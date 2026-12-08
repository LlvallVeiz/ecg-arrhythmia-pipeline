"""Transparent rule-based beat and rhythm screening for synthetic ECGs.

The output labels are screening flags for generated teaching signals.  They
are not diagnoses and must not be used to interpret a person's ECG.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np

from .config import ScreeningConfig
from .features import HRVFeatures


@dataclass(frozen=True)
class BeatClassification:
    """Classification evidence for one detected beat."""

    beat_index: int
    sample: int
    label: str
    rr_prev_ms: float | None
    rr_next_ms: float | None
    local_median_rr_ms: float | None
    prematurity_ratio: float | None
    qrs_width_ms: float
    qrs_energy_ratio: float
    reasons: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class ScreeningFinding:
    """One rhythm-screening finding with its numerical evidence."""

    code: str
    label: str
    evidence: str
    threshold: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


@dataclass(frozen=True)
class RhythmScreening:
    """Primary screening label plus all supporting findings."""

    primary_label: str
    findings: tuple[ScreeningFinding, ...]
    pvc_count: int
    pvc_burden_percent: float

    def to_dict(self) -> dict[str, object]:
        return {
            "primary_label": self.primary_label,
            "findings": [finding.to_dict() for finding in self.findings],
            "pvc_count": self.pvc_count,
            "pvc_burden_percent": self.pvc_burden_percent,
        }


def _moving_average(values: np.ndarray, window: int) -> np.ndarray:
    if window <= 1:
        return values.copy()
    return np.convolve(values, np.ones(window) / window, mode="same")


def qrs_width_ms(signal_mv: np.ndarray, peak: int, fs_hz: float) -> float:
    """Estimate QRS width from a smoothed absolute-deflection envelope.

    The contiguous envelope region around the R peak above 15% of its local
    maximum is measured, with expansion capped at ±120 ms so neighbouring P
    or T components at short RR intervals cannot inflate the estimate.  This
    is a reproducible teaching estimate, not a clinical QRS-duration
    measurement from diagnostic leads.
    """

    signal = np.asarray(signal_mv, dtype=float)
    if not 0 <= peak < len(signal):
        raise ValueError("peak lies outside the signal")
    half = int(round(0.16 * fs_hz))
    start = max(0, peak - half)
    stop = min(len(signal), peak + half + 1)
    segment = signal[start:stop]
    edge_count = max(1, int(round(0.02 * fs_hz)))
    baseline = float(np.median(np.concatenate([segment[:edge_count], segment[-edge_count:]])))
    envelope = _moving_average(np.abs(segment - baseline), max(1, int(round(0.015 * fs_hz))))
    center = peak - start
    search_half = int(round(0.08 * fs_hz))
    lo = max(0, center - search_half)
    hi = min(len(envelope), center + search_half + 1)
    peak_env_index = lo + int(np.argmax(envelope[lo:hi]))
    threshold = 0.15 * float(envelope[peak_env_index])
    max_half_width = int(round(0.12 * fs_hz))
    left = peak_env_index
    while (
        left > 0
        and peak_env_index - left < max_half_width
        and envelope[left - 1] > threshold
    ):
        left -= 1
    right = peak_env_index
    while (
        right < len(envelope) - 1
        and right - peak_env_index < max_half_width
        and envelope[right + 1] > threshold
    ):
        right += 1
    return float((right - left + 1) / fs_hz * 1000.0)


def qrs_energy(signal_mv: np.ndarray, peak: int, fs_hz: float) -> float:
    """Sum squared signal in a ±80 ms QRS window."""

    signal = np.asarray(signal_mv, dtype=float)
    half = int(round(0.08 * fs_hz))
    start = max(0, peak - half)
    stop = min(len(signal), peak + half + 1)
    segment = signal[start:stop]
    baseline = float(np.median(segment)) if len(segment) else 0.0
    return float(np.sum((segment - baseline) ** 2))


def classify_beats(
    signal_mv: np.ndarray,
    r_peaks: np.ndarray,
    fs_hz: float,
    config: ScreeningConfig | None = None,
) -> tuple[BeatClassification, ...]:
    """Classify detected beats as normal, PVC-like, or other flagged beats."""

    cfg = config or ScreeningConfig()
    cfg.validate()
    peaks = np.asarray(r_peaks, dtype=int)
    if len(peaks) == 0:
        return ()
    rr_ms = np.diff(peaks) / fs_hz * 1000.0 if len(peaks) > 1 else np.array([])
    widths = np.array([qrs_width_ms(signal_mv, int(peak), fs_hz) for peak in peaks])
    energies = np.array([qrs_energy(signal_mv, int(peak), fs_hz) for peak in peaks])
    median_energy = float(np.median(energies)) if len(energies) else 0.0

    results: list[BeatClassification] = []
    for i, peak in enumerate(peaks):
        rr_prev = float(rr_ms[i - 1]) if i > 0 else None
        rr_next = float(rr_ms[i]) if i < len(rr_ms) else None
        local_values: list[float] = []
        for j in range(max(0, i - 5), min(len(rr_ms), i + 5)):
            if j not in (i - 1, i):
                local_values.append(float(rr_ms[j]))
        local_median = float(np.median(local_values)) if local_values else None
        prematurity = (
            float(rr_prev / local_median)
            if rr_prev is not None and local_median not in (None, 0)
            else None
        )
        energy_ratio = float(energies[i] / median_energy) if median_energy > 0 else float("nan")
        premature = prematurity is not None and prematurity <= cfg.pvc_prematurity_ratio
        wide = widths[i] >= cfg.wide_qrs_ms
        energetic = np.isfinite(energy_ratio) and energy_ratio >= cfg.pvc_energy_ratio

        reasons: list[str] = []
        if premature:
            reasons.append(f"prematurity ratio {prematurity:.3f} <= {cfg.pvc_prematurity_ratio:.2f}")
        if wide:
            reasons.append(f"QRS width estimate {widths[i]:.1f} ms >= {cfg.wide_qrs_ms:.0f} ms")
        if energetic:
            reasons.append(f"QRS energy ratio {energy_ratio:.2f} >= {cfg.pvc_energy_ratio:.2f}")

        if premature and wide:
            label = "pvc_like"
        elif premature and energetic and widths[i] >= 0.85 * cfg.wide_qrs_ms:
            label = "pvc_like"
            reasons.append("premature beat with broad/high-energy morphology")
        elif wide:
            label = "wide_beat"
        elif premature:
            label = "premature_narrow_beat"
        else:
            label = "normal"
            reasons.append("no prematurity or wide-QRS flag")

        results.append(
            BeatClassification(
                beat_index=i,
                sample=int(peak),
                label=label,
                rr_prev_ms=rr_prev,
                rr_next_ms=rr_next,
                local_median_rr_ms=local_median,
                prematurity_ratio=prematurity,
                qrs_width_ms=float(widths[i]),
                qrs_energy_ratio=energy_ratio,
                reasons=tuple(reasons),
            )
        )
    return tuple(results)


def screen_rhythm(
    features: HRVFeatures,
    beats: tuple[BeatClassification, ...],
    config: ScreeningConfig | None = None,
) -> RhythmScreening:
    """Apply documented rate, irregularity and PVC screening rules."""

    cfg = config or ScreeningConfig()
    cfg.validate()
    findings: list[ScreeningFinding] = []
    pvc_count = sum(1 for beat in beats if beat.label == "pvc_like")
    burden = 100.0 * pvc_count / len(beats) if beats else 0.0

    if features.rr_count < 5 or not np.isfinite(features.mean_hr_bpm):
        findings.append(
            ScreeningFinding(
                code="insufficient_data",
                label="Insufficient RR data",
                evidence=f"{features.rr_count} RR intervals available",
                threshold="at least 5 RR intervals required by this teaching pipeline",
            )
        )
        return RhythmScreening("insufficient_data", tuple(findings), pvc_count, burden)

    if features.mean_hr_bpm > cfg.tachycardia_bpm:
        findings.append(
            ScreeningFinding(
                code="tachycardia_rate_flag",
                label="Tachycardia-rate flag",
                evidence=f"mean HR {features.mean_hr_bpm:.2f} bpm",
                threshold=f"mean HR > {cfg.tachycardia_bpm:.0f} bpm",
            )
        )
    elif features.mean_hr_bpm < cfg.bradycardia_bpm:
        findings.append(
            ScreeningFinding(
                code="bradycardia_rate_flag",
                label="Bradycardia-rate flag",
                evidence=f"mean HR {features.mean_hr_bpm:.2f} bpm",
                threshold=f"mean HR < {cfg.bradycardia_bpm:.0f} bpm",
            )
        )

    af_threshold_met = (
        np.isfinite(features.prr_3_25_percent)
        and features.prr_3_25_percent >= cfg.af_prr_threshold_percent
    )
    if af_threshold_met and features.duration_s >= cfg.af_min_duration_s:
        findings.append(
            ScreeningFinding(
                code="suspected_af_pattern",
                label="Suspected AF-like irregular RR pattern",
                evidence=(
                    f"pRR3.25% {features.prr_3_25_percent:.2f}%, "
                    f"CV {features.cv_rr:.3f}, RMSSD {features.rmssd_ms:.2f} ms, "
                    f"sample entropy {features.sample_entropy:.3f}"
                ),
                threshold=(
                    f"pRR3.25% >= {cfg.af_prr_threshold_percent:.2f}% on an approximately "
                    "60-second segment"
                ),
            )
        )
    elif af_threshold_met:
        findings.append(
            ScreeningFinding(
                code="irregular_rr_pattern_short_segment",
                label="Irregular RR pattern on a short segment",
                evidence=f"pRR3.25% {features.prr_3_25_percent:.2f}%",
                threshold="AF pRR operating point not applied below the configured duration",
            )
        )

    if pvc_count:
        findings.append(
            ScreeningFinding(
                code="pvc_like_beats",
                label="PVC-like beats detected",
                evidence=f"{pvc_count} of {len(beats)} beats ({burden:.2f}%)",
                threshold="premature timing plus wide/high-energy QRS morphology",
            )
        )

    codes = {finding.code for finding in findings}
    if "suspected_af_pattern" in codes:
        primary = "suspected_af_pattern"
    elif "tachycardia_rate_flag" in codes:
        primary = "tachycardia_rate_flag"
    elif "bradycardia_rate_flag" in codes:
        primary = "bradycardia_rate_flag"
    elif "pvc_like_beats" in codes:
        primary = "pvc_like_beats"
    elif "irregular_rr_pattern_short_segment" in codes:
        primary = "irregular_rr_pattern_short_segment"
    else:
        primary = "no_screening_flag"
        findings.append(
            ScreeningFinding(
                code="no_screening_flag",
                label="No screening flag",
                evidence=(
                    f"mean HR {features.mean_hr_bpm:.2f} bpm; "
                    f"pRR3.25% {features.prr_3_25_percent:.2f}%"
                ),
                threshold="rate and irregularity rules above were not triggered",
            )
        )

    return RhythmScreening(primary, tuple(findings), pvc_count, float(burden))
