import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ecg_pipeline.config import GeneratorConfig, NoiseConfig
from ecg_pipeline.generator import gaussian_wave, generate_ecg, make_noise, preset_scenarios


class GeneratorTests(unittest.TestCase):
    def test_gaussian_wave_peak(self):
        t = np.array([0.0, 1.0, 2.0])
        y = gaussian_wave(t, 1.0, 2.5, 0.5)
        self.assertAlmostEqual(y[1], 2.5)
        self.assertLess(y[0], y[1])

    def test_gaussian_wave_rejects_bad_sigma(self):
        with self.assertRaises(ValueError):
            gaussian_wave(np.array([0.0]), 0.0, 1.0, 0.0)

    def test_normal_generation_shape_and_truth(self):
        generated = generate_ecg(preset_scenarios()["normal_clean"])
        self.assertEqual(len(generated.signal_mv), 15001)
        self.assertTrue(np.all(np.diff(generated.r_peaks) > 0))
        self.assertTrue(all(label == "N" for label in generated.beat_labels))
        self.assertEqual(len(generated.beats), len(generated.r_peaks))

    def test_generation_is_deterministic(self):
        cfg = preset_scenarios()["normal_noisy"]
        first = generate_ecg(cfg)
        second = generate_ecg(cfg)
        np.testing.assert_allclose(first.signal_mv, second.signal_mv)
        np.testing.assert_array_equal(first.r_peaks, second.r_peaks)

    def test_different_seed_changes_noise(self):
        cfg = preset_scenarios()["normal_noisy"]
        changed = GeneratorConfig(**{**cfg.to_dict(), "seed": 999, "noise": cfg.noise})
        self.assertFalse(np.allclose(generate_ecg(cfg).signal_mv, generate_ecg(changed).signal_mv))

    def test_tachycardia_truth_rate(self):
        generated = generate_ecg(preset_scenarios()["sinus_tachycardia"])
        self.assertGreater(generated.truth_bpm, 115)
        self.assertLess(generated.truth_bpm, 125)

    def test_bradycardia_truth_rate(self):
        generated = generate_ecg(preset_scenarios()["sinus_bradycardia"])
        self.assertGreater(generated.truth_bpm, 40)
        self.assertLess(generated.truth_bpm, 50)

    def test_af_rr_more_variable_than_normal(self):
        normal = generate_ecg(preset_scenarios()["normal_clean"])
        af = generate_ecg(preset_scenarios()["af_like"])
        normal_cv = np.std(normal.rr_intervals_s, ddof=1) / np.mean(normal.rr_intervals_s)
        af_cv = np.std(af.rr_intervals_s, ddof=1) / np.mean(af.rr_intervals_s)
        self.assertGreater(af_cv, 3 * normal_cv)

    def test_pvc_labels_and_compensatory_timing(self):
        generated = generate_ecg(preset_scenarios()["pvc"])
        pvc_indices = [i for i, label in enumerate(generated.beat_labels) if label == "V"]
        self.assertGreater(len(pvc_indices), 0)
        base_rr = 60 / generated.config.target_bpm
        for index in pvc_indices:
            self.assertLess(generated.beats[index].rr_prev_s, base_rr)
            self.assertGreater(generated.beats[index + 1].rr_prev_s, base_rr)

    def test_noise_components_are_configurable(self):
        t = np.arange(2500) / 250.0
        quiet = make_noise(t, 250.0, NoiseConfig(), 1)
        powerline = make_noise(t, 250.0, NoiseConfig(powerline_amp_mv=0.1), 1)
        self.assertTrue(np.allclose(quiet, 0))
        self.assertGreater(np.std(powerline), 0.06)

    def test_invalid_rhythm_rejected(self):
        with self.assertRaises(ValueError):
            generate_ecg(GeneratorConfig(rhythm="unknown"))

    def test_invalid_sampling_rate_rejected(self):
        with self.assertRaises(ValueError):
            generate_ecg(GeneratorConfig(fs_hz=50))

    def test_clean_signal_has_r_peak_maxima_near_truth(self):
        generated = generate_ecg(preset_scenarios()["normal_clean"])
        for peak in generated.r_peaks[:5]:
            window = generated.clean_signal_mv[peak - 3 : peak + 4]
            self.assertGreater(generated.clean_signal_mv[peak], 0.8)
            self.assertEqual(int(np.argmax(window)), 3)


if __name__ == "__main__":
    unittest.main()
