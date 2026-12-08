"""Pan–Tompkins-style QRS detection for offline synthetic ECGs.

The processing chain follows the recognizable Pan–Tompkins stages:

1. bandpass filtering around the QRS energy band;
2. derivative filtering to emphasize QRS slope;
3. squaring to make the result positive and emphasize large slopes;
4. moving-window integration over roughly one QRS width;
5. adaptive signal/noise thresholds with a refractory period and searchback.

This is an offline teaching adaptation: SciPy zero-phase filtering replaces
the original causal integer filters, and detected integrated peaks are
refined to the largest nearby filtered R deflection.  Those choices are
documented here rather than presented as an exact 1985 hardware replica.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import signal as scipy_signal

from .config import DetectorConfig
from .filters import butter_bandpass, validate_signal


@dataclass(frozen=True)
class DetectorResult:
    """QRS detector output and inspectable intermediate signals."""

    r_peaks: np.ndarray
    candidate_peaks: np.ndarray
    accepted_candidate_peaks: np.ndarray
    bandpassed_mv: np.ndarray
    derivative: np.ndarray
    squared: np.ndarray
    integrated: np.ndarray
    signal_peak_estimate: float
    noise_peak_estimate: float
    threshold_1: float
    threshold_2: float


def five_point_derivative(signal_mv: np.ndarray) -> np.ndarray:
    """Apply the five-point derivative used in Pan–Tompkins descriptions.

    The centered form is ``(2x[n] + x[n-1] - x[n-3] - 2x[n-4]) / 8`` after
    aligning the convolution output with the input samples.
    """

    signal = np.asarray(signal_mv, dtype=float)
    coefficients = np.array([2.0, 1.0, 0.0, -1.0, -2.0]) / 8.0
    padded = np.pad(signal, (2, 2), mode="edge")
    return np.convolve(padded, coefficients, mode="valid")


def moving_window_integration(signal_mv: np.ndarray, window_samples: int) -> np.ndarray:
    """Compute a centered moving average with an odd or even window."""

    signal = np.asarray(signal_mv, dtype=float)
    if window_samples < 1:
        raise ValueError("window_samples must be positive")
    if window_samples == 1:
        return signal.copy()
    kernel = np.ones(window_samples, dtype=float) / window_samples
    return np.convolve(signal, kernel, mode="same")


def _initial_thresholds(integrated: np.ndarray, fs_hz: float) -> tuple[float, float]:
    learn_samples = min(len(integrated), max(1, int(round(2.0 * fs_hz))))
    learning = integrated[:learn_samples]
    signal_peak = float(np.max(learning)) if len(learning) else 0.0
    noise_peak = float(np.mean(learning)) if len(learning) else 0.0
    if signal_peak <= 0:
        signal_peak = float(np.max(integrated)) if len(integrated) else 0.0
    return signal_peak, noise_peak


def _thresholds(signal_peak: float, noise_peak: float) -> tuple[float, float]:
    threshold_1 = noise_peak + 0.25 * (signal_peak - noise_peak)
    return float(threshold_1), float(0.5 * threshold_1)


def _refine_peak(
    filtered_mv: np.ndarray,
    candidate: int,
    fs_hz: float,
    window_s: float,
) -> int:
    half = max(1, int(round(window_s * fs_hz)))
    start = max(0, candidate - half)
    stop = min(len(filtered_mv), candidate + half + 1)
    segment = filtered_mv[start:stop]
    # Synthetic R waves are positive.  Using the largest absolute deflection
    # keeps the refinement usable for inverted teaching waveforms too.
    return int(start + np.argmax(np.abs(segment)))


def detect_qrs(
    signal_mv: np.ndarray,
    fs_hz: float,
    config: DetectorConfig | None = None,
    refinement_signal_mv: np.ndarray | None = None,
) -> DetectorResult:
    """Detect R peaks with adaptive thresholds and searchback."""

    cfg = config or DetectorConfig()
    cfg.validate(fs_hz)
    signal = validate_signal(signal_mv, fs_hz)
    bandpassed = butter_bandpass(
        signal,
        fs_hz,
        cfg.bandpass_low_hz,
        cfg.bandpass_high_hz,
        cfg.bandpass_order,
    )
    derivative = five_point_derivative(bandpassed)
    squared = derivative**2
    window = max(1, int(round(cfg.integration_window_s * fs_hz)))
    integrated = moving_window_integration(squared, window)

    if float(np.max(integrated)) <= 0:
        return DetectorResult(
            r_peaks=np.array([], dtype=int),
            candidate_peaks=np.array([], dtype=int),
            accepted_candidate_peaks=np.array([], dtype=int),
            bandpassed_mv=bandpassed,
            derivative=derivative,
            squared=squared,
            integrated=integrated,
            signal_peak_estimate=0.0,
            noise_peak_estimate=0.0,
            threshold_1=0.0,
            threshold_2=0.0,
        )

    distance = max(1, int(round(cfg.candidate_distance_s * fs_hz)))
    prominence = max(float(np.max(integrated)) * 0.02, np.finfo(float).eps)
    candidates, _ = scipy_signal.find_peaks(
        integrated, distance=distance, prominence=prominence
    )

    signal_peak, noise_peak = _initial_thresholds(integrated, fs_hz)
    threshold_1, threshold_2 = _thresholds(signal_peak, noise_peak)
    accepted: list[int] = []
    refractory = int(round(cfg.refractory_s * fs_hz))
    recent_rr: list[int] = []

    for candidate in candidates:
        candidate = int(candidate)
        value = float(integrated[candidate])
        if accepted and candidate - accepted[-1] < refractory:
            noise_peak = 0.125 * value + 0.875 * noise_peak
            threshold_1, threshold_2 = _thresholds(signal_peak, noise_peak)
            continue

        is_qrs = value > threshold_1
        if not is_qrs and accepted and len(recent_rr) >= 2:
            mean_rr = float(np.mean(recent_rr[-8:]))
            if candidate - accepted[-1] > cfg.searchback_factor * mean_rr:
                is_qrs = value > threshold_2

        if is_qrs:
            if accepted:
                recent_rr.append(candidate - accepted[-1])
            accepted.append(candidate)
            signal_peak = 0.125 * value + 0.875 * signal_peak
        else:
            noise_peak = 0.125 * value + 0.875 * noise_peak
        threshold_1, threshold_2 = _thresholds(signal_peak, noise_peak)

    refine_source = (
        validate_signal(refinement_signal_mv, fs_hz)
        if refinement_signal_mv is not None
        else bandpassed
    )
    refined = [
        _refine_peak(refine_source, candidate, fs_hz, cfg.refinement_window_s)
        for candidate in accepted
    ]

    # Refinement can theoretically move two candidates together.  Enforce a
    # unique, refractory-separated final sequence.
    final: list[int] = []
    for peak in refined:
        if not final or peak - final[-1] >= refractory:
            final.append(int(peak))
        elif abs(refine_source[peak]) > abs(refine_source[final[-1]]):
            final[-1] = int(peak)

    return DetectorResult(
        r_peaks=np.array(final, dtype=int),
        candidate_peaks=np.array(candidates, dtype=int),
        accepted_candidate_peaks=np.array(accepted, dtype=int),
        bandpassed_mv=bandpassed,
        derivative=derivative,
        squared=squared,
        integrated=integrated,
        signal_peak_estimate=float(signal_peak),
        noise_peak_estimate=float(noise_peak),
        threshold_1=float(threshold_1),
        threshold_2=float(threshold_2),
    )
