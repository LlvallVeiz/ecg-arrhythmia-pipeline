"""CSV and JSON input/output helpers."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Iterable

import numpy as np

from .config import GeneratorConfig
from .generator import GeneratedECG, preset_scenarios


def ensure_parent(path: str | Path) -> Path:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    return output


def load_scenarios(path: str | Path) -> list[GeneratorConfig]:
    """Load one scenario object or a list of scenario objects from JSON."""

    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict) and "scenarios" in data:
        data = data["scenarios"]
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list):
        raise ValueError("scenario JSON must contain an object or a list")
    return [GeneratorConfig.from_dict(item) for item in data]


def get_scenario(name: str, scenario_file: str | Path | None = None) -> GeneratorConfig:
    """Resolve a scenario by name from a file or the built-in presets."""

    scenarios = load_scenarios(scenario_file) if scenario_file else list(preset_scenarios().values())
    for scenario in scenarios:
        if scenario.name == name:
            return scenario
    available = ", ".join(scenario.name for scenario in scenarios)
    raise ValueError(f"unknown scenario {name!r}; available: {available}")


def write_json(path: str | Path, data: object) -> Path:
    output = ensure_parent(path)
    output.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return output


def read_json(path: str | Path) -> object:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_generated_csv(path: str | Path, generated: GeneratedECG) -> Path:
    """Write a generated signal with ground-truth markers."""

    output = ensure_parent(path)
    truth = set(int(peak) for peak in generated.r_peaks)
    labels = {int(beat.sample): beat.label for beat in generated.beats}
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            ["sample", "time_s", "ecg_mv", "clean_ecg_mv", "ground_truth_r", "beat_label"]
        )
        for sample, (time_s, ecg, clean) in enumerate(
            zip(generated.time_s, generated.signal_mv, generated.clean_signal_mv)
        ):
            writer.writerow(
                [
                    sample,
                    f"{time_s:.6f}",
                    f"{ecg:.8f}",
                    f"{clean:.8f}",
                    1 if sample in truth else 0,
                    labels.get(sample, ""),
                ]
            )
    return output


def write_ground_truth_csv(path: str | Path, generated: GeneratedECG) -> Path:
    output = ensure_parent(path)
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["beat_index", "sample", "time_s", "label", "rr_prev_s"])
        for beat in generated.beats:
            writer.writerow(
                [
                    beat.index,
                    beat.sample,
                    f"{beat.time_s:.6f}",
                    beat.label,
                    "" if beat.rr_prev_s is None else f"{beat.rr_prev_s:.6f}",
                ]
            )
    return output


def read_signal_csv(
    path: str | Path,
    fs_hz: float | None = None,
) -> tuple[np.ndarray, float, np.ndarray | None]:
    """Read an ECG CSV.

    Accepted signal columns are ``ecg_mv``, ``ecg`` or ``signal_mv``.  If a
    ``time_s`` column is present and ``fs_hz`` is omitted, the sampling rate
    is inferred from the median time step.  A ``ground_truth_r`` column is
    returned as truth peaks when present.
    """

    with Path(path).open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("CSV file has no header")
        fields = {field.strip().lower(): field for field in reader.fieldnames}
        signal_field = next(
            (fields[name] for name in ("ecg_mv", "ecg", "signal_mv") if name in fields),
            None,
        )
        if signal_field is None:
            raise ValueError("CSV must contain ecg_mv, ecg, or signal_mv")
        rows = list(reader)

    signal = np.array([float(row[signal_field]) for row in rows], dtype=float)
    inferred_fs = fs_hz
    if inferred_fs is None:
        if "time_s" not in fields:
            raise ValueError("fs_hz is required when the CSV has no time_s column")
        times = np.array([float(row[fields["time_s"]]) for row in rows], dtype=float)
        steps = np.diff(times)
        if len(steps) == 0 or np.any(steps <= 0):
            raise ValueError("time_s must be strictly increasing")
        inferred_fs = float(1.0 / np.median(steps))

    truth_peaks = None
    if "ground_truth_r" in fields:
        flags = np.array([float(row[fields["ground_truth_r"]] or 0) for row in rows])
        truth_peaks = np.flatnonzero(flags > 0)
    return signal, float(inferred_fs), truth_peaks


def write_rows_csv(path: str | Path, rows: Iterable[dict[str, object]]) -> Path:
    """Write dictionaries with a stable union of columns."""

    materialized = list(rows)
    output = ensure_parent(path)
    if not materialized:
        output.write_text("", encoding="utf-8")
        return output
    fields: list[str] = []
    for row in materialized:
        for key in row:
            if key not in fields:
                fields.append(key)
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(materialized)
    return output
