"""Configuration objects for the synthetic ECG pipeline.

All amplitudes are in millivolts (mV) and all times are in seconds unless a
field name explicitly says otherwise.  The values in this module are teaching
parameters for a synthetic signal generator, not patient measurements.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class NoiseConfig:
    """Configurable synthetic noise components."""

    baseline_wander_amp_mv: float = 0.0
    baseline_wander_hz: float = 0.25
    powerline_amp_mv: float = 0.0
    powerline_hz: float = 50.0
    emg_std_mv: float = 0.0
    white_std_mv: float = 0.0

    def validate(self) -> None:
        for name in (
            "baseline_wander_amp_mv",
            "powerline_amp_mv",
            "emg_std_mv",
            "white_std_mv",
        ):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} must be non-negative")
        if self.baseline_wander_hz <= 0 or self.powerline_hz <= 0:
            raise ValueError("noise frequencies must be positive")


@dataclass(frozen=True)
class GeneratorConfig:
    """One synthetic ECG scenario.

    ``rhythm`` is one of ``normal_sinus``, ``sinus_tachycardia``,
    ``sinus_bradycardia``, ``af_like`` or ``pvc``.  The rhythm names describe
    the synthetic pattern being generated; they are not diagnoses.
    """

    name: str = "normal_clean"
    rhythm: str = "normal_sinus"
    duration_s: float = 60.0
    fs_hz: float = 250.0
    target_bpm: float = 65.0
    seed: int = 101
    rr_std_s: float = 0.025
    respiratory_modulation_s: float = 0.012
    respiratory_hz: float = 0.25
    pvc_every: int = 7
    pvc_coupling_ratio: float = 0.62
    af_rr_log_std: float = 0.22
    noise: NoiseConfig = field(default_factory=NoiseConfig)

    def validate(self) -> None:
        valid_rhythms = {
            "normal_sinus",
            "sinus_tachycardia",
            "sinus_bradycardia",
            "af_like",
            "pvc",
        }
        if self.rhythm not in valid_rhythms:
            raise ValueError(f"unsupported rhythm: {self.rhythm}")
        if self.duration_s < 5:
            raise ValueError("duration_s must be at least 5 seconds")
        if self.fs_hz < 100:
            raise ValueError("fs_hz must be at least 100 Hz for QRS timing work")
        if not 25 <= self.target_bpm <= 220:
            raise ValueError("target_bpm must be between 25 and 220")
        if self.rr_std_s < 0 or self.respiratory_modulation_s < 0:
            raise ValueError("RR variability parameters must be non-negative")
        if self.pvc_every < 2:
            raise ValueError("pvc_every must be at least 2")
        if not 0.3 <= self.pvc_coupling_ratio <= 0.9:
            raise ValueError("pvc_coupling_ratio must be between 0.3 and 0.9")
        if self.af_rr_log_std <= 0:
            raise ValueError("af_rr_log_std must be positive")
        self.noise.validate()

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "GeneratorConfig":
        values = dict(data)
        noise = values.get("noise", {})
        if isinstance(noise, dict):
            values["noise"] = NoiseConfig(**noise)
        config = cls(**values)
        config.validate()
        return config

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class FilterConfig:
    """Pre-processing filter settings."""

    bandpass_low_hz: float = 0.5
    bandpass_high_hz: float = 40.0
    bandpass_order: int = 4
    notch_hz: float = 50.0
    notch_q: float = 30.0
    baseline_window_s: float = 0.8
    normalize: bool = True

    def validate(self, fs_hz: float) -> None:
        nyquist = fs_hz / 2.0
        if not 0 < self.bandpass_low_hz < self.bandpass_high_hz < nyquist:
            raise ValueError("bandpass limits must lie inside (0, Nyquist)")
        if self.bandpass_order < 1:
            raise ValueError("bandpass_order must be positive")
        if not 0 < self.notch_hz < nyquist:
            raise ValueError("notch_hz must lie inside (0, Nyquist)")
        if self.notch_q <= 0:
            raise ValueError("notch_q must be positive")
        if self.baseline_window_s <= 0:
            raise ValueError("baseline_window_s must be positive")


@dataclass(frozen=True)
class DetectorConfig:
    """Pan–Tompkins-style detector settings for offline teaching use."""

    bandpass_low_hz: float = 5.0
    bandpass_high_hz: float = 15.0
    bandpass_order: int = 2
    integration_window_s: float = 0.15
    refractory_s: float = 0.25
    candidate_distance_s: float = 0.20
    searchback_factor: float = 1.66
    refinement_window_s: float = 0.16

    def validate(self, fs_hz: float) -> None:
        nyquist = fs_hz / 2.0
        if not 0 < self.bandpass_low_hz < self.bandpass_high_hz < nyquist:
            raise ValueError("detector bandpass limits must lie inside (0, Nyquist)")
        if self.integration_window_s <= 0 or self.refractory_s <= 0:
            raise ValueError("detector windows must be positive")
        if self.candidate_distance_s <= 0 or self.refinement_window_s <= 0:
            raise ValueError("detector distances must be positive")
        if self.searchback_factor <= 1:
            raise ValueError("searchback_factor must exceed 1")


@dataclass(frozen=True)
class ScreeningConfig:
    """Rule thresholds used only for synthetic-signal screening labels.

    The 60/100 bpm rate boundaries and the 120 ms wide-QRS boundary are
    literature-anchored conventions documented in ``docs/RESEARCH.md``.  The
    AF-like rule uses the published pRR3.25% operating point cited there.
    The prematurity ratio is an explicit operational definition for this
    teaching pipeline, not a clinical diagnostic criterion.
    """

    bradycardia_bpm: float = 60.0
    tachycardia_bpm: float = 100.0
    af_relative_change_percent: float = 3.25
    af_prr_threshold_percent: float = 75.32
    af_min_duration_s: float = 55.0
    pvc_prematurity_ratio: float = 0.85
    wide_qrs_ms: float = 120.0
    pvc_energy_ratio: float = 1.6

    def validate(self) -> None:
        if not 0 < self.bradycardia_bpm < self.tachycardia_bpm:
            raise ValueError("rate thresholds are inconsistent")
        if self.af_relative_change_percent <= 0:
            raise ValueError("AF relative-change percent must be positive")
        if not 0 <= self.af_prr_threshold_percent <= 100:
            raise ValueError("AF pRR threshold must be a percentage")
        if not 0 < self.pvc_prematurity_ratio < 1:
            raise ValueError("PVC prematurity ratio must lie in (0, 1)")
        if self.wide_qrs_ms <= 0 or self.pvc_energy_ratio <= 0:
            raise ValueError("PVC morphology thresholds must be positive")


@dataclass(frozen=True)
class AnalysisConfig:
    """Aggregate analysis configuration."""

    filters: FilterConfig = field(default_factory=FilterConfig)
    detector: DetectorConfig = field(default_factory=DetectorConfig)
    screening: ScreeningConfig = field(default_factory=ScreeningConfig)

    def validate(self, fs_hz: float) -> None:
        self.filters.validate(fs_hz)
        self.detector.validate(fs_hz)
        self.screening.validate()
