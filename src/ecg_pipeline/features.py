"""RR-interval and heart-rate-variability features.

Definitions follow the Task Force HRV nomenclature where applicable.  SDNN
and SDSD use the sample standard deviation (``ddof=1``); this convention is
stated explicitly because HRV software packages differ in small details.
Frequency-domain values from recordings shorter than five minutes are
reported with a warning flag and must not be treated as standardized
short-term HRV measurements.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
from scipy import signal as scipy_signal


def _trapz(y: np.ndarray, x: np.ndarray) -> float:
    """Trapezoidal integration across NumPy 1.x and 2.x naming."""

    trapezoid = getattr(np, "trapezoid", None)
    if trapezoid is not None:
        return float(trapezoid(y, x))
    return float(np.trapz(y, x))


@dataclass(frozen=True)
class HRVFeatures:
    """Time-, frequency- and nonlinear-domain HRV summary."""

    beat_count: int
    rr_count: int
    duration_s: float
    mean_rr_ms: float
    median_rr_ms: float
    min_rr_ms: float
    max_rr_ms: float
    mean_hr_bpm: float
    sdnn_ms: float
    rmssd_ms: float
    sdsd_ms: float
    nn50_count: int
    pnn50_percent: float
    cv_rr: float
    prr_3_25_percent: float
    prr_50_percent: float
    lf_power_ms2: float
    hf_power_ms2: float
    total_power_ms2: float
    lf_hf_ratio: float
    lf_normalized_units: float
    hf_normalized_units: float
    sd1_ms: float
    sd2_ms: float
    sd2_sd1_ratio: float
    sample_entropy: float
    shannon_entropy_bits: float
    frequency_domain_short_recording: bool

    def to_dict(self) -> dict[str, float | int | bool]:
        return asdict(self)


def rr_intervals_ms(r_peaks: np.ndarray, fs_hz: float) -> np.ndarray:
    """Convert R-peak sample indices to RR intervals in milliseconds."""

    peaks = np.asarray(r_peaks, dtype=float)
    if fs_hz <= 0:
        raise ValueError("fs_hz must be positive")
    if len(peaks) < 2:
        return np.array([], dtype=float)
    if np.any(np.diff(peaks) <= 0):
        raise ValueError("R peaks must be strictly increasing")
    return np.diff(peaks) / fs_hz * 1000.0


def successive_differences_ms(rr_ms: np.ndarray) -> np.ndarray:
    rr = np.asarray(rr_ms, dtype=float)
    return np.diff(rr) if len(rr) >= 2 else np.array([], dtype=float)


def sdnn_ms(rr_ms: np.ndarray) -> float:
    """Sample standard deviation of RR intervals."""

    rr = np.asarray(rr_ms, dtype=float)
    return float(np.std(rr, ddof=1)) if len(rr) >= 2 else float("nan")


def rmssd_ms(rr_ms: np.ndarray) -> float:
    """Root mean square of successive RR differences."""

    diffs = successive_differences_ms(rr_ms)
    return float(np.sqrt(np.mean(diffs**2))) if len(diffs) else float("nan")


def sdsd_ms(rr_ms: np.ndarray) -> float:
    """Sample standard deviation of successive RR differences."""

    diffs = successive_differences_ms(rr_ms)
    return float(np.std(diffs, ddof=1)) if len(diffs) >= 2 else float("nan")


def pnn50_percent(rr_ms: np.ndarray) -> tuple[int, float]:
    """Count and percentage of successive differences exceeding 50 ms."""

    diffs = successive_differences_ms(rr_ms)
    if not len(diffs):
        return 0, float("nan")
    count = int(np.count_nonzero(np.abs(diffs) > 50.0))
    return count, float(100.0 * count / len(diffs))


def prr_percent(rr_ms: np.ndarray, relative_change_percent: float = 3.25) -> float:
    """Percentage of successive RR changes at least ``x`` percent.

    The denominator is the preceding RR interval, matching the pRRx%
    definition used in the AF-screening literature cited in the research
    notes.
    """

    rr = np.asarray(rr_ms, dtype=float)
    if len(rr) < 2:
        return float("nan")
    if np.any(rr <= 0):
        raise ValueError("RR intervals must be positive")
    relative = np.abs(np.diff(rr)) / rr[:-1] * 100.0
    return float(100.0 * np.mean(relative >= relative_change_percent))


def prr50_percent(rr_ms: np.ndarray) -> float:
    """Percentage of successive RR differences of at least 50 ms."""

    diffs = successive_differences_ms(rr_ms)
    if not len(diffs):
        return float("nan")
    return float(100.0 * np.mean(np.abs(diffs) >= 50.0))


def poincare_sd1_sd2(rr_ms: np.ndarray) -> tuple[float, float]:
    """Return Poincaré SD1 and SD2 in milliseconds."""

    sdnn = sdnn_ms(rr_ms)
    sdsd = sdsd_ms(rr_ms)
    if not np.isfinite(sdnn) or not np.isfinite(sdsd):
        return float("nan"), float("nan")
    sd1 = float(np.sqrt(0.5) * sdsd)
    sd2 = float(np.sqrt(max(0.0, 2.0 * sdnn**2 - 0.5 * sdsd**2)))
    return sd1, sd2


def sample_entropy(
    values: np.ndarray,
    embedding_dimension: int = 2,
    tolerance_factor: float = 0.2,
) -> float:
    """Compute sample entropy with Chebyshev template distance.

    Templates of length ``m`` and ``m+1`` use the same starting positions so
    a constant series returns zero.  Self-matches are excluded.
    """

    series = np.asarray(values, dtype=float)
    m = int(embedding_dimension)
    if m < 1:
        raise ValueError("embedding_dimension must be positive")
    if tolerance_factor < 0:
        raise ValueError("tolerance_factor must be non-negative")
    if len(series) < m + 2:
        return float("nan")
    tolerance = tolerance_factor * float(np.std(series, ddof=1))
    starts = len(series) - m
    if starts < 2:
        return float("nan")

    def count_matches(length: int) -> int:
        templates = np.lib.stride_tricks.sliding_window_view(series, length)[:starts]
        count = 0
        for i in range(starts):
            distances = np.max(np.abs(templates[i + 1 :] - templates[i]), axis=1)
            count += int(np.count_nonzero(distances <= tolerance))
        return count

    b_count = count_matches(m)
    a_count = count_matches(m + 1)
    if b_count == 0 or a_count == 0:
        return float("nan")
    return float(-np.log(a_count / b_count))


def shannon_entropy_bits(rr_ms: np.ndarray, bins: int = 16) -> float:
    """Histogram Shannon entropy of RR intervals, in bits."""

    rr = np.asarray(rr_ms, dtype=float)
    if len(rr) < 2:
        return float("nan")
    counts, _ = np.histogram(rr, bins=bins)
    probabilities = counts[counts > 0] / len(rr)
    return float(-np.sum(probabilities * np.log2(probabilities)))


def frequency_domain_hrv(
    r_peaks: np.ndarray,
    fs_hz: float,
    resample_hz: float = 4.0,
) -> dict[str, float | bool]:
    """Estimate LF/HF power from a resampled RR tachogram.

    RR intervals are placed at the time of the second beat, linearly
    interpolated to ``resample_hz``, detrended, and analyzed with Welch's
    method.  LF is 0.04–0.15 Hz and HF is 0.15–0.40 Hz.
    """

    peaks = np.asarray(r_peaks, dtype=float)
    rr_ms = rr_intervals_ms(peaks, fs_hz)
    duration_s = float((peaks[-1] - peaks[0]) / fs_hz) if len(peaks) >= 2 else 0.0
    empty = {
        "lf_power_ms2": float("nan"),
        "hf_power_ms2": float("nan"),
        "total_power_ms2": float("nan"),
        "lf_hf_ratio": float("nan"),
        "lf_normalized_units": float("nan"),
        "hf_normalized_units": float("nan"),
        "frequency_domain_short_recording": True,
    }
    if len(rr_ms) < 8 or duration_s <= 0:
        return empty

    beat_times = peaks[1:] / fs_hz
    uniform_times = np.arange(beat_times[0], beat_times[-1], 1.0 / resample_hz)
    if len(uniform_times) < 16:
        return empty
    tachogram = np.interp(uniform_times, beat_times, rr_ms)
    tachogram = scipy_signal.detrend(tachogram, type="linear")
    nperseg = min(len(tachogram), 256)
    freqs, psd = scipy_signal.welch(
        tachogram, fs=resample_hz, window="hann", nperseg=nperseg
    )

    def integrate(low: float, high: float) -> float:
        mask = (freqs >= low) & (freqs <= high)
        return _trapz(psd[mask], freqs[mask]) if np.count_nonzero(mask) > 1 else 0.0

    lf = integrate(0.04, 0.15)
    hf = integrate(0.15, 0.40)
    total = integrate(0.0, 0.40)
    denominator = lf + hf
    return {
        "lf_power_ms2": lf,
        "hf_power_ms2": hf,
        "total_power_ms2": total,
        "lf_hf_ratio": float(lf / hf) if hf > 0 else float("nan"),
        "lf_normalized_units": float(100.0 * lf / denominator) if denominator > 0 else float("nan"),
        "hf_normalized_units": float(100.0 * hf / denominator) if denominator > 0 else float("nan"),
        "frequency_domain_short_recording": bool(duration_s < 300.0),
    }


def compute_hrv_features(r_peaks: np.ndarray, fs_hz: float) -> HRVFeatures:
    """Compute the complete HRV feature set for detected R peaks."""

    peaks = np.asarray(r_peaks, dtype=int)
    rr_ms = rr_intervals_ms(peaks, fs_hz)
    duration_s = float((peaks[-1] - peaks[0]) / fs_hz) if len(peaks) >= 2 else 0.0
    if not len(rr_ms):
        nan = float("nan")
        return HRVFeatures(
            beat_count=len(peaks),
            rr_count=0,
            duration_s=duration_s,
            mean_rr_ms=nan,
            median_rr_ms=nan,
            min_rr_ms=nan,
            max_rr_ms=nan,
            mean_hr_bpm=nan,
            sdnn_ms=nan,
            rmssd_ms=nan,
            sdsd_ms=nan,
            nn50_count=0,
            pnn50_percent=nan,
            cv_rr=nan,
            prr_3_25_percent=nan,
            prr_50_percent=nan,
            lf_power_ms2=nan,
            hf_power_ms2=nan,
            total_power_ms2=nan,
            lf_hf_ratio=nan,
            lf_normalized_units=nan,
            hf_normalized_units=nan,
            sd1_ms=nan,
            sd2_ms=nan,
            sd2_sd1_ratio=nan,
            sample_entropy=nan,
            shannon_entropy_bits=nan,
            frequency_domain_short_recording=True,
        )

    mean_rr = float(np.mean(rr_ms))
    sdnn = sdnn_ms(rr_ms)
    nn50, pnn50 = pnn50_percent(rr_ms)
    sd1, sd2 = poincare_sd1_sd2(rr_ms)
    freq = frequency_domain_hrv(peaks, fs_hz)
    return HRVFeatures(
        beat_count=len(peaks),
        rr_count=len(rr_ms),
        duration_s=duration_s,
        mean_rr_ms=mean_rr,
        median_rr_ms=float(np.median(rr_ms)),
        min_rr_ms=float(np.min(rr_ms)),
        max_rr_ms=float(np.max(rr_ms)),
        mean_hr_bpm=float(60000.0 / mean_rr),
        sdnn_ms=sdnn,
        rmssd_ms=rmssd_ms(rr_ms),
        sdsd_ms=sdsd_ms(rr_ms),
        nn50_count=nn50,
        pnn50_percent=pnn50,
        cv_rr=float(sdnn / mean_rr) if np.isfinite(sdnn) else float("nan"),
        prr_3_25_percent=prr_percent(rr_ms, 3.25),
        prr_50_percent=prr50_percent(rr_ms),
        lf_power_ms2=float(freq["lf_power_ms2"]),
        hf_power_ms2=float(freq["hf_power_ms2"]),
        total_power_ms2=float(freq["total_power_ms2"]),
        lf_hf_ratio=float(freq["lf_hf_ratio"]),
        lf_normalized_units=float(freq["lf_normalized_units"]),
        hf_normalized_units=float(freq["hf_normalized_units"]),
        sd1_ms=sd1,
        sd2_ms=sd2,
        sd2_sd1_ratio=float(sd2 / sd1) if sd1 and np.isfinite(sd1) and sd1 > 0 else float("nan"),
        sample_entropy=sample_entropy(rr_ms),
        shannon_entropy_bits=shannon_entropy_bits(rr_ms),
        frequency_domain_short_recording=bool(freq["frequency_domain_short_recording"]),
    )
