# ECG analysis report: normal_noisy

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
| Detected beats | 67 | count |
| RR intervals | 66 | count |
| Mean HR | 67.99 | bpm |
| Mean RR | 882.48 | ms |
| Median RR | 884.00 | ms |
| SDNN | 29.07 | ms |
| RMSSD | 40.02 | ms |
| SDSD | 40.33 | ms |
| pNN50 | 16.92 | % |
| CV of RR | 0.0329 | ratio |
| pRR3.25% | 47.69 | % |
| LF power | 156.70 | ms² |
| HF power | 369.57 | ms² |
| LF/HF | 0.424 | ratio |
| Poincaré SD1 | 28.52 | ms |
| Poincaré SD2 | 29.62 | ms |
| Sample entropy | 2.015 | nats |
| Shannon entropy | 3.562 | bits |

> Frequency-domain HRV is flagged as a short-recording estimate. The Task Force short-term standard uses approximately five-minute stationary recordings, so LF/HF values here are methodological outputs, not standardized clinical HRV measurements.

## Screening findings

- **No screening flag** (`no_screening_flag`): mean HR 67.99 bpm; pRR3.25% 47.69%. Rule: rate and irregularity rules above were not triggered.

## Detector evaluation against synthetic ground truth

| Metric | Value |
| --- | ---: |
| True positives | 67 |
| False positives | 0 |
| False negatives | 0 |
| Sensitivity | 1.0000 |
| Positive predictive value | 1.0000 |
| F1 score | 1.0000 |
| R-peak timing MAE | 0.358 ms |
| R-peak timing RMSE | 1.197 ms |
| Ground-truth HR | 67.990 bpm |
| Measured HR | 67.990 bpm |

## Beat classifications

