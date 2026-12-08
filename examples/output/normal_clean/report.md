# ECG analysis report: normal_clean

> **Scope:** Educational/research tool for synthetic ECG signals only. This report is not a medical diagnosis and must not be used for patient care.

## Summary

- Sampling rate: 250.0 Hz
- Recording duration: 60.00 s
- Source rhythm (synthetic scenario): normal_sinus
- Primary screening label: `no_screening_flag`
- PVC-like beats: 0 (0.00%)

![ECG and RR tachogram](ecg.png)

## HR and HRV features

| Feature | Value | Unit |
| --- | ---: | --- |
| Detected beats | 64 | count |
| RR intervals | 63 | count |
| Mean HR | 64.84 | bpm |
| Mean RR | 925.40 | ms |
| Median RR | 928.00 | ms |
| SDNN | 27.50 | ms |
| RMSSD | 32.99 | ms |
| SDSD | 33.26 | ms |
| pNN50 | 12.90 | % |
| CV of RR | 0.0297 | ratio |
| pRR3.25% | 33.87 | % |
| LF power | 215.73 | ms² |
| HF power | 228.98 | ms² |
| LF/HF | 0.942 | ratio |
| Poincaré SD1 | 23.52 | ms |
| Poincaré SD2 | 30.97 | ms |
| Sample entropy | 2.603 | nats |
| Shannon entropy | 3.603 | bits |

> Frequency-domain HRV is flagged as a short-recording estimate. The Task Force short-term standard uses approximately five-minute stationary recordings, so LF/HF values here are methodological outputs, not standardized clinical HRV measurements.

## Screening findings

- **No screening flag** (`no_screening_flag`): mean HR 64.84 bpm; pRR3.25% 33.87%. Rule: rate and irregularity rules above were not triggered.

## Detector evaluation against synthetic ground truth

| Metric | Value |
| --- | ---: |
| True positives | 64 |
| False positives | 0 |
| False negatives | 0 |
| Sensitivity | 1.0000 |
| Positive predictive value | 1.0000 |
| F1 score | 1.0000 |
| R-peak timing MAE | 0.125 ms |
| R-peak timing RMSE | 0.707 ms |
| Ground-truth HR | 64.837 bpm |
| Measured HR | 64.837 bpm |

## Beat classifications

