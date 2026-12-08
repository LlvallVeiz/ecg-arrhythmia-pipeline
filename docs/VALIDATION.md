# Validation

Validation has two layers:

1. hand-calculated HRV and filter cases whose expected values are derived
   independently of the implementation;
2. end-to-end synthetic scenarios whose R peaks, beat labels and mean rates
   are known from the generator.

The executable suite is `ecg_pipeline.evaluate.run_validation_cases()` and
can be run with:

```bash
PYTHONPATH=src python3 -m ecg_pipeline.cli validate
```

The generated output from the current code is stored in
`examples/output/validation.txt`. The unit-test suite contains additional
hand cases and edge cases:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Hand-calculated HRV case

For RR intervals `[800, 820, 780, 800, 840]` ms:

- mean RR = `4040 / 5 = 808` ms;
- successive differences = `[20, -40, 20, 40]` ms;
- RMSSD = `sqrt((20² + 40² + 20² + 40²) / 4) = sqrt(1000)
  = 31.622777` ms;
- squared deviations from the mean sum to `2080`, so sample SDNN =
  `sqrt(2080 / 4) = sqrt(520) = 22.803509` ms;
- SDSD = `sqrt(1200) = 34.641016` ms;
- SD1 = `sqrt(0.5) * SDSD = 24.494897` ms;
- SD2 = `sqrt(2 * 520 - 0.5 * 1200) = sqrt(440) = 20.976177` ms.

For RR intervals `[800, 900, 780, 850]` ms, the successive differences are
`[100, -120, 70]` ms. All three exceed 50 ms, so NN50 = 3 and pNN50 = 100%.

## Filter case

The notch validation constructs a four-second 250 Hz signal containing 10 Hz
and 50 Hz sinusoids. Welch PSD energy in the 49–51 Hz band is integrated
before and after the 50 Hz notch. The acceptance rule is a reduction greater
than 90%; the observed value is printed by the validation command rather
than copied into this document by hand.

## End-to-end acceptance rules

| Case | Acceptance rule |
| --- | --- |
| Clean QRS detection | sensitivity ≥ 0.98, PPV ≥ 0.98, timing MAE < 20 ms |
| Clean heart rate | absolute measured-vs-truth error < 2 bpm |
| Tachycardia scenario | primary label `tachycardia_rate_flag` |
| Bradycardia scenario | primary label `bradycardia_rate_flag` |
| AF-like scenario | primary label `suspected_af_pattern` |
| PVC scenario | detected PVC-like count equals generated `V` count |

Detector matching is one-to-one with a ±100 ms tolerance. Timing MAE is
computed only over matched pairs.

## Interpretation limits

Passing these cases verifies the code against its own synthetic model and
hand arithmetic. It does not validate the pipeline on patient ECGs, other
leads, other sampling rates, motion artefacts, electrode failure, or
clinical arrhythmia classification. Frequency-domain HRV from the 60-second
examples is a short-recording methodological estimate, not a standardized
five-minute HRV measurement.
