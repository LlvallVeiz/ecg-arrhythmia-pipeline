# ECG analysis report: sinus_tachycardia

> **Scope:** Educational/research tool for synthetic ECG signals only. This report is not a medical diagnosis and must not be used for patient care.

## Summary

- Sampling rate: 250.0 Hz
- Recording duration: 60.00 s
- Source rhythm (synthetic scenario): sinus_tachycardia
- Primary screening label: `tachycardia_rate_flag`
- PVC-like beats: 0 (0.00%)

![ECG and RR tachogram](ecg.png)

## HR and HRV features

| Feature | Value | Unit |
| --- | ---: | --- |
| Detected beats | 117 | count |
| RR intervals | 116 | count |
| Mean HR | 119.96 | bpm |
| Mean RR | 500.17 | ms |
| Median RR | 498.00 | ms |
| SDNN | 12.86 | ms |
| RMSSD | 18.24 | ms |
| SDSD | 18.32 | ms |
| pNN50 | 0.00 | % |
| CV of RR | 0.0257 | ratio |
| pRR3.25% | 42.61 | % |
| LF power | 3.65 | ms² |
| HF power | 40.46 | ms² |
| LF/HF | 0.090 | ratio |
| Poincaré SD1 | 12.96 | ms |
| Poincaré SD2 | 12.76 | ms |
| Sample entropy | 1.451 | nats |
| Shannon entropy | 3.579 | bits |

> Frequency-domain HRV is flagged as a short-recording estimate. The Task Force short-term standard uses approximately five-minute stationary recordings, so LF/HF values here are methodological outputs, not standardized clinical HRV measurements.

## Screening findings

- **Tachycardia-rate flag** (`tachycardia_rate_flag`): mean HR 119.96 bpm. Rule: mean HR > 100 bpm.

## Detector evaluation against synthetic ground truth

| Metric | Value |
| --- | ---: |
| True positives | 117 |
| False positives | 0 |
| False negatives | 0 |
| Sensitivity | 1.0000 |
| Positive predictive value | 1.0000 |
| F1 score | 1.0000 |
| R-peak timing MAE | 0.342 ms |
| R-peak timing RMSE | 1.169 ms |
| Ground-truth HR | 119.959 bpm |
| Measured HR | 119.959 bpm |

## Beat classifications

