#!/usr/bin/env python3
"""The acquisition crossover: which training scan the decision follows.

Companion to `fig_frozen_scan.py`, in the same visual language. One person has two
training acquisitions, A and B, carrying conflicting labels, and one held-out
acquisition C that never changes. The readout answers with the label of the training
scan nearest to C, so the answer flips where the two distances cross: the two bars in
each row are those distances, drawn one against the other.

This is the readout's own rule, not a measurement of this cohort: 1-NN takes the
nearest scan's label by definition, and the delivered run holds no per-acquisition
distances, so where the crossover falls for these people is not measured here. The
figure says that on its face rather than implying a result.

    python3 experiments/03_wrong_label_adoption/fig_acquisition_crossover.py --root .

Writes docs/figures/fig_acquisition_crossover.png and .pdf.
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fig_frozen_scan import (  # noqa: E402
    GROUND, INK, MUTED, NAVY, RULE, TILE_EDGE, label_tag, scan_tile,
)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "text.color": INK,
    "figure.dpi": 110,
    "savefig.dpi": 220,
})

A_X, B_X, C_X = 12.0, 21.0, 33.0
BAR_X0, BAR_MAX = 42.0, 10.5


def claims(root):
    with open(os.path.join(root, "claims", "claim_table.csv"), newline="") as fh:
        return {r["claim_id"]: r for r in csv.DictReader(fh)}


def numbers(rows):
    n14 = rows["N14"]["estimate"]
    targeted = int(re.search(r"(\d+) targeted", n14).group(1))
    pairs = int(re.search(r"(\d+) disjoint pairs", n14).group(1))
    parts = [p.strip() for p in rows["N15"]["estimate"].split("/")]
    assert float(parts[0]) == 1.0 and float(parts[1]) == 0.0
    return dict(targeted=targeted, pairs=pairs)


def case_row(ax, yc, a_near, v):
    """A and B carry different labels; the nearer one sets the answer."""
    for x, name, tag, changed in ((A_X, "training scan A", "class A", False),
                                  (B_X, "training scan B", "class B", True)):
        scan_tile(ax, x, yc, 4.6, edge=TILE_EDGE, edge_w=0.9)
        label_tag(ax, x, yc - 5.0, tag, changed, width=7.0, size=6.6)
        ax.text(x, yc + 4.6, name, fontsize=6.9, color=MUTED, ha="center", va="center")

    scan_tile(ax, C_X, yc, 6.8, edge=NAVY, edge_w=1.7)
    ax.text(C_X, yc + 4.6, "FIXED TEST SCAN", fontsize=6.9, color=NAVY,
            ha="center", va="center", fontweight="bold")

    # the two distances, one against the other
    near_len, far_len = BAR_MAX * 0.40, BAR_MAX * 0.92
    bars = ((A_X, near_len if a_near else far_len, a_near),
            (B_X, far_len if a_near else near_len, not a_near))
    for i, (x, length, is_near) in enumerate(bars):
        y = yc + 1.5 - i * 3.0
        ax.plot([BAR_X0, BAR_X0 + length], [y, y], color=NAVY if is_near else "#b8b4a9",
                linewidth=3.2 if is_near else 2.2, solid_capstyle="round", zorder=3)
        ax.text(BAR_X0 - 1.4, y, "A" if x == A_X else "B", fontsize=7.0, color=MUTED,
                ha="right", va="center")
        ax.text(BAR_X0 + length + 1.0, y, "nearer" if is_near else "farther",
                fontsize=6.6, color=MUTED, ha="left", va="center")
    ax.text(BAR_X0, yc + 4.6, "distance to the held-out scan", fontsize=6.9,
            color=MUTED, ha="left", va="center")

    answer = "predicts class A" if a_near else "predicts class B"
    why = ("A is the nearer scan, so its label is the answer" if a_near
           else "B is the nearer scan, so its label is the answer")
    ax.text(60.0, yc + 2.6, answer, fontsize=9.4, color=INK, va="center")
    ax.text(60.0, yc + 0.4, why, fontsize=7.2, color=MUTED, va="center")
    ax.text(60.0, yc - 1.8, f"same {v['targeted']} people, same held-out scan",
            fontsize=6.9, color=MUTED, va="center")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = args.out or os.path.join(args.root, "docs", "figures")
    os.makedirs(out, exist_ok=True)

    v = numbers(claims(args.root))

    fig = plt.figure(figsize=(9.2, 5.4))
    fig.patch.set_facecolor(GROUND)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 92)
    ax.set_ylim(0, 54)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text(3.2, 50.4,
            "When the two training scans disagree, the nearer one decides.",
            fontsize=12.6, fontweight="bold", color=INK, va="center")
    ax.text(3.2, 47.2,
            "The readout answers with the label of the training scan closest to the held-out "
            "acquisition. The answer flips where the two distances cross.",
            fontsize=8.4, color=MUTED, va="center")

    ax.plot([3.2, 88.8], [43.6, 43.6], color=RULE, linewidth=1.0)
    case_row(ax, 31.0, a_near=True, v=v)
    ax.plot([3.2, 88.8], [22.4, 22.4], color=RULE, linewidth=1.0)
    case_row(ax, 14.0, a_near=False, v=v)

    ax.text(3.2, 5.4,
            "The readout's rule, not a measurement of this cohort: the delivered run holds no "
            "per-acquisition distances, so where the crossover falls is not measured here.",
            fontsize=6.9, color=MUTED, va="center")
    ax.text(3.2, 3.2,
            f"{v['pairs']} matched pairs, {v['targeted']} targeted  ·  1-NN, cosine similarity on "
            "16×32×32 features, nothing fitted",
            fontsize=6.9, color=MUTED, va="center")
    ax.text(3.2, 1.4, "How it was measured  ·  Trace the result", fontsize=6.9,
            color=NAVY, va="center")

    for ext in ("png", "pdf"):
        path = os.path.join(out, f"fig_acquisition_crossover.{ext}")
        fig.savefig(path, facecolor=GROUND, dpi=220)
        print("wrote", path)
    plt.close(fig)
    return 0


if __name__ == "__main__":
    sys.exit(main())
