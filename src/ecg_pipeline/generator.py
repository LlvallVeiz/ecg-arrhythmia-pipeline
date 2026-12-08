"""Model-based synthetic ECG generation with stored ground truth.

Each beat is a superposition of Gaussian P, Q, R, S and T components.  The
approach is intentionally transparent: every waveform parameter is visible in
this file, every random draw is seeded, and the exact R-peak samples and beat
labels are returned for detector evaluation.

This generator creates teaching signals only.  It does not model a patient,
a lead placement, electrode contact, or a clinical recording device.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import signal as scipy_signal

from .config import GeneratorConfig, NoiseConfig


@dataclass(frozen=True)
class BeatTruth:
    """Ground-truth description of one generated beat."""

    index: int
    sample: int
    time_s: float
    label: str  # "N" for a conducted synthetic beat, "V" for a PVC-like beat
    rr_prev_s: float | None


@dataclass(frozen=True)
class GeneratedECG:
    """A generated recording and its evaluation ground truth."""

    name: str
    rhythm: str
    fs_hz: float
    time_s: np.ndarray
    signal_mv: np.ndarray
    clean_signal_mv: np.ndarray
    r_peaks: np.ndarray
    beat_labels: tuple[str, ...]
    beats: tuple[BeatTruth, ...]
    config: GeneratorConfig

    @property
    def duration_s(self) -> float:
        return float(self.time_s[-1]) if len(self.time_s) else 0.0

    @property
    def rr_intervals_s(self) -> np.ndarray:
        if len(self.r_peaks) < 2:
            return np.array([], dtype=float)
        return np.diff(self.r_peaks) / self.fs_hz

    @property
    def truth_bpm(self) -> float:
        rr = self.rr_intervals_s
        return float(60.0 / np.mean(rr)) if len(rr) else float("nan")


def gaussian_wave(
    time_s: np.ndarray,
    center_s: float,
    amplitude_mv: float,
    sigma_s: float,
) -> np.ndarray:
    """Return one Gaussian waveform component."""

    if sigma_s <= 0:
        raise ValueError("sigma_s must be positive")
    return amplitude_mv * np.exp(-0.5 * ((time_s - center_s) / sigma_s) ** 2)


def _add_component(
    signal: np.ndarray,
    time_s: np.ndarray,
    center_s: float,
    amplitude_mv: float,
    sigma_s: float,
    support_sigmas: float = 5.0,
) -> None:
    half_width = support_sigmas * sigma_s
    start = int(np.searchsorted(time_s, center_s - half_width))
    stop = int(np.searchsorted(time_s, center_s + half_width, side="right"))
    start = max(start, 0)
    stop = min(stop, len(signal))
    if stop > start:
        signal[start:stop] += gaussian_wave(
            time_s[start:stop], center_s, amplitude_mv, sigma_s
        )


def _add_normal_beat(signal: np.ndarray, time_s: np.ndarray, r_time_s: float) -> None:
    # Illustrative lead-II-like teaching morphology.  These are generator
    # parameters, not measurements from a person.
    _add_component(signal, time_s, r_time_s - 0.160, 0.12, 0.018)  # P
    _add_component(signal, time_s, r_time_s - 0.018, -0.12, 0.006)  # Q
    _add_component(signal, time_s, r_time_s, 1.00, 0.008)  # R
    _add_component(signal, time_s, r_time_s + 0.018, -0.22, 0.007)  # S
    _add_component(signal, time_s, r_time_s + 0.280, 0.28, 0.035)  # T


def _add_af_beat(signal: np.ndarray, time_s: np.ndarray, r_time_s: float) -> None:
    # AF-like teaching pattern: no discrete P component before the QRS.
    _add_component(signal, time_s, r_time_s - 0.018, -0.12, 0.006)
    _add_component(signal, time_s, r_time_s, 1.00, 0.008)
    _add_component(signal, time_s, r_time_s + 0.018, -0.22, 0.007)
    _add_component(signal, time_s, r_time_s + 0.280, 0.28, 0.035)


def _add_pvc_beat(signal: np.ndarray, time_s: np.ndarray, r_time_s: float) -> None:
    # Broad ventricular-like complex with discordant T component and no P.
    _add_component(signal, time_s, r_time_s - 0.045, -0.18, 0.025)
    _add_component(signal, time_s, r_time_s, 1.15, 0.045)
    _add_component(signal, time_s, r_time_s + 0.055, -0.30, 0.028)
    _add_component(signal, time_s, r_time_s + 0.320, -0.35, 0.050)


def _sinus_rr(
    rng: np.random.Generator,
    config: GeneratorConfig,
    beat_number: int,
    elapsed_s: float,
) -> float:
    base_rr = 60.0 / config.target_bpm
    respiratory = config.respiratory_modulation_s * np.sin(
        2.0 * np.pi * config.respiratory_hz * elapsed_s + 0.2 * beat_number
    )
    jitter = rng.normal(0.0, config.rr_std_s)
    return float(np.clip(base_rr + respiratory + jitter, 0.35, 2.5))


def _generate_beat_times(config: GeneratorConfig) -> list[tuple[float, str]]:
    rng = np.random.default_rng(config.seed)
    end_time = config.duration_s - 0.65
    beats: list[tuple[float, str]] = [(1.0, "N")]
    current = 1.0
    normal_count = 1

    while current < end_time:
        if config.rhythm == "af_like":
            base_rr = 60.0 / config.target_bpm
            rr = float(
                np.clip(
                    rng.lognormal(mean=np.log(base_rr), sigma=config.af_rr_log_std),
                    0.42,
                    1.35,
                )
            )
            current += rr
            if current <= end_time:
                beats.append((current, "N"))
            continue

        if config.rhythm == "pvc" and normal_count % config.pvc_every == 0:
            base_rr = 60.0 / config.target_bpm
            pvc_time = current + config.pvc_coupling_ratio * base_rr
            next_normal = current + 2.0 * base_rr
            if pvc_time <= end_time:
                beats.append((pvc_time, "V"))
            if next_normal > end_time:
                break
            beats.append((next_normal, "N"))
            current = next_normal
            normal_count += 1
            continue

        rr = _sinus_rr(rng, config, normal_count, current)
        current += rr
        if current <= end_time:
            beats.append((current, "N"))
            normal_count += 1

    return beats


def _emg_noise(rng: np.random.Generator, n: int, fs_hz: float, std_mv: float) -> np.ndarray:
    if std_mv == 0:
        return np.zeros(n)
    white = rng.normal(0.0, 1.0, n)
    high = min(100.0, fs_hz / 2.0 - 1.0)
    sos = scipy_signal.butter(2, [20.0, high], btype="bandpass", fs=fs_hz, output="sos")
    filtered = scipy_signal.sosfilt(sos, white)
    scale = np.std(filtered)
    return filtered / scale * std_mv if scale > 0 else np.zeros(n)


def make_noise(
    time_s: np.ndarray,
    fs_hz: float,
    noise: NoiseConfig,
    seed: int,
) -> np.ndarray:
    """Create the configured noise waveform for a time axis."""

    noise.validate()
    rng = np.random.default_rng(seed + 7919)
    result = np.zeros_like(time_s, dtype=float)
    if noise.baseline_wander_amp_mv:
        result += noise.baseline_wander_amp_mv * np.sin(
            2.0 * np.pi * noise.baseline_wander_hz * time_s + 0.7
        )
        result += 0.35 * noise.baseline_wander_amp_mv * np.sin(
            2.0 * np.pi * noise.baseline_wander_hz * 2.7 * time_s + 1.9
        )
    if noise.powerline_amp_mv:
        result += noise.powerline_amp_mv * np.sin(
            2.0 * np.pi * noise.powerline_hz * time_s
        )
    if noise.emg_std_mv:
        result += _emg_noise(rng, len(time_s), fs_hz, noise.emg_std_mv)
    if noise.white_std_mv:
        result += rng.normal(0.0, noise.white_std_mv, len(time_s))
    return result


def generate_ecg(config: GeneratorConfig) -> GeneratedECG:
    """Generate one synthetic ECG recording."""

    config.validate()
    n = int(round(config.duration_s * config.fs_hz)) + 1
    time_s = np.arange(n, dtype=float) / config.fs_hz
    clean = np.zeros(n, dtype=float)
    beat_times = _generate_beat_times(config)

    if config.rhythm == "af_like":
        # Small disorganized baseline undulations make the absence of a
        # discrete P component visible without pretending to be a patient.
        rng = np.random.default_rng(config.seed + 104729)
        clean += 0.018 * np.sin(2.0 * np.pi * 5.7 * time_s + 0.4)
        clean += 0.012 * np.sin(2.0 * np.pi * 7.3 * time_s + 2.1)
        clean += rng.normal(0.0, 0.004, n)

    beats: list[BeatTruth] = []
    previous_time: float | None = None
    for index, (beat_time, label) in enumerate(beat_times):
        if label == "V":
            _add_pvc_beat(clean, time_s, beat_time)
        elif config.rhythm == "af_like":
            _add_af_beat(clean, time_s, beat_time)
        else:
            _add_normal_beat(clean, time_s, beat_time)
        sample = int(round(beat_time * config.fs_hz))
        beats.append(
            BeatTruth(
                index=index,
                sample=sample,
                time_s=sample / config.fs_hz,
                label=label,
                rr_prev_s=None if previous_time is None else beat_time - previous_time,
            )
        )
        previous_time = beat_time

    noisy = clean + make_noise(time_s, config.fs_hz, config.noise, config.seed)
    return GeneratedECG(
        name=config.name,
        rhythm=config.rhythm,
        fs_hz=float(config.fs_hz),
        time_s=time_s,
        signal_mv=noisy,
        clean_signal_mv=clean,
        r_peaks=np.array([beat.sample for beat in beats], dtype=int),
        beat_labels=tuple(beat.label for beat in beats),
        beats=tuple(beats),
        config=config,
    )


def preset_scenarios() -> dict[str, GeneratorConfig]:
    """Return the six built-in teaching scenarios."""

    mild = NoiseConfig(
        baseline_wander_amp_mv=0.08,
        powerline_amp_mv=0.03,
        emg_std_mv=0.012,
        white_std_mv=0.004,
    )
    return {
        "normal_clean": GeneratorConfig(name="normal_clean", seed=101),
        "normal_noisy": GeneratorConfig(
            name="normal_noisy",
            target_bpm=68.0,
            seed=102,
            noise=NoiseConfig(
                baseline_wander_amp_mv=0.18,
                powerline_amp_mv=0.08,
                emg_std_mv=0.025,
                white_std_mv=0.006,
            ),
        ),
        "sinus_tachycardia": GeneratorConfig(
            name="sinus_tachycardia",
            rhythm="sinus_tachycardia",
            target_bpm=120.0,
            rr_std_s=0.012,
            respiratory_modulation_s=0.006,
            seed=103,
            noise=mild,
        ),
        "sinus_bradycardia": GeneratorConfig(
            name="sinus_bradycardia",
            rhythm="sinus_bradycardia",
            target_bpm=45.0,
            rr_std_s=0.040,
            respiratory_modulation_s=0.018,
            seed=104,
            noise=mild,
        ),
        "af_like": GeneratorConfig(
            name="af_like",
            rhythm="af_like",
            target_bpm=82.0,
            seed=105,
            noise=mild,
        ),
        "pvc": GeneratorConfig(
            name="pvc",
            rhythm="pvc",
            target_bpm=68.0,
            seed=106,
            noise=mild,
        ),
    }
