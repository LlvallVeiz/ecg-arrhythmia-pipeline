# ecg-arrhythmia-pipeline

An end-to-end educational ECG pipeline for **synthetic signals**: model-based
ECG generation with stored R-peak ground truth, filtering, Pan–Tompkins-style
QRS detection, RR/HRV feature extraction, transparent rule-based rhythm
screening, detector evaluation, and Markdown/HTML/PNG/CSV reporting.

> **Scope:** this is a research and teaching tool for generated ECG data. It
> is **not** a medical device, **not** a diagnostic tool, and must not be
> used to interpret a person's ECG or guide patient care. Screening labels
> describe patterns in synthetic recordings only.

## Background and theory

Each synthetic beat is built by superposing Gaussian P, Q, R, S and T
components. The generator supports normal sinus-like rhythm, sinus
tachycardia, sinus bradycardia, an AF-like irregular RR pattern without a
discrete P component, and PVC-like premature wide beats with compensatory
pauses. Baseline wander, 50 Hz powerline interference, EMG-like filtered
noise and white noise are independently configurable. Every random draw is
seeded and every generated R peak is stored, so detector sensitivity, PPV
and timing error are measured against known ground truth rather than
estimated visually.

Pre-processing applies median baseline removal, a 50 Hz notch, a 0.5–40 Hz
Butterworth bandpass and robust normalization. QRS detection follows the
Pan–Tompkins stage structure—5–15 Hz bandpass, five-point derivative,
squaring, 150 ms moving-window integration, adaptive signal/noise thresholds,
refractory handling and searchback—with zero-phase offline filtering and
R-peak refinement documented as teaching adaptations.

HRV features include mean/median RR, mean HR, SDNN, RMSSD, SDSD, pNN50, RR
coefficient of variation, pRR3.25%, LF/HF power from a resampled RR
tachogram, Poincaré SD1/SD2, sample entropy and Shannon entropy. The
60-second examples are shorter than standardized five-minute short-term HRV
recordings, so frequency-domain output is explicitly flagged as a
short-recording estimate.

Screening rules are deliberately transparent:

- tachycardia-rate flag: mean HR > 100 bpm;
- bradycardia-rate flag: mean HR < 60 bpm;
- suspected AF-like pattern: pRR3.25% ≥ 75.32% on an approximately
  60-second segment;
- PVC-like beat: premature timing plus wide/high-energy QRS morphology,
  with 120 ms as the wide-QRS boundary.

Full provenance, caveats and references are in
[docs/RESEARCH.md](docs/RESEARCH.md); hand calculations and acceptance rules
are in [docs/VALIDATION.md](docs/VALIDATION.md).

## Features

- Six seeded scenarios: clean normal, noisy normal, tachycardia,
  bradycardia, AF-like and PVC.
- Ground-truth R peaks and beat labels for detector evaluation.
- Pan–Tompkins-style detector with inspectable intermediate signals.
- Time-, frequency- and nonlinear-domain HRV features.
- Rule-based beat classification and rhythm screening with numerical
  evidence for every finding.
- One-to-one detector evaluation: sensitivity, PPV, F1 and R-peak timing
  MAE/RMSE.
- Per-recording reports: Markdown, HTML, PNG plot and signal CSV.
- CLI subcommands: `generate`, `analyze`, `batch`, `validate`, `report`.

## Project structure

```
ecg-arrhythmia-pipeline/
├── src/ecg_pipeline/
│   ├── config.py       # generator, filter, detector and screening settings
│   ├── generator.py    # Gaussian P-QRS-T synthetic ECG + ground truth
│   ├── filters.py      # baseline removal, notch, bandpass, normalization
│   ├── pantompkins.py  # QRS detector and intermediate signals
│   ├── features.py     # RR, HRV, LF/HF, Poincaré and entropy features
│   ├── classify.py     # PVC-like beat rules and rhythm screening
│   ├── evaluate.py     # peak matching, metrics and validation cases
│   ├── pipeline.py     # end-to-end analysis orchestration
│   ├── report.py       # Markdown/HTML/PNG/CSV report bundles
│   ├── io.py           # scenario JSON and signal CSV helpers
│   ├── cli.py          # generate / analyze / batch / validate / report
│   └── __init__.py
├── tests/              # 104 unittest tests in 8 files
├── examples/
│   ├── scenarios.json  # six 60-second, 250 Hz scenarios
│   ├── run_examples.py # regenerates examples/output/
│   └── output/         # real batch summary, validation and reports
├── docs/               # RESEARCH.md and VALIDATION.md
└── pyproject.toml, requirements.txt, LICENSE, .gitignore
```

## Quick start

Requires Python ≥ 3.10 with NumPy, SciPy and Matplotlib:

```bash
PYTHONPATH=src python3 -m ecg_pipeline.cli validate
PYTHONPATH=src python3 -m ecg_pipeline.cli generate --scenario af_like --out-dir out/af
PYTHONPATH=src python3 -m ecg_pipeline.cli analyze out/af/signal.csv --out-dir out/af-report
PYTHONPATH=src python3 -m ecg_pipeline.cli batch --scenarios examples/scenarios.json --out-dir examples/output
PYTHONPATH=src python3 -m unittest discover -s tests -v
python3 examples/run_examples.py
```

