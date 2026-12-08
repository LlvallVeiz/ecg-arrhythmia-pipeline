# ECG analysis report: af_like

> **Scope:** Educational/research tool for synthetic ECG signals only. This report is not a medical diagnosis and must not be used for patient care.

## Summary

- Sampling rate: 250.0 Hz
- Recording duration: 60.00 s
- Source rhythm (synthetic scenario): af_like
- Primary screening label: `suspected_af_pattern`
- PVC-like beats: 0 (0.00%)

![ECG and RR tachogram](ecg.png)

## HR and HRV features

| Feature | Value | Unit |
| --- | ---: | --- |
| Detected beats | 78 | count |
| RR intervals | 77 | count |
| Mean HR | 80.15 | bpm |
| Mean RR | 748.57 | ms |
| Median RR | 720.00 | ms |
| SDNN | 168.14 | ms |
| RMSSD | 233.27 | ms |
| SDSD | 234.82 | ms |
| pNN50 | 81.58 | % |
| CV of RR | 0.2246 | ratio |
| pRR3.25% | 92.11 | % |
| LF power | 2669.23 | ms² |
| HF power | 7116.20 | ms² |
| LF/HF | 0.375 | ratio |
| Poincaré SD1 | 166.04 | ms |
| Poincaré SD2 | 170.21 | ms |
| Sample entropy | 3.258 | nats |
| Shannon entropy | 3.473 | bits |

> Frequency-domain HRV is flagged as a short-recording estimate. The Task Force short-term standard uses approximately five-minute stationary recordings, so LF/HF values here are methodological outputs, not standardized clinical HRV measurements.

## Screening findings

- **Suspected AF-like irregular RR pattern** (`suspected_af_pattern`): pRR3.25% 92.11%, CV 0.225, RMSSD 233.27 ms, sample entropy 3.258. Rule: pRR3.25% >= 75.32% on an approximately 60-second segment.

## Detector evaluation against synthetic ground truth

| Metric | Value |
| --- | ---: |
| True positives | 78 |
| False positives | 0 |
| False negatives | 0 |
| Sensitivity | 1.0000 |
| Positive predictive value | 1.0000 |
| F1 score | 1.0000 |
| R-peak timing MAE | 0.205 ms |
| R-peak timing RMSE | 0.906 ms |
| Ground-truth HR | 80.153 bpm |
| Measured HR | 80.153 bpm |

## Beat classifications

