#!/usr/bin/env python3
"""The page-one two-by-two, drawn for a page rather than for a screen.

The overview canvas `fig1_split_and_cells` is 7.5 inches wide with a 7pt type scale: at the width
a three-page document can give it, its labels fall to about three points, which is not readable on
paper. This draws the same four cells and the same two inflations at a size that is: three and a
half inches wide, type at 8 to 12 points, no grids and no secondary strip.

Reads claim_table.csv only. Writes docs/figures/fig_page1_two_by_two.png/.pdf.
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
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "02_accuracy_cancellation"))
import style as S  # noqa: E402


def load(root):
    with open(os.path.join(root, "claims", "claim_table.csv"), newline="") as fh:
        return {r["claim_id"]: r for r in csv.DictReader(fh)}


def num(row):
    return float(re.search(r"[-+]?\d+(?:\.\d+)?", row["estimate"]).group(0))


def rng(row):
    m = re.search(r"(\d+\.\d+)\s*-\s*(\d+\.\d+)", row["interval"])
    return "%s, %s" % (m.group(1), m.group(2)) if m else ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    a = ap.parse_args()
    C = load(a.root)

    fig = plt.figure(figsize=(3.6, 2.35), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 65)
    ax.axis("off")

    ax.text(50, 60, "347 people, the same slices, two ways to split them", fontsize=8.4,
            ha="center", color=S.INK, fontweight="bold")
    ax.text(50, 53.5, "all 347 share a slice with their own fold's training set when split by image; "
                      "0 of 347 when split by person",
            fontsize=6.4, ha="center", color=S.MUTED)

    for x, label, colour in ((30, "split by image", S.TRAIN), (76, "split by person", S.TEST)):
        ax.text(x, 44, label, fontsize=8.0, ha="center", color=colour, fontweight="bold")

    rows = (("accuracy", "L01", "L03", 33), ("balanced accuracy", "L02", "L04", 17))
    for label, left, right, y in rows:
        ax.text(1.5, y + 3.2, label.replace(" ", "\n"), fontsize=6.2, ha="left", va="center",
                color=S.INK, linespacing=1.15)
        for x, cid, colour in ((30, left, S.ACC), (76, right, S.BAL)):
            ax.add_patch(FancyBboxPatch((x - 12.5, y - 1), 25, 9,
                                        boxstyle="round,pad=0.3,rounding_size=1.2",
                                        facecolor="white", edgecolor=S.FAINT, linewidth=0.8))
            ax.text(x, y + 5.6, "%.3f" % num(C[cid]), fontsize=12.0, ha="center",
                    color=colour, fontweight="bold")
            ax.text(x, y + 2.0, "[%s]" % rng(C[cid]), fontsize=6.0, ha="center", color=S.MUTED)
        gap = num(C["L10" if label == "accuracy" else "L11"])
        ax.add_patch(FancyArrowPatch((43, y + 3.5), (62, y + 3.5), arrowstyle="-|>",
                                     mutation_scale=9, color=S.REF, linewidth=1.2))
        ax.text(52.5, y + 6.2, "+%.1f points" % gap, fontsize=7.0, ha="center", color=S.REF,
                fontweight="bold")

    ax.text(50, 6.0, "linear 16x16, patient level, five folds at one seed, fresh run; intervals "
                     "resample patients",
            fontsize=5.6, color=S.MUTED, ha="center")
    out = os.path.join(a.root, "docs", "figures")
    for ext in ("png", "pdf"):
        path = os.path.join(out, "fig_page1_two_by_two.%s" % ext)
        fig.savefig(path, dpi=300, facecolor="white", bbox_inches="tight", pad_inches=0.03)
        print(path)
    plt.close(fig)
    return 0


if __name__ == "__main__":
    sys.exit(main())