| Beat | Time (s) | Label | Previous RR (ms) | Prematurity | QRS width (ms) | Energy ratio |
| ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 0 | 1.000 | normal | n/a | n/a | 52.0 | 1.01 |
| 1 | 1.520 | normal | 520.0 | 1.053 | 52.0 | 1.01 |
| 2 | 2.004 | normal | 484.0 | 0.976 | 68.0 | 0.98 |
| 3 | 2.508 | normal | 504.0 | 1.016 | 60.0 | 0.99 |
| 4 | 2.988 | normal | 480.0 | 0.968 | 68.0 | 0.99 |
| 5 | 3.500 | normal | 512.0 | 1.032 | 52.0 | 1.00 |
| 6 | 3.984 | normal | 484.0 | 0.988 | 60.0 | 1.01 |
| 7 | 4.480 | normal | 496.0 | 1.025 | 52.0 | 1.01 |
| 8 | 4.976 | normal | 496.0 | 1.012 | 64.0 | 1.00 |
| 9 | 5.452 | normal | 476.0 | 0.960 | 72.0 | 0.98 |
| 10 | 5.956 | normal | 504.0 | 1.020 | 52.0 | 1.01 |
| 11 | 6.432 | normal | 476.0 | 0.960 | 76.0 | 0.99 |
| 12 | 6.916 | normal | 484.0 | 0.980 | 68.0 | 1.02 |
| 13 | 7.412 | normal | 496.0 | 1.008 | 64.0 | 1.01 |
| 14 | 7.928 | normal | 516.0 | 1.040 | 52.0 | 1.00 |
| 15 | 8.420 | normal | 492.0 | 0.992 | 52.0 | 1.00 |
| 16 | 8.940 | normal | 520.0 | 1.048 | 52.0 | 1.00 |
| 17 | 9.432 | normal | 492.0 | 0.984 | 68.0 | 0.98 |
| 18 | 9.928 | normal | 496.0 | 1.004 | 60.0 | 1.00 |
| 19 | 10.436 | normal | 508.0 | 1.028 | 60.0 | 1.00 |
| 20 | 10.940 | normal | 504.0 | 1.008 | 60.0 | 1.02 |
| 21 | 11.432 | normal | 492.0 | 0.976 | 64.0 | 1.00 |
| 22 | 11.924 | normal | 492.0 | 0.976 | 52.0 | 1.00 |
| 23 | 12.420 | normal | 496.0 | 0.992 | 52.0 | 1.01 |
| 24 | 12.932 | normal | 512.0 | 1.032 | 52.0 | 1.01 |
| 25 | 13.436 | normal | 504.0 | 1.016 | 64.0 | 1.03 |
| 26 | 13.948 | normal | 512.0 | 1.024 | 64.0 | 0.99 |
| 27 | 14.428 | normal | 480.0 | 0.945 | 68.0 | 0.98 |
| 28 | 14.924 | normal | 496.0 | 0.969 | 60.0 | 1.00 |
| 29 | 15.420 | normal | 496.0 | 0.984 | 52.0 | 1.03 |
| 30 | 15.936 | normal | 516.0 | 1.036 | 56.0 | 0.99 |
| 31 | 16.452 | normal | 516.0 | 1.040 | 52.0 | 1.00 |
| 32 | 16.956 | normal | 504.0 | 1.016 | 64.0 | 1.00 |
| 33 | 17.472 | normal | 516.0 | 1.032 | 48.0 | 0.98 |
| 34 | 17.972 | normal | 500.0 | 0.980 | 64.0 | 0.99 |
| 35 | 18.460 | normal | 488.0 | 0.964 | 64.0 | 1.00 |
| 36 | 18.952 | normal | 492.0 | 0.972 | 64.0 | 0.99 |
| 37 | 19.444 | normal | 492.0 | 0.980 | 64.0 | 1.00 |
| 38 | 19.952 | normal | 508.0 | 1.028 | 52.0 | 0.99 |
| 39 | 20.464 | normal | 512.0 | 1.036 | 56.0 | 1.00 |
| 40 | 20.968 | normal | 504.0 | 1.020 | 52.0 | 0.99 |
| 41 | 21.480 | normal | 512.0 | 1.016 | 52.0 | 1.00 |
| 42 | 21.960 | normal | 480.0 | 0.945 | 68.0 | 1.01 |
| 43 | 22.456 | normal | 496.0 | 0.973 | 52.0 | 1.00 |
| 44 | 22.960 | normal | 504.0 | 0.996 | 48.0 | 1.00 |
| 45 | 23.440 | normal | 480.0 | 0.949 | 64.0 | 1.00 |
| 46 | 23.956 | normal | 516.0 | 1.032 | 52.0 | 1.02 |
| 47 | 24.464 | normal | 508.0 | 1.016 | 52.0 | 1.01 |
| 48 | 24.980 | normal | 516.0 | 1.016 | 52.0 | 1.00 |
| 49 | 25.472 | normal | 492.0 | 0.969 | 68.0 | 1.01 |
| 50 | 25.980 | normal | 508.0 | 1.012 | 52.0 | 0.99 |
| 51 | 26.492 | normal | 512.0 | 1.012 | 52.0 | 1.00 |
| 52 | 26.976 | normal | 484.0 | 0.957 | 64.0 | 1.00 |
| 53 | 27.484 | normal | 508.0 | 1.016 | 52.0 | 1.01 |
| 54 | 27.964 | normal | 480.0 | 0.945 | 64.0 | 1.02 |
| 55 | 28.460 | normal | 496.0 | 0.980 | 68.0 | 0.99 |
| 56 | 28.964 | normal | 504.0 | 1.008 | 56.0 | 1.00 |
| 57 | 29.472 | normal | 508.0 | 1.008 | 48.0 | 1.01 |
| 58 | 29.952 | normal | 480.0 | 0.960 | 72.0 | 0.98 |
| 59 | 30.472 | normal | 520.0 | 1.040 | 60.0 | 1.00 |
| 60 | 30.976 | normal | 504.0 | 1.000 | 52.0 | 1.01 |
| 61 | 31.484 | normal | 508.0 | 1.008 | 52.0 | 1.01 |
| 62 | 31.968 | normal | 484.0 | 0.960 | 64.0 | 1.02 |
| 63 | 32.464 | normal | 496.0 | 0.984 | 64.0 | 0.99 |
| 64 | 32.996 | normal | 532.0 | 1.077 | 52.0 | 1.00 |
| 65 | 33.500 | normal | 504.0 | 1.016 | 60.0 | 0.99 |
| 66 | 33.992 | normal | 492.0 | 0.992 | 64.0 | 1.00 |
| 67 | 34.484 | normal | 492.0 | 0.992 | 68.0 | 0.99 |
| 68 | 34.992 | normal | 508.0 | 1.016 | 52.0 | 1.01 |
| 69 | 35.472 | normal | 480.0 | 0.960 | 64.0 | 1.01 |
| 70 | 35.968 | normal | 496.0 | 0.996 | 64.0 | 1.01 |
| 71 | 36.464 | normal | 496.0 | 0.996 | 60.0 | 1.00 |
| 72 | 37.000 | normal | 536.0 | 1.076 | 52.0 | 1.00 |
| 73 | 37.508 | normal | 508.0 | 1.016 | 64.0 | 1.00 |
| 74 | 38.004 | normal | 496.0 | 0.992 | 64.0 | 0.98 |
| 75 | 38.504 | normal | 500.0 | 1.000 | 52.0 | 0.99 |
| 76 | 39.004 | normal | 500.0 | 1.000 | 56.0 | 0.99 |
| 77 | 39.504 | normal | 500.0 | 1.000 | 52.0 | 1.01 |
| 78 | 40.004 | normal | 500.0 | 1.000 | 56.0 | 1.02 |
| 79 | 40.528 | normal | 524.0 | 1.048 | 52.0 | 0.98 |
| 80 | 41.016 | normal | 488.0 | 0.972 | 64.0 | 1.02 |
| 81 | 41.508 | normal | 492.0 | 0.984 | 68.0 | 1.00 |
| 82 | 42.012 | normal | 504.0 | 1.020 | 68.0 | 1.00 |
| 83 | 42.536 | normal | 524.0 | 1.065 | 48.0 | 1.04 |
| 84 | 43.048 | normal | 512.0 | 1.041 | 48.0 | 1.00 |
| 85 | 43.536 | normal | 488.0 | 0.980 | 52.0 | 1.01 |
| 86 | 44.032 | normal | 496.0 | 0.988 | 60.0 | 1.01 |
| 87 | 44.524 | normal | 492.0 | 0.972 | 60.0 | 0.99 |
| 88 | 45.008 | normal | 484.0 | 0.968 | 68.0 | 0.99 |
| 89 | 45.500 | normal | 492.0 | 0.996 | 64.0 | 0.99 |
| 90 | 46.012 | normal | 512.0 | 1.036 | 60.0 | 1.00 |
| 91 | 46.512 | normal | 500.0 | 1.012 | 60.0 | 1.01 |
| 92 | 47.028 | normal | 516.0 | 1.040 | 52.0 | 1.01 |
| 93 | 47.528 | normal | 500.0 | 1.000 | 52.0 | 1.02 |
| 94 | 48.016 | normal | 488.0 | 0.976 | 64.0 | 0.99 |
| 95 | 48.516 | normal | 500.0 | 1.004 | 64.0 | 1.00 |
| 96 | 49.012 | normal | 496.0 | 1.000 | 60.0 | 1.01 |
| 97 | 49.508 | normal | 496.0 | 1.004 | 68.0 | 0.99 |
| 98 | 50.020 | normal | 512.0 | 1.032 | 64.0 | 1.00 |
| 99 | 50.512 | normal | 492.0 | 0.992 | 64.0 | 1.01 |
| 100 | 50.984 | normal | 472.0 | 0.952 | 84.0 | 1.00 |
| 101 | 51.468 | normal | 484.0 | 0.976 | 52.0 | 1.00 |
| 102 | 51.976 | normal | 508.0 | 1.033 | 60.0 | 0.99 |
| 103 | 52.472 | normal | 496.0 | 1.008 | 60.0 | 1.02 |
| 104 | 52.968 | normal | 496.0 | 1.004 | 64.0 | 1.02 |
| 105 | 53.480 | normal | 512.0 | 1.032 | 52.0 | 1.00 |
| 106 | 53.972 | normal | 492.0 | 0.992 | 64.0 | 1.02 |
| 107 | 54.464 | normal | 492.0 | 0.992 | 60.0 | 0.99 |
| 108 | 54.960 | normal | 496.0 | 1.000 | 64.0 | 0.99 |
| 109 | 55.480 | normal | 520.0 | 1.048 | 52.0 | 1.00 |
| 110 | 55.976 | normal | 496.0 | 0.992 | 64.0 | 1.00 |
| 111 | 56.460 | normal | 484.0 | 0.949 | 72.0 | 0.99 |
| 112 | 56.956 | normal | 496.0 | 0.984 | 64.0 | 0.98 |
| 113 | 57.472 | normal | 516.0 | 1.016 | 60.0 | 1.00 |
| 114 | 57.976 | normal | 504.0 | 1.016 | 64.0 | 1.01 |
| 115 | 58.500 | normal | 524.0 | 1.048 | 60.0 | 0.99 |
| 116 | 59.020 | normal | 520.0 | 1.020 | 60.0 | 1.02 |

## Method and limitations

- Pre-processing: median baseline removal, 50 Hz notch, 0.5–40 Hz Butterworth bandpass, robust normalization.
- QRS detection: 5–15 Hz bandpass, five-point derivative, squaring, 150 ms moving-window integration, adaptive thresholds, refractory period and searchback.
- The detector is an offline teaching adaptation of Pan–Tompkins, not a certified monitor algorithm.
- Features are computed from detected RR intervals without ectopic editing, so PVC-like and AF-like patterns intentionally inflate RR variability rather than representing NN-only HRV.
- Synthetic Gaussian morphology cannot represent the full variability of real ECG leads, patients, electrodes or disease.
- Screening labels describe patterns in the generated signal and require no clinical interpretation.
