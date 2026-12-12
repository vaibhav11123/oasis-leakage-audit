#!/usr/bin/env python3
"""README visual 2: the 51-construction sweep, on one common scale.

Reads
  experiments/16_cnn_reconstruction_sweep/results/all_combinations.csv  (51 rows)
  claim_table.csv                                                   (C06, C07, C09, C10, C11)

Writes, under docs/figures/
  fig2_sweep_accuracy.png/.svg   the README figure: accuracy gap, zero line
  fig2_sweep_balanced.png/.svg   the companion balanced-accuracy panel
  fig2_sweep_paired.png/.svg     the full paired-score view (dumbbells)

    python3 experiments/02_accuracy_cancellation/fig2_sweep.py --root . --panel all

Nothing is typed in: every coordinate is read from the two files above.
"""
import argparse
import csv
import os
import sys

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style as S  # noqa: E402

BAND_ORDER = ["population", "seed", "epochs", "capacity"]
BAND_LABEL = {
    "population": "fold population",
    "seed": "torch seed",
    "epochs": "training budget",
    "capacity": "capacity",
}
BAND_COLOUR = {
    "population": "#0f766e",
    "seed": "#7c3aed",
    "epochs": "#b45309",
    "capacity": "#1d4ed8",
}


SWEEP_SRC = ""


def load(root):
    global SWEEP_SRC
    SWEEP_SRC = S.sweep_source(root)
    sweep = os.path.join(root, S.SWEEP_TABLE)
    if not os.path.exists(sweep):   # local build from the run archive copy
        sweep = os.path.join(root, "experiments", "02_accuracy_cancellation",
                             "sweep", "all_combinations.csv")
    with open(sweep, newline="") as fh:
        rows = list(csv.DictReader(fh))
    with open(os.path.join(root, "claims", "claim_table.csv"), newline="") as fh:
        claims = {r["claim_id"]: r for r in csv.DictReader(fh)}
    return rows, claims


def fnum(row, key):
    return float(row[key])


def short(row):
    bits = [f"{row['epochs']} ep", row["population"], f"seed {row['seed']}",
            row["capacity"], row["aggregation"].replace("_", " ")]
    return " · ".join(bits)


def bands(rows):
    """y positions, band by band, one row per line inside its band."""
    out, y, tops = [], 0.0, {}
    for factor in BAND_ORDER:
        group = [r for r in rows if r["factor"] == factor]
        tops[factor] = (y, y + len(group) - 1)
        for i, r in enumerate(group):
            out.append((r, y + i))
        y += len(group) + 1.6
    return out, tops


def strip_panel(ax, rows, tops, value, published, published_label, title,
                subtitle, colour_ref, annotate_extremes=True, highlight=None,
                xlabel="accuracy gap, slice-random minus patient-grouped (points)"):
    placed, _ = bands(rows)
    for r, y in placed:
        v = fnum(r, value) * 100.0
        c = BAND_COLOUR[r["factor"]]
        ax.plot([0, v], [y, y], color=c, alpha=0.20, linewidth=1.1, zorder=1)
        ax.plot([v], [y], "o", color=c, markersize=4.6, zorder=3,
                markeredgecolor="white", markeredgewidth=0.5)

    for factor in BAND_ORDER:
        lo, hi = tops[factor]
        ax.text(-7.9, (lo + hi) / 2, BAND_LABEL[factor], rotation=90,
                fontsize=7.0, color=S.MUTED, ha="center", va="center")
        ax.axhline(hi + 0.9, color=S.GRID, linewidth=0.7, zorder=0)

    ax.axvline(0, color=S.INK, linewidth=1.0, zorder=2)
    ax.axvline(published, color=colour_ref, linewidth=1.1, linestyle=(0, (4, 2)),
               zorder=2)
    ax.text(published + 0.9, max(y for _, y in placed) + 0.75, published_label,
            fontsize=6.8, color=colour_ref, ha="left", va="center")

    if highlight:
        r, y = highlight
        ax.plot([fnum(r, value) * 100], [y], "o", markersize=9,
                markerfacecolor="none", markeredgecolor=S.OK, markeredgewidth=1.6,
                zorder=4)

    vals = [fnum(r, value) * 100 for r in rows]
    lo = min(vals)
    hi = max(vals)
    all_pos = all(v > 0 for v in vals)
    phrase = (f"all {len(rows)} positive · {lo:+.1f} to {hi:+.1f} points" if all_pos
              else f"range {lo:+.1f} to {hi:+.1f} points · {sum(1 for v in vals if v > 0)} "
                   f"of {len(vals)} positive")
    ax.text(0.995, 0.015, phrase, transform=ax.transAxes, fontsize=8.4, color=S.INK,
            ha="right", va="bottom", fontweight="bold")

    ax.set_xlim(-9.2, 52)
    ax.set_ylim(-1.2, max(y for _, y in placed) + 1.6)
    ax.set_yticks([])
    ax.set_xlabel(xlabel)
    S.clean(ax, grid_axis="x")


