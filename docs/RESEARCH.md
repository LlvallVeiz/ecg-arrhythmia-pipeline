# Research notes

## Scope

`ecg-arrhythmia-pipeline` is an educational and research tool for **synthetic**
ECG signals. It generates model-based waveforms with known R-peak ground
truth, detects QRS complexes, computes RR/HRV features, and applies
transparent screening rules to the generated patterns. It is not a medical
device, does not diagnose arrhythmia, and must not be used to interpret a
person's ECG or guide care.

## Synthetic ECG model

The generator superposes Gaussian P, Q, R, S and T components for each beat.
Gaussian-wave dynamical models are an established way to construct synthetic
ECG waveforms with controllable characteristic waves; Sayadi, Shamsollahi &
Clifford describe separate state variables for P, QRS and T waves in a
Gaussian wave-based model [1]. This project uses a simpler direct Gaussian
superposition because the teaching goal is inspectability: amplitudes,
centers and widths are visible in `generator.py`, random RR variation is
seeded, and exact R-peak samples are retained for evaluation.

The morphology values in the generator are illustrative parameters, not
measurements from a patient or a fitted population model. The AF-like
scenario removes the discrete P component and draws irregular RR intervals.
The PVC-like scenario uses a premature, broad ventricular-like complex and a
compensatory pause. Those pattern choices follow the qualitative ECG
features summarized in the sources below, but the generated amplitudes and
widths remain synthetic teaching parameters.

## QRS detection

QRS detection follows the recognizable Pan–Tompkins processing chain:
bandpass filtering, derivative filtering, squaring, moving-window
integration, adaptive thresholds, refractory handling and searchback. Pan &
Tompkins reported a real-time algorithm based on digital analyses of slope,
amplitude and width, with automatically adjusting thresholds [2].

This implementation is an **offline teaching adaptation**, not an exact
reproduction of the 1985 causal integer-filter implementation:

- SciPy zero-phase Butterworth filtering is used for the 5–15 Hz detector
  band so stored-signal R timing is not shifted by filter delay.
- The five-point derivative, squaring and 150 ms moving-window integration
  preserve the Pan–Tompkins stage structure.
- Signal and noise peak estimates are updated with the classic
  `0.125 * new + 0.875 * old` style of adaptation.
- Integrated peaks are refined to the largest nearby filtered deflection.

Performance numbers in this repository are measured only against the
project's synthetic ground truth. They are not comparable with clinical
database performance and are not evidence of diagnostic accuracy.

## HRV definitions

Time- and frequency-domain HRV nomenclature follows the Task Force standards
for measurement, physiological interpretation and clinical use [3]. The
implementation reports:

- mean and median RR interval;
- mean heart rate from mean RR;
- SDNN, RMSSD, SDSD and pNN50;
- LF power over 0.04–0.15 Hz and HF power over 0.15–0.40 Hz;
- LF/HF ratio and normalized LF/HF units.

SDNN and SDSD use the sample standard deviation (`ddof=1`) in this code.
That convention is stated explicitly because HRV implementations can differ
in small statistical details. Features are computed from detected RR
intervals without ectopic editing; PVC-like and AF-like scenarios therefore
show RR variability for screening, not NN-only HRV after clinical beat
editing.

The Task Force frequency-domain table is framed around short-term recordings
of about five minutes, and its text states that approximately five-minute
stationary recordings are preferred for standardized short-term HRV studies
[3]. The example recordings here are 60 seconds. The code therefore flags
frequency-domain output as a short-recording estimate. LF/HF values in the
examples demonstrate the computation; they are not standardized clinical HRV
measurements.

Poincaré SD1 and SD2 are computed from SDSD and SDNN using the standard
relations `SD1 = sqrt(0.5) * SDSD` and
`SD2 = sqrt(2 * SDNN^2 - 0.5 * SDSD^2)` [4]. Sample entropy follows Richman
& Moorman's sample-entropy formulation, which excludes self-matches [5].

## Rate screening thresholds

The rate rules use the conventional adult resting-rate boundaries summarized
in Harrison's Principles of Internal Medicine: normal sinus rhythm is
60–100 beats/min, sinus tachycardia is above 100 beats/min, and sinus
bradycardia is below 60 beats/min [6]. The code applies those boundaries to
the **mean rate of a synthetic recording** and labels the result a rate flag,
not a diagnosis. Context matters clinically—for example, bradycardia can be
physiological during sleep or in fit individuals [6]—which is one reason the
project does not present the flag as a clinical conclusion.

## AF-like irregularity screening

The 2023 ACC/AHA/ACCP/HRS atrial fibrillation guideline is the clinical
reference point for AF diagnosis and management, and ECG documentation is
required for diagnosis [7]. This project does not attempt that clinical
task. It only screens generated RR sequences for an AF-like irregularity
pattern.