| Beat | Time (s) | Label | Previous RR (ms) | Prematurity | QRS width (ms) | Energy ratio |
| ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 0 | 1.000 | normal | n/a | n/a | 48.0 | 1.00 |
| 1 | 1.908 | normal | 908.0 | 1.025 | 64.0 | 0.99 |
| 2 | 2.844 | normal | 936.0 | 1.064 | 52.0 | 1.02 |
| 3 | 3.736 | normal | 892.0 | 0.987 | 48.0 | 0.98 |
| 4 | 4.596 | normal | 860.0 | 0.956 | 52.0 | 0.99 |
| 5 | 5.476 | normal | 880.0 | 0.978 | 48.0 | 1.00 |
| 6 | 6.376 | normal | 900.0 | 0.996 | 52.0 | 1.00 |
| 7 | 7.248 | normal | 872.0 | 0.984 | 48.0 | 1.02 |
| 8 | 8.164 | normal | 916.0 | 1.036 | 52.0 | 1.01 |
| 9 | 9.008 | normal | 844.0 | 0.955 | 52.0 | 0.98 |
| 10 | 9.936 | normal | 928.0 | 1.069 | 60.0 | 1.01 |
| 11 | 10.856 | normal | 920.0 | 1.045 | 52.0 | 0.98 |
| 12 | 11.708 | normal | 852.0 | 0.951 | 48.0 | 0.95 |
| 13 | 12.596 | normal | 888.0 | 1.018 | 52.0 | 0.99 |
| 14 | 13.456 | normal | 860.0 | 0.966 | 52.0 | 0.99 |
| 15 | 14.320 | normal | 864.0 | 0.977 | 52.0 | 0.99 |
| 16 | 15.232 | normal | 912.0 | 1.043 | 52.0 | 1.01 |
| 17 | 16.112 | normal | 880.0 | 0.993 | 44.0 | 0.98 |
| 18 | 16.964 | normal | 852.0 | 0.966 | 56.0 | 1.01 |
| 19 | 17.856 | normal | 892.0 | 1.011 | 52.0 | 0.97 |
| 20 | 18.780 | normal | 924.0 | 1.041 | 52.0 | 1.00 |
| 21 | 19.664 | normal | 884.0 | 0.991 | 48.0 | 1.02 |
| 22 | 20.548 | normal | 884.0 | 0.991 | 48.0 | 1.03 |
| 23 | 21.384 | normal | 836.0 | 0.941 | 52.0 | 1.00 |
| 24 | 22.300 | normal | 916.0 | 1.036 | 60.0 | 0.98 |
| 25 | 23.252 | normal | 952.0 | 1.082 | 48.0 | 0.97 |
| 26 | 24.144 | normal | 892.0 | 1.009 | 48.0 | 1.03 |
| 27 | 25.020 | normal | 876.0 | 0.980 | 48.0 | 1.01 |
| 28 | 25.860 | normal | 840.0 | 0.927 | 68.0 | 1.00 |
| 29 | 26.744 | normal | 884.0 | 0.989 | 48.0 | 0.99 |
| 30 | 27.568 | normal | 824.0 | 0.930 | 48.0 | 1.03 |
| 31 | 28.464 | normal | 896.0 | 1.018 | 52.0 | 1.00 |
| 32 | 29.404 | normal | 940.0 | 1.066 | 48.0 | 1.02 |
| 33 | 30.328 | normal | 924.0 | 1.043 | 52.0 | 0.95 |
| 34 | 31.208 | normal | 880.0 | 0.991 | 52.0 | 1.02 |
| 35 | 32.096 | normal | 888.0 | 1.000 | 48.0 | 1.01 |
| 36 | 32.976 | normal | 880.0 | 0.995 | 48.0 | 1.01 |
| 37 | 33.872 | normal | 896.0 | 1.016 | 52.0 | 1.02 |
| 38 | 34.752 | normal | 880.0 | 0.998 | 52.0 | 1.05 |
| 39 | 35.628 | normal | 876.0 | 0.989 | 56.0 | 1.04 |
| 40 | 36.456 | normal | 828.0 | 0.939 | 52.0 | 1.06 |
| 41 | 37.352 | normal | 896.0 | 1.021 | 52.0 | 0.98 |
| 42 | 38.236 | normal | 884.0 | 0.995 | 60.0 | 1.07 |
| 43 | 39.096 | normal | 860.0 | 0.975 | 52.0 | 1.01 |
| 44 | 40.000 | normal | 904.0 | 1.039 | 52.0 | 0.97 |
| 45 | 40.912 | normal | 912.0 | 1.034 | 52.0 | 0.96 |
| 46 | 41.728 | normal | 816.0 | 0.929 | 52.0 | 1.03 |
| 47 | 42.628 | normal | 900.0 | 1.037 | 52.0 | 1.00 |
| 48 | 43.508 | normal | 880.0 | 1.002 | 52.0 | 1.03 |
| 49 | 44.364 | normal | 856.0 | 0.984 | 52.0 | 0.99 |
| 50 | 45.240 | normal | 876.0 | 1.021 | 52.0 | 0.98 |
| 51 | 46.096 | normal | 856.0 | 0.986 | 52.0 | 1.02 |
| 52 | 46.976 | normal | 880.0 | 1.028 | 52.0 | 0.99 |
| 53 | 47.836 | normal | 860.0 | 1.005 | 52.0 | 0.97 |
| 54 | 48.688 | normal | 852.0 | 0.982 | 52.0 | 1.00 |
| 55 | 49.532 | normal | 844.0 | 0.984 | 52.0 | 0.97 |
| 56 | 50.408 | normal | 876.0 | 1.007 | 64.0 | 1.02 |
| 57 | 51.264 | normal | 856.0 | 0.968 | 52.0 | 1.02 |
| 58 | 52.100 | normal | 836.0 | 0.946 | 48.0 | 0.97 |
| 59 | 53.004 | normal | 904.0 | 1.023 | 48.0 | 1.02 |
| 60 | 53.896 | normal | 892.0 | 1.009 | 52.0 | 1.01 |
| 61 | 54.792 | normal | 896.0 | 1.004 | 60.0 | 1.03 |
| 62 | 55.708 | normal | 916.0 | 1.027 | 48.0 | 0.99 |
| 63 | 56.604 | normal | 896.0 | 1.002 | 48.0 | 0.99 |
| 64 | 57.496 | normal | 892.0 | 0.996 | 48.0 | 1.01 |
| 65 | 58.352 | normal | 856.0 | 0.955 | 60.0 | 0.98 |
| 66 | 59.244 | normal | 892.0 | 0.998 | 52.0 | 0.98 |

## Method and limitations

- Pre-processing: median baseline removal, 50 Hz notch, 0.5–40 Hz Butterworth bandpass, robust normalization.
- QRS detection: 5–15 Hz bandpass, five-point derivative, squaring, 150 ms moving-window integration, adaptive thresholds, refractory period and searchback.
- The detector is an offline teaching adaptation of Pan–Tompkins, not a certified monitor algorithm.
- Features are computed from detected RR intervals without ectopic editing, so PVC-like and AF-like patterns intentionally inflate RR variability rather than representing NN-only HRV.
- Synthetic Gaussian morphology cannot represent the full variability of real ECG leads, patients, electrodes or disease.
- Screening labels describe patterns in the generated signal and require no clinical interpretation.