| Beat | Time (s) | Label | Previous RR (ms) | Prematurity | QRS width (ms) | Energy ratio |
| ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 0 | 1.000 | normal | n/a | n/a | 44.0 | 0.91 |
| 1 | 1.720 | normal | 720.0 | 0.874 | 36.0 | 0.91 |
| 2 | 2.684 | normal | 964.0 | 1.331 | 36.0 | 1.01 |
| 3 | 3.816 | normal | 1132.0 | 1.401 | 44.0 | 1.00 |
| 4 | 4.540 | premature_narrow_beat | 724.0 | 0.784 | 36.0 | 0.98 |
| 5 | 5.236 | premature_narrow_beat | 696.0 | 0.817 | 44.0 | 0.94 |
| 6 | 6.160 | normal | 924.0 | 1.024 | 40.0 | 1.08 |
| 7 | 6.900 | premature_narrow_beat | 740.0 | 0.845 | 36.0 | 0.99 |
| 8 | 7.776 | normal | 876.0 | 1.117 | 48.0 | 1.06 |
| 9 | 8.816 | normal | 1040.0 | 1.287 | 44.0 | 0.99 |
| 10 | 9.644 | normal | 828.0 | 1.025 | 48.0 | 0.98 |
| 11 | 10.572 | normal | 928.0 | 1.184 | 44.0 | 1.04 |
| 12 | 11.012 | premature_narrow_beat | 440.0 | 0.573 | 116.0 | 0.90 |
| 13 | 11.932 | normal | 920.0 | 1.411 | 44.0 | 1.04 |
| 14 | 12.640 | normal | 708.0 | 1.110 | 44.0 | 0.99 |
| 15 | 13.236 | normal | 596.0 | 0.990 | 48.0 | 0.97 |
| 16 | 13.944 | normal | 708.0 | 1.216 | 48.0 | 1.00 |
| 17 | 14.508 | normal | 564.0 | 0.904 | 44.0 | 1.01 |
| 18 | 15.076 | normal | 568.0 | 0.910 | 44.0 | 1.04 |
| 19 | 15.540 | premature_narrow_beat | 464.0 | 0.768 | 52.0 | 0.90 |
| 20 | 16.176 | normal | 636.0 | 1.078 | 44.0 | 1.07 |
| 21 | 16.720 | normal | 544.0 | 0.904 | 48.0 | 1.09 |
| 22 | 17.332 | normal | 612.0 | 1.017 | 36.0 | 0.94 |
| 23 | 18.208 | normal | 876.0 | 1.404 | 48.0 | 0.99 |
| 24 | 18.948 | normal | 740.0 | 1.008 | 36.0 | 0.97 |
| 25 | 19.500 | premature_narrow_beat | 552.0 | 0.752 | 48.0 | 1.02 |
| 26 | 20.308 | normal | 808.0 | 1.116 | 36.0 | 0.92 |
| 27 | 21.220 | normal | 912.0 | 1.239 | 40.0 | 1.02 |
| 28 | 21.956 | normal | 736.0 | 0.951 | 44.0 | 1.02 |
| 29 | 22.688 | normal | 732.0 | 0.948 | 36.0 | 1.02 |
| 30 | 23.404 | normal | 716.0 | 0.927 | 40.0 | 1.09 |
| 31 | 23.988 | premature_narrow_beat | 584.0 | 0.804 | 48.0 | 0.97 |
| 32 | 24.908 | normal | 920.0 | 1.281 | 40.0 | 1.03 |
| 33 | 25.716 | normal | 808.0 | 1.125 | 48.0 | 0.98 |
| 34 | 26.432 | normal | 716.0 | 1.008 | 48.0 | 1.01 |
| 35 | 27.152 | normal | 720.0 | 0.981 | 48.0 | 0.93 |
| 36 | 27.856 | normal | 704.0 | 0.957 | 36.0 | 0.92 |
| 37 | 28.868 | normal | 1012.0 | 1.375 | 36.0 | 0.98 |
| 38 | 29.552 | normal | 684.0 | 0.929 | 44.0 | 1.02 |
| 39 | 30.048 | premature_narrow_beat | 496.0 | 0.697 | 48.0 | 1.00 |
| 40 | 30.800 | normal | 752.0 | 1.084 | 40.0 | 1.00 |
| 41 | 31.684 | normal | 884.0 | 1.312 | 44.0 | 0.92 |
| 42 | 32.528 | normal | 844.0 | 1.182 | 44.0 | 0.97 |
| 43 | 33.192 | normal | 664.0 | 0.888 | 44.0 | 1.00 |
| 44 | 33.700 | premature_narrow_beat | 508.0 | 0.704 | 48.0 | 1.07 |
| 45 | 34.848 | normal | 1148.0 | 1.683 | 44.0 | 0.90 |
| 46 | 35.432 | normal | 584.0 | 0.882 | 40.0 | 0.99 |
| 47 | 36.176 | normal | 744.0 | 1.224 | 44.0 | 1.08 |
| 48 | 36.876 | normal | 700.0 | 1.136 | 44.0 | 1.04 |
| 49 | 37.500 | normal | 624.0 | 0.931 | 44.0 | 0.96 |
| 50 | 38.160 | normal | 660.0 | 0.985 | 44.0 | 0.94 |
| 51 | 38.720 | premature_narrow_beat | 560.0 | 0.824 | 44.0 | 0.92 |
| 52 | 39.312 | normal | 592.0 | 0.871 | 48.0 | 1.09 |
| 53 | 39.952 | normal | 640.0 | 0.997 | 36.0 | 0.94 |
| 54 | 40.652 | normal | 700.0 | 1.080 | 40.0 | 0.96 |
| 55 | 41.880 | normal | 1228.0 | 1.895 | 44.0 | 0.94 |
| 56 | 42.456 | premature_narrow_beat | 576.0 | 0.850 | 44.0 | 1.05 |
| 57 | 43.376 | normal | 920.0 | 1.420 | 36.0 | 1.02 |
| 58 | 44.104 | normal | 728.0 | 1.037 | 44.0 | 1.07 |
| 59 | 44.760 | normal | 656.0 | 0.882 | 36.0 | 1.06 |
| 60 | 45.284 | premature_narrow_beat | 524.0 | 0.757 | 44.0 | 0.98 |
| 61 | 45.988 | normal | 704.0 | 0.946 | 40.0 | 1.07 |
| 62 | 46.552 | premature_narrow_beat | 564.0 | 0.810 | 44.0 | 1.05 |
| 63 | 47.312 | normal | 760.0 | 1.131 | 40.0 | 0.91 |
| 64 | 48.080 | normal | 768.0 | 1.079 | 36.0 | 1.08 |
| 65 | 48.628 | premature_narrow_beat | 548.0 | 0.770 | 48.0 | 1.08 |
| 66 | 49.548 | normal | 920.0 | 1.243 | 44.0 | 1.02 |
| 67 | 50.236 | normal | 688.0 | 0.898 | 44.0 | 1.06 |
| 68 | 50.956 | normal | 720.0 | 0.947 | 44.0 | 1.01 |
| 69 | 51.720 | normal | 764.0 | 0.927 | 36.0 | 0.92 |
| 70 | 52.384 | premature_narrow_beat | 664.0 | 0.800 | 48.0 | 0.93 |
| 71 | 53.292 | normal | 908.0 | 1.198 | 44.0 | 0.99 |
| 72 | 54.328 | normal | 1036.0 | 1.282 | 44.0 | 0.89 |
| 73 | 55.080 | normal | 752.0 | 0.883 | 44.0 | 1.02 |
| 74 | 55.976 | normal | 896.0 | 1.117 | 40.0 | 1.02 |
| 75 | 57.088 | normal | 1112.0 | 1.241 | 48.0 | 1.02 |
| 76 | 57.940 | normal | 852.0 | 0.882 | 48.0 | 1.11 |
| 77 | 58.640 | premature_narrow_beat | 700.0 | 0.801 | 44.0 | 1.08 |

## Method and limitations

- Pre-processing: median baseline removal, 50 Hz notch, 0.5–40 Hz Butterworth bandpass, robust normalization.
- QRS detection: 5–15 Hz bandpass, five-point derivative, squaring, 150 ms moving-window integration, adaptive thresholds, refractory period and searchback.
- The detector is an offline teaching adaptation of Pan–Tompkins, not a certified monitor algorithm.
- Features are computed from detected RR intervals without ectopic editing, so PVC-like and AF-like patterns intentionally inflate RR variability rather than representing NN-only HRV.
- Synthetic Gaussian morphology cannot represent the full variability of real ECG leads, patients, electrodes or disease.
- Screening labels describe patterns in the generated signal and require no clinical interpretation.
