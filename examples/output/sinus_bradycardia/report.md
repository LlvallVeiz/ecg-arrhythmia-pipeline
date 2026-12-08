# ECG analysis report: sinus_bradycardia

> **Scope:** Educational/research tool for synthetic ECG signals only. This report is not a medical diagnosis and must not be used for patient care.

## Summary

- Sampling rate: 250.0 Hz
- Recording duration: 60.00 s
- Source rhythm (synthetic scenario): sinus_bradycardia
- Primary screening label: `bradycardia_rate_flag`
- PVC-like beats: 0 (0.00%)

![ECG and RR tachogram](ecg.png)

## HR and HRV features

| Feature | Value | Unit |
| --- | ---: | --- |
| Detected beats | 44 | count |
| RR intervals | 43 | count |
| Mean HR | 44.62 | bpm |
| Mean RR | 1344.84 | ms |
| Median RR | 1340.00 | ms |
| SDNN | 37.43 | ms |
| RMSSD | 61.75 | ms |
| SDSD | 62.49 | ms |
| pNN50 | 38.10 | % |
| CV of RR | 0.0278 | ratio |
| pRR3.25% | 40.48 | % |
| LF power | 124.32 | ms² |
| HF power | 585.58 | ms² |
| LF/HF | 0.212 | ratio |
| Poincaré SD1 | 44.19 | ms |
| Poincaré SD2 | 29.14 | ms |
| Sample entropy | 1.386 | nats |
| Shannon entropy | 3.598 | bits |

> Frequency-domain HRV is flagged as a short-recording estimate. The Task Force short-term standard uses approximately five-minute stationary recordings, so LF/HF values here are methodological outputs, not standardized clinical HRV measurements.

## Screening findings

- **Bradycardia-rate flag** (`bradycardia_rate_flag`): mean HR 44.62 bpm. Rule: mean HR < 60 bpm.

## Detector evaluation against synthetic ground truth

| Metric | Value |
| --- | ---: |
| True positives | 44 |
| False positives | 0 |
| False negatives | 0 |
| Sensitivity | 1.0000 |
| Positive predictive value | 1.0000 |
| F1 score | 1.0000 |
| R-peak timing MAE | 0.182 ms |
| R-peak timing RMSE | 0.853 ms |
| Ground-truth HR | 44.615 bpm |
| Measured HR | 44.615 bpm |

## Beat classifications

| Beat | Time (s) | Label | Previous RR (ms) | Prematurity | QRS width (ms) | Energy ratio |
| ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 0 | 1.000 | normal | n/a | n/a | 52.0 | 0.98 |
| 1 | 2.372 | normal | 1372.0 | 1.032 | 52.0 | 1.00 |
| 2 | 3.716 | normal | 1344.0 | 0.997 | 48.0 | 1.00 |
| 3 | 5.024 | normal | 1308.0 | 0.972 | 60.0 | 1.01 |
| 4 | 6.372 | normal | 1348.0 | 1.003 | 56.0 | 1.02 |
| 5 | 7.684 | normal | 1312.0 | 0.978 | 48.0 | 0.99 |
| 6 | 9.032 | normal | 1348.0 | 1.017 | 52.0 | 1.01 |
| 7 | 10.456 | normal | 1424.0 | 1.066 | 52.0 | 1.01 |
| 8 | 11.764 | normal | 1308.0 | 0.976 | 52.0 | 0.98 |
| 9 | 13.104 | normal | 1340.0 | 1.000 | 52.0 | 1.00 |
| 10 | 14.408 | normal | 1304.0 | 0.970 | 48.0 | 1.00 |
| 11 | 15.780 | normal | 1372.0 | 1.035 | 48.0 | 0.99 |
| 12 | 17.112 | normal | 1332.0 | 0.982 | 52.0 | 1.01 |
| 13 | 18.424 | normal | 1312.0 | 0.979 | 52.0 | 0.99 |
| 14 | 19.800 | normal | 1376.0 | 1.030 | 48.0 | 0.99 |
| 15 | 21.172 | normal | 1372.0 | 1.007 | 48.0 | 1.00 |
| 16 | 22.448 | normal | 1276.0 | 0.937 | 52.0 | 1.01 |
| 17 | 23.868 | normal | 1420.0 | 1.043 | 52.0 | 1.01 |
| 18 | 25.208 | normal | 1340.0 | 0.980 | 52.0 | 1.00 |
| 19 | 26.568 | normal | 1360.0 | 1.018 | 52.0 | 0.99 |
| 20 | 27.932 | normal | 1364.0 | 1.021 | 52.0 | 0.98 |
| 21 | 29.320 | normal | 1388.0 | 1.028 | 52.0 | 1.02 |
| 22 | 30.644 | normal | 1324.0 | 0.975 | 52.0 | 0.99 |
| 23 | 31.964 | normal | 1320.0 | 0.969 | 48.0 | 0.98 |
| 24 | 33.296 | normal | 1332.0 | 0.991 | 52.0 | 1.00 |
| 25 | 34.696 | normal | 1400.0 | 1.042 | 52.0 | 1.00 |
| 26 | 36.028 | normal | 1332.0 | 0.979 | 52.0 | 1.02 |
| 27 | 37.384 | normal | 1356.0 | 1.018 | 48.0 | 0.98 |
| 28 | 38.800 | normal | 1416.0 | 1.049 | 52.0 | 1.00 |
| 29 | 40.064 | normal | 1264.0 | 0.936 | 52.0 | 1.00 |
| 30 | 41.452 | normal | 1388.0 | 1.037 | 48.0 | 0.99 |
| 31 | 42.844 | normal | 1392.0 | 1.034 | 52.0 | 1.01 |
| 32 | 44.140 | normal | 1296.0 | 0.959 | 52.0 | 1.00 |
| 33 | 45.484 | normal | 1344.0 | 0.994 | 48.0 | 1.00 |
| 34 | 46.804 | normal | 1320.0 | 0.978 | 48.0 | 1.01 |
| 35 | 48.152 | normal | 1348.0 | 1.006 | 52.0 | 1.02 |
| 36 | 49.480 | normal | 1328.0 | 0.994 | 52.0 | 1.02 |
| 37 | 50.836 | normal | 1356.0 | 1.018 | 48.0 | 1.00 |
| 38 | 52.216 | normal | 1380.0 | 1.033 | 52.0 | 0.99 |
| 39 | 53.496 | normal | 1280.0 | 0.958 | 52.0 | 1.02 |
| 40 | 54.832 | normal | 1336.0 | 1.003 | 48.0 | 1.00 |
| 41 | 56.168 | normal | 1336.0 | 1.000 | 48.0 | 0.99 |
| 42 | 57.492 | normal | 1324.0 | 0.991 | 56.0 | 0.99 |
| 43 | 58.828 | normal | 1336.0 | 1.005 | 52.0 | 1.02 |

## Method and limitations

- Pre-processing: median baseline removal, 50 Hz notch, 0.5–40 Hz Butterworth bandpass, robust normalization.
- QRS detection: 5–15 Hz bandpass, five-point derivative, squaring, 150 ms moving-window integration, adaptive thresholds, refractory period and searchback.
- The detector is an offline teaching adaptation of Pan–Tompkins, not a certified monitor algorithm.
- Features are computed from detected RR intervals without ectopic editing, so PVC-like and AF-like patterns intentionally inflate RR variability rather than representing NN-only HRV.
- Synthetic Gaussian morphology cannot represent the full variability of real ECG leads, patients, electrodes or disease.
- Screening labels describe patterns in the generated signal and require no clinical interpretation.