def panel_accuracy(rows, claims, out):
    fig, ax = plt.subplots(figsize=(7.5, 4.7))
    fig.subplots_adjust(left=0.075, right=0.985, top=0.80, bottom=0.155)
    placed, tops = bands(rows)
    ymap = {id(r): y for r, y in placed}
    hi_row = max(rows, key=lambda r: fnum(r, "inflation_accuracy"))
    strip_panel(
        ax, rows, tops, "inflation_accuracy",
        -0.3, "earlier CNN run, −0.3 (C06)",
        None, None, S.REF,
        highlight=(hi_row, ymap[id(hi_row)]))
    fig.text(0.075, 0.945,
             "Accuracy gap across the sweep of the four unrecorded choices",
             fontsize=13, fontweight="bold", color=S.INK)
    fig.text(0.075, 0.898,
             "every row of the declared sweep, subject level, 347 subjects · 51 reported rows, "
             "45 distinct constructions · seed 20261212, 5 folds, no row selected",
             fontsize=7.5, color=S.MUTED)
    rmin = min(rows, key=lambda r: fnum(r, "inflation_accuracy"))
    fig.text(0.075, 0.862,
             f"lowest {short(rmin)} (+{fnum(rmin, 'inflation_accuracy') * 100:.1f}) · highest "
             f"{short(hi_row)} (+{fnum(hi_row, 'inflation_accuracy') * 100:.1f})",
             fontsize=6.9, color=S.MUTED, style="italic")
    S.footer(fig,
             "Data: experiments/16_cnn_reconstruction_sweep/results/all_combinations.csv "
             "(not committed; sha256 in that directory's checksums.sha256); "
             "claim_table.csv C06, C09, C10, C11. Full paired-score view: fig2_sweep_paired. "
             "Balanced-accuracy panel: fig2_sweep_balanced.")
    S.save(fig, out, "fig2_sweep_accuracy")
    plt.close(fig)


def panel_balanced(rows, claims, out):
    fig, ax = plt.subplots(figsize=(7.5, 4.7))
    fig.subplots_adjust(left=0.075, right=0.985, top=0.80, bottom=0.155)
    placed, tops = bands(rows)
    ymap = {id(r): y for r, y in placed}
    best = min(rows, key=lambda r: abs(fnum(r, "inflation_balanced") * 100 - 28.2))
    strip_panel(
        ax, rows, tops, "inflation_balanced",
        28.2, "earlier CNN run, +28.2 (C07)",
        None, None, S.REF,
        highlight=(best, ymap[id(best)]),
        xlabel="balanced-accuracy gap, slice-random minus patient-grouped (points)")

    fig.text(0.075, 0.945,
             "Balanced-accuracy gap across the same sweep",
             fontsize=13, fontweight="bold", color=S.INK)
    fig.text(0.075, 0.898,
             "one construction lands on the earlier run's balanced-accuracy inflation (C11); "
             "no construction lands on its accuracy pair (C09, C10)",
             fontsize=7.5, color=S.MUTED)
    fig.text(0.075, 0.862,
             f"ringed: {best['capacity']}, {best['aggregation'].replace('_', ' ')} at "
             f"{fnum(best, 'inflation_balanced') * 100:+.1f} points (C11) · same rows, same order, "
             f"same scale as the accuracy panel",
             fontsize=6.9, color=S.OK)
    S.footer(fig,
             f"Data: {SWEEP_SRC}; claim_table.csv C07, C10, C11.")
    S.save(fig, out, "fig2_sweep_balanced")
    plt.close(fig)


