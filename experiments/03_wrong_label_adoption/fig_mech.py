#!/usr/bin/env python3
"""Deeper page 5: mechanism — the readout effect, the vote trace, and the crossover.

Reads
  claim_table.csv                    (N15-N19 targeted adoption, N32 untouched, N33 the
                                      difference in differences)
  docs/interactive/vote_trace.json   (the aggregate vote trace, k = 1 to 5)

Writes, under docs/figures/
  fig_mech_readout.png/.svg     adoption by readout, and the vote trace
  fig_mech_crossover.png/.svg   the crossover the design asks for, and what backs it
"""
import argparse
import csv
import json
import os
import sys

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style as S  # noqa: E402

TRACE = os.path.join("docs", "interactive", "vote_trace.json")
READOUTS = [("1-NN", "N15"), ("MLP", "N16"), ("nearest centroid", "N17"),
            ("logistic", "N18"), ("5-NN", "N19")]


def load(root):
    with open(os.path.join(root, "claim_table.csv"), newline="") as fh:
        claims = {r["claim_id"]: r for r in csv.DictReader(fh)}
    trace_path = os.path.join(root, TRACE)
    if not os.path.exists(trace_path):          # local build before the interactive lands
        trace_path = os.path.join(root, "vote_trace.json")
    with open(trace_path) as fh:
        trace = json.load(fh)
    return claims, trace


def num(text):
    return float(text.split("/")[0].strip())


def readout(root, out):
    C, trace = load(root)
    targeted = [num(C[cid]["estimate"]) for _, cid in READOUTS]
    did = [float(x.strip()) for x in C["N33"]["estimate"].split(",")]
    assert len(did) == len(READOUTS)
    ks = sorted(trace["curves"], key=int)
    adopt = [trace["curves"][k]["adoption_share"] for k in ks]
    tied = [trace["curves"][k]["tied"] for k in ks]

    fig = plt.figure(figsize=(9.6, 4.4))
    fig.text(0.012, 0.945, "Mechanism: which readout adopts, and where the vote dilutes",
             fontsize=13, fontweight="bold", color=S.INK)
    fig.text(0.012, 0.888,
             "65 targeted subjects, 75 untouched · wrong-label adoption on the targeted arm, "
             "with the difference in differences beside it",
             fontsize=7.4, color=S.MUTED)

    ax = fig.add_axes([0.09, 0.30, 0.40, 0.48])
    xs = range(len(READOUTS))
    bars = ax.bar(xs, targeted, width=0.6, color=S.TRAIN, edgecolor="none")
    for b, v, d in zip(bars, targeted, did):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.02, f"{v:.3f}", fontsize=6.6,
                ha="center", color=S.INK)
        ax.text(b.get_x() + b.get_width() / 2, 0.05, f"DiD {d:.3f}", fontsize=6.0,
                ha="center", color="white")
    ax.set_xticks(list(xs))
    ax.set_xticklabels([n.replace("nearest centroid", "nearest\ncentroid")
                        for n, _ in READOUTS], fontsize=6.2)
    ax.set_ylim(0, 1.16)
    ax.set_ylabel("adoption rate, targeted", fontsize=7)
    ax.tick_params(axis="y", labelsize=6.6)
    S.clean(ax, grid_axis="y")

    ax2 = fig.add_axes([0.60, 0.30, 0.36, 0.48])
    ax2.plot([int(k) for k in ks], adopt, "-o", color=S.BAL, ms=3.6, lw=1.4)
    for i, k in enumerate(ks):
        if tied[i]:
            ax2.annotate(f"{tied[i]} tied", (int(k), adopt[i]),
                         textcoords="offset points", xytext=(6, -10), fontsize=6.0,
                         color=S.MUTED)
    ax2.set_xlabel("neighbours consulted, k", fontsize=7)
    ax2.set_ylabel("share adopting the wrong label", fontsize=7)
    ax2.set_ylim(0.55, 1.06)
    ax2.set_xticks([int(k) for k in ks])
    ax2.set_xticklabels([int(k) for k in ks], fontsize=6.6)
    ax2.tick_params(labelsize=6.6)
    S.clean(ax2, grid_axis="y")

    fig.text(0.09, 0.175,
             "the targeted arm adopts under every readout, from 0.738 at nearest centroid to "
             "1.000 at 1-NN,\nand the untouched arm stays near zero (0.040 at the MLP), which "
             "is what the difference in differences prices",
             fontsize=6.7, color=S.INK, linespacing=1.5)
    fig.text(0.09, 0.085,
             f"the vote trace: k=1 and k=2 are unanimous, k=3 splits 33 / 32, k=4 leaves "
             f"{tied[ks.index('4')] if '4' in ks else 0} tied, and k=5 turns 10 of those ties",
             fontsize=6.7, color=S.MUTED)

    S.footer(fig, "Data: claim_table.csv N15-N19 (targeted adoption), N32 (untouched), N33 "
                  "(difference in differences); docs/interactive/vote_trace.json (the trace).",
             y=0.0)
    png, svg = S.save(fig, out, "fig_mech_readout")
    print("wrote", png)
    print("wrote", svg)


