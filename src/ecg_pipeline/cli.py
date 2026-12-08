"""Command-line interface.

Examples
--------
Generate a synthetic recording::

    PYTHONPATH=src python3 -m ecg_pipeline.cli generate --scenario af_like --out-dir out/af

Analyze it and write a report bundle::

    PYTHONPATH=src python3 -m ecg_pipeline.cli analyze out/af/signal.csv --out-dir out/af-report
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .evaluate import run_validation_cases
from .generator import generate_ecg
from .io import (
    get_scenario,
    load_scenarios,
    read_signal_csv,
    write_generated_csv,
    write_ground_truth_csv,
    write_json,
    write_rows_csv,
)
from .pipeline import analyze_generated, analyze_signal
from .report import write_report_bundle


def _add_scenario_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--scenario", default="normal_clean", help="scenario name")
    parser.add_argument("--scenario-file", help="JSON file containing scenario definitions")
    parser.add_argument("--seed", type=int, help="override the scenario seed")
    parser.add_argument("--duration", type=float, help="override duration in seconds")


def _scenario_from_args(args: argparse.Namespace):
    scenario = get_scenario(args.scenario, args.scenario_file)
    overrides = {}
    if getattr(args, "seed", None) is not None:
        overrides["seed"] = args.seed
    if getattr(args, "duration", None) is not None:
        overrides["duration_s"] = args.duration
    if overrides:
        from dataclasses import replace

        scenario = replace(scenario, **overrides)
        scenario.validate()
    return scenario


def cmd_generate(args: argparse.Namespace) -> int:
    scenario = _scenario_from_args(args)
    generated = generate_ecg(scenario)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_generated_csv(out_dir / "signal.csv", generated)
    write_ground_truth_csv(out_dir / "ground_truth.csv", generated)
    write_json(
        out_dir / "metadata.json",
        {
            "name": generated.name,
            "rhythm": generated.rhythm,
            "fs_hz": generated.fs_hz,
            "duration_s": generated.duration_s,
            "truth_bpm": generated.truth_bpm,
            "beat_count": len(generated.beats),
            "config": scenario.to_dict(),
            "disclaimer": "Synthetic educational signal; not a medical recording.",
        },
    )
    print(
        f"generated {generated.name}: {len(generated.beats)} beats, "
        f"truth HR {generated.truth_bpm:.3f} bpm -> {out_dir}"
    )
    return 0


def _analyze_csv(args: argparse.Namespace):
    signal, fs_hz, truth_peaks = read_signal_csv(args.input, args.fs)
    name = args.name or Path(args.input).stem
    return analyze_signal(signal, fs_hz, name=name, truth_peaks=truth_peaks)


def cmd_analyze(args: argparse.Namespace) -> int:
    analysis = _analyze_csv(args)
    out_dir = Path(args.out_dir)
    paths = write_report_bundle(analysis, out_dir)
    write_json(out_dir / "analysis.json", analysis.to_dict())
    print(
        f"analyzed {analysis.name}: {len(analysis.detected_peaks)} beats, "
        f"HR {analysis.features.mean_hr_bpm:.3f} bpm, "
        f"screening {analysis.screening.primary_label} -> {paths['markdown']}"
    )
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    analysis = _analyze_csv(args)
    paths = write_report_bundle(analysis, args.out_dir)
    print(f"report written: {paths['markdown']} and {paths['html']}")
    return 0


def cmd_batch(args: argparse.Namespace) -> int:
    scenarios = load_scenarios(args.scenarios)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for scenario in scenarios:
        generated = generate_ecg(scenario)
        analysis = analyze_generated(generated)
        write_report_bundle(analysis, out_dir / scenario.name)
        rows.append(analysis.summary_dict())
        print(
            f"{scenario.name}: HR {analysis.features.mean_hr_bpm:.3f} bpm, "
            f"screening {analysis.screening.primary_label}"
        )
    write_rows_csv(out_dir / "summary.csv", rows)
    print(f"batch summary -> {out_dir / 'summary.csv'}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    cases = run_validation_cases()
    lines = [
        "case                                      expected                                      observed                                      result",
        "-" * 140,
    ]
    for case in cases:
        result = "PASS" if case.passed else "FAIL"
        lines.append(
            f"{case.name:<42} {case.expected:<46} {case.observed:<46} {result}"
        )
        if case.detail:
            lines.append(f"  {case.detail}")
    passed = sum(1 for case in cases if case.passed)
    lines.append(f"{passed}/{len(cases)} validation cases passed")
    text = "\n".join(lines) + "\n"
    print(text, end="")
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding="utf-8")
    return 0 if passed == len(cases) else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ecg-arrhythmia-pipeline",
        description="Educational synthetic ECG generation, QRS detection, HRV and screening.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    generate = subparsers.add_parser("generate", help="generate a synthetic ECG CSV")
    _add_scenario_arguments(generate)
    generate.add_argument("--out-dir", default="out/generated")
    generate.set_defaults(func=cmd_generate)

    analyze = subparsers.add_parser("analyze", help="analyze an ECG CSV and write JSON + reports")
    analyze.add_argument("input")
    analyze.add_argument("--fs", type=float, help="sampling rate if not inferable from time_s")
    analyze.add_argument("--name", help="report name")
    analyze.add_argument("--out-dir", default="out/analysis")
    analyze.set_defaults(func=cmd_analyze)

    report = subparsers.add_parser("report", help="write Markdown/HTML/PNG/CSV report bundle")
    report.add_argument("input")
    report.add_argument("--fs", type=float, help="sampling rate if not inferable from time_s")
    report.add_argument("--name", help="report name")
    report.add_argument("--out-dir", default="out/report")
    report.set_defaults(func=cmd_report)

    batch = subparsers.add_parser("batch", help="analyze all scenarios in a JSON file")
    batch.add_argument("--scenarios", default="examples/scenarios.json")
    batch.add_argument("--out-dir", default="examples/output")
    batch.set_defaults(func=cmd_batch)

    validate = subparsers.add_parser("validate", help="run hand-check and synthetic validation")
    validate.add_argument("--out", help="optional text file for the validation table")
    validate.set_defaults(func=cmd_validate)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except (ValueError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
