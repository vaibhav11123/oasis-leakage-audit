#!/usr/bin/env python3
"""README/evidence figure: both headline results traced all the way back.

Two columns, one per split arm. Each is traced from its claim row through the output file, the
inputs and the command that reruns them, and every one of those steps is in this tree.

The archived CNN cancellation used to occupy the right-hand column, drawn as a trace that stops at
a missing artefact. That claim is no longer in the report, so the canvas no longer draws it: a
figure for a claim the document does not make is not a figure this deliverable should carry. When
the fresh CNN run lands, the CNN half comes back as a new column against that run.

Every number is read from claims/claim_table.csv and asserted, so a stale row fails here rather
than shipping a picture of a number the table no longer carries.

    python3 experiments/01_four_cells/fig_evidence_trace.py --root .

Writes docs/figures/fig_evidence_trace.png and .pdf.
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
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "03_wrong_label_adoption"))
from figstyle import (  # noqa: E402
    AMBER, AMBER_EDGE, AMBER_INK, FRAME, GROUND, INK, MUTED, NAVY, RULE, SCALE,
    canvas, rule, save,
)

REF = "#b91c1c"


def claims(root):
    with open(os.path.join(root, "claims", "claim_table.csv"), newline="") as fh:
        return {r["claim_id"]: r for r in csv.DictReader(fh)}


def numbers(rows):
    acc_leaky = float(rows["L01"]["estimate"])
    bal_leaky = float(rows["L02"]["estimate"])
    acc_grouped = float(rows["L03"]["estimate"])
    bal_grouped = float(rows["L04"]["estimate"])
    gap = float(re.search(r"([\d.]+) points", rows["L10"]["estimate"]).group(1))
    gap_bal = float(re.search(r"([\d.]+) points", rows["L11"]["estimate"]).group(1))
    assert (acc_leaky, bal_leaky, acc_grouped, bal_grouped) == (0.83, 0.5279, 0.7666, 0.2736), \
        (acc_leaky, bal_leaky, acc_grouped, bal_grouped)
    assert (gap, gap_bal) == (6.34, 25.43), (gap, gap_bal)
    return dict(acc_leaky=acc_leaky, bal_leaky=bal_leaky, acc_grouped=acc_grouped,
                bal_grouped=bal_grouped, gap=gap, gap_bal=gap_bal)


def box(ax, x, y, w, h, title, lines, edge=FRAME, mono=False, z=3):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0,rounding_size=0.55",
                                facecolor="#ffffff", edgecolor=edge, linewidth=0.9, zorder=z))
    ax.text(x + 0.9, y + h - 1.5, title, fontsize=SCALE["label"], color=INK, va="center",
            fontweight="bold", zorder=z + 1)
    for i, line in enumerate(lines):
        ax.text(x + 0.9, y + h - 3.4 - i * 2.0, line, fontsize=SCALE["footer"], color=MUTED,
                va="center", zorder=z + 1,
                family="DejaVu Sans Mono" if mono else "DejaVu Sans")


def arrow(ax, x, y0, y1, color=MUTED):
    ax.annotate("", xy=(x, y1), xytext=(x, y0),
                arrowprops=dict(arrowstyle="-|>", color=color, linewidth=1.0,
                                shrinkA=0, shrinkB=0), zorder=4)


def column(ax, x, w, title, headline, subline, rows_label, v):
    ax.text(x, 48.6, title, fontsize=SCALE["title"], fontweight="bold", color=NAVY, va="center")
    ax.text(x, 45.0, headline, fontsize=SCALE["value"], color=INK, va="center", fontweight="bold")
    ax.text(x + 17.0, 45.0, subline, fontsize=SCALE["label"], color=MUTED, va="center")
    box(ax, x, 38.4, w, 4.6, "claim rows", [rows_label])
    box(ax, x, 32.2, w, 4.6, "output", ["research/linear_converged_20261215/results/cells.json"])
    box(ax, x, 26.0, w, 4.6, "inputs",
        ["imagesoasis.zip sha256 441c7790…  ·  folds at seed 20261212"])
    box(ax, x, 19.8, w, 4.6, "command",
        ["python3 research/linear_converged_20261215/run.py --root ."])
    for y0, y1 in ((38.4, 37.0), (32.2, 30.8), (26.0, 24.6)):
        arrow(ax, x + w / 2, y0, y1)
    ax.plot([x + w / 2], [18.6], marker="o", markersize=5.2, color=NAVY, zorder=6)
    ax.text(x + w / 2 + 1.2, 18.6, "every step resolves in this tree", fontsize=SCALE["label"],
            color=NAVY, va="center")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = args.out or os.path.join(args.root, "docs", "figures")
    v = numbers(claims(args.root))

    fig, ax = canvas(92, 60, inch_width=9.2)

    ax.text(3.2, 56.6, "Both headline results are traced all the way back.",
            fontsize=SCALE["display"], fontweight="bold", color=INK, va="center")
    ax.text(3.2, 53.2, "Same table, same metric, same claim table: every step below resolves in "
            "this tree.", fontsize=SCALE["body"], color=MUTED, va="center")

    column(ax, 3.2, 39.0, "slice-random split",
           f"{v['acc_leaky']:.3f} / {v['bal_leaky']:.3f}",
           f"accuracy / balanced accuracy, {v['gap']:.1f} and {v['gap_bal']:.1f} points above the "
           "grouped arm",
           "L01 and L02  ·  claims/claim_table.csv", v)
    column(ax, 48.4, 40.0, "patient-grouped split",
           f"{v['acc_grouped']:.3f} / {v['bal_grouped']:.3f}",
           "accuracy / balanced accuracy, the do-nothing line on 266 of 347 patients",
           "L03 and L04  ·  claims/claim_table.csv", v)

    rule(ax, 3.2, 88.8, 15.6, color=RULE, width=1.0)
    ax.text(3.2, 13.2, "one fresh run under both split policies, ten folds, every fit converged "
            "at the solver tolerance", fontsize=SCALE["label"], color=INK, va="center",
            fontweight="bold")
    ax.text(3.2, 10.2, "the published arm's own settings were never recorded, so the cells above "
            "are a fresh run of the documented recipe and not a reproduction of the published "
            "cells", fontsize=SCALE["footer"], color=MUTED, va="center")

    rule(ax, 3.2, 88.8, 2.6, color=RULE, width=1.0)
    ax.text(3.2, 1.2, "How it was measured  ·  Trace the result", fontsize=SCALE["footer"],
            color=NAVY, va="center")
    ax.text(88.8, 1.2, "347 patients, four CDR classes  ·  one decision per person",
            fontsize=SCALE["footer"], color=MUTED, va="center", ha="right")

    for p in save(fig, out, "fig_evidence_trace", facecolor=GROUND):
        print("wrote", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