def crossover(root, out):
    fig = plt.figure(figsize=(8.8, 4.0))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(2, 93, "The three-acquisition crossover: asked for, and not backed",
            fontsize=13, fontweight="bold", color=S.INK)
    ax.text(2, 86.5,
            "four cells, both acquisitions of a person against the two of a partner, and the "
            "interaction that separates the pair from the population",
            fontsize=7.2, color=S.MUTED)

    cells = [("00", "neither carries the partner's label"),
             ("10", "A carries it, B does not"),
             ("01", "B carries it, A does not"),
             ("11", "both carry it")]
    for i, (code, text) in enumerate(cells):
        col, row = i % 2, i // 2
        x, y = 8 + col * 22, 62 - row * 24
        ax.add_patch(FancyBboxPatch((x, y), 19, 19,
                                    boxstyle="round,pad=0,rounding_size=0.8",
                                    facecolor="#fbfbfc", edgecolor=S.FAINT, lw=1.0))
        ax.text(x + 1.6, y + 15.4, f"cell {code}", fontsize=7.0, color=S.INK,
                fontweight="bold")
        ax.text(x + 1.6, y + 11.6, text, fontsize=6.0, color=S.MUTED)
        ax.text(x + 1.6, y + 6.4, "no value", fontsize=6.4, color=S.BAL, style="italic")

    ax.text(56, 82, "WHAT EXISTS", fontsize=6.6, color=S.MUTED, fontweight="bold")
    ax.text(56, 76,
            "experiments/04_smoothing_tolerance/crossover.py, which computes the four\n"
            "cells, the excess over the 00 baseline, the interaction S11 - S10 - S01 + S00\n"
            "with a paired bootstrap, and the unrelated-swap control",
            fontsize=6.6, color=S.INK, linespacing=1.5, va="top")
    ax.text(56, 52, "WHAT DOES NOT", fontsize=6.6, color=S.MUTED, fontweight="bold")
    ax.text(56, 46,
            "no claim row carries the four cells or the interaction, and no output file\n"
            "for them is committed: claim_table.csv has no row whose outcome is a\n"
            "crossover cell. The panel stays empty rather than being reconstructed\n"
            "from the write-up's prose.\n\n"
            "What would fill it: crossover.py, in this repository, reads\n"
            "crossover/vol/shard*.npz, the 24-cubed volume shards for the repeat-\n"
            "acquisition panel, and those are written by\n"
            "experiments/04_smoothing_tolerance/extract.py from the Kaggle JPEG tree.\n"
            "Neither the shards nor the tree is in this environment, so the cells are a\n"
            "data gap a reader can close and not an oversight.",
            fontsize=6.6, color=S.BAL, linespacing=1.5, va="top")
    ax.text(6, 24, "WHY IT MATTERS", fontsize=6.6, color=S.MUTED, fontweight="bold")
    ax.text(6, 18,
            "the interaction is what separates a cue that travels with the person from\n"
            "one that travels with the acquisition. Without a claim row it is a gap in\n"
            "the audit, not a number to draw.",
            fontsize=6.6, color=S.INK, linespacing=1.5, va="top")

    S.footer(fig, "Data: claim_table.csv (no crossover row exists); "
                  "experiments/04_smoothing_tolerance/crossover.py (the script).", y=0.0)
    png, svg = S.save(fig, out, "fig_mech_crossover")
    print("wrote", png)
    print("wrote", svg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = args.out or os.path.join(args.root, "docs", "figures")
    readout(args.root, out)
    crossover(args.root, out)


if __name__ == "__main__":
    main()
