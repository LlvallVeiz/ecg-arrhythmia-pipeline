"""Markdown, HTML, CSV and PNG reporting."""

from __future__ import annotations

import csv
import html
from pathlib import Path

import numpy as np

from .io import ensure_parent
from .pipeline import AnalysisResult

DISCLAIMER = (
    "Educational/research tool for synthetic ECG signals only. "
    "This report is not a medical diagnosis and must not be used for patient care."
)


def _fmt(value: float | None, digits: int = 3) -> str:
    if value is None or not np.isfinite(value):
        return "n/a"
    return f"{value:.{digits}f}"


def write_signal_csv(path: str | Path, analysis: AnalysisResult) -> Path:
    """Write raw/filtered signal data with truth and detection markers."""

    output = ensure_parent(path)
    truth = set(int(p) for p in analysis.truth_peaks) if analysis.truth_peaks is not None else set()
    detected = set(int(p) for p in analysis.detected_peaks)
    labels = {beat.sample: beat.label for beat in analysis.beats}
    time_s = np.arange(len(analysis.signal_mv)) / analysis.fs_hz
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "sample",
                "time_s",
                "ecg_mv",
                "filtered_mv",
                "ground_truth_r",
                "detected_r",
                "beat_label",
            ]
        )
        for sample in range(len(analysis.signal_mv)):
            writer.writerow(
                [
                    sample,
                    f"{time_s[sample]:.6f}",
                    f"{analysis.signal_mv[sample]:.8f}",
                    f"{analysis.preprocessed.bandpassed_mv[sample]:.8f}",
                    1 if sample in truth else 0,
                    1 if sample in detected else 0,
                    labels.get(sample, ""),
                ]
            )
    return output


def plot_ecg_png(path: str | Path, analysis: AnalysisResult, seconds: float = 10.0) -> Path:
    """Create a two-panel ECG and RR tachogram PNG with matplotlib."""

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    output = ensure_parent(path)
    fs = analysis.fs_hz
    samples = min(len(analysis.signal_mv), int(round(seconds * fs)))
    time_s = np.arange(samples) / fs
    fig, axes = plt.subplots(2, 1, figsize=(11, 6), constrained_layout=True)

    axes[0].plot(time_s, analysis.signal_mv[:samples], linewidth=0.8, label="Raw synthetic ECG")
    axes[0].plot(
        time_s,
        analysis.preprocessed.bandpassed_mv[:samples],
        linewidth=0.8,
        label="Preprocessed",
    )
    detected = analysis.detected_peaks[analysis.detected_peaks < samples]
    axes[0].scatter(
        detected / fs,
        analysis.preprocessed.bandpassed_mv[detected],
        s=28,
        marker="x",
        label="Detected R",
    )
    if analysis.truth_peaks is not None:
        truth = analysis.truth_peaks[analysis.truth_peaks < samples]
        axes[0].scatter(
            truth / fs,
            analysis.signal_mv[truth],
            s=42,
            facecolors="none",
            edgecolors="tab:red",
            label="Ground truth R",
        )
    axes[0].set_title(f"{analysis.name}: first {samples / fs:.1f} s (synthetic)")
    axes[0].set_xlabel("Time (s)")
    axes[0].set_ylabel("Amplitude (mV or filtered units)")
    axes[0].grid(alpha=0.25)
    axes[0].legend(loc="upper right", fontsize=8)

    if len(analysis.detected_peaks) >= 2:
        rr_ms = np.diff(analysis.detected_peaks) / fs * 1000.0
        rr_times = analysis.detected_peaks[1:] / fs
        axes[1].plot(rr_times, rr_ms, marker="o", markersize=3, linewidth=1.0)
    axes[1].set_title("Detected RR tachogram")
    axes[1].set_xlabel("Time (s)")
    axes[1].set_ylabel("RR interval (ms)")
    axes[1].grid(alpha=0.25)
    fig.savefig(output, dpi=160)
    plt.close(fig)
    return output


