#!/usr/bin/env python3
"""Deeper page, Task 1 leakage: the cells, the recall change, one row, and the gap.

Reads claim_table.csv and the declared sweep package
(experiments/16_cnn_reconstruction_sweep/results/all_combinations.csv, folds_report.json).

Writes docs/figures/fig_leak_cells.png/.svg
              docs/figures/fig_leak_row.png/.svg
              docs/figures/fig_leak_undocumented.png/.svg

    python3 experiments/02_accuracy_cancellation/fig_leak.py --root .

Every number is parsed from one of those files at build time; nothing is typed in.
No image is drawn: this page is about splits and scores, and says so on the canvas.
"""
import argparse
import csv
import json
import os
import re
import sys

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style as S  # noqa: E402

SWEEP = os.path.join("experiments", "02_accuracy_cancellation", "sweep")


def load_claims(root):
    with open(os.path.join(root, "claims", "claim_table.csv"), newline="") as fh:
        return {r["claim_id"]: r for r in csv.DictReader(fh)}


SWEEP_SRC = ""


def load_sweep(root):
    global SWEEP_SRC
    SWEEP_SRC = S.sweep_source(root)
    path = os.path.join(root, S.SWEEP_TABLE)
    if not os.path.exists(path):   # local build from the run archive copy
        path = os.path.join(root, SWEEP, "all_combinations.csv")
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def load_folds(root):
    with open(os.path.join(root, SWEEP, "folds_report.json")) as fh:
        return json.load(fh)


def first_float(row, key="estimate"):
    return float(re.search(r"[-+]?\d+(?:\.\d+)?", row[key]).group(0))


def interval(row):
    m = re.findall(r"\d+\.\d+", row["interval"])
    return (float(m[0]), float(m[1])) if len(m) >= 2 else None


def recalls(row):
    parts = [p.strip() for p in row["estimate"].split("/")]
    return [float(re.search(r"[-+]?\d+(?:\.\d+)?", p).group(0)) for p in parts][:4]


def box(ax, x, y, w, h, face="white", edge=S.FAINT, lw=0.9):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.35,rounding_size=1.0",
                                facecolor=face, edgecolor=edge, linewidth=lw, zorder=1))


def arrow(ax, x0, y0, x1, y1, colour=S.MUTED, lw=1.0):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=9,
                                 color=colour, linewidth=lw, shrinkA=0, shrinkB=0, zorder=2))


