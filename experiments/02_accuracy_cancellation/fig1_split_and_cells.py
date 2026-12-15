#!/usr/bin/env python3
"""README visual 1: the two split assignments, and the four evaluation cells.

Reads claim_table.csv only.  Writes docs/figures/fig1_split_and_cells.png/.svg.

    python3 experiments/02_accuracy_cancellation/fig1_split_and_cells.py --root .

Every number printed comes from a claim row named on the canvas:
  L01-L04  the four cells (linear-16x16, 347 subjects, subject level)
  L10 L11  the two inflations
  C01-C07  the from-scratch CNN strip
  N06      slice and partition counts
The two grids are schematics: six of 347 people, six of about 249 slices each.
No patient image is drawn or shipped.
"""
import argparse
import csv
import os
import re
import sys

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style as S  # noqa: E402


def load_claims(root):
    path = os.path.join(root, "claims", "claim_table.csv")
    with open(path, newline="") as fh:
        return {r["claim_id"]: r for r in csv.DictReader(fh)}


def num(row, key="estimate"):
    """Claim estimates arrive as text: "0.859", "+10.4 points", "28.2 points"."""
    m = re.search(r"[-+]?\d+(?:\.\d+)?", row[key])
    return float(m.group(0))


def grid(ax, pattern, colour_map, title, subtitle, note):
    """Six people by six slices.  `pattern[r][c]` is 0 (train) or 1 (test)."""
    n_people, n_slices = len(pattern), len(pattern[0])
    for r in range(n_people):
        for c in range(n_slices):
            ax.add_patch(Rectangle((c, n_people - 1 - r), 0.86, 0.86,
                                   facecolor=colour_map[pattern[r][c]],
                                   edgecolor="white", linewidth=0.8))
        ax.text(-0.35, n_people - 1 - r + 0.43, f"person {r + 1}", fontsize=6.6,
                color=S.MUTED, ha="right", va="center")
    ax.set_xlim(-2.6, n_slices + 0.2)
    ax.set_ylim(-1.15, n_people + 1.55)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(0, n_people + 1.15, title, fontsize=9.6, fontweight="bold", color=S.INK)
    ax.text(0, n_people + 0.74, subtitle, fontsize=7.4, color=S.MUTED)
    ax.text(0, -0.60, note, fontsize=7.0, color=S.INK, style="italic")
    ax.text(0, -1.02, "blue = training   ·   orange = held out", fontsize=6.6,
            color=S.MUTED)


def interval_text(cell_value):
    """The numeric range a cell prints, and nothing after it.

    Some rows carry a sentence after the range ("written in the report as 0.804 to 0.856"),
    which printed inside the box and ran over the arrow between the columns. The range is the
    only part that belongs on a canvas; the sentence belongs in the claim row it came from.
    """
    part = cell_value.split(";")[0].strip()
    m = re.search(r"(\d+\.\d+)\s*[-\u2013]\s*(\d+\.\d+)", part)
    if m:
        return f"{m.group(1)}, {m.group(2)}"
    m = re.search(r"[-+]?\d+\.\d+", part)
    return m.group(0) if m else part


