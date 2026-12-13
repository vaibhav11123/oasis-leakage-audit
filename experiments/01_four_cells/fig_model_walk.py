#!/usr/bin/env python3
"""The model walkthrough: how one person becomes one prediction.

Reads
  experiments/01_four_cells/aggregate_slices.py   lines 81-86, the aggregation rule
  experiments/03_wrong_label_adoption/exp2.py     function fitpred, the five readouts
  docs/models.md                                  the two anchors this canvas prints
  claim_table.csv                                 C01, C13, the CNN's recorded gap

Writes
  docs/figures/fig_model_walk.png/.pdf

The canvas draws the two chains that turn a scan into a person-level answer, and then says
where a reader can check them and where the record stops. The gap is drawn with the same
device the other figures use for a declared-but-absent thing: dashed amber, red cross.
"""
import argparse
import csv
import os
import sys

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "03_wrong_label_adoption"))
from figstyle import (  # noqa: E402
    AMBER_EDGE, AMBER_INK, FRAME, GROUND, INK, MUTED, NAVY, RULE, SCALE, TILE_EDGE,
    canvas, footer, rule, save,
)

RED = "#b3261e"


def read(root, rel):
    with open(os.path.join(root, rel), encoding="utf-8") as fh:
        return fh.read()


def check_anchors(root):
    agg = read(root, "experiments/01_four_cells/aggregate_slices.py").splitlines()
    block = "\n".join(agg[80:86])
    assert "mean" in block and "argmax" in block, block
    exp2 = read(root, "experiments/03_wrong_label_adoption/exp2.py")
    assert "def fitpred" in exp2, "fitpred is not in exp2.py"
    line = [i for i, t in enumerate(exp2.splitlines(), 1) if t.startswith("def fitpred")]
    assert line and line[0] == 34, line
    models = read(root, "docs/models.md")
    for anchor in ("aggregate_slices.py:81-86", "function `fitpred` at line 34"):
        assert anchor in models, anchor
    with open(os.path.join(root, "claims", "claim_table.csv"), newline="") as fh:
        C = {r["claim_id"]: r for r in csv.DictReader(fh)}
    for cid in ("C01", "C13"):
        assert cid in C, cid
    return C


def box(ax, x, y, w, h, head, sub, edge=NAVY, head_size=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.55",
                                facecolor="#ffffff", edgecolor=edge, linewidth=1.0, zorder=3))
    ax.text(x + w / 2, y + h * 0.62, head, fontsize=head_size or SCALE["label"], color=INK,
            ha="center", va="center", zorder=4)
    ax.text(x + w / 2, y + h * 0.28, sub, fontsize=SCALE["footer"], color=MUTED,
            ha="center", va="center", zorder=4)


def arrow(ax, x0, x1, y):
    ax.annotate("", xy=(x1, y), xytext=(x0, y), zorder=3,
                arrowprops=dict(arrowstyle="-|>", color=MUTED, linewidth=0.9,
                                shrinkA=0, shrinkB=0))