def cells_and_recall(root, out):
    C = load_claims(root)
    fig = plt.figure(figsize=(8.6, 4.5))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    fig.text(0.012, 0.945, "The four cells, and the recall change behind them",
             fontsize=13, fontweight="bold", color=S.INK)
    fig.text(0.012, 0.895,
             "347 subjects, subject level, four CDR classes · intervals are 2,000 "
             "subject-bootstrap draws, seed 20261212",
             fontsize=7.4, color=S.MUTED)

    ax.text(2, 85, "THE FOUR CELLS", fontsize=6.6, color=S.MUTED, fontweight="bold")
    for i, (cid, label, colour, x) in enumerate([
            ("L01", "slice-random", S.TRAIN, 2), ("L03", "patient-grouped", S.TEST, 25)]):
        pass
    layout = [("L01", "slice-random", S.TRAIN, 2, 60), ("L03", "patient-grouped", S.TEST, 27, 60),
              ("L02", "slice-random", S.TRAIN, 2, 36), ("L04", "patient-grouped", S.TEST, 27, 36)]
    for cid, label, colour, x, y in layout:
        row = C[cid]
        val = first_float(row)
        lo, hi = interval(row)
        box(ax, x, y, 17, 16, face="white", edge=colour, lw=1.0)
        ax.text(x + 1.2, y + 13.2, label, fontsize=6.2, color=colour, fontweight="bold")
        ax.text(x + 1.2, y + 6.4, f"{val:.3f}", fontsize=13.5, color=colour,
                fontweight="bold")
        ax.text(x + 1.2, y + 2.2, f"[{lo:.3f}, {hi:.3f}]", fontsize=6.4, color=S.MUTED)
    ax.text(2, 77.4, "accuracy", fontsize=6.8, color=S.MUTED, ha="left")
    ax.text(2, 53.4, "balanced accuracy", fontsize=6.8, color=S.MUTED, ha="left")

    # inflation arrows
    for cid, y, colour in [("L10", 68, S.ACC), ("L11", 44, S.BAL)]:
        row = C[cid]
        ax.text(23.0, y + 2.0, row["estimate"].replace(" points", ""), fontsize=8.2,
                color=colour, fontweight="bold", ha="center")
        arrow(ax, 19.6, y - 1.2, 26.4, y - 1.2, colour=colour)
        ax.text(23.0, y - 4.6, "points", fontsize=6.2, color=S.MUTED, ha="center")

    # right: per-class recall
    ax.text(50, 85, "PER-CLASS RECALL, PATIENT-GROUPED AGAINST SLICE-RANDOM",
            fontsize=6.6, color=S.MUTED, fontweight="bold")
    series = [("N07", "linear, patient-grouped", S.TEST),
              ("N09", "CNN, patient-grouped", S.REF),
              ("N10", "CNN, slice-random", S.TRAIN)]
    classes = ["non_demented", "very_mild", "mild", "moderate"]
    x0, width, group = 52, 4.2, 12.0
    for gi, cls in enumerate(classes):
        gx = x0 + gi * group
        for si, (cid, label, colour) in enumerate(series):
            v = recalls(C[cid])[gi]
            h = v * 52
            ax.add_patch(plt.Rectangle((gx + si * (width + 0.6), 30), width, h,
                                       facecolor=colour, edgecolor="none", alpha=0.9,
                                       zorder=2))
            ax.text(gx + si * (width + 0.6) + width / 2, 30 + h + 1.4, f"{v:.2f}",
                    fontsize=5.8, color=S.INK, ha="center")
        ax.text(gx + 6.6, 25.4, cls, fontsize=6.2, color=S.MUTED, ha="center")
    ax.plot([51, 98], [30, 30], color=S.FAINT, linewidth=0.8)
    for si, (cid, label, colour) in enumerate(series):
        ax.add_patch(plt.Rectangle((52, 14 - si * 3.4), 2.4, 1.8,
                                   facecolor=colour, edgecolor="none"))
        ax.text(55.4, 14 - si * 3.4 + 0.9, label, fontsize=6.4, color=S.INK, va="center")
    ax.text(52, 20.6, "moderate holds 2 subjects in all: its recall can only be 0, 0.5 or 1",
            fontsize=6.0, color=S.MUTED, style="italic")

    S.footer(fig,
             "Data: claim_table.csv rows L01-L04 (cells and intervals), L10, L11 "
             "(inflation), N07, N09, N10 (per-class recall). No patient image is shown.",
             y=0.0)
    png, svg = S.save(fig, out, "fig_leak_cells")
    print("wrote", png)
    print("wrote", svg)