The `analyze` command writes `analysis.json` plus `report.md`,
`report.html`, `ecg.png` and `signal.csv`. The `report` command writes the
same report bundle without the JSON analysis file.

## Example output (real run)

Generated by `python3 examples/run_examples.py`; full values are in
`examples/output/summary.csv`, with a report bundle per scenario.

| Scenario | Truth HR (bpm) | Measured HR (bpm) | Sensitivity | PPV | Timing MAE (ms) | Screening |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| normal_clean | 64.837 | 64.837 | 1.0000 | 1.0000 | 0.125 | no_screening_flag |
| normal_noisy | 67.990 | 67.990 | 1.0000 | 1.0000 | 0.358 | no_screening_flag |
| sinus_tachycardia | 119.959 | 119.959 | 1.0000 | 1.0000 | 0.342 | tachycardia_rate_flag |
| sinus_bradycardia | 44.615 | 44.615 | 1.0000 | 1.0000 | 0.182 | bradycardia_rate_flag |
| af_like | 80.153 | 80.153 | 1.0000 | 1.0000 | 0.205 | suspected_af_pattern |
| pvc | 68.041 | 68.041 | 1.0000 | 1.0000 | 0.299 | pvc_like_beats |

Selected HRV/screening evidence from the same run:

| Scenario | SDNN (ms) | RMSSD (ms) | pRR3.25% | PVC-like beats |
| --- | ---: | ---: | ---: | ---: |
| normal_clean | 27.499 | 32.993 | 33.871 | 0 |
| normal_noisy | 29.072 | 40.018 | 47.692 | 0 |
| sinus_tachycardia | 12.861 | 18.243 | 42.609 | 0 |
| sinus_bradycardia | 37.427 | 61.749 | 40.476 | 0 |
| af_like | 168.137 | 233.268 | 92.105 | 0 |
| pvc | 167.986 | 287.255 | 53.846 | 8 |

These perfect detection scores are expected on clean, model-matched
synthetic waveforms. They verify the implementation against its generator;
they are not clinical performance claims.

## Validation

`validate` checks hand-calculated HRV values, measured notch attenuation,
clean-signal detector performance, heart-rate error and all screening
scenarios:

```
hand_sdnn                                  22.803509                                      22.803509                                      PASS
hand_rmssd                                 31.622777                                      31.622777                                      PASS
hand_poincare                              SD1 24.494897, SD2 20.976177                   SD1 24.494897, SD2 20.976177                   PASS
hand_pnn50                                 NN50 3, pNN50 100.000000%                      NN50 3, pNN50 100.000000%                      PASS
notch_50hz_energy_reduction                > 90%                                          99.999%                                        PASS
clean_qrs_detection                        Se >= 0.98, PPV >= 0.98, MAE < 20 ms           Se 1.0000, PPV 1.0000, MAE 0.125 ms            PASS
clean_heart_rate                           absolute error < 2 bpm                         0.000 bpm                                      PASS
tachycardia_screen                         tachycardia_rate_flag                          tachycardia_rate_flag                          PASS
bradycardia_screen                         bradycardia_rate_flag                          bradycardia_rate_flag                          PASS
af_like_screen                             suspected_af_pattern                           suspected_af_pattern                           PASS
pvc_screen                                 8 PVC-like beats                               8 PVC-like beats                               PASS
11/11 validation cases passed
```

The unittest suite passes with 104 tests:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Design decisions

- **Ground truth first:** the generator stores exact R-peak samples and
  beat labels, so every detector claim is computed from one-to-one peak
  matching.
- **Transparent rules over black-box classification:** every screening
  finding carries its measured evidence and threshold.
- **Offline timing accuracy:** zero-phase filtering is used for stored
  teaching signals; the README and research notes state that this is not a
  causal monitor implementation.
- **Width-estimate guard:** QRS width expansion is capped at ±120 ms so
  neighbouring P/T components at short RR intervals cannot inflate a normal
  AF-like beat into a wide beat.
- **Short-recording honesty:** LF/HF values are computed for methodology
  demonstration but flagged because 60-second examples do not meet the
  five-minute short-term HRV standard.

## Limitations and future work

- Gaussian morphology cannot represent real lead variability, patient
  variability, electrode artefacts, bundle-branch blocks, paced rhythms or
  the full range of arrhythmias.
- The detector is tuned and verified on model-matched synthetic data; real
  database evaluation would require separate validation and must not reuse
  these synthetic scores as evidence.
- Beat classification uses one synthetic lead, timing and an envelope-based
  width estimate. It is not multi-lead clinical beat classification.
- Future work: optional MIT-BIH-format import for external detector
  benchmarking, causal-filter mode, additional synthetic morphologies, and
  uncertainty reporting for noisy segments.

## License

MIT — see [LICENSE](LICENSE).