The operational irregularity statistic is pRR3.25%: the percentage of
successive RR intervals whose relative change is at least 3.25%. Buś,
Jędrzejewski & Guzik evaluated pRRx% statistics on one-minute ECG segments
and reported that pRR3.25% had an optimal AF-versus-sinus-rhythm threshold
of 75.32% in their dataset [8]. This pipeline uses that published operating
point only on approximately 60-second synthetic segments. On shorter
segments it reports an irregular-RR pattern instead of applying the AF-like
label. CV, RMSSD and sample entropy are reported as supporting descriptive
evidence; they do not override the pRR3.25% rule.

That threshold was derived from real ECG databases, while this project
evaluates it on generated RR patterns. The transfer is therefore a teaching
exercise in rule application, not validation for screening people.

## PVC-like beat screening

The PVC-like rule combines premature timing with wide/high-energy QRS
morphology. Educational ECG references describe premature ventricular
complexes as early beats with wide QRS complexes of at least 0.12 s, commonly
without a preceding P wave and often followed by a compensatory pause [9].
The code uses 120 ms as the wide-QRS boundary.

Two parts of the rule are explicit project operationalizations rather than
clinical criteria:

- prematurity is defined as a preceding RR interval no greater than 0.85
  times the local median RR interval;
- QRS width is estimated from a smoothed absolute-deflection envelope,
  capped at ±120 ms around the R peak so neighbouring P/T components at
  short RR intervals cannot inflate the estimate.

Those choices are reproducible for the synthetic morphology in this
repository. They are not a substitute for multi-lead clinical beat
classification.

## Reference dataset context

No external ECG dataset is bundled with or required by this project. The
MIT-BIH Arrhythmia Database is cited as the standard public reference point
for annotated ambulatory ECG evaluation: PhysioNet describes 48
approximately half-hour two-channel recordings from 47 subjects with
expert-reviewed reference annotations [10]. Future work could adapt the
detector to that database, but results on synthetic Gaussian waveforms must
not be presented as MIT-BIH performance.

## References

1. Sayadi O, Shamsollahi MB, Clifford GD. Synthetic ECG Generation and
   Bayesian Filtering Using a Gaussian Wave-Based Dynamical Model.
   https://ora.ox.ac.uk/objects/uuid:8bce029c-ffbf-43e9-838a-7aaa9ce2e66d/files/m959f8b4428f9157561bbbbdbc1add3f9
2. Pan J, Tompkins WJ. A Real-Time QRS Detection Algorithm. *IEEE
   Transactions on Biomedical Engineering*. 1985;32(3):230–236.
   https://pubmed.ncbi.nlm.nih.gov/3997178/
3. Task Force of the European Society of Cardiology and the North American
   Society of Pacing and Electrophysiology. Heart Rate Variability:
   Standards of Measurement, Physiological Interpretation and Clinical Use.
   *Circulation*. 1996;93(5):1043–1065.
   https://pubmed.ncbi.nlm.nih.gov/8598068/
4. van Roon AM, Span MM. Overview of Mathematical Relations Between Poincaré
   Plot Measures and Time and Frequency Domain Measures of Heart Rate
   Variability. *Entropy*. 2025;27:861.
   https://pmc.ncbi.nlm.nih.gov/articles/PMC12385925/
5. Richman JS, Moorman JR. Physiological Time-Series Analysis Using
   Approximate Entropy and Sample Entropy. *American Journal of
   Physiology-Heart and Circulatory Physiology*. 2000;278(6):H2039–H2049.
   https://pubmed.ncbi.nlm.nih.gov/10843903/
6. Physiologic and Nonphysiologic Sinus Tachycardia. In: *Harrison's
   Principles of Internal Medicine*. AccessMedicine.
   https://accessmedicine.mhmedical.com/content.aspx?bookid=3095&sectionid=265437527
7. 2023 ACC/AHA/ACCP/HRS Guideline for the Diagnosis and Management of
   Atrial Fibrillation. American Heart Association.
   https://professional.heart.org/en/guidelines-statements/2023-accahaaccphrs-guideline-for-the-diagnosis-and-management-of-atrialcir0000000000001193
8. Buś S, Jędrzejewski K, Guzik P. A New Approach to Detecting Atrial
   Fibrillation Using Count Statistics of Relative Changes between
   Consecutive RR Intervals. *Journal of Clinical Medicine*. 2023;12(2):687.
   https://www.mdpi.com/2077-0383/12/2/687/htm
9. Ventricular Arrhythmias. In: *EKG Essentials: A Student Handbook*.
   University of Arkansas Pressbooks.
   https://uark.pressbooks.pub/ekgmanual/?p=155
10. Moody G, Mark R. MIT-BIH Arrhythmia Database v1.0.0. PhysioNet.
    https://www.physionet.org/content/mitdb/1.0.0/
