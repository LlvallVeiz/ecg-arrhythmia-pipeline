import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ecg_pipeline.features import (
    compute_hrv_features,
    frequency_domain_hrv,
    pnn50_percent,
    poincare_sd1_sd2,
    prr50_percent,
    prr_percent,
    rmssd_ms,
    rr_intervals_ms,
    sample_entropy,
    sdsd_ms,
    sdnn_ms,
    shannon_entropy_bits,
)
from ecg_pipeline.generator import generate_ecg, preset_scenarios


def peaks_from_modulated_rr(freq_hz, duration_s=180):
    fs = 250.0
    times = [1.0]
    while times[-1] < duration_s:
        rr = 0.8 + 0.08 * np.sin(2 * np.pi * freq_hz * times[-1])
        times.append(times[-1] + rr)
    return np.array([round(t * fs) for t in times]), fs


class FeatureTests(unittest.TestCase):
    def setUp(self):
        self.rr = np.array([800.0, 820.0, 780.0, 800.0, 840.0])

    def test_rr_conversion(self):
        rr = rr_intervals_ms(np.array([0, 250, 500]), 250.0)
        np.testing.assert_allclose(rr, [1000.0, 1000.0])

    def test_rr_conversion_rejects_nonincreasing_peaks(self):
        with self.assertRaises(ValueError):
            rr_intervals_ms(np.array([100, 100]), 250.0)

    def test_hand_sdnn(self):
        self.assertAlmostEqual(sdnn_ms(self.rr), 22.80350850198276)

    def test_hand_rmssd(self):
        self.assertAlmostEqual(rmssd_ms(self.rr), 31.622776601683793)

    def test_hand_sdsd(self):
        self.assertAlmostEqual(sdsd_ms(self.rr), 34.64101615137755)

    def test_hand_pnn50_zero(self):
        count, percent = pnn50_percent(self.rr)
        self.assertEqual(count, 0)
        self.assertEqual(percent, 0.0)

    def test_hand_pnn50_all(self):
        count, percent = pnn50_percent(np.array([800.0, 900.0, 780.0, 850.0]))
        self.assertEqual(count, 3)
        self.assertEqual(percent, 100.0)

    def test_prr_percent_hand_case(self):
        # Relative changes: 10%, 11.111%, 8.75%; all exceed 3.25%.
        self.assertEqual(prr_percent(np.array([1000.0, 900.0, 1000.0, 1087.5])), 100.0)

    def test_prr50_hand_case(self):
        self.assertEqual(prr50_percent(np.array([800.0, 850.0, 820.0])), 50.0)

    def test_hand_poincare(self):
        sd1, sd2 = poincare_sd1_sd2(self.rr)
        self.assertAlmostEqual(sd1, 24.49489742783178)
        self.assertAlmostEqual(sd2, 20.97617696340303)

    def test_sample_entropy_constant_is_zero(self):
        self.assertAlmostEqual(sample_entropy(np.full(20, 800.0)), 0.0)

    def test_sample_entropy_irregular_exceeds_constant(self):
        rng = np.random.default_rng(4)
        irregular = 800 + rng.normal(0, 80, 80)
        self.assertGreater(sample_entropy(irregular), sample_entropy(np.full(80, 800.0)))

    def test_sample_entropy_short_series_is_nan(self):
        self.assertTrue(np.isnan(sample_entropy(np.array([800.0, 810.0]))))

    def test_shannon_entropy_constant_is_zero(self):
        self.assertAlmostEqual(shannon_entropy_bits(np.full(20, 800.0)), 0.0)

    def test_frequency_domain_lf_modulation(self):
        peaks, fs = peaks_from_modulated_rr(0.10)
        result = frequency_domain_hrv(peaks, fs)
        self.assertGreater(result["lf_power_ms2"], result["hf_power_ms2"])

    def test_frequency_domain_hf_modulation(self):
        peaks, fs = peaks_from_modulated_rr(0.25)
        result = frequency_domain_hrv(peaks, fs)
        self.assertGreater(result["hf_power_ms2"], result["lf_power_ms2"])

    def test_compute_features_on_generated_normal(self):
        generated = generate_ecg(preset_scenarios()["normal_clean"])
        features = compute_hrv_features(generated.r_peaks, generated.fs_hz)
        self.assertAlmostEqual(features.mean_hr_bpm, generated.truth_bpm, places=9)
        self.assertTrue(features.frequency_domain_short_recording)
        self.assertTrue(np.isfinite(features.sdnn_ms))

    def test_compute_features_empty_peaks(self):
        features = compute_hrv_features(np.array([], dtype=int), 250.0)
        self.assertEqual(features.rr_count, 0)
        self.assertTrue(np.isnan(features.mean_hr_bpm))


if __name__ == "__main__":
    unittest.main()
