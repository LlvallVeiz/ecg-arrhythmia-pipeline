import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ecg_pipeline.evaluate import (
    evaluate_detection,
    heart_rate_error_bpm,
    match_peaks,
    run_validation_cases,
)


class EvaluateTests(unittest.TestCase):
    def test_match_exact_peaks(self):
        pairs = match_peaks(np.array([100, 200]), np.array([100, 200]), 1000)
        self.assertEqual(pairs, ((100, 100), (200, 200)))

    def test_match_respects_tolerance(self):
        pairs = match_peaks(np.array([100]), np.array([250]), 1000, tolerance_ms=100)
        self.assertEqual(pairs, ())

    def test_match_is_one_to_one(self):
        pairs = match_peaks(np.array([100]), np.array([99, 101]), 1000)
        self.assertEqual(len(pairs), 1)

    def test_perfect_metrics(self):
        metrics = evaluate_detection(np.array([100, 200]), np.array([100, 200]), 1000)
        self.assertEqual(metrics.sensitivity, 1.0)
        self.assertEqual(metrics.positive_predictive_value, 1.0)
        self.assertEqual(metrics.timing_mae_ms, 0.0)

    def test_false_positive_and_negative_counts(self):
        metrics = evaluate_detection(np.array([100, 200, 300]), np.array([100, 401]), 1000)
        self.assertEqual(metrics.true_positives, 1)
        self.assertEqual(metrics.false_positives, 1)
        self.assertEqual(metrics.false_negatives, 2)

    def test_timing_mae_hand_case(self):
        metrics = evaluate_detection(np.array([100, 200]), np.array([101, 204]), 1000)
        self.assertAlmostEqual(metrics.timing_mae_ms, 2.5)
        self.assertAlmostEqual(metrics.timing_max_abs_ms, 4.0)

    def test_timing_rmse_hand_case(self):
        metrics = evaluate_detection(np.array([100, 200]), np.array([101, 204]), 1000)
        self.assertAlmostEqual(metrics.timing_rmse_ms, np.sqrt(8.5))

    def test_empty_detection_metrics(self):
        metrics = evaluate_detection(np.array([100]), np.array([], dtype=int), 1000)
        self.assertEqual(metrics.sensitivity, 0.0)
        self.assertTrue(np.isnan(metrics.positive_predictive_value))

    def test_empty_truth_metrics(self):
        metrics = evaluate_detection(np.array([], dtype=int), np.array([100]), 1000)
        self.assertTrue(np.isnan(metrics.sensitivity))
        self.assertEqual(metrics.positive_predictive_value, 0.0)

    def test_heart_rate_error(self):
        self.assertAlmostEqual(heart_rate_error_bpm(70.0, 72.5), 2.5)

    def test_validation_cases_all_pass(self):
        cases = run_validation_cases()
        self.assertTrue(all(case.passed for case in cases), [c for c in cases if not c.passed])
        self.assertGreaterEqual(len(cases), 10)


if __name__ == "__main__":
    unittest.main()