def _feature_rows(analysis: AnalysisResult) -> list[tuple[str, str, str]]:
    f = analysis.features
    return [
        ("Detected beats", str(f.beat_count), "count"),
        ("RR intervals", str(f.rr_count), "count"),
        ("Mean HR", _fmt(f.mean_hr_bpm, 2), "bpm"),
        ("Mean RR", _fmt(f.mean_rr_ms, 2), "ms"),
        ("Median RR", _fmt(f.median_rr_ms, 2), "ms"),
        ("SDNN", _fmt(f.sdnn_ms, 2), "ms"),
        ("RMSSD", _fmt(f.rmssd_ms, 2), "ms"),
        ("SDSD", _fmt(f.sdsd_ms, 2), "ms"),
        ("pNN50", _fmt(f.pnn50_percent, 2), "%"),
        ("CV of RR", _fmt(f.cv_rr, 4), "ratio"),
        ("pRR3.25%", _fmt(f.prr_3_25_percent, 2), "%"),
        ("LF power", _fmt(f.lf_power_ms2, 2), "ms²"),
        ("HF power", _fmt(f.hf_power_ms2, 2), "ms²"),
        ("LF/HF", _fmt(f.lf_hf_ratio, 3), "ratio"),
        ("Poincaré SD1", _fmt(f.sd1_ms, 2), "ms"),
        ("Poincaré SD2", _fmt(f.sd2_ms, 2), "ms"),
        ("Sample entropy", _fmt(f.sample_entropy, 3), "nats"),
        ("Shannon entropy", _fmt(f.shannon_entropy_bits, 3), "bits"),
    ]


