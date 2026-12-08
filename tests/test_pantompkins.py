import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ecg_pipeline.evaluate import evaluate_detection
from ecg_pipeline.filters import preprocess_ecg
from ecg_pipeline.generator import generate_ecg, preset_scenarios
from ecg_pipeline.pantompkins import detect_qrs, five_point_derivative, moving_window_integration


class PanTompkinsTests(unittest.TestCase):
    def test_derivative_of_ramp(self):
        derivative = five_point_derivative(np.arange(20.0))
        self.assertAlmostEqual(derivative[10], 1.25)

    def test_derivative_of_constant_is_zero_interior(self):
        derivative = five_point_derivative(np.ones(20))
        self.assertAlmostEqual(derivative[10], 0.0)

    def test_moving_integration_constant(self):
        integrated = moving_window_integration(np.ones(20), 5)
        self.assertAlmostEqual(integrated[10], 1.0)

    def test_moving_integration_rejects_zero_window(self):
        with self.assertRaises(ValueError):
            moving_window_integration(np.ones(20), 0)

    def test_clean_detection_is_exact(self):
        generated = generate_ecg(preset_scenarios()["normal_clean"])
        preprocessed = preprocess_ecg(generated.signal_mv, generated.fs_hz)
        result = detect_qrs(
            preprocessed.bandpassed_mv,
            generated.fs_hz,
            refinement_signal_mv=preprocessed.bandpassed_mv,
        )
        metrics = evaluate_detection(generated.r_peaks, result.r_peaks, generated.fs_hz)
        self.assertGreaterEqual(metrics.sensitivity, 0.98)
        self.assertGreaterEqual(metrics.positive_predictive_value, 0.98)
        self.assertLess(metrics.timing_mae_ms, 20)

    def test_noisy_detection_remains_accurate(self):
        generated = generate_ecg(preset_scenarios()["normal_noisy"])
        preprocessed = preprocess_ecg(generated.signal_mv, generated.fs_hz)
        result = detect_qrs(
            preprocessed.bandpassed_mv,
            generated.fs_hz,
            refinement_signal_mv=preprocessed.bandpassed_mv,
        )
        metrics = evaluate_detection(generated.r_peaks, result.r_peaks, generated.fs_hz)
        self.assertGreaterEqual(metrics.sensitivity, 0.98)
        self.assertGreaterEqual(metrics.positive_predictive_value, 0.98)

    def test_tachycardia_detection_count(self):
        generated = generate_ecg(preset_scenarios()["sinus_tachycardia"])
        result = detect_qrs(generated.signal_mv, generated.fs_hz)
        metrics = evaluate_detection(generated.r_peaks, result.r_peaks, generated.fs_hz)
        self.assertGreaterEqual(metrics.sensitivity, 0.98)

    def test_bradycardia_detection_count(self):
        generated = generate_ecg(preset_scenarios()["sinus_bradycardia"])
        result = detect_qrs(generated.signal_mv, generated.fs_hz)
        metrics = evaluate_detection(generated.r_peaks, result.r_peaks, generated.fs_hz)
        self.assertGreaterEqual(metrics.sensitivity, 0.98)

    def test_flat_signal_has_no_peaks(self):
        result = detect_qrs(np.zeros(2500), 250.0)
        self.assertEqual(len(result.r_peaks), 0)

    def test_intermediate_signals_are_aligned(self):
        generated = generate_ecg(preset_scenarios()["normal_clean"])
        result = detect_qrs(generated.signal_mv, generated.fs_hz)
        for signal in (result.bandpassed_mv, result.derivative, result.squared, result.integrated):
            self.assertEqual(len(signal), len(generated.signal_mv))
        self.assertTrue(np.all(result.squared >= 0))

    def test_thresholds_are_ordered(self):
        generated = generate_ecg(preset_scenarios()["normal_clean"])
        result = detect_qrs(generated.signal_mv, generated.fs_hz)
        self.assertGreater(result.threshold_1, result.threshold_2)
        self.assertGreater(result.signal_peak_estimate, result.noise_peak_estimate)

    def test_invalid_sampling_rate_rejected(self):
        with self.assertRaises(ValueError):
            detect_qrs(np.ones(100), 0)


if __name__ == "__main__":
    unittest.main()
