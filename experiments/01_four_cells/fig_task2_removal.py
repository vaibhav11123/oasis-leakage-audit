#!/usr/bin/env python3
"""Task 2, one graphic: where the score lives, what removal does, and why the index is not anatomy.

Three panels, all on the same 61 stored positions, 100 to 160:

  1. attribution mass by position, gradient and occlusion, mean over the five folds, from
     research/window_removal_20261215/outputs/positions.json. A local derivative: how much each
     position contributes to the gradient-times-input or occlusion statistic.
  2. removal effect, fold-routed, from outputs/routed.json: the two selected windows against the
     spread of 200 routed random windows of the same width, on the true-class score. A finite
     perturbation, not a derivative: what happens to the score when 17 positions are deleted.
  3. support: slices and patients behind each position, and the measured spread of the index across
     people, which is what stands between a stored index and an anatomical plane.

    python3 experiments/01_four_cells/fig_task2_removal.py --root .

Writes docs/figures/fig_task2_removal.png and .pdf.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "03_wrong_label_adoption"))
from figstyle import GROUND, INK, MUTED, NAVY, RULE, canvas, save  # noqa: E402

AMBER = "#b45309"
RED = "#b91c1c"


def load(root):
    probe = os.path.join(root, "research", "window_removal_20261215", "outputs")
    pos = json.load(open(os.path.join(probe, "positions.json"), encoding="utf-8"))
    routed = json.load(open(os.path.join(probe, "routed.json"), encoding="utf-8"))
    positions = sorted(int(k) for k in pos)
    grad = [sum(pos[str(p)]["gradient"]) / len(pos[str(p)]["gradient"]) for p in positions]
    occ = [sum(pos[str(p)]["occlusion"]) / len(pos[str(p)]["occlusion"]) for p in positions]
    return positions, grad, occ, routed


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    a = ap.parse_args()
    positions, grad, occ, routed = load(a.root)
    width = routed["checks"]["width"]
    base = routed["base"]["true_class_score"]
    cond = routed["conditions"]
    rnd = routed["random"]
    paired = routed["paired"]
    windows = routed["windows"]

    fig = plt.figure(figsize=(9.2, 7.4), facecolor=GROUND)
    gs = fig.add_gridspec(3, 1, height_ratios=[1.0, 1.15, 0.55], hspace=0.75,
                          left=0.125, right=0.98, top=0.845, bottom=0.09)

    # panel 1: attribution mass
    ax1 = fig.add_subplot(gs[0])
    g_mean = sum(grad) / len(grad)
    o_mean = sum(occ) / len(occ)
    ax1.plot(positions, [g / g_mean for g in grad], color=NAVY, lw=1.6, label="gradient x input")
    ax1.plot(positions, [o / o_mean for o in occ], color=AMBER, lw=1.6, label="occlusion drop")
    ax1.axhline(1.0, color=MUTED, lw=0.8, ls=":")
    ax1.set_ylabel("attribution mass,\nrelative to its own mean", color=INK, fontsize=9)
    ax1.set_xlim(positions[0], positions[-1])
    ax1.legend(frameon=False, fontsize=8, loc="upper left")
    ax1.set_title("1. Where the model's attribution sits, mean over five folds", fontsize=10,
                  color=INK, loc="left")
    for ax in (ax1,):
        ax.tick_params(colors=MUTED, labelsize=8)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)

    # panel 2: removal effect with the random band
    ax2 = fig.add_subplot(gs[1])
    lo, hi = rnd["true_class_score_span"]
    ax2.axhspan(lo, hi, color=RULE, alpha=0.55, lw=0,
                label="200 routed random windows, 2.5th to 97.5th percentile")
    ax2.axhline(rnd["true_class_score_change"], color=MUTED, lw=1, ls="--",
                label="random mean %.4f" % rnd["true_class_score_change"])
    for name, colour, off in (("gradient", NAVY, 0.0), ("occlusion", AMBER, 1.0)):
        m = paired[name]["true_class_score"]
        ax2.errorbar([off], [m["mean"]], yerr=[[m["mean"] - m["ci"][0]], [m["ci"][1] - m["mean"]]],
                     fmt="o", color=colour, ms=7, capsize=4, lw=1.6, label="%s-selected window" % name)
        start = windows[name]["0"][0]
        ax2.annotate("%s window %d-%d" % (name, start, start + width - 1), (off, m["mean"]),
                     textcoords="offset points", xytext=(0, 12), ha="center", fontsize=8, color=colour)
    ax2.axhline(0, color=INK, lw=0.8)
    ax2.set_xlim(-0.7, 1.7)
    ax2.set_ylim(min(lo, paired["gradient"]["true_class_score"]["ci"][0]) - 0.002,
                 max(hi, 0.001) + 0.001)
    ax2.set_xticks([])
    ax2.set_ylabel("change in true-class score\n(347 patients, paired)", color=INK, fontsize=9)
    ax2.set_title("2. What removing 17 of 61 positions does, fold-routed", fontsize=10, color=INK, loc="left")
    ax2.legend(frameon=False, fontsize=7.5, loc="upper center", ncol=3,
               bbox_to_anchor=(0.5, -0.10), columnspacing=1.2, handletextpad=0.5)
    ax2.tick_params(colors=MUTED, labelsize=8)
    for s in ("top", "right"):
        ax2.spines[s].set_visible(False)

    # panel 3: support and the anatomy gap
    ax3 = fig.add_subplot(gs[2])
    ax3.bar(positions, [1] * len(positions), width=0.8, color=RULE, lw=0)
    ax3.set_xlim(positions[0] - 0.6, positions[-1] + 0.6)
    ax3.set_yticks([])
    ax3.set_xlabel("stored slice index in the export (100 to 160); 1,417 slices and 347 patients behind every position",
                   color=MUTED, fontsize=8, labelpad=16)
    ax3.text(positions[0], -0.75,
             "no anatomical plane is claimed: the index moves with head placement, and the measured\n"
             "spread across people is wider than the windows tested here",
             fontsize=7.5, color=RED, va="center")
    ax3.set_ylim(-1.1, 1.15)
    ax3.set_title("3. Support per position, and why the index is not an anatomical level", fontsize=10,
                  color=INK, loc="left")
    for s in ("top", "right", "left"):
        ax3.spines[s].set_visible(False)
    ax3.tick_params(colors=MUTED, labelsize=8)

    fig.text(0.09, 0.972, "The slice-position result: attribution, removal, and the anatomy gap",
             fontsize=12.5, color=INK)
    fig.text(0.09, 0.935,
             "Panels 1 and 2 ask different questions: a local derivative says how much a position contributes,\n"
             "a finite perturbation says what the score does without it. Neither names an anatomical level.",
             fontsize=8, color=MUTED, va="top")
    out = os.path.join(a.root, "docs", "figures")
    for path in save(fig, out, "fig_task2_removal", facecolor=GROUND):
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