def markdown_report(analysis: AnalysisResult, plot_filename: str = "ecg.png") -> str:
    """Build a Markdown report for one analysis."""

    f = analysis.features
    lines = [
        f"# ECG analysis report: {analysis.name}",
        "",
        f"> **Scope:** {DISCLAIMER}",
        "",
        "## Summary",
        "",
        f"- Sampling rate: {analysis.fs_hz:.1f} Hz",
        f"- Recording duration: {len(analysis.signal_mv) / analysis.fs_hz:.2f} s",
        f"- Source rhythm (synthetic scenario): {analysis.source_rhythm or 'external CSV'}",
        f"- Primary screening label: `{analysis.screening.primary_label}`",
        f"- PVC-like beats: {analysis.screening.pvc_count} ({analysis.screening.pvc_burden_percent:.2f}%)",
        "",
        f"![ECG and RR tachogram]({plot_filename})",
        "",
        "## HR and HRV features",
        "",
        "| Feature | Value | Unit |",
        "| --- | ---: | --- |",
    ]
    lines.extend(f"| {name} | {value} | {unit} |" for name, value, unit in _feature_rows(analysis))
    if f.frequency_domain_short_recording:
        lines.extend(
            [
                "",
                "> Frequency-domain HRV is flagged as a short-recording estimate. "
                "The Task Force short-term standard uses approximately five-minute "
                "stationary recordings, so LF/HF values here are methodological "
                "outputs, not standardized clinical HRV measurements.",
            ]
        )

    lines.extend(["", "## Screening findings", ""])
    for finding in analysis.screening.findings:
        lines.append(
            f"- **{finding.label}** (`{finding.code}`): {finding.evidence}. "
            f"Rule: {finding.threshold}."
        )

    if analysis.evaluation is not None:
        e = analysis.evaluation
        lines.extend(
            [
                "",
                "## Detector evaluation against synthetic ground truth",
                "",
                "| Metric | Value |",
                "| --- | ---: |",
                f"| True positives | {e.true_positives} |",
                f"| False positives | {e.false_positives} |",
                f"| False negatives | {e.false_negatives} |",
                f"| Sensitivity | {e.sensitivity:.4f} |",
                f"| Positive predictive value | {e.positive_predictive_value:.4f} |",
                f"| F1 score | {e.f1_score:.4f} |",
                f"| R-peak timing MAE | {e.timing_mae_ms:.3f} ms |",
                f"| R-peak timing RMSE | {e.timing_rmse_ms:.3f} ms |",
                f"| Ground-truth HR | {_fmt(analysis.truth_bpm, 3)} bpm |",
                f"| Measured HR | {f.mean_hr_bpm:.3f} bpm |",
            ]
        )

    lines.extend(
        [
            "",
            "## Beat classifications",
            "",
            "| Beat | Time (s) | Label | Previous RR (ms) | Prematurity | QRS width (ms) | Energy ratio |",
            "| ---: | ---: | --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for beat in analysis.beats:
        lines.append(
            "| "
            f"{beat.beat_index} | {beat.sample / analysis.fs_hz:.3f} | {beat.label} | "
            f"{_fmt(beat.rr_prev_ms, 1)} | {_fmt(beat.prematurity_ratio, 3)} | "
            f"{beat.qrs_width_ms:.1f} | {beat.qrs_energy_ratio:.2f} |"
        )

    lines.extend(
        [
            "",
            "## Method and limitations",
            "",
            "- Pre-processing: median baseline removal, 50 Hz notch, 0.5–40 Hz Butterworth bandpass, robust normalization.",
            "- QRS detection: 5–15 Hz bandpass, five-point derivative, squaring, 150 ms moving-window integration, adaptive thresholds, refractory period and searchback.",
            "- The detector is an offline teaching adaptation of Pan–Tompkins, not a certified monitor algorithm.",
            "- Features are computed from detected RR intervals without ectopic editing, so PVC-like and AF-like patterns intentionally inflate RR variability rather than representing NN-only HRV.",
            "- Synthetic Gaussian morphology cannot represent the full variability of real ECG leads, patients, electrodes or disease.",
            "- Screening labels describe patterns in the generated signal and require no clinical interpretation.",
            "",
        ]
    )
    return "\n".join(lines)


def html_report(analysis: AnalysisResult, plot_filename: str = "ecg.png") -> str:
    """Build a standalone HTML report that references the PNG plot."""

    feature_rows = "\n".join(
        f"<tr><td>{html.escape(name)}</td><td>{html.escape(value)}</td><td>{html.escape(unit)}</td></tr>"
        for name, value, unit in _feature_rows(analysis)
    )
    findings = "\n".join(
        "<li><strong>"
        + html.escape(finding.label)
        + "</strong>: "
        + html.escape(finding.evidence)
        + ". Rule: "
        + html.escape(finding.threshold)
        + ".</li>"
        for finding in analysis.screening.findings
    )
    evaluation = ""
    if analysis.evaluation is not None:
        e = analysis.evaluation
        evaluation = f"""
        <h2>Detector evaluation</h2>
        <table>
          <tr><th>Metric</th><th>Value</th></tr>
          <tr><td>Sensitivity</td><td>{e.sensitivity:.4f}</td></tr>
          <tr><td>Positive predictive value</td><td>{e.positive_predictive_value:.4f}</td></tr>
          <tr><td>R-peak timing MAE</td><td>{e.timing_mae_ms:.3f} ms</td></tr>
          <tr><td>Ground-truth HR</td><td>{_fmt(analysis.truth_bpm, 3)} bpm</td></tr>
          <tr><td>Measured HR</td><td>{analysis.features.mean_hr_bpm:.3f} bpm</td></tr>
        </table>
        """
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>ECG analysis: {html.escape(analysis.name)}</title>
<style>
body {{ font-family: system-ui, sans-serif; margin: 2rem auto; max-width: 980px; line-height: 1.5; padding: 0 1rem; }}
.scope {{ border-left: 4px solid #b00020; background: #fff3f3; padding: 0.8rem 1rem; }}
table {{ border-collapse: collapse; width: 100%; margin: 1rem 0; }}
th, td {{ border: 1px solid #bbb; padding: 0.4rem 0.6rem; text-align: left; }}
img {{ max-width: 100%; height: auto; }}
code {{ background: #eee; padding: 0.1rem 0.3rem; }}
</style>
</head>
<body>
<h1>ECG analysis report: {html.escape(analysis.name)}</h1>
<p class="scope"><strong>Scope:</strong> {html.escape(DISCLAIMER)}</p>
<p>Primary screening label: <code>{html.escape(analysis.screening.primary_label)}</code></p>
<img src="{html.escape(plot_filename)}" alt="ECG and RR tachogram plot">
<h2>HR and HRV features</h2>
<table><tr><th>Feature</th><th>Value</th><th>Unit</th></tr>{feature_rows}</table>
<h2>Screening findings</h2>
<ul>{findings}</ul>
{evaluation}
<h2>Limitations</h2>
<p>Synthetic Gaussian morphology and rule-based screening cannot represent real patient ECG interpretation. Frequency-domain HRV from short recordings is a methodological estimate, not a standardized clinical measurement.</p>
</body>
</html>
"""


def write_report_bundle(analysis: AnalysisResult, out_dir: str | Path) -> dict[str, Path]:
    """Write report.md, report.html, ecg.png and signal.csv."""

    directory = Path(out_dir)
    directory.mkdir(parents=True, exist_ok=True)
    paths = {
        "markdown": directory / "report.md",
        "html": directory / "report.html",
        "plot": directory / "ecg.png",
        "signal_csv": directory / "signal.csv",
    }
    paths["markdown"].write_text(markdown_report(analysis), encoding="utf-8")
    paths["html"].write_text(html_report(analysis), encoding="utf-8")
    plot_ecg_png(paths["plot"], analysis)
    write_signal_csv(paths["signal_csv"], analysis)
    return paths
