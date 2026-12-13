#!/usr/bin/env python3
"""README/evidence figure: one result traced all the way back, one that stops.

Two columns. On the left the split audit's headline cells, traced from the claim row through
the output file, the inputs and the command that reruns them, all of which are in this tree.
On the right the from-scratch CNN's accuracy cell, which stops at the first missing artefact.
Under both, the reconstruction sweep, with the earlier run's minus 0.3 drawn separately as a
reference rather than as a result.

Every number is read from claims/claim_table.csv and asserted, so a stale row fails here
rather than shipping a picture of a number the table no longer carries.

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


def sweep_values(root):
    """Every row's accuracy inflation, read from the sweep's own table and asserted."""
    path = os.path.join(root, "experiments", "16_cnn_reconstruction_sweep", "results",
                        "all_combinations.csv")
    with open(path, newline="") as fh:
        vals = [float(r["inflation_accuracy"]) * 100.0 for r in csv.DictReader(fh)]
    assert len(vals) == 51, len(vals)
    assert abs(min(vals) - 3.2) < 0.05 and abs(max(vals) - 48.7) < 0.05, (min(vals), max(vals))
    return vals


def numbers(rows):
    acc_leaky = float(rows["L01"]["estimate"])
    acc_grouped = float(rows["L03"]["estimate"])
    gap = float(re.search(r"([\d.]+) points", rows["L10"]["estimate"]).group(1))
    cnn_gap = float(re.search(r"(-?[\d.]+)", rows["C06"]["estimate"]).group(1))
    sweep_lo, sweep_hi = (float(v) for v in
                          re.search(r"\+([\d.]+) to \+([\d.]+)", rows["C09"]["estimate"]).groups())
    rows_n = int(re.search(r"(\d+) rows", rows["C09"]["denominator"]).group(1))
    settings = int(re.search(r"(\d+) distinct settings", rows["C09"]["denominator"]).group(1))
    assert (acc_leaky, acc_grouped, gap) == (0.859, 0.755, 10.4), (acc_leaky, acc_grouped, gap)
    assert cnn_gap == -0.3, cnn_gap
    assert (sweep_lo, sweep_hi) == (3.2, 48.7), (sweep_lo, sweep_hi)
    assert (rows_n, settings) == (51, 27), (rows_n, settings)
    return dict(acc_leaky=acc_leaky, acc_grouped=acc_grouped, gap=gap, cnn_gap=cnn_gap,
                sweep_lo=sweep_lo, sweep_hi=sweep_hi, rows_n=rows_n, settings=settings)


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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = args.out or os.path.join(args.root, "docs", "figures")
    v = numbers(claims(args.root))
    sweep = sweep_values(args.root)

    fig, ax = canvas(92, 60, inch_width=9.2)

    ax.text(3.2, 56.6, "One result is traced all the way back. The other stops at the first "
            "missing file.", fontsize=SCALE["display"], fontweight="bold", color=INK, va="center")
    ax.text(3.2, 53.2, "Same table, same metric, same claim table: what differs is whether the "
            "run that produced the number is still here.", fontsize=SCALE["body"], color=MUTED,
            va="center")

    # ---- left: the verified column
    ax.text(3.2, 48.6, "verified end to end", fontsize=SCALE["title"], fontweight="bold",
            color=NAVY, va="center")
    ax.text(3.2, 45.0, f"{v['acc_leaky']:.3f} → {v['acc_grouped']:.3f}", fontsize=SCALE["value"],
            color=INK, va="center", fontweight="bold")
    ax.text(20.0, 45.0, f"accuracy, slice-random to patient-grouped, {v['gap']:.1f} points",
            fontsize=SCALE["label"], color=MUTED, va="center")

    x, w = 3.2, 39.0
    box(ax, x, 38.4, w, 4.6, "claim row", ["L01 and L03  ·  claims/claim_table.csv"])
    box(ax, x, 32.2, w, 4.6, "output", ["results/table1_four_cells.csv  ·  2,000 subject resamples"],
        mono=False)
    box(ax, x, 26.0, w, 4.6, "inputs", ["predictions/  ·  three exports, sha256 in the provenance record"])
    box(ax, x, 19.8, w, 4.6, "command", ["make reproduce  ·  exits non-zero on a claim mismatch"])
    for y0, y1 in ((38.4, 37.0), (32.2, 30.8), (26.0, 24.6)):
        arrow(ax, x + w / 2, y0, y1)
    ax.plot([x + w / 2], [18.6], marker="o", markersize=5.2, color=NAVY, zorder=6)
    ax.text(x + w / 2 + 1.2, 18.6, "every step resolves in this tree", fontsize=SCALE["label"],
            color=NAVY, va="center")

    # ---- right: the broken column
    ax.text(48.4, 48.6, "quoted, and it stops", fontsize=SCALE["title"], fontweight="bold",
            color=AMBER_INK, va="center")
    ax.text(48.4, 45.0, f"{v['cnn_gap']:.1f}", fontsize=SCALE["value"], color=INK,
            va="center", fontweight="bold")
    ax.text(58.8, 45.0, "accuracy, from-scratch CNN, the earlier run", fontsize=SCALE["label"],
            color=MUTED, va="center")

    x2, w2 = 48.4, 40.0
    box(ax, x2, 38.4, w2, 4.6, "claim row", ["C06  ·  quoted, not regenerated"])
    box(ax, x2, 32.2, w2, 4.6, "run", ["cnn_cancellation_2026-12-12  ·  not in this tree"])
    ax.add_patch(FancyBboxPatch((x2, 26.0), w2, 4.6, boxstyle="round,pad=0,rounding_size=0.55",
                                facecolor="#ffffff", edgecolor=AMBER_EDGE, linewidth=1.0,
                                linestyle=(0, (3, 2)), zorder=3))
    ax.text(x2 + 0.9, 29.1, "per-slice predictions", fontsize=SCALE["label"], color=AMBER_INK,
            va="center", fontweight="bold", zorder=4)
    ax.text(x2 + 0.9, 27.2, "not retained  ·  the trail ends here", fontsize=SCALE["footer"],
            color=MUTED, va="center", zorder=4)
    for y0, y1 in ((38.4, 37.0), (32.2, 30.8)):
        arrow(ax, x2 + w2 / 2, y0, y1, color=AMBER_EDGE)
    ax.plot([x2 + w2 / 2], [24.8], marker="x", markersize=6.4, color=REF, zorder=6,
            markeredgewidth=1.6)
    ax.text(x2 + w2 / 2 + 1.4, 24.8, "no route from here", fontsize=SCALE["label"], color=REF,
            va="center")

    # ---- the sweep, under both
    rule(ax, 3.2, 88.8, 15.6, color=RULE, width=1.0)
    ax.text(3.2, 13.2, "what 51 reconstructions of the same arm's unrecorded choices produced",
            fontsize=SCALE["label"], color=INK, va="center", fontweight="bold")
    x0, x1, y = 8.0, 84.0, 8.6
    lo, hi = v["cnn_gap"], v["sweep_hi"]
    span = hi - lo

    def sx(val):
        return x0 + (x1 - x0) * (val - lo) / span

    ax.plot([x0, x1], [y, y], color=RULE, linewidth=1.6, zorder=1, solid_capstyle="butt")
    for val in sweep:
        xx = sx(val)
        ax.plot([xx, xx], [y - 0.6, y + 0.6], color=NAVY, linewidth=0.9, alpha=0.6, zorder=2)
    ax.text(sx(v["sweep_lo"]), y - 2.4, f"+{v['sweep_lo']:.1f}", fontsize=SCALE["label"], color=MUTED,
            ha="center", va="center")
    ax.text(sx(v["sweep_hi"]), y - 2.4, f"+{v['sweep_hi']:.1f}", fontsize=SCALE["label"], color=MUTED,
            ha="center", va="center")
    ax.text((x0 + x1) / 2, y - 2.4, f"accuracy inflation, points  ·  {v['rows_n']} rows over "
            f"{v['settings']} settings  ·  positive in every one", fontsize=SCALE["label"],
            color=MUTED, ha="center", va="center")
    ax.plot([sx(v["cnn_gap"])], [y], marker="o", markersize=5.0, markerfacecolor=GROUND,
            markeredgecolor=REF, markeredgewidth=1.3, zorder=6)
    ax.text(sx(v["cnn_gap"]), y + 2.0, "−0.3", fontsize=SCALE["label"], color=REF, ha="center",
            va="center", fontweight="bold")
    ax.text(3.2, 4.0, "the earlier run, drawn as a reference rather than a result: nothing here "
            "reproduces it", fontsize=SCALE["footer"], color=MUTED, va="center")

    rule(ax, 3.2, 88.8, 2.6, color=RULE, width=1.0)
    ax.text(3.2, 1.2, "How it was measured  ·  Trace the result", fontsize=SCALE["footer"],
            color=NAVY, va="center")
    ax.text(88.8, 1.2, "347 subjects, four CDR classes  ·  one decision per person",
            fontsize=SCALE["footer"], color=MUTED, va="center", ha="right")

    for p in save(fig, out, "fig_evidence_trace", facecolor=GROUND):
        print("wrote", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
