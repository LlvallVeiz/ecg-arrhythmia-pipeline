# ECG analysis report: pvc

> **Scope:** Educational/research tool for synthetic ECG signals only. This report is not a medical diagnosis and must not be used for patient care.

## Summary

- Sampling rate: 250.0 Hz
- Recording duration: 60.00 s
- Source rhythm (synthetic scenario): pvc
- Primary screening label: `pvc_like_beats`
- PVC-like beats: 8 (11.94%)

![ECG and RR tachogram](ecg.png)

## HR and HRV features

| Feature | Value | Unit |
| --- | ---: | --- |
| Detected beats | 67 | count |
| RR intervals | 66 | count |
| Mean HR | 68.04 | bpm |
| Mean RR | 881.82 | ms |
| Median RR | 880.00 | ms |
| SDNN | 167.99 | ms |
| RMSSD | 287.25 | ms |
| SDSD | 289.49 | ms |
| pNN50 | 46.15 | % |
| CV of RR | 0.1905 | ratio |
| pRR3.25% | 53.85 | % |
| LF power | 1000.57 | ms² |
| HF power | 5806.62 | ms² |
| LF/HF | 0.172 | ratio |
| Poincaré SD1 | 204.70 | ms |
| Poincaré SD2 | 120.57 | ms |
| Sample entropy | 0.704 | nats |
| Shannon entropy | 1.974 | bits |

> Frequency-domain HRV is flagged as a short-recording estimate. The Task Force short-term standard uses approximately five-minute stationary recordings, so LF/HF values here are methodological outputs, not standardized clinical HRV measurements.

## Screening findings

- **PVC-like beats detected** (`pvc_like_beats`): 8 of 67 beats (11.94%). Rule: premature timing plus wide/high-energy QRS morphology.

## Detector evaluation against synthetic ground truth

| Metric | Value |
| --- | ---: |
| True positives | 67 |
| False positives | 0 |
| False negatives | 0 |
| Sensitivity | 1.0000 |
| Positive predictive value | 1.0000 |
| F1 score | 1.0000 |
| R-peak timing MAE | 0.299 ms |
| R-peak timing RMSE | 1.093 ms |
| Ground-truth HR | 68.041 bpm |
| Measured HR | 68.041 bpm |

## Beat classifications

