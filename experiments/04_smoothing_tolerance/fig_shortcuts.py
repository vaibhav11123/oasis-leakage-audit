#!/usr/bin/env python3
"""Deeper page 4: the shortcut sheet, and the baselines it is compared against.

Reads
  claim_table.csv   (V05, V06: the intensity control; N23, N24: the baselines)

Writes, under docs/figures/
  fig_shortcut_sheet.png/.pdf       original, intervention, difference, score change
  fig_shortcut_baselines.png/.pdf   the matched-cohort baselines, and what backs them

Both canvases use the shared figure language (figstyle): one type scale, one baseline
step, dashed amber for something declared but not run, and a red cross where a reader
would otherwise fill the space with an assumption.

Where an intervention in the page's own design has no claim row and no script behind it,
the row is drawn as an absence rather than as an empty panel, because an empty panel
reads as a missing result and an absence reads as a finding.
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
    AMBER, AMBER_EDGE, AMBER_INK, FRAME, GROUND, INK, MUTED, NAVY, RULE, SCALE, TILE_EDGE,
    canvas, footer, rule, save, scan_tile,
)

COLS = ["original", "intervention", "difference", "score change"]
ROWS = ["border edit", "mask", "intensity control (Gaussian blur)"]
RED = "#b3261e"


def load(root):
    with open(os.path.join(root, "claims", "claim_table.csv"), newline="") as fh:
        return {r["claim_id"]: r for r in csv.DictReader(fh)}


def absent_box(ax, x0, y0, w, h, text):
    """The same device as the other figures: dashed amber, meaning declared and not run."""
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0,rounding_size=0.6",
                                facecolor="none", edgecolor=AMBER_EDGE, linewidth=1.0,
                                linestyle=(0, (4, 3)), zorder=2))
    ax.plot([x0 + 2.2], [y0 + h / 2.0], marker="x", markersize=6.6, color=RED,
            markeredgewidth=1.6, zorder=6)
    ax.text(x0 + 3.6, y0 + h / 2.0, text, fontsize=SCALE["label"], color=AMBER_INK,
            va="center", zorder=6)


def sheet(root, out):
    C = load(root)
    v5, v6, v9 = C["V05"], C["V06"], C["V09"]
    for row, want in ((v5, ("0.950 to 0.495", "minus 0.0111")),
                      (v6, ("0.957 to 0.423", "minus 0.0095"))):
        for w in want:
            assert w in row["estimate"], (w, row["estimate"][:120])
    assert "0.02" in v9["estimate"] and "0.05" in v9["estimate"], v9["estimate"][:120]

    fig, ax = canvas(92.0, 80.0)

    ax.text(2, 75.2, "One of three interventions was run. The other two were declared.",
            fontsize=SCALE["display"], fontweight="bold", color=INK, va="center")
    ax.text(2, 71.2, "the page's own four-column sheet · sigma 6, 81 pairs, 162 evaluation "
            "subjects · every panel is a schematic, not a scan",
            fontsize=SCALE["body"], color=MUTED, va="center")

    x0, w, gap = 24.0, 15.0, 2.0
    for c, name in enumerate(COLS):
        ax.text(x0 + c * (w + gap), 66.0, name, fontsize=SCALE["label"], color=INK,
                fontweight="bold", va="center")

    for i, name in enumerate(ROWS[:2]):
        yc = 57.6 - i * 12.0
        ax.text(2, yc, name, fontsize=SCALE["title"], color=INK, va="center")
        absent_box(ax, x0, yc - 4.0, 4 * w + 3 * gap, 8.0,
                   "declared in the page's design, not run: no claim row, no script, "
                   "no output in the tree")

    yc = 31.6
    ax.text(2, yc, ROWS[2], fontsize=SCALE["title"], color=INK, va="center")

    ty, ts, cy = 24.6, 7.6, 29.9
    scan_tile(ax, x0 + w / 2, cy, ts)
    ax.text(x0 + w / 2, ty - 2.0, "one slice, schematic", fontsize=SCALE["label"],
            color=MUTED, ha="center", va="center")
    # the blur: the same silhouette, its edge spread over widening passes at falling
    # opacity. Same size, no scaling, so it reads as a defocused brain and not a bigger one.
    bx = x0 + (w + gap) + w / 2
    scan_tile(ax, bx, cy, ts, alpha=0.6)
    for width, alpha in ((2.4, 0.30), (4.2, 0.18), (6.0, 0.10)):
        scan_tile(ax, bx, cy, ts, face="none", edge_w=width, alpha=alpha, frame=False)
    ax.text(x0 + (w + gap) + w / 2, ty - 2.0, "blurred, sigma 6", fontsize=SCALE["label"],
            color=MUTED, ha="center", va="center")
    scan_tile(ax, x0 + 2 * (w + gap) + w / 2, cy, ts, edge=AMBER_EDGE, edge_w=1.1,
              face=AMBER, alpha=0.45)
    ax.text(x0 + 2 * (w + gap) + w / 2, ty - 2.0, "the change it makes", fontsize=SCALE["label"],
            color=MUTED, ha="center", va="center")

    xs = x0 + 3 * (w + gap)
    lines = [
        ("wrong-label transfer", MUTED),
        ("brain interior   0.950 to 0.495", INK),
        ("full frame        0.957 to 0.423", INK),
        ("unseen-person AUROC", MUTED),
        ("brain interior   -0.0111", INK),
        ("full frame        -0.0095", INK),
    ]
    for j, (text, colour) in enumerate(lines):
        ax.text(xs, ty + 10.0 - j * 1.9, text, fontsize=SCALE["footer"], color=colour,
                va="center")

    rule(ax, 2, 90, 20.6)
    prose = [
        "Read this sheet as a scope statement: the audit ran one of the three interventions in "
        "its own design. Border edits and masks have no claim row",
        "and no run behind them, so no score change is shown for either.",
        "Heavy smoothing removes most of the transfer: 0.950 to 0.495 on the brain interior. "
        "Unseen-person AUROC changes by -0.0111, interval -0.0550 to +0.0315,",
        "so the data admit a loss of up to 0.055. Preservation needs a tolerance that wide and "
        "none in the tree is: the question is open, not answered.",
        "The brain mask is an average of repeat acquisitions from one session, so the held-out "
        "scan may have entered it: the interior effect size is provisional",
        "until that trace lands.",
    ]
    for j, text in enumerate(prose):
        ax.text(2, 18.6 - j * 1.9, text, fontsize=SCALE["footer"], color=INK, va="center")

    footer(ax, 2, 6.4, "claim_table.csv V05, V06, V09")
    footer(ax, 90, 6.4, "claims/claim_table.csv · rows V05, V06, V09", ha="right")
    return save(fig, out, "fig_shortcut_sheet")


def baselines(root, out):
    C = load(root)
    n23, n24 = C["N23"], C["N24"]
    assert "0.725" in n23["estimate"], n23["estimate"][:120]
    assert "0.693 against 0.707" in n24["estimate"], n24["estimate"][:160]
    assert "0.721 against 0.707" in n24["estimate"], n24["estimate"][:160]
    sim, base = 0.725, 0.707

    fig, ax = canvas(92.0, 54.0)

    ax.text(2, 49.2, "Two baselines are drawn because two are computed.",
            fontsize=SCALE["display"], fontweight="bold", color=INK, va="center")
    ax.text(2, 45.4, "matched-cohort comparison, 140 people split in half · can a rule that "
            "sees no image predict which people flip?",
            fontsize=SCALE["body"], color=MUTED, va="center")

    axb = fig.add_axes([8 / 92, 12 / 54, 32 / 92, 26 / 54])
    axb.set_facecolor(GROUND)
    bars = axb.bar([0, 1], [sim, base], width=0.46,
                   color=[NAVY, "#ffffff"], edgecolor=[NAVY, MUTED], linewidth=[0.0, 1.1],
                   zorder=3)
    for b, v in zip(bars, [sim, base]):
        axb.text(b.get_x() + b.get_width() / 2, v + 0.0018, f"{v:.3f}",
                 fontsize=SCALE["label"], ha="center", va="bottom", color=INK)
    axb.set_xlim(-0.62, 1.62)
    axb.set_ylim(0.66, 0.75)
    axb.set_yticks([0.66, 0.68, 0.70, 0.72, 0.74])
    axb.set_xticks([0, 1])
    axb.set_xticklabels(["similarity rule", "majority baseline"], fontsize=SCALE["label"])
    for s in ("top", "right"):
        axb.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        axb.spines[s].set_color(RULE)
    axb.tick_params(axis="both", labelsize=SCALE["label"], colors=MUTED, length=0)
    axb.grid(axis="y", color=RULE, linewidth=0.8, zorder=0)
    axb.set_axisbelow(True)
    axb.set_ylabel("out-of-sample accuracy", fontsize=SCALE["label"], color=MUTED)

    tx = 46.0
    ax.text(tx, 38.6, "PLOTTED, BECAUSE SOMETHING COMPUTES THEM", fontsize=SCALE["footer"],
            color=MUTED, fontweight="bold", va="center")
    ax.text(tx, 34.6, "the similarity rule 0.725: sensitivity 0.729, specificity 0.721,",
            fontsize=SCALE["footer"], color=INK, va="center")
    ax.text(tx, 32.7, "confusion 102 / 39 / 38 / 101, permutation p below 0.0005,",
            fontsize=SCALE["footer"], color=INK, va="center")
    ax.text(tx, 30.8, "fixed before any per-subject outcome was computed (N23)",
            fontsize=SCALE["footer"], color=INK, va="center")
    ax.text(tx, 27.9, "the majority baseline 0.707: the rate of always guessing the",
            fontsize=SCALE["footer"], color=INK, va="center")
    ax.text(tx, 26.0, "common outcome on the same split (N24)",
            fontsize=SCALE["footer"], color=INK, va="center")

    ax.add_patch(FancyBboxPatch((tx - 1.6, 12.4), 44.0, 11.4,
                                boxstyle="round,pad=0,rounding_size=0.6",
                                facecolor="none", edgecolor=AMBER_EDGE, linewidth=1.0,
                                linestyle=(0, (4, 3)), zorder=2))
    ax.text(tx, 21.6, "NAMED, NOT DRAWN", fontsize=SCALE["footer"], color=AMBER_INK,
            fontweight="bold", va="center")
    ax.text(tx, 19.0, "the near-tie rule 0.693 and the low-confidence rule 0.721 have no",
            fontsize=SCALE["footer"], color=AMBER_INK, va="center")
    ax.text(tx, 17.1, "script and no output in the tree: they exist only in the claim table",
            fontsize=SCALE["footer"], color=AMBER_INK, va="center")
    ax.text(tx, 15.2, "and the write-up, so no bar is drawn for either",
            fontsize=SCALE["footer"], color=AMBER_INK, va="center")

    ax.plot([tx - 0.2], [9.6], marker="x", markersize=6.6, color=RED, markeredgewidth=1.6,
            zorder=6)
    ax.text(tx + 1.2, 9.6, "age and nWBV, which the page's design names, appear nowhere",
            fontsize=SCALE["footer"], color=RED, va="center")
    ax.text(tx + 1.2, 7.7, "in claim_table.csv, so no baseline exists for them either",
            fontsize=SCALE["footer"], color=RED, va="center")

    footer(ax, 2, 4.2, "claim_table.csv N23, N24")
    footer(ax, 90, 4.2, "claims/claim_table.csv · rows N23, N24", ha="right")
    return save(fig, out, "fig_shortcut_baselines")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = args.out or os.path.join(args.root, "docs", "figures")
    for path in sheet(args.root, out) + baselines(args.root, out):
        print("wrote", path)


if __name__ == "__main__":
    main()
