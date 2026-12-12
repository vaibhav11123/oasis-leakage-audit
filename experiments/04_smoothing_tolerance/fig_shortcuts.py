#!/usr/bin/env python3
"""Deeper page 4: the shortcut sheet, and the baselines it is compared against.

Reads
  claim_table.csv   (V05, V06: the intensity control's score change; N23, N24: the baselines)

Writes, under docs/figures/
  fig_shortcut_sheet.png/.svg       original, intervention, difference, score change
  fig_shortcut_baselines.png/.svg   the matched-cohort baselines, and what backs them

Both canvases draw schematics, never a scan. Where an intervention in the page's own
design has no claim row and no script behind it, the canvas says so rather than drawing
a panel that implies a result.
"""
import argparse
import csv
import os
import sys

import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style as S  # noqa: E402

COLS = ["original", "intervention", "difference", "score change"]
ROWS = ["border edit", "mask", "intensity control (Gaussian blur)"]


def load(root):
    with open(os.path.join(root, "claims", "claim_table.csv"), newline="") as fh:
        return {r["claim_id"]: r for r in csv.DictReader(fh)}


def tile(ax, x, y, w, h, edge, face="white", lw=0.9, rings=0, label=""):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.5",
                                facecolor=face, edgecolor=edge, linewidth=lw))
    ax.add_patch(Ellipse((x + w / 2, y + h / 2), w * 0.6, h * 0.7, facecolor="none",
                         edgecolor=edge, linewidth=0.7, alpha=0.6))
    for i in range(rings):
        ax.add_patch(Ellipse((x + w / 2, y + h / 2), w * (0.6 + 0.09 * (i + 1)),
                             h * (0.7 + 0.09 * (i + 1)), facecolor="none",
                             edgecolor=edge, linewidth=0.6, alpha=0.28))
    if label:
        ax.text(x + w / 2, y - 2.2, label, fontsize=5.8, color=S.MUTED, ha="center")


def sheet(root, out):
    C = load(root)
    v5, v6 = C["V05"], C["V06"]
    for row, want in ((v5, ("0.950", "0.495")), (v6, ("0.957", "0.423"))):
        for w in want:
            assert w in row["estimate"], (w, row["estimate"])

    fig = plt.figure(figsize=(9.6, 5.0))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(2, 95.5, "The shortcut sheet: what was run, and what was only declared",
            fontsize=13, fontweight="bold", color=S.INK)
    ax.text(2, 90.6,
            "four columns in the page's own design · one row carries a measurement, two "
            "carry none · every panel is a schematic, not a scan",
            fontsize=7.2, color=S.MUTED)

    x0, w = 17.0, 17.6
    for c, name in enumerate(COLS):
        ax.text(x0 + c * (w + 2.2) + w / 2, 85.0, name, fontsize=7.0, color=S.INK,
                fontweight="bold", ha="center")

    tops = [78.0, 58.0, 38.0]
    for r, name in enumerate(ROWS):
        ax.text(2, tops[r] - 7.0, name, fontsize=7.0, color=S.INK, fontweight="bold")
        if r < 2:
            ax.add_patch(FancyBboxPatch((x0, tops[r] - 14.5), 4 * w + 3 * 2.2, 13.0,
                                        boxstyle="round,pad=0,rounding_size=0.6",
                                        facecolor="#fbfbfc", edgecolor=S.FAINT, lw=0.9))
            ax.text(x0 + (4 * w + 3 * 2.2) / 2, tops[r] - 8.4,
                    "declared in the page's design, not run: no claim row, no script, "
                    "no output in the tree",
                    fontsize=7.0, color=S.MUTED, ha="center", style="italic")

    y = tops[2] - 14.5
    tile(ax, x0, y, w, 12.5, S.FAINT, label="one slice, schematic")
    tile(ax, x0 + w + 2.2, y, w, 12.5, S.TRAIN, rings=3, label="blurred, sigma 6")
    tile(ax, x0 + 2 * (w + 2.2), y, w, 12.5, S.BAL, rings=3, label="the change it makes")

    xs = x0 + 3 * (w + 2.2)
    ax.text(xs, y + 10.0, "wrong-label transfer", fontsize=6.4, color=S.MUTED)
    ax.text(xs, y + 6.4, f"brain-interior  {v5['estimate'].split(',')[0].split()[-3]} → "
                         f"{v5['estimate'].split(',')[0].split()[-1]}", fontsize=6.6,
            color=S.INK)
    ax.text(xs, y + 2.6, f"full frame  {v6['estimate'].split(',')[0].split()[-3]} → "
                         f"{v6['estimate'].split(',')[0].split()[-1]}", fontsize=6.6,
            color=S.INK)
    ax.text(xs, y - 2.0, "unseen-person AUROC: minus 0.0111 brain-interior, minus 0.0095 "
                         "full frame", fontsize=6.0, color=S.MUTED)

    ax.text(2, 12.0, "READ THIS SHEET AS A SCOPE STATEMENT", fontsize=6.6, color=S.MUTED,
            fontweight="bold")
    ax.text(2, 6.0,
            "the audit ran one of the three interventions in its own design. Border edits and "
            "masks have no claim row and no run behind them, so no score change is shown for "
            "either; the column stays empty rather than borrowing the intensity result.",
            fontsize=6.6, color=S.INK)

    S.footer(fig, "Data: claim_table.csv V05, V06 (the intensity control). The two empty rows "
                  "are empty because nothing backs them. No patient image is shown.", y=0.0)
    png, svg = S.save(fig, out, "fig_shortcut_sheet")
    print("wrote", png)
    print("wrote", svg)


