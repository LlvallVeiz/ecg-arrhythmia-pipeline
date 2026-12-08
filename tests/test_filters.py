import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ecg_pipeline.filters import (
    band_energy,
    butter_bandpass,
    butter_highpass,
    normalize_signal,
    notch_filter,
    powerline_reduction_percent,
    preprocess_ecg,
    remove_baseline_median,
    validate_signal,
)


class FilterTests(unittest.TestCase):
    def setUp(self):
        self.fs = 250.0
        self.t = np.arange(int(4 * self.fs)) / self.fs

    def test_validate_signal_accepts_1d(self):
        signal = validate_signal(np.arange(20.0), self.fs)
        self.assertEqual(signal.dtype, float)

    def test_validate_signal_rejects_2d(self):
        with self.assertRaises(ValueError):
            validate_signal(np.ones((2, 20)), self.fs)

    def test_validate_signal_rejects_nonfinite(self):
        signal = np.ones(20)
        signal[3] = np.nan
        with self.assertRaises(ValueError):
            validate_signal(signal, self.fs)

    def test_bandpass_preserves_inband_sine(self):
        signal = np.sin(2 * np.pi * 10 * self.t)
        filtered = butter_bandpass(signal, self.fs, 5, 15)
        self.assertGreater(np.std(filtered), 0.6)

    def test_bandpass_attenuates_out_of_band_sine(self):
        signal = np.sin(2 * np.pi * 80 * self.t)
        filtered = butter_bandpass(signal, self.fs, 5, 15)
        self.assertLess(np.std(filtered), 0.05)

    def test_highpass_removes_dc(self):
        signal = np.ones_like(self.t) + 0.1 * np.sin(2 * np.pi * 10 * self.t)
        filtered = butter_highpass(signal, self.fs, 1.0)
        self.assertLess(abs(np.mean(filtered)), 0.02)

    def test_notch_reduces_50hz_energy(self):
        signal = 0.2 * np.sin(2 * np.pi * 10 * self.t) + 0.1 * np.sin(2 * np.pi * 50 * self.t)
        self.assertGreater(powerline_reduction_percent(signal, self.fs), 90)

    def test_notch_preserves_10hz_component(self):
        signal = np.sin(2 * np.pi * 10 * self.t) + np.sin(2 * np.pi * 50 * self.t)
        filtered = notch_filter(signal, self.fs, 50)
        self.assertGreater(band_energy(filtered, self.fs, 9, 11), 0.2)

    def test_median_baseline_removal_reduces_wander(self):
        signal = np.sin(2 * np.pi * 0.25 * self.t)
        filtered = remove_baseline_median(signal, self.fs, 0.8)
        self.assertLess(np.std(filtered), np.std(signal) * 0.5)

    def test_robust_normalization_centers_median(self):
        signal = np.array([1.0, 2.0, 3.0, 4.0, 100.0] * 5)
        normalized = normalize_signal(signal, "robust")
        self.assertAlmostEqual(np.median(normalized), 0.0)

    def test_zscore_normalization(self):
        normalized = normalize_signal(np.arange(100.0), "zscore")
        self.assertAlmostEqual(np.mean(normalized), 0.0, places=12)
        self.assertAlmostEqual(np.std(normalized), 1.0, places=12)

    def test_normalization_rejects_unknown_method(self):
        with self.assertRaises(ValueError):
            normalize_signal(np.arange(20.0), "unknown")

    def test_preprocess_outputs_are_finite_and_aligned(self):
        signal = np.sin(2 * np.pi * 10 * self.t) + 0.1 * np.sin(2 * np.pi * 50 * self.t)
        result = preprocess_ecg(signal, self.fs)
        for output in (
            result.baseline_removed_mv,
            result.notched_mv,
            result.bandpassed_mv,
            result.filtered_mv,
        ):
            self.assertEqual(len(output), len(signal))
            self.assertTrue(np.all(np.isfinite(output)))

    def test_band_energy_rejects_bad_band(self):
        with self.assertRaises(ValueError):
            band_energy(np.ones(100), self.fs, 60, 50)


if __name__ == "__main__":
    unittest.main()