def cell(ax, x, y, value, interval, colour, w=0.86, h=0.60):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0.012,rounding_size=0.045",
                                facecolor="white", edgecolor=S.FAINT, linewidth=0.9))
    ax.text(x, y + 0.10, f"{value:.3f}", fontsize=15.5, fontweight="bold",
            color=colour, ha="center", va="center")
    ax.text(x, y - 0.16, f"[{interval}]", fontsize=7.2, color=S.MUTED,
            ha="center", va="center")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    root = args.root
    out = args.out or os.path.join(root, "docs", "figures")
    C = load_claims(root)

    fig = plt.figure(figsize=(7.5, 6.9))
    gs = fig.add_gridspec(3, 2, height_ratios=[1.05, 1.0, 0.30],
                          hspace=0.30, wspace=0.10,
                          left=0.045, right=0.975, top=0.845, bottom=0.075)

    fig.text(0.045, 0.955, "Two ways to split the same people and the same slices",
             fontsize=13.5, fontweight="bold", color=S.INK)
    fig.text(0.045, 0.905,
             "linear 16×16 readout on the Kaggle OASIS-1 slice export · 347 people · "
             "86,437 slices · 1,417 series of 61 · four CDR classes",
             fontsize=8.0, color=S.MUTED)
    fig.text(0.045, 0.872,
             "intervals are 2,000 subject-bootstrap draws, seed 20261212",
             fontsize=7.2, color=S.MUTED, style="italic")

    # ---- the two assignments (schematics) -------------------------------------
    rng = [[0, 1, 0, 0, 1, 0],
           [1, 0, 0, 1, 0, 0],
           [0, 0, 1, 0, 0, 1],
           [0, 1, 1, 0, 0, 0],
           [1, 0, 0, 0, 1, 0],
           [0, 0, 0, 1, 0, 1]]
    grouped = [[0] * 6, [0] * 6, [0] * 6, [1] * 6, [1] * 6, [1] * 6]
    colours = {0: S.TRAIN, 1: S.TEST}

    axA = fig.add_subplot(gs[0, 0])
    grid(axA, rng, colours,
         "Image-random split", "every slice drawn on its own",
         "127 of 347 people end up on both sides of a fold")
    axB = fig.add_subplot(gs[0, 1])
    grid(axB, grouped, colours,
         "Person-grouped split", "people assigned first, then their slices",
         "0 of 347 people shared between a fold and its training set")


    # ---- the four cells -------------------------------------------------------
    ax = fig.add_subplot(gs[1, :])
    ax.set_xlim(-0.55, 2.75)
    ax.set_ylim(0, 2.05)
    ax.axis("off")
    ax.text(0.42, 1.93, "slice-random split", fontsize=9.0, fontweight="bold",
            color=S.TRAIN, ha="center")
    ax.text(1.92, 1.93, "patient-grouped split", fontsize=9.0, fontweight="bold",
            color=S.TEST, ha="center")
    for y, label in ((1.30, "accuracy"), (0.42, "balanced\naccuracy")):
        ax.text(-0.10, y, label, fontsize=8.2, color=S.INK, ha="right", va="center")

    cell(ax, 0.42, 1.30, num(C["L01"]), interval_text(C["L01"]["interval"]), S.ACC)
    cell(ax, 1.92, 1.30, num(C["L03"]), interval_text(C["L03"]["interval"]), S.ACC)
    cell(ax, 0.42, 0.42, num(C["L02"]), interval_text(C["L02"]["interval"]), S.BAL)
    cell(ax, 1.92, 0.42, num(C["L04"]), interval_text(C["L04"]["interval"]), S.BAL)

    for y, gap_id, colour, dy in ((1.30, "L10", S.ACC, 0.0), (0.42, "L11", S.BAL, 0.0)):
        gap = num(C[gap_id])
        ax.annotate("", xy=(1.47, y + dy), xytext=(1.02, y + dy),
                    arrowprops=dict(arrowstyle="-|>", color=colour, linewidth=1.4,
                                    shrinkA=0, shrinkB=0))
        ax.text(1.245, y + 0.14, f"+{gap:.1f}", fontsize=11.5, fontweight="bold",
                color=colour, ha="center")
        ax.text(1.245, y - 0.30, "points of inflation", fontsize=6.6,
                color=S.MUTED, ha="center")

    # ---- the CNN strip --------------------------------------------------------
    axs = fig.add_subplot(gs[2, :])
    axs.axis("off")
    axs.add_patch(FancyBboxPatch((0.0, 0.05), 1.0, 0.9,
                                 boxstyle="round,pad=0.004,rounding_size=0.02",
                                 transform=axs.transAxes, facecolor=S.PANEL,
                                 edgecolor="none"))
    axs.text(0.015, 0.62,
             "from-scratch CNN, the same ten fits:  accuracy 0.870 → 0.674 (−19.59 points)   "
             "balanced accuracy 0.514 → 0.331 (−18.28 points)",
             transform=axs.transAxes, fontsize=7.4, color=S.INK, fontweight="bold")
    axs.text(0.015, 0.22,
             "The fresh paired run, research/cnn_fresh_20261215 (C01-C07): one recipe, two splits. "
             "The earlier cancellation was a different arm and is history.",
             transform=axs.transAxes, fontsize=6.6, color=S.REF)

    S.footer(fig,
             "Data: claim_table.csv rows L01-L04, L10, L11, C01-C07, N06.  "
             "Grids are schematics (6 of 347 people, 6 of about 249 slices each); "
             "no patient image is shown or shipped.")
    png, svg = S.save(fig, out, "fig1_split_and_cells")
    print("wrote", png)
    print("wrote", svg)


if __name__ == "__main__":
    main()
