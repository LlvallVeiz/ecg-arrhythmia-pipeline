import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ecg_pipeline.cli import build_parser, main
from ecg_pipeline.generator import generate_ecg, preset_scenarios
from ecg_pipeline.pipeline import analyze_generated, analyze_signal


class CliPipelineTests(unittest.TestCase):
    def test_analyze_generated_summary(self):
        analysis = analyze_generated(generate_ecg(preset_scenarios()["normal_clean"]))
        summary = analysis.summary_dict()
        self.assertEqual(summary["scenario"], "normal_clean")
        self.assertEqual(summary["sensitivity"], 1.0)
        self.assertLess(summary["bpm_error"], 2)

    def test_analyze_signal_without_truth(self):
        generated = generate_ecg(preset_scenarios()["normal_clean"])
        analysis = analyze_signal(generated.signal_mv, generated.fs_hz)
        self.assertIsNone(analysis.evaluation)
        self.assertGreater(len(analysis.detected_peaks), 0)

    def test_parser_has_required_subcommands(self):
        parser = build_parser()
        # argparse stores subcommand choices on the subparsers action.
        subparsers = [
            action for action in parser._actions if getattr(action, "choices", None)
        ][0]
        self.assertEqual(
            set(subparsers.choices),
            {"generate", "analyze", "batch", "validate", "report"},
        )

    def test_cli_generate(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = main(["generate", "--scenario", "normal_clean", "--out-dir", tmp])
            self.assertEqual(code, 0)
            self.assertTrue((Path(tmp) / "signal.csv").exists())
            self.assertTrue((Path(tmp) / "ground_truth.csv").exists())
            metadata = json.loads((Path(tmp) / "metadata.json").read_text())
            self.assertEqual(metadata["name"], "normal_clean")

    def test_cli_analyze(self):
        with tempfile.TemporaryDirectory() as tmp:
            generated_dir = Path(tmp) / "generated"
            report_dir = Path(tmp) / "report"
            self.assertEqual(
                main(["generate", "--scenario", "normal_clean", "--out-dir", str(generated_dir)]),
                0,
            )
            code = main(
                ["analyze", str(generated_dir / "signal.csv"), "--out-dir", str(report_dir)]
            )
            self.assertEqual(code, 0)
            self.assertTrue((report_dir / "analysis.json").exists())
            self.assertTrue((report_dir / "report.md").exists())

    def test_cli_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            generated_dir = Path(tmp) / "generated"
            report_dir = Path(tmp) / "report"
            main(["generate", "--scenario", "pvc", "--out-dir", str(generated_dir)])
            code = main(
                ["report", str(generated_dir / "signal.csv"), "--out-dir", str(report_dir)]
            )
            self.assertEqual(code, 0)
            self.assertTrue((report_dir / "report.html").exists())
            self.assertTrue((report_dir / "ecg.png").exists())

    def test_cli_batch(self):
        with tempfile.TemporaryDirectory() as tmp:
            scenarios = [
                preset_scenarios()["normal_clean"].to_dict(),
                preset_scenarios()["af_like"].to_dict(),
            ]
            scenario_path = Path(tmp) / "scenarios.json"
            scenario_path.write_text(json.dumps(scenarios))
            out_dir = Path(tmp) / "out"
            code = main(["batch", "--scenarios", str(scenario_path), "--out-dir", str(out_dir)])
            self.assertEqual(code, 0)
            with (out_dir / "summary.csv").open() as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 2)
            self.assertTrue((out_dir / "af_like" / "report.md").exists())

    def test_cli_validate(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "validation.txt"
            code = main(["validate", "--out", str(out)])
            self.assertEqual(code, 0)
            self.assertIn("11/11 validation cases passed", out.read_text())

    def test_cli_unknown_scenario_returns_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = main(["generate", "--scenario", "missing", "--out-dir", tmp])
            self.assertEqual(code, 2)

    def test_cli_missing_input_returns_error(self):
        code = main(["analyze", "does-not-exist.csv", "--out-dir", "out-test"])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
