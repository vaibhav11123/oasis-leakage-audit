#!/usr/bin/env python3
"""Task 2: where in the stack the result changes, and why the index is not anatomy.

The linear arm's own curve, from results/slice_position.csv, which is in this tree: 61 stored
positions, each with the paired difference between the splits and its interval. The CNN sweep's
16-position curve is named on the figure as quoted from the run archive, not drawn.

The absence of an anatomical claim is drawn rather than captioned: a dashed band on the index
strip shows the measured spread between people, and a red cross marks where a mapping would go.

    python3 experiments/01_four_cells/fig_task2_position.py --root .

Writes docs/figures/fig_task2_position.png and .pdf.
"""
from __future__ import annotations

import argparse
import csv
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "03_wrong_label_adoption"))
from figstyle import (  # noqa: E402
    AMBER_EDGE, AMBER_INK, FRAME, GROUND, INK, MUTED, NAVY, RULE, SCALE,
    canvas, rule, save,
)

REF = "#b91c1c"


def curve(root):
    path = os.path.join(root, "results", "slice_position.csv")
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    pos = [int(r["position"]) for r in rows]
    diff = [float(r["paired_difference"]) for r in rows]
    lo = [float(r["ci_low"]) for r in rows]
    hi = [float(r["ci_high"]) for r in rows]
    slices = {int(r["slices_slice_random"]) for r in rows}
    subjects = {int(r["subjects_slice_random"]) for r in rows}
    assert len(pos) == 61, len(pos)
    assert slices == {1417} and subjects == {347}, (slices, subjects)
    assert all(l > 0 for l in lo), min(lo)
    i_lo, i_hi = diff.index(min(diff)), diff.index(max(diff))
    assert pos[i_lo] == 160 and pos[i_hi] == 120, (pos[i_lo], pos[i_hi])
    assert abs(min(diff) - 0.055) < 0.001 and abs(max(diff) - 0.147) < 0.001, (min(diff), max(diff))
    assert abs(sum(diff) / len(diff) - 0.101) < 0.001, sum(diff) / len(diff)
    return dict(pos=pos, diff=diff, lo=lo, hi=hi, i_lo=i_lo, i_hi=i_hi,
                n=len(pos), slices=slices.pop(), subjects=subjects.pop())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = args.out or os.path.join(args.root, "docs", "figures")
    v = curve(args.root)

    fig, ax = canvas(92, 62, inch_width=9.2)

    ax.text(3.2, 58.4, "Where in the stack the result changes. Where it does is not anatomy.",
            fontsize=SCALE["display"], fontweight="bold", color=INK, va="center")
    ax.text(3.2, 55.0, "The linear arm's own curve, 61 stored positions, every position holding "
            "the same slices from the same people.", fontsize=SCALE["body"], color=MUTED,
            va="center")

    # ---- the index strip, with the absence drawn on it
    ax.text(3.2, 50.4, "the stored index", fontsize=SCALE["title"], fontweight="bold",
            color=INK, va="center")
    x0, x1, y = 8.0, 88.0, 46.4
    ax.plot([x0, x1], [y, y], color=RULE, linewidth=2.2, solid_capstyle="butt", zorder=1)
    for p in v["pos"]:
        xx = x0 + (x1 - x0) * (p - 100) / 60.0
        ax.plot([xx, xx], [y - 0.9, y + 0.9], color=NAVY, linewidth=0.9, alpha=0.6, zorder=2)
    ax.text(x0, y - 2.6, "100", fontsize=SCALE["label"], color=MUTED, ha="center", va="center")
    ax.text(x1, y - 2.6, "160", fontsize=SCALE["label"], color=MUTED, ha="center", va="center")

    # the measured spread: the same index lands this far apart across people
    ax.add_patch(FancyBboxPatch((x0 + (x1 - x0) * 0.30, y + 1.6), (x1 - x0) * 0.45, 2.6,
                                boxstyle="round,pad=0,rounding_size=0.5", facecolor="#ffffff",
                                edgecolor=AMBER_EDGE, linewidth=1.0, linestyle=(0, (3, 2)),
                                zorder=4))
    ax.text(x0 + (x1 - x0) * 0.30 + 1.0, y + 2.9,
            "30 to 35 indices of spread between people: same index, different place",
            fontsize=SCALE["footer"], color=AMBER_INK, va="center", zorder=5)
    ax.plot([x0 + 2.0], [y - 4.4], marker="x", markersize=6.6, color=REF,
            markeredgewidth=1.6, zorder=6)
    ax.text(x0 + 3.4, y - 4.4,
            "no anatomical claim: the two-scan comparison is withheld, so the mapping is not made here",
            fontsize=SCALE["label"], color=REF, va="center")

    # ---- the paired gap by position
    ax.text(3.2, 34.2, "the split's effect at each position", fontsize=SCALE["title"],
            fontweight="bold", color=INK, va="center")
    px, py0, py1 = 12.0, 20.0, 32.0
    ax.plot([px, 88.0], [py0, py0], color=RULE, linewidth=1.0)
    lo_d, hi_d = 0.0, 0.16

    def sx(p):
        return px + (88.0 - px) * (p - 100) / 60.0

    def sy(val):
        return py0 + (py1 - py0) * (val - lo_d) / (hi_d - lo_d)

    xs = [sx(p) for p in v["pos"]]
    ax.fill_between(xs, [sy(a) for a in v["lo"]], [sy(b) for b in v["hi"]],
                    color=NAVY, alpha=0.12, linewidth=0, zorder=2)
    ax.plot(xs, [sy(d) for d in v["diff"]], color=NAVY, linewidth=1.6, zorder=3)
    for idx, label in ((v["i_lo"], "+0.055 at 160"), (v["i_hi"], "+0.147 at 120")):
        ax.plot([xs[idx]], [sy(v["diff"][idx])], marker="o", markersize=4.6, color=NAVY, zorder=5)
        low = idx == v["i_lo"]
        ax.text(xs[idx] + (-1.4 if low else 0.0), sy(v["diff"][idx]) + (-2.4 if low else 1.6),
                label, fontsize=SCALE["label"], color=INK,
                ha="right" if low else "center", va="center")
    ax.text(px - 1.0, sy(0.0), "0", fontsize=SCALE["label"], color=MUTED, ha="right", va="center")
    ax.text(px - 1.0, sy(0.16), "0.16", fontsize=SCALE["label"], color=MUTED, ha="right", va="center")
    ax.text(3.2, 17.6, f"paired difference in subject accuracy, slice-random minus grouped, with "
            f"its interval at every position: all {v['n']} of {v['n']} exclude zero",
            fontsize=SCALE["label"], color=MUTED, va="center")

    # ---- support, and what is quoted rather than drawn
    ax.text(3.2, 13.6, f"every position holds {v['slices']:,} slices from {v['subjects']} subjects, "
            "so the curve is like for like along its whole length", fontsize=SCALE["label"],
            color=MUTED, va="center")

    ax.add_patch(FancyBboxPatch((3.2, 5.4), 45.0, 5.6, boxstyle="round,pad=0,rounding_size=0.6",
                                facecolor="#ffffff", edgecolor=AMBER_EDGE, linewidth=1.0,
                                linestyle=(0, (3, 2)), zorder=3))
    ax.text(4.2, 9.2, "quoted, not drawn", fontsize=SCALE["label"], color=AMBER_INK,
            fontweight="bold", va="center", zorder=4)
    ax.text(4.2, 7.0, "the CNN sweep's 16-position curve: its aggregate table is in the run "
            "archive", fontsize=SCALE["footer"], color=MUTED, va="center", zorder=4)

    ax.text(52.0, 9.6, "The split moves 10.4 accuracy points and 32.9", fontsize=SCALE["label"],
            color=INK, va="center")
    ax.text(52.0, 7.8, "balanced-accuracy points on this export.", fontsize=SCALE["label"],
            color=INK, va="center")
    ax.text(52.0, 5.9, "Position, same measure: +0.055 to +0.147 across the 61", fontsize=SCALE["footer"],
            color=MUTED, va="center")
    ax.text(52.0, 4.4, "positions, mean +0.101.", fontsize=SCALE["footer"], color=MUTED, va="center")

    rule(ax, 3.2, 88.8, 3.4, color=RULE, width=1.0)
    ax.text(3.2, 1.4, "How it was measured  ·  Trace the result", fontsize=SCALE["footer"],
            color=NAVY, va="center")
    ax.text(88.8, 1.4, "results/slice_position.csv  ·  claim rows P02 to P05, P19",
            fontsize=SCALE["footer"], color=MUTED, va="center", ha="right")

    for p in save(fig, out, "fig_task2_position", facecolor=GROUND):
        print("wrote", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
