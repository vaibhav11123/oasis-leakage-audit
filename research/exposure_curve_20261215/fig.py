#!/usr/bin/env python3
"""The exposure curve, one graphic: what the doses do, who is behind each class, and what moves.

Three panels, all on the fixed 347-patient panel and the fixed gallery of
`research/exposure_curve_20261215`:

  1. the paired change against dose zero, accuracy points and balanced-accuracy points, with the
     patient-bootstrap intervals, from outputs/curve_pooled.json.
  2. per-class recall at dose zero and at dose eight, with the class denominators, from
     outputs/curve.csv.
  3. a schematic of the replacement: d gallery rows removed, d exposure slices of the same
     evaluated patient added, each removal matched on class and stored position, so the gallery's
     size and class composition do not move.

    python3 research/exposure_curve_20261215/fig.py --root .

Writes docs/figures/fig_exposure_curve.png and .pdf.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "experiments", "03_wrong_label_adoption"))
from figstyle import AMBER, AMBER_EDGE, GROUND, INK, MUTED, RULE, save  # noqa: E402

CLASSES = ["Non Demented", "Very mild", "Mild", "Moderate"]


def load(root):
    out = os.path.join(root, "research", "exposure_curve_20261215", "outputs")
    pooled = json.load(open(os.path.join(out, "curve_pooled.json"), encoding="utf-8"))
    with open(os.path.join(out, "curve.csv"), encoding="utf-8") as fh:
        rows = {int(r["dose"]): r for r in csv.DictReader(fh)}
    panel = json.load(open(os.path.join(out, "panel.json"), encoding="utf-8"))
    counts = [0, 0, 0, 0]
    for p in panel["patients"]:
        counts[p["class_index"]] += 1
    return pooled, rows, counts


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    a = ap.parse_args()
    pooled, rows, counts = load(a.root)

    doses = [d["dose"] for d in pooled["doses"]]
    xs = list(range(len(doses)))
    dacc = [100 * d["delta_accuracy"] for d in pooled["doses"]]
    dacc_lo = [100 * d["delta_accuracy_ci"][0] for d in pooled["doses"]]
    dacc_hi = [100 * d["delta_accuracy_ci"][1] for d in pooled["doses"]]
    dbac = [100 * d["delta_balanced_accuracy"] for d in pooled["doses"]]
    dbac_lo = [100 * d["delta_balanced_ci"][0] for d in pooled["doses"]]
    dbac_hi = [100 * d["delta_balanced_ci"][1] for d in pooled["doses"]]

    fig = plt.figure(figsize=(9.2, 7.2), facecolor=GROUND)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 0.72], width_ratios=[1.25, 1.0],
                          hspace=0.62, wspace=0.28, left=0.115, right=0.975, top=0.76, bottom=0.10)

    # 1. the curve — solid+filled circles vs dashed+open squares (print B&W)
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.axhline(0, color=INK, lw=0.8)
    series = (
        (dacc, dacc_lo, dacc_hi, INK, "accuracy", "o", "-", INK),
        (dbac, dbac_lo, dbac_hi, MUTED, "balanced accuracy", "s", "--", "white"),
    )
    for vals, lo, hi, colour, label, mk, ls, mfc in series:
        ax1.errorbar(xs, vals,
                     yerr=[[v - l for v, l in zip(vals, lo)], [h - v for v, h in zip(vals, hi)]],
                     fmt=mk, color=colour, linestyle=ls, ms=6, lw=1.7, capsize=4,
                     markerfacecolor=mfc, markeredgecolor=INK, markeredgewidth=1.0,
                     label="change in " + label)
    ax1.set_xticks(xs)
    ax1.set_xticklabels([str(d) for d in doses])
    ax1.set_xlim(-0.35, len(doses) - 0.65)
    ax1.set_yticks([0, 10, 20, 30])
    ax1.set_xlabel("exposure slices per evaluated patient", color=INK, fontsize=9)
    ax1.set_ylabel("change from dose zero,\nprobability points", color=INK, fontsize=9)
    ax1.set_title("1. The same patient's own slices, against dose zero", fontsize=10,
                  color=INK, loc="left")
    ax1.legend(frameon=False, fontsize=8, loc="upper left")
    ax1.tick_params(colors=MUTED, labelsize=8)
    for s in ("top", "right"):
        ax1.spines[s].set_visible(False)

    # 2. per-class recall — open vs hatched bars (print B&W)
    ax2 = fig.add_subplot(gs[0, 1])
    zero = rows[0]
    eight = rows[max(doses)]
    keys = ["recall_non_demented", "recall_very_mild", "recall_mild", "recall_moderate"]
    w = 0.36
    vals0 = [float(zero[k]) for k in keys]
    vals8 = [float(eight[k]) for k in keys]
    pos = list(range(len(keys)))
    ax2.bar([p - w / 2 for p in pos], vals0, width=w, color="white", edgecolor=MUTED, lw=0.9,
            label="dose zero")
    ax2.bar([p + w / 2 for p in pos], vals8, width=w, color=RULE, edgecolor=INK, lw=0.9,
            hatch="///", label="dose eight")
    ax2.set_xticks(pos)
    ax2.set_xticklabels(["%s\n%d" % (c, n) for c, n in zip(CLASSES, counts)], fontsize=7.5)
    ax2.set_yticks([0.0, 0.5, 1.0])
    ax2.set_ylim(0, 1.12)
    ax2.set_ylabel("recall", color=INK, fontsize=9)
    ax2.set_title("2. Per-class recall, both ends of the curve", fontsize=10, color=INK, loc="left")
    ax2.legend(frameon=False, fontsize=8, loc="upper right")
    ax2.tick_params(colors=MUTED, labelsize=8)
    for s in ("top", "right"):
        ax2.spines[s].set_visible(False)
    ax2.text(-0.5, -0.34, "each class bar carries its patient count under the label",
             fontsize=7, color=MUTED, transform=ax2.transData)

    # 3. the schematic — hatch marks replaced rows (not hue alone)
    ax3 = fig.add_subplot(gs[1, :])
    ax3.set_xlim(0, 10)
    ax3.set_ylim(0, 3.2)
    ax3.axis("off")
    ax3.set_title("3. What is replaced: one gallery row per exposure slice, matched on class and "
                  "position", fontsize=10, color=INK, loc="left")
    for j in range(9):
        y = 0.45 + j * 0.26
        replaced = j in (2, 5)
        ax3.add_patch(Rectangle((0.5, y), 2.1, 0.19,
                                facecolor=AMBER if replaced else "none",
                                edgecolor=AMBER_EDGE if replaced else MUTED, lw=0.7,
                                hatch="///" if replaced else None))
    ax3.text(0.5, 2.85, "gallery rows held fixed in count", fontsize=8, color=INK)
    ax3.text(0.5, 0.12, "two rows shown replaced, d in the run", fontsize=7.2, color=MUTED)
    for j in (2, 5):
        y = 0.45 + j * 0.26
        ax3.add_patch(Rectangle((4.2, y), 2.1, 0.19, facecolor="none", edgecolor=INK, lw=1.1,
                                linestyle="--"))
    ax3.text(4.2, 2.85, "the evaluated patient's own exposure slices", fontsize=8, color=INK)
    ax3.annotate("", xy=(4.05, 1.35), xytext=(2.75, 1.35),
                 arrowprops=dict(arrowstyle="-|>", color=AMBER_EDGE, lw=1.4))
    ax3.text(3.4, 1.55, "matched on class\nand stored position", fontsize=7.2, color=AMBER_EDGE,
             ha="center")
    ax3.text(6.9, 1.70, "gallery size and class composition\nnever move: only whose rows they are",
             fontsize=8, color=INK)
    ax3.text(6.9, 0.95, "the evaluation slices are the same\nat every dose", fontsize=7.2, color=MUTED)
    ax3.text(6.9, 0.35, "no model is fitted in this probe", fontsize=7.2, color=MUTED)

    fig.text(0.115, 0.968, "The exposure curve: a fixed panel, a fixed gallery, and whose slices "
                           "are in it", fontsize=12.5, color=INK)
    fig.text(0.115, 0.915,
             "Replacing class- and position-matched gallery rows with other acquisitions of the\n"
             "evaluated patients, on the same 347 patients and the same 4,511 evaluation slices at\n"
             "every dose. Intervals are paired patient bootstraps against dose zero.",
             fontsize=8, color=MUTED, va="top")
    out = os.path.join(a.root, "docs", "figures")
    for path in save(fig, out, "fig_exposure_curve", facecolor=GROUND):
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
