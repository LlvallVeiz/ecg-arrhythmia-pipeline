"""Detector evaluation and hand-check validation cases."""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np

from .features import pnn50_percent, poincare_sd1_sd2, rmssd_ms, sdnn_ms
from .filters import powerline_reduction_percent
from .generator import generate_ecg, preset_scenarios


@dataclass(frozen=True)
class DetectionMetrics:
    """One-to-one R-peak matching metrics."""

    true_positives: int
    false_positives: int
    false_negatives: int
    sensitivity: float
    positive_predictive_value: float
    f1_score: float
    timing_mae_ms: float
    timing_rmse_ms: float
    timing_max_abs_ms: float
    matched_pairs: tuple[tuple[int, int], ...]

    def to_dict(self) -> dict[str, object]:
        data = asdict(self)
        data["matched_pairs"] = [list(pair) for pair in self.matched_pairs]
        return data


def match_peaks(
    truth_peaks: np.ndarray,
    detected_peaks: np.ndarray,
    fs_hz: float,
    tolerance_ms: float = 100.0,
) -> tuple[tuple[int, int], ...]:
    """Greedily match detected peaks to nearest unmatched truth peaks."""

    truth = np.asarray(truth_peaks, dtype=int)
    detected = np.asarray(detected_peaks, dtype=int)
    tolerance = int(round(tolerance_ms / 1000.0 * fs_hz))
    candidates: list[tuple[int, int, int]] = []
    for truth_index, truth_peak in enumerate(truth):
        for detected_index, detected_peak in enumerate(detected):
            distance = abs(int(detected_peak) - int(truth_peak))
            if distance <= tolerance:
                candidates.append((distance, truth_index, detected_index))
    candidates.sort()
    used_truth: set[int] = set()
    used_detected: set[int] = set()
    pairs: list[tuple[int, int]] = []
    for _, truth_index, detected_index in candidates:
        if truth_index in used_truth or detected_index in used_detected:
            continue
        used_truth.add(truth_index)
        used_detected.add(detected_index)
        pairs.append((int(truth[truth_index]), int(detected[detected_index])))
    return tuple(sorted(pairs))


def evaluate_detection(
    truth_peaks: np.ndarray,
    detected_peaks: np.ndarray,
    fs_hz: float,
    tolerance_ms: float = 100.0,
) -> DetectionMetrics:
    """Compute sensitivity, PPV, F1 and R-peak timing errors."""

    truth = np.asarray(truth_peaks, dtype=int)
    detected = np.asarray(detected_peaks, dtype=int)
    pairs = match_peaks(truth, detected, fs_hz, tolerance_ms)
    tp = len(pairs)
    fp = len(detected) - tp
    fn = len(truth) - tp
    sensitivity = tp / len(truth) if len(truth) else float("nan")
    ppv = tp / len(detected) if len(detected) else float("nan")
    f1 = (
        2.0 * sensitivity * ppv / (sensitivity + ppv)
        if np.isfinite(sensitivity) and np.isfinite(ppv) and sensitivity + ppv > 0
        else float("nan")
    )
    errors_ms = np.array(
        [(detected_peak - truth_peak) / fs_hz * 1000.0 for truth_peak, detected_peak in pairs],
        dtype=float,
    )
    return DetectionMetrics(
        true_positives=tp,
        false_positives=fp,
        false_negatives=fn,
        sensitivity=float(sensitivity),
        positive_predictive_value=float(ppv),
        f1_score=float(f1),
        timing_mae_ms=float(np.mean(np.abs(errors_ms))) if len(errors_ms) else float("nan"),
        timing_rmse_ms=float(np.sqrt(np.mean(errors_ms**2))) if len(errors_ms) else float("nan"),
        timing_max_abs_ms=float(np.max(np.abs(errors_ms))) if len(errors_ms) else float("nan"),
        matched_pairs=pairs,
    )


def heart_rate_error_bpm(truth_bpm: float, measured_bpm: float) -> float:
    """Absolute heart-rate error in bpm."""

    return float(abs(measured_bpm - truth_bpm))


@dataclass(frozen=True)
class ValidationCase:
    """One executable validation case."""

    name: str
    expected: str
    observed: str
    passed: bool
    detail: str = ""


def _format_float(value: float, digits: int = 6) -> str:
    return f"{value:.{digits}f}"


