#!/usr/bin/env python3
"""README opening: who crosses the split, and what it does to the score.

Two grids of six schematic people. In the slice-random split every person's row holds
both training and evaluation slices, so the model can meet the same person twice; in
the patient-grouped split each row is wholly on one side. Beneath them, the measured
split by scoring-unit matrix: the four accuracy cells of the linear arm, with balanced
accuracy under each.

Every cell is read from claims/claim_table.csv (L01, L03, L05, L07 for accuracy; L02,
L04, L06, L08 for balanced accuracy; L10 and L11 for the two person-level gaps) and
asserted, so the figure fails rather than drifting.

    python3 experiments/01_four_cells/fig_split_grid.py --root .

Writes docs/figures/fig_split_grid.png and .pdf.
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
from matplotlib.patches import Rectangle

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                                "03_wrong_label_adoption"))
from figstyle import GROUND, INK, MUTED, NAVY, RULE, SCALE  # noqa: E402

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "text.color": INK,
    "figure.dpi": 110,
    "savefig.dpi": 220,
})

CELL, GAP = 1.15, 0.28
ROWS, COLS = 6, 8


def claims(root):
    with open(os.path.join(root, "claims", "claim_table.csv"), newline="") as fh:
        return {r["claim_id"]: r for r in csv.DictReader(fh)}


def cells(rows):
    out = {}
    for cid in ("L01", "L02", "L03", "L04", "L05", "L06", "L07", "L08"):
        r = rows[cid]
        out[cid] = dict(acc=float(r["estimate"]) if r["metric"] == "accuracy" else None,
                        bal=float(r["estimate"]) if r["metric"] == "balanced_accuracy" else None,
                        interval=r["interval"])
    acc_sr_slice, acc_sr_person = out["L05"]["acc"], out["L01"]["acc"]
    acc_pg_slice, acc_pg_person = out["L07"]["acc"], out["L03"]["acc"]
    bal_sr_slice, bal_sr_person = out["L06"]["bal"], out["L02"]["bal"]
    bal_pg_slice, bal_pg_person = out["L08"]["bal"], out["L04"]["bal"]
    gap_acc = float(re.search(r"([\d.]+) points", rows["L10"]["estimate"]).group(1))
    gap_bal = float(re.search(r"([\d.]+) points", rows["L11"]["estimate"]).group(1))
    assert (acc_sr_slice, acc_sr_person, acc_pg_slice, acc_pg_person) == (
        0.8329, 0.83, 0.7546, 0.7666), (acc_sr_slice, acc_sr_person, acc_pg_slice, acc_pg_person)
    assert (bal_sr_slice, bal_sr_person, bal_pg_slice, bal_pg_person) == (
        0.5417, 0.5279, 0.2997, 0.2736), (bal_sr_slice, bal_sr_person, bal_pg_slice, bal_pg_person)
    assert (gap_acc, gap_bal) == (6.34, 25.43), (gap_acc, gap_bal)
    return dict(
        slice_row=(acc_sr_slice, acc_pg_slice, bal_sr_slice, bal_pg_slice),
        person_row=(acc_sr_person, acc_pg_person, bal_sr_person, bal_pg_person),
        gap_acc=gap_acc, gap_bal=gap_bal)


def square(ax, x, y, filled):
    ax.add_patch(Rectangle((x, y), CELL, CELL,
                           facecolor=NAVY if filled else GROUND,
                           edgecolor=NAVY, linewidth=1.0, zorder=3))


def grid(ax, x0, y0, pattern, highlight):
    """pattern[row] = list of booleans, True where the slice is in training."""
    for r, row in enumerate(pattern):
        y = y0 + (ROWS - 1 - r) * (CELL + GAP)
        for c, filled in enumerate(row):
            square(ax, x0 + c * (CELL + GAP), y, filled)
        ax.text(x0 - 1.2, y + CELL / 2, f"person {r + 1}", fontsize=SCALE["label"], color=MUTED,
                ha="right", va="center")
    y_hi = y0 + (ROWS - 1 - highlight) * (CELL + GAP)
    ax.add_patch(Rectangle((x0 - 0.45, y_hi - 0.22), COLS * (CELL + GAP) - GAP + 0.9, CELL + 0.44,
                           facecolor="none", edgecolor="#b45309", linewidth=1.2,
                           linestyle=(0, (3, 2)), zorder=5))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = args.out or os.path.join(args.root, "docs", "figures")
    os.makedirs(out, exist_ok=True)

    v = cells(claims(args.root))

    fig = plt.figure(figsize=(9.2, 6.8))
    fig.patch.set_facecolor(GROUND)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 92)
    ax.set_ylim(0, 68)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text(3.2, 64.2, "Can the model see the same person twice?",
            fontsize=SCALE["display"], fontweight="bold", color=INK, va="center")
    ax.text(3.2, 60.8,
            "Slice-random puts one person on both sides of the split; patient-grouped never does.",
            fontsize=SCALE["body"], color=MUTED, va="center")

    # ---- the two grids -------------------------------------------------------
    sr = [[(r + c) % 3 != 0 for c in range(COLS)] for r in range(ROWS)]
    pg = [[r != 2 for _ in range(COLS)] for r in range(ROWS)]

    ax.text(9.0, 55.6, "slice-random split", fontsize=SCALE["title"], fontweight="bold",
            color=INK, va="center")
    ax.text(9.0, 53.4, "every person appears on both sides", fontsize=SCALE["label"],
            color=MUTED, va="center")
    grid(ax, 9.0, 42.6, sr, highlight=2)

    ax.text(52.0, 55.6, "patient-grouped split", fontsize=SCALE["title"], fontweight="bold",
            color=INK, va="center")
    ax.text(52.0, 53.4, "each person is wholly on one side", fontsize=SCALE["label"],
            color=MUTED, va="center")
    grid(ax, 52.0, 42.6, pg, highlight=2)

    # the legend: fill and outline, so the marking survives a printout
    ax.add_patch(Rectangle((9.0, 38.0), 1.15, 1.15, facecolor=NAVY, edgecolor=NAVY,
                           linewidth=1.0))
    ax.text(11.0, 38.6, "in training", fontsize=SCALE["label"], color=MUTED, va="center")
    ax.add_patch(Rectangle((21.0, 38.0), 1.15, 1.15, facecolor=GROUND, edgecolor=NAVY,
                           linewidth=1.0))
    ax.text(23.0, 38.6, "held out", fontsize=SCALE["label"], color=MUTED, va="center")
    ax.add_patch(Rectangle((31.0, 37.9), 1.6, 1.35, facecolor="none", edgecolor="#b45309",
                           linewidth=1.2, linestyle=(0, (3, 2))))
    ax.text(33.4, 38.6, "the person in question", fontsize=SCALE["label"], color=MUTED, va="center")

    ax.plot([3.2, 88.8], [35.6, 35.6], color=RULE, linewidth=1.0)

    # ---- the measured matrix -------------------------------------------------
    ax.text(3.2, 32.4, "What the split does to the score",
            fontsize=SCALE["title"], fontweight="bold", color=INK, va="center")
    ax.text(3.2, 30.0,
            "linear model on the Kaggle slice export, 347 subjects, 86,437 slices per partition",
            fontsize=SCALE["label"], color=MUTED, va="center")

    col_x = (30.0, 56.0)
    ax.text(col_x[0], 26.6, "slice-random", fontsize=SCALE["title"], color=INK, ha="center",
            va="center", fontweight="bold")
    ax.text(col_x[1], 26.6, "patient-grouped", fontsize=SCALE["title"], color=INK, ha="center",
            va="center", fontweight="bold")
    ax.plot([col_x[0] - 12, col_x[1] + 12], [24.9, 24.9], color=RULE, linewidth=1.0)

    row_specs = (
        ("score every slice", 21.2, v["slice_row"]),
        ("score every person", 13.2, v["person_row"]),
    )
    for label, y, (acc_sr, acc_pg, bal_sr, bal_pg) in row_specs:
        ax.text(3.2, y + 0.9, label, fontsize=SCALE["body"], color=INK, va="center")
        for x, acc, bal in ((col_x[0], acc_sr, bal_sr), (col_x[1], acc_pg, bal_pg)):
            ax.text(x, y + 1.4, f"{acc:.3f}", fontsize=SCALE["value"], color=INK, ha="center",
                    va="center")
            ax.text(x, y - 1.5, f"balanced accuracy {bal:.3f}", fontsize=SCALE["label"],
                    color=MUTED, ha="center", va="center")

    ax.text(3.2, 8.6,
            f"At person level the split costs {v['gap_acc']:.1f} accuracy points and "
            f"{v['gap_bal']:.1f} balanced-accuracy points (L10, L11).",
            fontsize=SCALE["body"], color=INK, va="center")
    ax.text(3.2, 6.6,
            "The scoring unit moves accuracy by about a point in both splits; the split is "
            "what collapses balanced accuracy.",
            fontsize=SCALE["body"], color=MUTED, va="center")

    ax.plot([3.2, 88.8], [4.6, 4.6], color=RULE, linewidth=1.0)
    ax.text(3.2, 2.9,
            "347 subjects, four classes, 2,000 subject resamples per cell  ·  intervals in the "
            "methods page",
            fontsize=SCALE["footer"], color=MUTED, va="center")
    ax.text(3.2, 1.3, "How it was measured  ·  Trace the result", fontsize=SCALE["footer"],
            color=NAVY, va="center")

    for ext in ("png", "pdf"):
        path = os.path.join(out, f"fig_split_grid.{ext}")
        fig.savefig(path, facecolor=GROUND, dpi=220)
        print("wrote", path)
    plt.close(fig)
    return 0


if __name__ == "__main__":
    sys.exit(main())
