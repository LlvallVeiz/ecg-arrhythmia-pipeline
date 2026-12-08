"""End-to-end analysis orchestration."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .classify import BeatClassification, RhythmScreening, classify_beats, screen_rhythm
from .config import AnalysisConfig
from .evaluate import DetectionMetrics, evaluate_detection
from .features import HRVFeatures, compute_hrv_features
from .filters import PreprocessedECG, preprocess_ecg
from .generator import GeneratedECG
from .pantompkins import DetectorResult, detect_qrs


@dataclass(frozen=True)
class AnalysisResult:
    """Complete result for one recording."""

    name: str
    fs_hz: float
    signal_mv: np.ndarray
    preprocessed: PreprocessedECG
    detector: DetectorResult
    features: HRVFeatures
    beats: tuple[BeatClassification, ...]
    screening: RhythmScreening
    truth_peaks: np.ndarray | None = None
    truth_labels: tuple[str, ...] | None = None
    truth_bpm: float | None = None
    evaluation: DetectionMetrics | None = None
    source_rhythm: str | None = None

    @property
    def detected_peaks(self) -> np.ndarray:
        return self.detector.r_peaks

    def summary_dict(self) -> dict[str, object]:
        """Return a flat, CSV-friendly summary."""

        row: dict[str, object] = {
            "scenario": self.name,
            "source_rhythm": self.source_rhythm or "",
            "fs_hz": self.fs_hz,
            "duration_s": len(self.signal_mv) / self.fs_hz,
            "detected_beats": len(self.detected_peaks),
            "truth_beats": "" if self.truth_peaks is None else len(self.truth_peaks),
            "truth_bpm": "" if self.truth_bpm is None else self.truth_bpm,
            "measured_bpm": self.features.mean_hr_bpm,
            "bpm_error": (
                ""
                if self.truth_bpm is None
                else abs(self.features.mean_hr_bpm - self.truth_bpm)
            ),
            "mean_rr_ms": self.features.mean_rr_ms,
            "sdnn_ms": self.features.sdnn_ms,
            "rmssd_ms": self.features.rmssd_ms,
            "pnn50_percent": self.features.pnn50_percent,
            "cv_rr": self.features.cv_rr,
            "prr_3_25_percent": self.features.prr_3_25_percent,
            "lf_power_ms2": self.features.lf_power_ms2,
            "hf_power_ms2": self.features.hf_power_ms2,
            "lf_hf_ratio": self.features.lf_hf_ratio,
            "sd1_ms": self.features.sd1_ms,
            "sd2_ms": self.features.sd2_ms,
            "sample_entropy": self.features.sample_entropy,
            "primary_screening": self.screening.primary_label,
            "pvc_count": self.screening.pvc_count,
            "pvc_burden_percent": self.screening.pvc_burden_percent,
        }
        if self.evaluation is not None:
            row.update(
                {
                    "sensitivity": self.evaluation.sensitivity,
                    "ppv": self.evaluation.positive_predictive_value,
                    "f1": self.evaluation.f1_score,
                    "timing_mae_ms": self.evaluation.timing_mae_ms,
                    "timing_rmse_ms": self.evaluation.timing_rmse_ms,
                    "true_positives": self.evaluation.true_positives,
                    "false_positives": self.evaluation.false_positives,
                    "false_negatives": self.evaluation.false_negatives,
                }
            )
        return row

    def to_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "source_rhythm": self.source_rhythm,
            "fs_hz": self.fs_hz,
            "summary": self.summary_dict(),
            "features": self.features.to_dict(),
            "screening": self.screening.to_dict(),
            "beats": [beat.to_dict() for beat in self.beats],
            "evaluation": None if self.evaluation is None else self.evaluation.to_dict(),
            "disclaimer": (
                "Educational/research analysis of synthetic ECG data only; "
                "not a medical diagnosis."
            ),
        }


def analyze_signal(
    signal_mv: np.ndarray,
    fs_hz: float,
    name: str = "recording",
    truth_peaks: np.ndarray | None = None,
    truth_labels: tuple[str, ...] | None = None,
    truth_bpm: float | None = None,
    source_rhythm: str | None = None,
    config: AnalysisConfig | None = None,
) -> AnalysisResult:
    """Preprocess, detect QRS complexes, extract HRV and screen the rhythm."""

    cfg = config or AnalysisConfig()
    cfg.validate(fs_hz)
    preprocessed = preprocess_ecg(signal_mv, fs_hz, cfg.filters)
    detector = detect_qrs(
        preprocessed.bandpassed_mv,
        fs_hz,
        cfg.detector,
        refinement_signal_mv=preprocessed.bandpassed_mv,
    )
    features = compute_hrv_features(detector.r_peaks, fs_hz)
    beats = classify_beats(preprocessed.bandpassed_mv, detector.r_peaks, fs_hz, cfg.screening)
    screening = screen_rhythm(features, beats, cfg.screening)
    evaluation = (
        evaluate_detection(truth_peaks, detector.r_peaks, fs_hz)
        if truth_peaks is not None
        else None
    )
    return AnalysisResult(
        name=name,
        fs_hz=float(fs_hz),
        signal_mv=np.asarray(signal_mv, dtype=float),
        preprocessed=preprocessed,
        detector=detector,
        features=features,
        beats=beats,
        screening=screening,
        truth_peaks=None if truth_peaks is None else np.asarray(truth_peaks, dtype=int),
        truth_labels=truth_labels,
        truth_bpm=truth_bpm,
        evaluation=evaluation,
        source_rhythm=source_rhythm,
    )


def analyze_generated(
    generated: GeneratedECG,
    config: AnalysisConfig | None = None,
) -> AnalysisResult:
    """Analyze a generated recording against its stored ground truth."""

    return analyze_signal(
        generated.signal_mv,
        generated.fs_hz,
        name=generated.name,
        truth_peaks=generated.r_peaks,
        truth_labels=generated.beat_labels,
        truth_bpm=generated.truth_bpm,
        source_rhythm=generated.rhythm,
        config=config,
    )