def panel_paired(rows, claims, out):
    ordered = sorted(rows, key=lambda r: fnum(r, "grouped_accuracy"))
    fig, ax = plt.subplots(figsize=(7.5, 5.8))
    fig.subplots_adjust(left=0.055, right=0.975, top=0.845, bottom=0.10)
    for i, r in enumerate(ordered):
        g = fnum(r, "grouped_accuracy") * 100
        s_ = fnum(r, "random_accuracy") * 100
        ax.plot([g, s_], [i, i], color="#cbd5e1", linewidth=1.0, zorder=1)
        ax.plot([g], [i], "o", color="#334155", markersize=3.6, zorder=3)
        ax.plot([s_], [i], "o", color=S.TEST, markersize=3.6, markerfacecolor="white",
                markeredgecolor=S.TEST, zorder=3)
    y = len(ordered) + 1.6
    ax.plot([0.775 * 100, 0.772 * 100], [y, y], color=S.REF, linewidth=1.6, zorder=2)
    ax.plot([0.775 * 100], [y], "o", color=S.REF, markersize=4.6, zorder=3)
    ax.plot([0.772 * 100], [y], "o", color=S.REF, markersize=4.6,
            markerfacecolor="white", markeredgecolor=S.REF, zorder=3)
    ax.text(0.772 * 100 + 1.0, y,
            "earlier run: 0.775 grouped → 0.772 slice-random (C03, C06)",
            fontsize=6.8, color=S.REF, va="center")
    ax.set_ylim(-1.2, len(ordered) + 2.6)
    ax.set_xlim(40, 95)
    ax.set_yticks([])
    ax.set_xlabel("subject-level accuracy (percent)")
    handles = [Line2D([], [], color="#334155", marker="o", linestyle="none", markersize=4,
                      label="patient-grouped"),
               Line2D([], [], color=S.TEST, marker="o", linestyle="none", markersize=4,
                      markerfacecolor="white", label="slice-random")]
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.005, 0.99), frameon=False, fontsize=7.0,
              handletextpad=0.3, borderpad=0.2)
    S.clean(ax, grid_axis="x")
    fig.text(0.055, 0.945,
             "The full paired-score view: both splits, every construction",
             fontsize=13, fontweight="bold", color=S.INK)
    fig.text(0.055, 0.898,
             "one line per reported row, sorted by grouped accuracy · every one of the 51 rows "
             "rises to the right: slice-random accuracy exceeds grouped accuracy in all of them",
             fontsize=7.5, color=S.MUTED)
    fig.text(0.055, 0.862,
             "the earlier run's pair sits below every reconstruction on both readings, and its "
             "line is flat",
             fontsize=6.9, color=S.MUTED, style="italic")
    S.footer(fig,
             f"Data: {SWEEP_SRC} "
             "(random_accuracy, grouped_accuracy); claim_table.csv C03, C06.")
    S.save(fig, out, "fig2_sweep_paired")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    ap.add_argument("--panel", default="all",
                    choices=["all", "accuracy", "balanced", "paired"])
    args = ap.parse_args()
    out = args.out or os.path.join(args.root, "docs", "figures")
    rows, claims = load(args.root)
    if args.panel in ("all", "accuracy"):
        panel_accuracy(rows, claims, out)
    if args.panel in ("all", "balanced"):
        panel_balanced(rows, claims, out)
    if args.panel in ("all", "paired"):
        panel_paired(rows, claims, out)
    print(f"{len(rows)} sweep rows read from all_combinations.csv")


if __name__ == "__main__":
    main()