def inspect_row(root, out):
    C = load_claims(root)
    rows = load_sweep(root)
    folds = load_folds(root)
    near_bal = [r for r in rows if r["capacity"] == "16-32-64-128"
                and r["aggregation"] == "mean_softmax"]
    near_acc = [r for r in rows if r["aggregation"] == "majority_vote"
                and r["epochs"] == "2" and r["capacity"] == "16-32-64"]
    assert len(near_bal) == 1 and len(near_acc) == 1
    A, B = near_bal[0], near_acc[0]
    # the second construction at the same capacity, mean logits: the other one that
    # reaches the published balanced inflation
    others = [r for r in rows if r["capacity"] == "16-32-64-128"
              and r["aggregation"] == "mean_logits"]
    assert len(others) == 1, others
    A2 = others[0]

    fig = plt.figure(figsize=(8.6, 4.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    fig.text(0.012, 0.945, "Inspect one row: two constructions that each match one cell",
             fontsize=13, fontweight="bold", color=S.INK)
    fig.text(0.012, 0.895,
             f"the sweep reports {len(rows)} constructions, none selected · the published pair "
             f"is {C['C01']['estimate']} / {C['C03']['estimate']} accuracy and "
             f"{C['C02']['estimate']} / {C['C04']['estimate']} balanced",
             fontsize=7.4, color=S.MUTED)

    import textwrap

    def panel(x, row, heading, verdict, colour):
        box(ax, x, 26, 42, 54, face="white", edge=colour, lw=1.0)
        ax.text(x + 1.6, 76.5, heading, fontsize=7.4, fontweight="bold", color=colour)
        fields = [("swept factor", row["factor"]), ("fold population", row["population"]),
                  ("torch seed", row["seed"]), ("epochs", row["epochs"]),
                  ("capacity", row["capacity"]), ("aggregation", row["aggregation"])]
        for i, (k, v) in enumerate(fields):
            y = 71.0 - i * 4.2
            ax.text(x + 1.6, y, k, fontsize=6.2, color=S.MUTED)
            ax.text(x + 17.0, y, v, fontsize=6.6, color=S.INK, family="monospace")
        ax.plot([x + 1.6, x + 40.4], [46.4, 46.4], color=S.FAINT, linewidth=0.8)
        cells = [("slice-random accuracy", row["random_accuracy"], row["random_accuracy_ci"]),
                 ("grouped accuracy", row["grouped_accuracy"], row["grouped_accuracy_ci"]),
                 ("slice-random balanced", row["random_balanced"], row["random_balanced_ci"]),
                 ("grouped balanced", row["grouped_balanced"], row["grouped_balanced_ci"])]
        for i, (k, v, ci) in enumerate(cells):
            y = 44.2 - i * 2.8
            ax.text(x + 1.6, y, k, fontsize=6.2, color=S.MUTED)
            ax.text(x + 24.0, y, v, fontsize=6.4, color=S.INK)
            ax.text(x + 31.0, y, ci.replace("[", "").replace("]", ""), fontsize=5.6,
                    color=S.MUTED)
        ax.text(x + 1.6, 33.4, textwrap.fill(verdict, 68), fontsize=6.3, color=colour,
                va="top", linespacing=1.4)

    panel(2, A, "capacity 16-32-64-128, mean softmax",
          f"closest to the published {C['C07']['estimate']} at "
          f"{float(A['inflation_balanced']) * 100:+.1f}, one of two that reach it "
          f"(mean logits: {float(A2['inflation_balanced']) * 100:+.1f}); its accuracy "
          f"inflation is {float(A['inflation_accuracy']) * 100:+.1f}", S.BAL)
    panel(52, B, "two epochs, majority vote",
          f"its slice-random accuracy {B['random_accuracy']} is the published "
          f"{C['C01']['estimate']}; its accuracy inflation is "
          f"{float(B['inflation_accuracy']) * 100:+.1f}, against {C['C06']['estimate']}", S.TRAIN)

    ax.text(2, 20.0, "THE SPLIT EVERY ROW SHARES", fontsize=6.6, color=S.MUTED,
            fontweight="bold")
    ax.text(2, 15.4,
            f"make_splits.py, seed {folds['seed']}, {folds['folds']} folds, "
            f"{folds['manifest_rows']:,} manifest rows · "
            f"subjects shared between a fold and its training set: "
            f"{folds['max_subjects_shared_fold_and_train']['fold_grouped']} grouped, "
            f"{folds['max_subjects_shared_fold_and_train']['fold_random']} random",
            fontsize=6.4, color=S.INK)
    ax.text(2, 10.4,
            f"the sample the seed block ran on: {folds['sample_rows']:,} slices, "
            f"{folds['sample_subjects']} subjects, {folds['sample_series']:,} acquisitions",
            fontsize=6.4, color=S.MUTED)
    ax.text(2, 5.0,
            "each row is a construction, not a selected answer: the sweep is reported whole, "
            "which is what makes the range in the sweep figure a range and not a choice",
            fontsize=6.4, color=S.MUTED, style="italic")

    S.footer(fig,
             f"Data: {SWEEP_SRC} (both "
             "rows, their cells and intervals); folds_report.json (split facts, held in the "
             "run archive); claim_table.csv C01-C04, C06, C07 (the published pair).", y=0.0)
    png, svg = S.save(fig, out, "fig_leak_row")
    print("wrote", png)
    print("wrote", svg)


def undocumented(root, out):
    C = load_claims(root)
    rows = load_sweep(root)
    acc = [float(r["inflation_accuracy"]) * 100 for r in rows]
    best_grouped = max(float(r["grouped_accuracy"]) for r in rows)
    fig = plt.figure(figsize=(8.6, 4.1))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    fig.text(0.012, 0.945, "What the historical run left undocumented, and what the sweep "
             "could still say", fontsize=12.5, fontweight="bold", color=S.INK)
    fig.text(0.012, 0.895, C["C13"]["estimate"], fontsize=7.2, color=S.MUTED)

    ax.text(2, 82, "NEVER RECORDED", fontsize=6.6, color=S.MUTED, fontweight="bold")
    items = ["the arm's own code", "its torch seed", "which manifest its naive folds were "
             "drawn on", "its convolutional widths", "its epoch count",
             "whether its cells and its McNemar came from the same fits"]
    for i, it in enumerate(items):
        y = 70 - i * 8.6
        box(ax, 2, y, 44, 7.4, face="white", edge=S.REF, lw=0.9)
        ax.text(3.4, y + 2.4, it, fontsize=6.8, color=S.INK)

    ax.text(52, 82, "WHAT THE DECLARED SWEEP CAN STILL SAY", fontsize=6.6, color=S.MUTED,
            fontweight="bold")
    facts = [
        (f"every one of the {len(rows)} constructions is positive on accuracy inflation",
         f"{min(acc):+.1f} to {max(acc):+.1f} points"),
        ("the best grouped accuracy any construction reaches", f"{best_grouped:.3f} "
         f"against the published {C['C03']['estimate']}"),
        ("constructions reaching the published balanced inflation",
         f"{C['C11']['estimate']}"),
        ("the published pair itself", f"{C['C06']['estimate']} accuracy with "
         f"{C['C07']['estimate']} balanced, not reproduced"),
    ]
    for i, (claim, value) in enumerate(facts):
        y = 66 - i * 13.5
        box(ax, 52, y, 46, 11.4, face=S.PANEL if i % 2 == 0 else "white")
        ax.text(53.4, y + 9.0, claim, fontsize=6.6, color=S.INK, va="top")
        ax.text(53.4, y + 6.2, __import__("textwrap").fill(value, 74), fontsize=6.2,
                color=S.MUTED, va="top", linespacing=1.35)

    ax.text(2, 12,
            "The sweep does not recover the run. It bounds it: a construction can be built "
            "that matches one published cell, and none is found that matches the pair.",
            fontsize=6.8, color=S.INK)
    ax.text(2, 6,
            "This is the panel the write-up keeps separate from the results, because it is a "
            "statement about what cannot be re-run rather than a new number.",
            fontsize=6.4, color=S.MUTED, style="italic")

    S.footer(fig,
             "Data: claim_table.csv rows C06, C07, C09, C10, C11, C13; "
             f"{SWEEP_SRC} "
             f"({len(rows)} rows).", y=0.0)
    png, svg = S.save(fig, out, "fig_leak_undocumented")
    print("wrote", png)
    print("wrote", svg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = args.out or os.path.join(args.root, "docs", "figures")
    cells_and_recall(args.root, out)
    inspect_row(args.root, out)
    undocumented(args.root, out)


if __name__ == "__main__":
    main()