| Beat | Time (s) | Label | Previous RR (ms) | Prematurity | QRS width (ms) | Energy ratio |
| ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 0 | 1.000 | normal | n/a | n/a | 52.0 | 1.00 |
| 1 | 1.916 | normal | 916.0 | 0.987 | 48.0 | 1.00 |
| 2 | 2.784 | normal | 868.0 | 0.935 | 52.0 | 1.00 |
| 3 | 3.712 | normal | 928.0 | 1.002 | 48.0 | 1.00 |
| 4 | 4.656 | normal | 944.0 | 1.017 | 52.0 | 1.00 |
| 5 | 5.584 | normal | 928.0 | 0.991 | 48.0 | 1.00 |
| 6 | 6.508 | normal | 924.0 | 0.996 | 52.0 | 1.00 |
| 7 | 7.464 | normal | 956.0 | 1.030 | 52.0 | 1.00 |
| 8 | 8.424 | normal | 960.0 | 1.034 | 48.0 | 1.00 |
| 9 | 9.372 | normal | 948.0 | 1.024 | 48.0 | 1.00 |
| 10 | 10.300 | normal | 928.0 | 0.991 | 52.0 | 1.00 |
| 11 | 11.196 | normal | 896.0 | 0.976 | 52.0 | 1.00 |
| 12 | 12.156 | normal | 960.0 | 1.048 | 48.0 | 1.00 |
| 13 | 13.040 | normal | 884.0 | 0.955 | 52.0 | 1.00 |
| 14 | 13.944 | normal | 904.0 | 0.983 | 48.0 | 1.00 |
| 15 | 14.852 | normal | 908.0 | 0.998 | 52.0 | 1.00 |
| 16 | 15.744 | normal | 892.0 | 0.978 | 52.0 | 1.00 |
| 17 | 16.668 | normal | 924.0 | 1.020 | 48.0 | 1.00 |
| 18 | 17.620 | normal | 952.0 | 1.044 | 48.0 | 1.00 |
| 19 | 18.536 | normal | 916.0 | 0.987 | 48.0 | 1.00 |
| 20 | 19.440 | normal | 904.0 | 0.974 | 48.0 | 1.00 |
| 21 | 20.356 | normal | 916.0 | 0.989 | 48.0 | 1.00 |
| 22 | 21.292 | normal | 936.0 | 1.015 | 48.0 | 1.00 |
| 23 | 22.224 | normal | 932.0 | 1.011 | 48.0 | 1.00 |
| 24 | 23.156 | normal | 932.0 | 0.998 | 52.0 | 1.00 |
| 25 | 24.036 | normal | 880.0 | 0.942 | 48.0 | 1.00 |
| 26 | 24.964 | normal | 928.0 | 0.996 | 48.0 | 1.00 |
| 27 | 25.904 | normal | 940.0 | 1.011 | 48.0 | 1.00 |
| 28 | 26.872 | normal | 968.0 | 1.064 | 48.0 | 1.00 |
| 29 | 27.824 | normal | 952.0 | 1.046 | 48.0 | 1.00 |
| 30 | 28.756 | normal | 932.0 | 1.004 | 52.0 | 1.00 |
| 31 | 29.648 | normal | 892.0 | 0.953 | 52.0 | 1.00 |
| 32 | 30.540 | normal | 892.0 | 0.959 | 52.0 | 1.00 |
| 33 | 31.424 | normal | 884.0 | 0.957 | 48.0 | 1.00 |
| 34 | 32.352 | normal | 928.0 | 1.004 | 48.0 | 1.00 |
| 35 | 33.268 | normal | 916.0 | 0.991 | 48.0 | 1.00 |
| 36 | 34.224 | normal | 956.0 | 1.037 | 52.0 | 1.00 |
| 37 | 35.144 | normal | 920.0 | 0.991 | 48.0 | 1.00 |
| 38 | 36.072 | normal | 928.0 | 1.000 | 48.0 | 1.00 |
| 39 | 37.028 | normal | 956.0 | 1.017 | 52.0 | 1.00 |
| 40 | 37.956 | normal | 928.0 | 0.973 | 48.0 | 1.00 |
| 41 | 38.832 | normal | 876.0 | 0.944 | 48.0 | 1.00 |
| 42 | 39.820 | normal | 988.0 | 1.083 | 48.0 | 1.00 |
| 43 | 40.792 | normal | 972.0 | 1.087 | 48.0 | 1.00 |
| 44 | 41.744 | normal | 952.0 | 1.046 | 48.0 | 1.00 |
| 45 | 42.640 | normal | 896.0 | 0.949 | 48.0 | 1.00 |
| 46 | 43.528 | normal | 888.0 | 0.931 | 48.0 | 1.00 |
| 47 | 44.420 | normal | 892.0 | 0.935 | 52.0 | 1.00 |
| 48 | 45.308 | normal | 888.0 | 0.943 | 52.0 | 1.00 |
| 49 | 46.244 | normal | 936.0 | 1.024 | 48.0 | 1.00 |
| 50 | 47.200 | normal | 956.0 | 1.035 | 52.0 | 1.00 |
| 51 | 48.168 | normal | 968.0 | 1.048 | 48.0 | 1.00 |
| 52 | 49.132 | normal | 964.0 | 1.041 | 48.0 | 1.00 |
| 53 | 50.064 | normal | 932.0 | 0.989 | 48.0 | 1.00 |
| 54 | 51.008 | normal | 944.0 | 1.004 | 52.0 | 1.00 |
| 55 | 51.924 | normal | 916.0 | 0.977 | 48.0 | 1.00 |
| 56 | 52.824 | normal | 900.0 | 0.968 | 48.0 | 1.00 |
| 57 | 53.720 | normal | 896.0 | 0.972 | 48.0 | 1.00 |
| 58 | 54.668 | normal | 948.0 | 1.039 | 52.0 | 1.00 |
| 59 | 55.596 | normal | 928.0 | 1.013 | 52.0 | 1.00 |
| 60 | 56.500 | normal | 904.0 | 0.966 | 48.0 | 1.00 |
| 61 | 57.408 | normal | 908.0 | 0.978 | 48.0 | 1.00 |
| 62 | 58.352 | normal | 944.0 | 1.028 | 48.0 | 1.00 |
| 63 | 59.300 | normal | 948.0 | 1.033 | 52.0 | 1.00 |

## Method and limitations

- Pre-processing: median baseline removal, 50 Hz notch, 0.5–40 Hz Butterworth bandpass, robust normalization.
- QRS detection: 5–15 Hz bandpass, five-point derivative, squaring, 150 ms moving-window integration, adaptive thresholds, refractory period and searchback.
- The detector is an offline teaching adaptation of Pan–Tompkins, not a certified monitor algorithm.
- Features are computed from detected RR intervals without ectopic editing, so PVC-like and AF-like patterns intentionally inflate RR variability rather than representing NN-only HRV.
- Synthetic Gaussian morphology cannot represent the full variability of real ECG leads, patients, electrodes or disease.
- Screening labels describe patterns in the generated signal and require no clinical interpretation.
