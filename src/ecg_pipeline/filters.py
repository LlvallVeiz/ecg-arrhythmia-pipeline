"""ECG pre-processing filters.

The functions use zero-phase filtering for offline teaching analysis.  That
choice preserves R-peak timing in stored recordings; it is not a claim that
the same implementation could run causally on a bedside monitor.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import signal as scipy_signal

from .config import FilterConfig


def _trapz(y: np.ndarray, x: np.ndarray) -> float:
    """Trapezoidal integration across NumPy 1.x and 2.x naming."""

    trapezoid = getattr(np, "trapezoid", None)
    if trapezoid is not None:
        return float(trapezoid(y, x))
    return float(np.trapz(y, x))


@dataclass(frozen=True)
class PreprocessedECG:
    """Intermediate and final pre-processing outputs."""

    raw_mv: np.ndarray
    baseline_removed_mv: np.ndarray
    notched_mv: np.ndarray
    bandpassed_mv: np.ndarray
    filtered_mv: np.ndarray


def validate_signal(signal_mv: np.ndarray, fs_hz: float) -> np.ndarray:
    """Validate and return a one-dimensional float signal."""

    signal = np.asarray(signal_mv, dtype=float)
    if signal.ndim != 1:
        raise ValueError("signal must be one-dimensional")
    if len(signal) < 16:
        raise ValueError("signal is too short")
    if not np.all(np.isfinite(signal)):
        raise ValueError("signal contains non-finite values")
    if fs_hz <= 0:
        raise ValueError("fs_hz must be positive")
    return signal


def _filtfilt(sos: np.ndarray, signal: np.ndarray) -> np.ndarray:
    # sosfiltfilt needs a minimum length related to its padding.  Very short
    # teaching snippets fall back to causal filtering rather than failing.
    try:
        return scipy_signal.sosfiltfilt(sos, signal)
    except ValueError:
        return scipy_signal.sosfilt(sos, signal)


def butter_bandpass(
    signal_mv: np.ndarray,
    fs_hz: float,
    low_hz: float,
    high_hz: float,
    order: int = 4,
) -> np.ndarray:
    """Apply a zero-phase Butterworth bandpass filter."""

    signal = validate_signal(signal_mv, fs_hz)
    if not 0 < low_hz < high_hz < fs_hz / 2.0:
        raise ValueError("bandpass limits must lie inside (0, Nyquist)")
    sos = scipy_signal.butter(
        order, [low_hz, high_hz], btype="bandpass", fs=fs_hz, output="sos"
    )
    return _filtfilt(sos, signal)


def butter_highpass(
    signal_mv: np.ndarray,
    fs_hz: float,
    cutoff_hz: float,
    order: int = 2,
) -> np.ndarray:
    """Apply a zero-phase Butterworth highpass filter."""

    signal = validate_signal(signal_mv, fs_hz)
    if not 0 < cutoff_hz < fs_hz / 2.0:
        raise ValueError("cutoff_hz must lie inside (0, Nyquist)")
    sos = scipy_signal.butter(order, cutoff_hz, btype="highpass", fs=fs_hz, output="sos")
    return _filtfilt(sos, signal)


def notch_filter(
    signal_mv: np.ndarray,
    fs_hz: float,
    notch_hz: float = 50.0,
    quality: float = 30.0,
) -> np.ndarray:
    """Apply a zero-phase IIR notch filter."""

    signal = validate_signal(signal_mv, fs_hz)
    if not 0 < notch_hz < fs_hz / 2.0:
        raise ValueError("notch_hz must lie inside (0, Nyquist)")
    if quality <= 0:
        raise ValueError("quality must be positive")
    b, a = scipy_signal.iirnotch(notch_hz, quality, fs=fs_hz)
    try:
        return scipy_signal.filtfilt(b, a, signal)
    except ValueError:
        return scipy_signal.lfilter(b, a, signal)


def remove_baseline_median(
    signal_mv: np.ndarray,
    fs_hz: float,
    window_s: float = 0.8,
) -> np.ndarray:
    """Remove a slowly varying baseline estimated by a median filter."""

    signal = validate_signal(signal_mv, fs_hz)
    if window_s <= 0:
        raise ValueError("window_s must be positive")
    kernel = int(round(window_s * fs_hz))
    if kernel % 2 == 0:
        kernel += 1
    kernel = max(kernel, 3)
    if kernel >= len(signal):
        kernel = len(signal) - 1 if len(signal) % 2 == 0 else len(signal)
    baseline = scipy_signal.medfilt(signal, kernel_size=kernel)
    return signal - baseline


def normalize_signal(signal_mv: np.ndarray, method: str = "robust") -> np.ndarray:
    """Normalize a signal without changing its sample timing."""

    signal = np.asarray(signal_mv, dtype=float)
    if method == "none":
        return signal.copy()
    if method == "zscore":
        scale = float(np.std(signal))
        return (signal - np.mean(signal)) / scale if scale > 0 else np.zeros_like(signal)
    if method == "robust":
        center = float(np.median(signal))
        q1, q3 = np.percentile(signal, [25, 75])
        scale = float(q3 - q1)
        if scale <= 0:
            scale = float(np.std(signal))
        return (signal - center) / scale if scale > 0 else np.zeros_like(signal)
    raise ValueError(f"unknown normalization method: {method}")


def preprocess_ecg(
    signal_mv: np.ndarray,
    fs_hz: float,
    config: FilterConfig | None = None,
) -> PreprocessedECG:
    """Run baseline removal, notch filtering, bandpass and normalization."""

    cfg = config or FilterConfig()
    cfg.validate(fs_hz)
    raw = validate_signal(signal_mv, fs_hz)
    baseline_removed = remove_baseline_median(raw, fs_hz, cfg.baseline_window_s)
    notched = notch_filter(baseline_removed, fs_hz, cfg.notch_hz, cfg.notch_q)
    bandpassed = butter_bandpass(
        notched,
        fs_hz,
        cfg.bandpass_low_hz,
        cfg.bandpass_high_hz,
        cfg.bandpass_order,
    )
    filtered = normalize_signal(bandpassed, "robust") if cfg.normalize else bandpassed
    return PreprocessedECG(
        raw_mv=raw,
        baseline_removed_mv=baseline_removed,
        notched_mv=notched,
        bandpassed_mv=bandpassed,
        filtered_mv=filtered,
    )


def band_energy(
    signal_mv: np.ndarray,
    fs_hz: float,
    low_hz: float,
    high_hz: float,
) -> float:
    """Integrate Welch PSD over a frequency band."""

    signal = validate_signal(signal_mv, fs_hz)
    if not 0 <= low_hz < high_hz <= fs_hz / 2.0:
        raise ValueError("energy band must lie inside [0, Nyquist]")
    nperseg = min(len(signal), 1024)
    freqs, psd = scipy_signal.welch(signal, fs=fs_hz, nperseg=nperseg)
    mask = (freqs >= low_hz) & (freqs <= high_hz)
    if np.count_nonzero(mask) < 2:
        return float(np.sum(psd[mask]))
    return _trapz(psd[mask], freqs[mask])


def powerline_reduction_percent(
    signal_mv: np.ndarray,
    fs_hz: float,
    notch_hz: float = 50.0,
    quality: float = 30.0,
) -> float:
    """Measure percentage energy reduction in a ±1 Hz notch band."""

    before = band_energy(signal_mv, fs_hz, notch_hz - 1.0, notch_hz + 1.0)
    after_signal = notch_filter(signal_mv, fs_hz, notch_hz, quality)
    after = band_energy(after_signal, fs_hz, notch_hz - 1.0, notch_hz + 1.0)
    if before <= 0:
        return 0.0
    return float(100.0 * (before - after) / before)