def walk(root, out):
    C = check_anchors(root)
    fig, ax = canvas(92.0, 78.0)

    ax.text(2, 73.2, "One person, one prediction. Both chains are code in this tree.",
            fontsize=SCALE["display"], fontweight="bold", color=INK, va="center")
    ax.text(2, 69.2, "the fits that fed them are not here; the last panel says where the record stops",
            fontsize=SCALE["body"], color=MUTED, va="center")

    # ---- the aggregation chain
    ax.text(2, 64.4, "how 86,437 slice scores become 347 predictions",
            fontsize=SCALE["title"], color=INK, va="center")
    w, h, gap, y = 18.0, 8.0, 4.6, 52.0
    xs = [2 + i * (w + gap) for i in range(4)]
    steps = [("slice scores", "four probabilities"),
             ("mean within person", "class by class"),
             ("argmax", "highest mean wins"),
             ("one prediction", "one row per person")]
    for x, (head, sub) in zip(xs, steps):
        box(ax, x, y, w, h, head, sub)
    for i in range(3):
        arrow(ax, xs[i] + w + 0.6, xs[i + 1] - 0.6, y + h / 2)
    ax.text(2, 49.4, "86,437 slices · 347 subjects · 61 slices to a series",
            fontsize=SCALE["footer"], color=INK, va="center")
    ax.text(2, 47.4, "aggregate_slices.py:81-86 · the rule is a choice, so it sits in one "
            "place with its provenance", fontsize=SCALE["footer"], color=MUTED, va="center")

    # ---- the readout chain
    ax.text(2, 43.0, "how one slice score is made: one feature chain, five decision rules",
            fontsize=SCALE["title"], color=INK, va="center")
    y2 = 31.0
    steps2 = [("features", "per slice"),
              ("standardise", "L2-normalise rows"),
              ("SVD, 64 components", "scaled by singular values"),
              ("one of five rules", "four probabilities out")]
    for x, (head, sub) in zip(xs, steps2):
        box(ax, x, y2, w, h, head, sub)
    for i in range(3):
        arrow(ax, xs[i] + w + 0.6, xs[i + 1] - 0.6, y2 + h / 2)

    tag_y, tag_h = 25.6, 2.8
    tag_x = 2.0
    for name in ("1-NN", "5-NN", "nearest centroid", "logistic", "MLP"):
        tw = 0.9 * len(name) + 2.6
        ax.add_patch(FancyBboxPatch((tag_x, tag_y - tag_h / 2), tw, tag_h,
                                    boxstyle="round,pad=0,rounding_size=0.4",
                                    facecolor="#ffffff", edgecolor=TILE_EDGE,
                                    linewidth=0.9, zorder=3))
        ax.text(tag_x + tw / 2, tag_y, name, fontsize=SCALE["label"], color=INK,
                ha="center", va="center", zorder=4)
        tag_x += tw + 1.6
    ax.text(tag_x + 0.6, tag_y, "exp2.py, fitpred, line 34 · fits averaged over seeds 0, 1, 2",
            fontsize=SCALE["footer"], color=MUTED, va="center")

    # ---- what is checkable, and where the record stops
    rule(ax, 2, 90, 21.6)
    ax.add_patch(FancyBboxPatch((2, 8.2), 52.0, 11.4, boxstyle="round,pad=0,rounding_size=0.6",
                                facecolor="none", edgecolor=AMBER_EDGE, linewidth=1.0,
                                linestyle=(0, (4, 3)), zorder=2))
    ax.plot([4.2], [16.6], marker="x", markersize=6.6, color=RED, markeredgewidth=1.6, zorder=6)
    ax.text(5.6, 16.6, "the CNN's configuration is a recorded gap, not a missing file",
            fontsize=SCALE["footer"], color=AMBER_INK, va="center")
    ax.text(3.8, 14.0, "architecture, input pipeline, seed, training budget and aggregation are "
            "asserted in notes", fontsize=SCALE["footer"], color=AMBER_INK, va="center")
    ax.text(3.8, 12.1, "and in the construction record, with no code, run record or log behind "
            "any of them (C01);", fontsize=SCALE["footer"], color=AMBER_INK, va="center")
    ax.text(3.8, 10.2, "its torch seed, widths, epoch count and fold manifest were never "
            "recorded (C13)", fontsize=SCALE["footer"], color=AMBER_INK, va="center")

    ax.text(58.0, 18.0, "CHECKABLE HERE", fontsize=SCALE["footer"], color=MUTED,
            fontweight="bold", va="center")
    ax.text(58.0, 15.4, "the aggregation rule, the feature chain and the five",
            fontsize=SCALE["footer"], color=INK, va="center")
    ax.text(58.0, 13.5, "decision rules, at the lines named, exercised by make test",
            fontsize=SCALE["footer"], color=INK, va="center")
    ax.text(58.0, 10.6, "NOT CHECKABLE HERE", fontsize=SCALE["footer"], color=MUTED,
            fontweight="bold", va="center")
    ax.text(58.0, 8.0, "the fit behind the four cells, in either arm: the linear",
            fontsize=SCALE["footer"], color=INK, va="center")
    ax.text(58.0, 6.1, "arm's predictions were exported, the CNN's were not kept",
            fontsize=SCALE["footer"], color=INK, va="center")

    footer(ax, 2, 3.2, "docs/models.md · aggregate_slices.py:81-86 · exp2.py:34")
    footer(ax, 90, 3.2, "claims/claim_table.csv · rows C01, C13", ha="right")
    return save(fig, out, "fig_model_walk")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = args.out or os.path.join(args.root, "docs", "figures")
    for path in walk(args.root, out):
        print("wrote", path)


if __name__ == "__main__":
    main()