| Beat | Time (s) | Label | Previous RR (ms) | Prematurity | QRS width (ms) | Energy ratio |
| ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 0 | 1.000 | normal | n/a | n/a | 52.0 | 0.99 |
| 1 | 1.916 | normal | 916.0 | 1.039 | 52.0 | 1.00 |
| 2 | 2.804 | normal | 888.0 | 1.009 | 48.0 | 0.98 |
| 3 | 3.688 | normal | 884.0 | 0.980 | 48.0 | 1.01 |
| 4 | 4.568 | normal | 880.0 | 0.991 | 52.0 | 1.00 |
| 5 | 5.484 | normal | 916.0 | 1.034 | 48.0 | 0.99 |
| 6 | 6.324 | normal | 840.0 | 0.948 | 48.0 | 1.00 |
| 7 | 6.872 | pvc_like | 548.0 | 0.626 | 144.0 | 1.56 |
| 8 | 8.092 | normal | 1220.0 | 1.415 | 48.0 | 1.01 |
| 9 | 9.012 | normal | 920.0 | 1.067 | 52.0 | 0.98 |
| 10 | 9.884 | normal | 872.0 | 1.019 | 52.0 | 0.99 |
| 11 | 10.752 | normal | 868.0 | 0.998 | 52.0 | 0.99 |
| 12 | 11.608 | normal | 856.0 | 0.960 | 48.0 | 1.00 |
| 13 | 12.464 | normal | 856.0 | 0.973 | 48.0 | 0.99 |
| 14 | 13.332 | normal | 868.0 | 0.986 | 48.0 | 0.99 |
| 15 | 13.880 | pvc_like | 548.0 | 0.627 | 136.0 | 1.52 |
| 16 | 15.096 | normal | 1216.0 | 1.391 | 52.0 | 0.99 |
| 17 | 16.008 | normal | 912.0 | 1.036 | 52.0 | 0.99 |
| 18 | 16.896 | normal | 888.0 | 1.009 | 52.0 | 1.00 |
| 19 | 17.788 | normal | 892.0 | 1.000 | 52.0 | 0.99 |
| 20 | 18.668 | normal | 880.0 | 0.989 | 48.0 | 1.00 |
| 21 | 19.564 | normal | 896.0 | 1.014 | 56.0 | 0.99 |
| 22 | 20.444 | normal | 880.0 | 0.995 | 48.0 | 1.01 |
| 23 | 20.988 | pvc_like | 544.0 | 0.618 | 140.0 | 1.47 |
| 24 | 22.208 | normal | 1220.0 | 1.386 | 48.0 | 1.01 |
| 25 | 23.076 | normal | 868.0 | 0.982 | 48.0 | 1.01 |
| 26 | 23.956 | normal | 880.0 | 1.000 | 48.0 | 1.00 |
| 27 | 24.812 | normal | 856.0 | 0.973 | 52.0 | 1.00 |
| 28 | 25.716 | normal | 904.0 | 1.027 | 48.0 | 1.00 |
| 29 | 26.604 | normal | 888.0 | 0.996 | 48.0 | 0.99 |
| 30 | 27.484 | normal | 880.0 | 0.982 | 48.0 | 1.00 |
| 31 | 28.032 | pvc_like | 548.0 | 0.620 | 140.0 | 1.53 |
| 32 | 29.248 | normal | 1216.0 | 1.376 | 52.0 | 1.00 |
| 33 | 30.156 | normal | 908.0 | 1.027 | 52.0 | 0.98 |
| 34 | 31.060 | normal | 904.0 | 1.018 | 48.0 | 0.99 |
| 35 | 31.928 | normal | 868.0 | 0.958 | 48.0 | 1.01 |
| 36 | 32.808 | normal | 880.0 | 0.971 | 48.0 | 1.01 |
| 37 | 33.704 | normal | 896.0 | 1.023 | 52.0 | 0.99 |
| 38 | 34.612 | normal | 908.0 | 1.023 | 52.0 | 0.98 |
| 39 | 35.160 | pvc_like | 548.0 | 0.623 | 144.0 | 1.54 |
| 40 | 36.376 | normal | 1216.0 | 1.369 | 52.0 | 0.99 |
| 41 | 37.248 | normal | 872.0 | 0.973 | 52.0 | 1.00 |
| 42 | 38.104 | normal | 856.0 | 0.977 | 48.0 | 1.00 |
| 43 | 39.044 | normal | 940.0 | 1.088 | 52.0 | 1.00 |
| 44 | 39.924 | normal | 880.0 | 1.005 | 52.0 | 0.99 |
| 45 | 40.820 | normal | 896.0 | 1.018 | 52.0 | 0.98 |
| 46 | 41.652 | normal | 832.0 | 0.945 | 48.0 | 1.02 |
| 47 | 42.196 | pvc_like | 544.0 | 0.618 | 140.0 | 1.50 |
| 48 | 43.416 | normal | 1220.0 | 1.393 | 48.0 | 1.01 |
| 49 | 44.296 | normal | 880.0 | 1.000 | 52.0 | 0.99 |
| 50 | 45.176 | normal | 880.0 | 1.005 | 52.0 | 0.99 |
| 51 | 46.032 | normal | 856.0 | 0.968 | 52.0 | 1.00 |
| 52 | 46.904 | normal | 872.0 | 0.984 | 48.0 | 1.01 |
| 53 | 47.792 | normal | 888.0 | 1.014 | 48.0 | 1.00 |
| 54 | 48.684 | normal | 892.0 | 1.018 | 48.0 | 1.02 |
| 55 | 49.228 | pvc_like | 544.0 | 0.618 | 140.0 | 1.46 |
| 56 | 50.448 | normal | 1220.0 | 1.386 | 52.0 | 1.00 |
| 57 | 51.364 | normal | 916.0 | 1.029 | 52.0 | 1.01 |
| 58 | 52.216 | normal | 852.0 | 0.955 | 52.0 | 1.00 |
| 59 | 53.056 | normal | 840.0 | 0.955 | 52.0 | 1.00 |
| 60 | 53.948 | normal | 892.0 | 1.035 | 52.0 | 1.02 |
| 61 | 54.844 | normal | 896.0 | 1.037 | 52.0 | 0.99 |
| 62 | 55.708 | normal | 864.0 | 0.995 | 44.0 | 1.01 |
| 63 | 56.252 | pvc_like | 544.0 | 0.628 | 140.0 | 1.50 |
| 64 | 57.472 | normal | 1220.0 | 1.406 | 52.0 | 0.99 |
| 65 | 58.332 | normal | 860.0 | 0.977 | 52.0 | 1.00 |
| 66 | 59.200 | normal | 868.0 | 1.007 | 48.0 | 0.97 |

## Method and limitations

- Pre-processing: median baseline removal, 50 Hz notch, 0.5–40 Hz Butterworth bandpass, robust normalization.
- QRS detection: 5–15 Hz bandpass, five-point derivative, squaring, 150 ms moving-window integration, adaptive thresholds, refractory period and searchback.
- The detector is an offline teaching adaptation of Pan–Tompkins, not a certified monitor algorithm.
- Features are computed from detected RR intervals without ectopic editing, so PVC-like and AF-like patterns intentionally inflate RR variability rather than representing NN-only HRV.
- Synthetic Gaussian morphology cannot represent the full variability of real ECG leads, patients, electrodes or disease.
- Screening labels describe patterns in the generated signal and require no clinical interpretation.