def baselines(root, out):
    C = load(root)
    n23, n24 = C["N23"], C["N24"]
    sim = float(n23["estimate"].split(",")[0])
    base = 0.707
    assert "0.725" in n23["estimate"]
    assert "0.693 against 0.707" in n24["estimate"]
    assert "0.721 against 0.707" in n24["estimate"]

    fig = plt.figure(figsize=(9.4, 4.3))
    ax = fig.add_axes([0.085, 0.30, 0.34, 0.48])
    labels = ["similarity rule\n(N23)", "majority baseline\n(N24)"]
    vals = [sim, base]
    bars = ax.bar(range(2), vals, color=[S.TRAIN, S.FAINT], width=0.5, edgecolor="none")
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.006, f"{v:.3f}", fontsize=7.2,
                ha="center", color=S.INK)
    ax.set_xticks(range(2))
    ax.set_xticklabels(labels, fontsize=6.6)
    ax.set_xlim(-0.6, 1.6)
    ax.set_ylim(0.60, 0.76)
    ax.set_ylabel("out-of-sample accuracy", fontsize=7)
    ax.tick_params(axis="y", labelsize=6.6)
    S.clean(ax, grid_axis="y")

    fig.text(0.012, 0.945, "The baselines: two that are real, two that are only declared",
             fontsize=13, fontweight="bold", color=S.INK)
    fig.text(0.012, 0.888,
             "matched-cohort comparison, 140 people split in half · can a rule that sees no "
             "image predict which people flip?",
             fontsize=7.4, color=S.MUTED)

    fig.text(0.50, 0.72, "PLOTTED, BECAUSE SOMETHING COMPUTES THEM", fontsize=6.6,
             color=S.MUTED, fontweight="bold")
    fig.text(0.50, 0.62,
             "the similarity rule: 0.725, sensitivity 0.729, specificity 0.721,\n"
             "confusion 102 / 39 / 38 / 101, permutation p below 0.0005, fixed\n"
             "before any per-subject outcome was computed (N23)",
             fontsize=6.6, color=S.INK, linespacing=1.5)
    fig.text(0.50, 0.50,
             "the majority baseline: 0.707, the rate a rule that always guesses\n"
             "the common outcome reaches on the same split (N24)",
             fontsize=6.6, color=S.INK, linespacing=1.5)

    fig.text(0.50, 0.37, "NOT PLOTTED, BECAUSE NOTHING DOES", fontsize=6.6,
             color=S.MUTED, fontweight="bold")
    fig.text(0.50, 0.27,
             "the near-tie rule and the low-confidence rule are named in N24 with\n"
             "no script and no output behind them: 0.693 and 0.721 exist only in\n"
             "the claim table and the write-up, so neither is drawn here",
             fontsize=6.6, color=S.BAL, linespacing=1.5)
    fig.text(0.50, 0.13,
             "age and nWBV, which the page's design names, appear nowhere in\n"
             "claim_table.csv at all, so no baseline exists for them either",
             fontsize=6.6, color=S.MUTED, linespacing=1.5)

    S.footer(fig, "Data: claim_table.csv N23 (similarity rule), N24 (the majority baseline, "
                  "and the two covariate rules it records as computed by nothing).", y=0.0)
    png, svg = S.save(fig, out, "fig_shortcut_baselines")
    print("wrote", png)
    print("wrote", svg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = args.out or os.path.join(args.root, "docs", "figures")
    sheet(args.root, out)
    baselines(args.root, out)


if __name__ == "__main__":
    main()
