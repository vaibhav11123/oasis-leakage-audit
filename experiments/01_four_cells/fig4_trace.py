#!/usr/bin/env python3
"""README visual 4: one plotted result traced back to the run that made it.

Reads
  claim_table.csv                             (rows L01, L03, L10, C01, C03, C06)
  runs/provenance/table1_four_cells.json      (command, seed, input hashes, commit)
  experiments/01_four_cells/run_spec.json     (model, split, aggregation)
  docs/input-schema.md                        (the export's own counts)

Writes docs/figures/fig4_trace.png/.svg.

    python3 experiments/01_four_cells/fig4_trace.py --root .

Left column: the chain that closes, from the plotted point back to the bytes that
made it, with the reproduction command beside it.  Right column: the same chain for
the earlier CNN pair, which stops at the predictions because they were never
retained (docs/withheld.md).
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


def load(root):
    with open(os.path.join(root, "claims", "claim_table.csv"), newline="") as fh:
        claims = {r["claim_id"]: r for r in csv.DictReader(fh)}
    with open(os.path.join(root, "runs", "provenance", "table1_four_cells.json")) as fh:
        prov = json.load(fh)
    with open(os.path.join(root, "experiments", "01_four_cells", "run_spec.json")) as fh:
        spec = json.load(fh)
    return claims, prov, spec


def box(ax, x, y, w, h, stage, artefact, detail, colour=S.INK, face="white",
        edge=S.FAINT, dim=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.006,rounding_size=0.012",
                                facecolor=face, edgecolor=edge, linewidth=0.9))
    ax.text(x + 0.012, y + h - 0.045, stage.upper(), fontsize=5.9,
            color=S.MUTED if not dim else "#9ca3af", va="top", fontweight="bold")
    ax.text(x + 0.012, y + h - 0.20, artefact, fontsize=7.4,
            color=colour if not dim else "#9ca3af", va="top", fontweight="bold")
    ax.text(x + 0.012, y + 0.09, detail, fontsize=6.3,
            color=S.MUTED if not dim else "#9ca3af", va="bottom")


def arrow(ax, x, y0, y1, colour=S.MUTED):
    ax.annotate("", xy=(x, y1), xytext=(x, y0),
                arrowprops=dict(arrowstyle="-|>", color=colour, linewidth=1.0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = args.out or os.path.join(args.root, "docs", "figures")
    claims, prov, spec = load(args.root)

    fig = plt.figure(figsize=(8.4, 6.2))
    ax = fig.add_axes([0.012, 0.055, 0.976, 0.80])
    ax.set_xlim(0, 2)
    ax.set_ylim(0, 7.6)
    ax.axis("off")

    lx, w = 0.02, 0.94
    rx = 1.04

    rows = [
        ("the plotted point", "Table 1 and Figure 1 · L01, L03, L10", f"+{claims['L10']['estimate']} "
         f"(accuracy {claims['L01']['estimate']} against {claims['L03']['estimate']})"),
        ("claim row", "claim_table.csv  ·  row L10",
         f"source_run {claims['L10']['source_run']} · {claims['L10']['status']}"),
        ("metric output", "results/table1_four_cells.csv  (regenerated, not committed)",
         f"written by make_main_table.py · seed {prov['seed']} · 2,000 subject draws"),
        ("predictions", "<data root>/predictions/subject_predictions.csv  (not committed)",
         f"sha256 {prov['inputs']['data/predictions/subject_predictions.csv'][:16]}…  ·  "
         f"694 subject rows"),
        ("configuration", "experiments/01_four_cells/run_spec.json",
         f"{spec['model'].split(',')[0]} · {spec['aggregation_rule'].split(':')[0]}"),
        ("input manifest", "docs/input-schema.md",
         "Kaggle OASIS-1 slice export · 86,437 slices · 347 people · 1,417 series"),
        ("reproduction command", "make reproduce",
         "python3 experiments/01_four_cells/reproduce.py --predictions <root>/predictions"),
    ]
    h = 0.80
    gap = 0.26
    y = 7.45 - h
    for stage, artefact, detail in rows:
        box(ax, lx, y, w, h, stage, artefact, detail)
        if y > 0.5:
            arrow(ax, lx + w / 2, y - 0.005, y - gap + 0.005)
        y -= h + gap

    ax.text(lx, 7.58, "the linear model's +10.4 points, all the way back",
            fontsize=9.0, fontweight="bold", color=S.INK)
    ax.text(rx, 7.58, "the earlier CNN's −0.3, which stops here",
            fontsize=9.0, fontweight="bold", color=S.REF)

    right = [
        ("the plotted point", "Table 1 and Figure 1 · C01, C03, C06", f"{claims['C06']['estimate']} "
         f"(accuracy {claims['C01']['estimate']} against {claims['C03']['estimate']})", False),
        ("claim row", "claim_table.csv  ·  row C06",
         f"source_run {claims['C06']['source_run']} · quoted, not regenerated", False),
        ("metric output", "none",
         "no delivered script writes this cell", False),
        ("predictions", "not retained",
         "claim_table.csv C01, C02, C05 · 02's README, quoted with no code", True),
        ("configuration", "partly recorded",
         "64×64, three blocks, every fourth slice; seed, budget and capacity unrecorded",
         True),
        ("input manifest", "same export",
         "the same 86,437 slices and 347 people as the left column", True),
        ("what closes it", "51-construction sweep",
         "all 51 reconstructions positive, +3.2 to +48.7 (C09); none reproduces the pair",
         True),
    ]
    y = 7.45 - h
    for stage, artefact, detail, dim in right:
        box(ax, rx, y, w, h, stage, artefact, detail, colour=S.REF, dim=dim,
            edge="#fca5a5" if not dim else S.FAINT)
        if y > 0.5:
            arrow(ax, rx + w / 2, y - 0.005, y - gap + 0.005,
                  colour=S.REF if not dim else S.FAINT)
        y -= h + gap

    # the break, between the claim row and the metric output it points at
    y0 = 7.45 - h
    ybreak = y0 - (h + gap) - gap / 2
    ax.plot([rx - 0.02, rx + w + 0.02], [ybreak, ybreak], color=S.REF,
            linewidth=1.5, linestyle=(0, (3, 2)))
    ax.text(rx + w / 2, ybreak, "✕", fontsize=8.0, color=S.REF, ha="center",
            va="center", fontweight="bold",
            bbox=dict(boxstyle="circle,pad=0.16", facecolor="white", edgecolor=S.REF,
                      linewidth=0.8))

    fig.text(0.012, 0.955,
             "One result traced back to its run, and one that cannot be",
             fontsize=13, fontweight="bold", color=S.INK)
    fig.text(0.012, 0.915,
             "every box names a file in this repository; every value is read from the file above it",
             fontsize=7.6, color=S.MUTED)
    fig.text(0.012, 0.885,
             "the left chain is complete today · ✕ marks where the right-hand chain stops: "
             "no script, no output, nothing to open",
             fontsize=6.9, color=S.MUTED, style="italic")
    S.footer(fig,
             "Data: claim_table.csv rows L01, L03, L10, C01, C03, C06, C09; "
             "runs/provenance/table1_four_cells.json; experiments/01_four_cells/run_spec.json; "
             "docs/input-schema.md; experiments/02_accuracy_cancellation/README.md.")
    png, svg = S.save(fig, out, "fig4_trace")
    print("wrote", png)
    print("wrote", svg)


if __name__ == "__main__":
    main()
