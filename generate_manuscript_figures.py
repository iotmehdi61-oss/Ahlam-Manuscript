#!/usr/bin/env python3
"""Generate figures from aggregate values printed in Res V1.ipynb.

This script intentionally uses only the saved aggregate result tables recovered in
RES_V1_EXTRACTED_RESULTS.md. It cannot recreate SNR-stratified plots, per-speaker
plots, or additional statistical analyses because those underlying tables/DB are
not present in the repository. Values below are transcribed from the notebook's
saved output; review them against the archived run artifacts before submission.

Usage:
    python generate_manuscript_figures.py --outdir figures

Dependencies: matplotlib, numpy.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# Aggregate means printed by cell 12 of Res V1.ipynb.
SUMMARY = {
    "ar-darija": {
        "noisy": {"pesq": 1.807528, "stoi": 0.872792, "wer": 1.319804},
        "metricganplus_a0.5": {"pesq": 2.152530, "stoi": 0.874119, "wer": 1.422097},
        "metricganplus_a1": {"pesq": 2.307330, "stoi": 0.846924, "wer": 1.568153},
        "oracle_wiener_a0.5": {"pesq": 2.132234, "stoi": 0.890259, "wer": 1.260861},
        "oracle_wiener_a1": {"pesq": 2.633639, "stoi": 0.904072, "wer": 1.220116},
    },
    "en": {
        "noisy": {"pesq": 1.857025, "stoi": 0.912171, "wer": 0.117226},
        "metricganplus_a0.5": {"pesq": 2.340922, "stoi": 0.922322, "wer": 0.122311},
        "metricganplus_a1": {"pesq": 2.577371, "stoi": 0.911218, "wer": 0.181837},
        "oracle_wiener_a0.5": {"pesq": 2.256716, "stoi": 0.926484, "wer": 0.101291},
        "oracle_wiener_a1": {"pesq": 2.825422, "stoi": 0.934339, "wer": 0.086865},
    },
}

# Primary WER contrasts printed by the notebook. CI bounds and deltas are in WER ratio units.
CONTRASTS = [
    ("ar-darija", "MetricGAN+ α=0.5", 0.102293, 0.005652, 0.240809, 0.240376),
    ("ar-darija", "MetricGAN+ α=1", 0.248349, 0.131055, 0.356485, 0.001500),
    ("ar-darija", "Oracle Wiener α=0.5", -0.058943, -0.114169, 0.010525, 0.240376),
    ("ar-darija", "Oracle Wiener α=1", -0.099689, -0.149427, -0.046014, 0.000600),
    ("en", "MetricGAN+ α=0.5", 0.005085, 0.002234, 0.008154, 0.001300),
    ("en", "MetricGAN+ α=1", 0.064611, 0.057226, 0.072650, 0.000600),
    ("en", "Oracle Wiener α=0.5", -0.015935, -0.018469, -0.013491, 0.000600),
    ("en", "Oracle Wiener α=1", -0.030361, -0.035993, -0.025429, 0.000600),
]

CONDITION_ORDER = [
    "noisy", "metricganplus_a0.5", "metricganplus_a1",
    "oracle_wiener_a0.5", "oracle_wiener_a1",
]
DISPLAY = {
    "noisy": "Noisy",
    "metricganplus_a0.5": "MetricGAN+ α=0.5",
    "metricganplus_a1": "MetricGAN+ α=1",
    "oracle_wiener_a0.5": "Oracle Wiener α=0.5",
    "oracle_wiener_a1": "Oracle Wiener α=1",
}
COLORS = {
    "noisy": "#555555",
    "metricganplus_a0.5": "#4C78A8",
    "metricganplus_a1": "#72A0C1",
    "oracle_wiener_a0.5": "#F58518",
    "oracle_wiener_a1": "#FFB05A",
}
LANGS = [("en", "English"), ("ar-darija", "Moroccan Darija")]


def save(fig: plt.Figure, outdir: Path, name: str) -> None:
    fig.savefig(outdir / f"{name}.png", dpi=300, bbox_inches="tight")
    fig.savefig(outdir / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


def make_figures(outdir: Path) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9})

    # Figure 1: two separate metric panels; scales remain distinct.
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.0))
    x = np.arange(len(CONDITION_ORDER))
    for ax, (metric, ylabel, title) in zip(
        axes,
        [("pesq", "PESQ", "Perceptual quality"), ("stoi", "STOI", "Intelligibility proxy")],
    ):
        width = 0.36
        for offset, (language, language_title) in zip([-width / 2, width / 2], LANGS):
            values = [SUMMARY[language][c][metric] for c in CONDITION_ORDER]
            ax.bar(x + offset, values, width=width, label=language_title,
                   color="#4C78A8" if language == "en" else "#E45756")
        ax.set_xticks(x, [DISPLAY[c].replace("MetricGAN+ ", "MG+ ").replace("Oracle Wiener", "Oracle W.") for c in CONDITION_ORDER], rotation=27, ha="right")
        ax.set_ylabel(ylabel)
        ax.set_title(title)
        ax.grid(axis="y", alpha=.25)
        ax.legend(frameon=False)
    fig.suptitle("Aggregate speech-quality metrics by language and condition")
    fig.text(.5, -.01, "Bars show aggregate means reported in Res V1.ipynb; no confidence intervals are available in the embedded summary.", ha="center", fontsize=8)
    fig.tight_layout()
    save(fig, outdir, "fig1_quality_metrics")

    # Figure 2: WER aggregates. WER is a ratio and may exceed 1.
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.0))
    for ax, (language, title) in zip(axes, LANGS):
        vals = [SUMMARY[language][c]["wer"] for c in CONDITION_ORDER]
        ax.bar(np.arange(len(vals)), vals, color=[COLORS[c] for c in CONDITION_ORDER])
        ax.set_xticks(np.arange(len(vals)), [DISPLAY[c].replace("MetricGAN+ ", "MG+ ").replace("Oracle Wiener", "Oracle W.") for c in CONDITION_ORDER], rotation=27, ha="right")
        ax.set_title(title)
        ax.set_ylabel("WER (ratio)")
        ax.grid(axis="y", alpha=.25)
    fig.suptitle("Aggregate ASR word error rate by language and condition")
    fig.text(.5, -.01, "Descriptive aggregate means only; no per-condition confidence intervals are embedded in the source notebook.", ha="center", fontsize=8)
    fig.tight_layout()
    save(fig, outdir, "fig2_wer_means")

    # Figure 3: paired delta WER with reported bootstrap intervals; x 100 -> percentage points.
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.6), sharex=True)
    for ax, (language, title) in zip(axes, LANGS):
        rows = [r for r in CONTRASTS if r[0] == language]
        rows = rows[::-1]
        y = np.arange(len(rows))
        delta = np.array([r[2] for r in rows]) * 100
        low = np.array([r[3] for r in rows]) * 100
        high = np.array([r[4] for r in rows]) * 100
        ax.errorbar(delta, y, xerr=np.vstack([delta - low, high - delta]), fmt="o", capsize=3, color="#333333")
        ax.axvline(0, color="#B22222", linewidth=1, linestyle="--")
        ax.set_yticks(y, [r[1] for r in rows])
        ax.set_title(title)
        ax.set_xlabel("Paired ΔWER vs noisy (percentage points)")
        ax.grid(axis="x", alpha=.25)
    fig.suptitle("Paired WER contrasts with reported 95% intervals")
    fig.text(.5, -.01, "Δ = condition − noisy; negative favors the condition. Intervals are transcribed from Res V1.ipynb; inferential warnings and cluster-count limits apply.", ha="center", fontsize=8)
    fig.tight_layout()
    save(fig, outdir, "fig3_wer_contrasts")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", type=Path, default=Path("figures"), help="Output directory (default: figures)")
    args = parser.parse_args()
    make_figures(args.outdir)
    print(f"Generated 3 figure pairs (PNG 300 dpi + PDF) in {args.outdir.resolve()}")
    print("Source: aggregate saved outputs in Res V1.ipynb; this is not a rerun or independent validation.")


if __name__ == "__main__":
    main()
