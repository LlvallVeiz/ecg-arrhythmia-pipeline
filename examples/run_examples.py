"""Regenerate all example outputs from the scenario JSON file."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ecg_pipeline.cli import main  # noqa: E402


if __name__ == "__main__":
    output_dir = ROOT / "examples" / "output"
    code = main(
        [
            "batch",
            "--scenarios",
            str(ROOT / "examples" / "scenarios.json"),
            "--out-dir",
            str(output_dir),
        ]
    )
    if code != 0:
        raise SystemExit(code)
    validation = subprocess.run(
        [
            sys.executable,
            "-m",
            "ecg_pipeline.cli",
            "validate",
            "--out",
            str(output_dir / "validation.txt"),
        ],
        cwd=ROOT,
        env={**dict(__import__("os").environ), "PYTHONPATH": str(ROOT / "src")},
        check=False,
    )
    raise SystemExit(validation.returncode)
