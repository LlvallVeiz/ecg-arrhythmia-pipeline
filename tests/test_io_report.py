import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ecg_pipeline.generator import generate_ecg, preset_scenarios
from ecg_pipeline.io import (
    get_scenario,
    load_scenarios,
    read_signal_csv,
    write_generated_csv,
    write_rows_csv,
)
from ecg_pipeline.pipeline import analyze_generated
from ecg_pipeline.report import html_report, markdown_report, write_report_bundle


class IoReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.generated = generate_ecg(preset_scenarios()["normal_clean"])
        cls.analysis = analyze_generated(cls.generated)

    def test_load_scenarios_from_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scenarios.json"
            path.write_text(json.dumps([preset_scenarios()["normal_clean"].to_dict()]))
            scenarios = load_scenarios(path)
            self.assertEqual(scenarios[0].name, "normal_clean")

    def test_get_unknown_scenario_raises(self):
        with self.assertRaises(ValueError):
            get_scenario("does_not_exist")

    def test_generated_csv_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "signal.csv"
            write_generated_csv(path, self.generated)
            signal, fs, truth = read_signal_csv(path)
            self.assertEqual(len(signal), len(self.generated.signal_mv))
            self.assertAlmostEqual(fs, self.generated.fs_hz)
            np.testing.assert_array_equal(truth, self.generated.r_peaks)

    def test_signal_csv_without_time_requires_fs(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "signal.csv"
            path.write_text("ecg_mv\n0.1\n0.2\n0.3\n")
            with self.assertRaises(ValueError):
                read_signal_csv(path)

    def test_signal_csv_accepts_explicit_fs(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "signal.csv"
            path.write_text("ecg_mv\n0.1\n0.2\n0.3\n")
            signal, fs, truth = read_signal_csv(path, fs_hz=250)
            self.assertEqual(len(signal), 3)
            self.assertEqual(fs, 250)
            self.assertIsNone(truth)

    def test_write_rows_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rows.csv"
            write_rows_csv(path, [{"a": 1, "b": 2}, {"a": 3, "c": 4}])
            with path.open() as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(rows[1]["c"], "4")

    def test_markdown_report_has_disclaimer_and_metrics(self):
        report = markdown_report(self.analysis)
        self.assertIn("not a medical diagnosis", report)
        self.assertIn("Sensitivity", report)
        self.assertIn("no_screening_flag", report)

    def test_html_report_has_disclaimer_and_plot(self):
        report = html_report(self.analysis)
        self.assertIn("not a medical diagnosis", report)
        self.assertIn('src="ecg.png"', report)

    def test_report_bundle_creates_all_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_report_bundle(self.analysis, tmp)
            for path in paths.values():
                self.assertTrue(path.exists(), path)
            self.assertEqual(paths["plot"].read_bytes()[:8], b"\x89PNG\r\n\x1a\n")

    def test_report_signal_csv_markers(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_report_bundle(self.analysis, tmp)
            with paths["signal_csv"].open() as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(sum(int(r["detected_r"]) for r in rows), len(self.analysis.detected_peaks))
            self.assertEqual(sum(int(r["ground_truth_r"]) for r in rows), len(self.generated.r_peaks))

    def test_analysis_dict_is_json_serializable(self):
        encoded = json.dumps(self.analysis.to_dict())
        self.assertIn("not a medical diagnosis", encoded)


if __name__ == "__main__":
    unittest.main()