def run_validation_cases() -> tuple[ValidationCase, ...]:
    """Run hand-check and end-to-end synthetic validation cases.

    The pipeline import is local to avoid a module cycle: ``pipeline`` uses
    detector evaluation, while this validation suite exercises the pipeline.
    """

    from .pipeline import analyze_generated

    cases: list[ValidationCase] = []
    rr = np.array([800.0, 820.0, 780.0, 800.0, 840.0])
    expected_sdnn = 22.80350850198276
    expected_rmssd = 31.622776601683793
    sd1, sd2 = poincare_sd1_sd2(rr)
    cases.append(
        ValidationCase(
            "hand_sdnn",
            _format_float(expected_sdnn),
            _format_float(sdnn_ms(rr)),
            abs(sdnn_ms(rr) - expected_sdnn) < 1e-9,
            "RR = [800, 820, 780, 800, 840] ms; sample SD",
        )
    )
    cases.append(
        ValidationCase(
            "hand_rmssd",
            _format_float(expected_rmssd),
            _format_float(rmssd_ms(rr)),
            abs(rmssd_ms(rr) - expected_rmssd) < 1e-9,
            "successive differences [20, -40, 20, 40] ms",
        )
    )
    cases.append(
        ValidationCase(
            "hand_poincare",
            "SD1 24.494897, SD2 20.976177",
            f"SD1 {_format_float(sd1)}, SD2 {_format_float(sd2)}",
            abs(sd1 - 24.49489742783178) < 1e-9 and abs(sd2 - 20.97617696340303) < 1e-9,
            "SDSD = sqrt(1200) ms",
        )
    )
    nn50, pnn50 = pnn50_percent(np.array([800.0, 900.0, 780.0, 850.0]))
    cases.append(
        ValidationCase(
            "hand_pnn50",
            "NN50 3, pNN50 100.000000%",
            f"NN50 {nn50}, pNN50 {_format_float(pnn50)}%",
            nn50 == 3 and abs(pnn50 - 100.0) < 1e-12,
            "successive differences [100, -120, 70] ms",
        )
    )

    fs = 250.0
    t = np.arange(int(4 * fs)) / fs
    powerline = 0.2 * np.sin(2 * np.pi * 10 * t) + 0.1 * np.sin(2 * np.pi * 50 * t)
    reduction = powerline_reduction_percent(powerline, fs, 50.0, 30.0)
    cases.append(
        ValidationCase(
            "notch_50hz_energy_reduction",
            "> 90%",
            f"{reduction:.3f}%",
            reduction > 90.0,
            "Welch energy in 49–51 Hz before/after notch",
        )
    )

    presets = preset_scenarios()
    analyses = {}
    for name in ("normal_clean", "sinus_tachycardia", "sinus_bradycardia", "af_like", "pvc"):
        analyses[name] = analyze_generated(generate_ecg(presets[name]))

    clean = analyses["normal_clean"]
    assert clean.evaluation is not None
    cases.append(
        ValidationCase(
            "clean_qrs_detection",
            "Se >= 0.98, PPV >= 0.98, MAE < 20 ms",
            (
                f"Se {clean.evaluation.sensitivity:.4f}, "
                f"PPV {clean.evaluation.positive_predictive_value:.4f}, "
                f"MAE {clean.evaluation.timing_mae_ms:.3f} ms"
            ),
            clean.evaluation.sensitivity >= 0.98
            and clean.evaluation.positive_predictive_value >= 0.98
            and clean.evaluation.timing_mae_ms < 20.0,
            "normal_clean synthetic scenario",
        )
    )
    hr_error = heart_rate_error_bpm(clean.truth_bpm or float("nan"), clean.features.mean_hr_bpm)
    cases.append(
        ValidationCase(
            "clean_heart_rate",
            "absolute error < 2 bpm",
            f"{hr_error:.3f} bpm",
            hr_error < 2.0,
            f"truth {clean.truth_bpm:.3f} bpm; measured {clean.features.mean_hr_bpm:.3f} bpm",
        )
    )
    cases.append(
        ValidationCase(
            "tachycardia_screen",
            "tachycardia_rate_flag",
            analyses["sinus_tachycardia"].screening.primary_label,
            analyses["sinus_tachycardia"].screening.primary_label == "tachycardia_rate_flag",
            f"measured HR {analyses['sinus_tachycardia'].features.mean_hr_bpm:.3f} bpm",
        )
    )
    cases.append(
        ValidationCase(
            "bradycardia_screen",
            "bradycardia_rate_flag",
            analyses["sinus_bradycardia"].screening.primary_label,
            analyses["sinus_bradycardia"].screening.primary_label == "bradycardia_rate_flag",
            f"measured HR {analyses['sinus_bradycardia'].features.mean_hr_bpm:.3f} bpm",
        )
    )
    cases.append(
        ValidationCase(
            "af_like_screen",
            "suspected_af_pattern",
            analyses["af_like"].screening.primary_label,
            analyses["af_like"].screening.primary_label == "suspected_af_pattern",
            f"pRR3.25% {analyses['af_like'].features.prr_3_25_percent:.3f}%",
        )
    )
    pvc_truth = sum(1 for label in analyses["pvc"].truth_labels or () if label == "V")
    cases.append(
        ValidationCase(
            "pvc_screen",
            f"{pvc_truth} PVC-like beats",
            f"{analyses['pvc'].screening.pvc_count} PVC-like beats",
            analyses["pvc"].screening.pvc_count == pvc_truth and pvc_truth > 0,
            "premature timing plus wide/high-energy morphology",
        )
    )
    return tuple(cases)
