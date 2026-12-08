import sys
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ecg_pipeline.classify import qrs_energy, qrs_width_ms, screen_rhythm
from ecg_pipeline.features import compute_hrv_features
from ecg_pipeline.filters import preprocess_ecg
from ecg_pipeline.generator import generate_ecg, preset_scenarios
from ecg_pipeline.pipeline import analyze_generated


def features_with(hr=70.0, prr=10.0, duration=60.0, rr_count=50):
    base = compute_hrv_features(np.arange(0, 60 * 250, 214), 250.0)
    return replace(
        base,
        mean_hr_bpm=hr,
        prr_3_25_percent=prr,
        duration_s=duration,
        rr_count=rr_count,
        cv_rr=0.03,
        rmssd_ms=30.0,
        sample_entropy=1.0,
    )


class ClassifyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.analyses = {
            name: analyze_generated(generate_ecg(cfg))
            for name, cfg in preset_scenarios().items()
        }

    def test_normal_qrs_width_below_wide_threshold(self):
        generated = generate_ecg(preset_scenarios()["normal_clean"])
        filtered = preprocess_ecg(generated.signal_mv, generated.fs_hz).bandpassed_mv
        widths = [qrs_width_ms(filtered, int(p), generated.fs_hz) for p in generated.r_peaks]
        self.assertLess(max(widths), 120)

    def test_pvc_qrs_width_at_least_wide_threshold(self):
        pvc_beats = [b for b in self.analyses["pvc"].beats if b.label == "pvc_like"]
        self.assertTrue(pvc_beats)
        self.assertTrue(all(b.qrs_width_ms >= 120 for b in pvc_beats))

    def test_pvc_qrs_energy_exceeds_normal_median(self):
        generated = generate_ecg(preset_scenarios()["pvc"])
        filtered = preprocess_ecg(generated.signal_mv, generated.fs_hz).bandpassed_mv
        energies = np.array([qrs_energy(filtered, int(p), generated.fs_hz) for p in generated.r_peaks])
        pvc_energies = energies[[i for i, label in enumerate(generated.beat_labels) if label == "V"]]
        self.assertGreater(np.median(pvc_energies), np.median(energies))

    def test_pvc_count_matches_truth(self):
        truth = sum(1 for label in self.analyses["pvc"].truth_labels if label == "V")
        self.assertEqual(self.analyses["pvc"].screening.pvc_count, truth)

    def test_normal_has_no_pvc_flags(self):
        self.assertEqual(self.analyses["normal_clean"].screening.pvc_count, 0)

    def test_af_has_no_pvc_flags_after_width_guard(self):
        self.assertEqual(self.analyses["af_like"].screening.pvc_count, 0)

    def test_tachycardia_screen(self):
        self.assertEqual(
            self.analyses["sinus_tachycardia"].screening.primary_label,
            "tachycardia_rate_flag",
        )

    def test_bradycardia_screen(self):
        self.assertEqual(
            self.analyses["sinus_bradycardia"].screening.primary_label,
            "bradycardia_rate_flag",
        )

    def test_af_screen(self):
        self.assertEqual(
            self.analyses["af_like"].screening.primary_label,
            "suspected_af_pattern",
        )

    def test_normal_screen_has_no_flag(self):
        self.assertEqual(
            self.analyses["normal_clean"].screening.primary_label,
            "no_screening_flag",
        )

    def test_exact_100_bpm_is_not_tachycardia(self):
        screening = screen_rhythm(features_with(hr=100.0), ())
        self.assertNotEqual(screening.primary_label, "tachycardia_rate_flag")

    def test_exact_60_bpm_is_not_bradycardia(self):
        screening = screen_rhythm(features_with(hr=60.0), ())
        self.assertNotEqual(screening.primary_label, "bradycardia_rate_flag")

    def test_af_threshold_on_short_segment_is_not_af_label(self):
        screening = screen_rhythm(features_with(prr=90.0, duration=20.0), ())
        self.assertEqual(screening.primary_label, "irregular_rr_pattern_short_segment")

    def test_insufficient_data_screen(self):
        screening = screen_rhythm(features_with(rr_count=3), ())
        self.assertEqual(screening.primary_label, "insufficient_data")

    def test_pvc_burden_is_percentage(self):
        screening = self.analyses["pvc"].screening
        expected = 100 * screening.pvc_count / len(self.analyses["pvc"].beats)
        self.assertAlmostEqual(screening.pvc_burden_percent, expected)


if __name__ == "__main__":
    unittest.main()
