#!/usr/bin/env python3
"""Deeper page 3: slice position, and the check that needs the images.

Reads
  experiments/16_cnn_reconstruction_sweep/results/position_curve.csv
      (32 rows: 16 positions x 2 splits, aggregates only)
  claims/claim_table.csv                   (L10, L11: what the split moves)

Writes, under docs/figures/
  fig_pos_curve.png/.svg     the linked slice strip and the accuracy curve
  fig_pos_drift.png/.svg     the same index in two people, and why it cannot be shown

Both canvases draw schematics, never a scan: the repository ships no image of a person.
"""
import argparse
import csv
import os
import sys

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style as S  # noqa: E402

POS_CSV = "experiments/16_cnn_reconstruction_sweep/results/position_curve.csv"
MISSING_HINT = (
    "\n  expected aggregate table: experiments/16_cnn_reconstruction_sweep/results/"
    "position_curve.csv\n"
    "  (32 rows: 16 positions x 2 splits). Do not substitute the linear arm's "
    "results/slice_position.csv — that is a different protocol (X05 / R8)."
)


def load(root):
    path = os.path.join(root, POS_CSV)
    if not os.path.exists(path):
        raise SystemExit("missing aggregate table: " + POS_CSV + MISSING_HINT)
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    with open(os.path.join(root, "claims", "claim_table.csv"), newline="") as fh:
        claims = {r["claim_id"]: r for r in csv.DictReader(fh)}
    return rows, claims


def series(rows, split, key):
    sel = sorted((r for r in rows if r["split"] == split), key=lambda r: int(r["position"]))
    return [int(r["position"]) for r in sel], [float(r[key]) for r in sel]


def schematic_tile(ax, x, y, w, h, edge, face="white", lw=0.9, glyph=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.6",
                                facecolor=face, edgecolor=edge, linewidth=lw))
    if glyph:  # an oval, not anatomy: a placeholder that says "a slice lives here"
        ax.add_patch(plt.matplotlib.patches.Ellipse(
            (x + w / 2, y + h / 2), w * 0.62, h * 0.72, facecolor="none",
            edgecolor=edge, linewidth=0.7, alpha=0.55))


def curve(root, out):
    rows, claims = load(root)
    pos_g, acc_g = series(rows, "patient_grouped", "accuracy")
    pos_r, acc_r = series(rows, "slice_random", "accuracy")
    assert pos_g == pos_r and len(pos_g) == 16, (len(pos_g),)
    assert len({r["subjects"] for r in rows}) == 1
    n_subj = rows[0]["subjects"]
    n_slice = rows[0]["slices"]
    step = pos_g[1] - pos_g[0]
    span = pos_g[-1] - pos_g[0]
    assert step == 4 and (span // step + 1) == 16

    lo_g, hi_g = min(acc_g), max(acc_g)
    lo_r, hi_r = min(acc_r), max(acc_r)
    best = pos_g[acc_g.index(hi_g)]

    fig = plt.figure(figsize=(9.4, 4.5))
    fig.text(0.012, 0.945, "Slice position: a real effect, second order to the split",
             fontsize=13, fontweight="bold", color=S.INK)
    fig.text(0.012, 0.893,
             f"{len(pos_g)} sampled positions per series, every fourth slice of the "
             f"{span + 1}-slice span {pos_g[0]} to {pos_g[-1]} · {n_subj} subjects, "
             f"{int(n_slice):,} slices at every position · subject level",
             fontsize=7.4, color=S.MUTED)

    # left: the strip
    axl = fig.add_axes([0.035, 0.30, 0.42, 0.50])
    axl.set_xlim(0, 4.6)
    axl.set_ylim(0, 8.6)
    axl.axis("off")
    axl.text(0.0, 8.25, "THE SLICE STACK, SCHEMATIC", fontsize=6.8, color=S.MUTED,
             fontweight="bold")
    axl.text(0.0, 0.05, "schematic, not a scan: the repository ships no image of a person",
             fontsize=6.4, color=S.MUTED, style="italic")
    for i, p in enumerate(pos_g):
        col, row = i % 4, i // 4
        x, y = col * 1.1, 6.9 - row * 1.9
        hot = p == best
        schematic_tile(axl, x, y, 0.95, 1.5, S.INK if hot else S.FAINT,
                       face=S.HOT_FACE if hot else "white", lw=1.5 if hot else 0.9)
        axl.text(x + 0.475, y - 0.28, str(p), fontsize=5.8,
                 color=S.INK if hot else S.MUTED, ha="center")
    axl.annotate("", xy=(2.3, 8.0), xytext=(2.3, 8.6),
                 arrowprops=dict(arrowstyle="-|>", color=S.MUTED, lw=0.8))
    axl.text(2.45, 8.25, "toward the top of the head", fontsize=6.0, color=S.MUTED)

    # right: the curve — solid filled vs dashed open (print B&W, not hue)
    axr = fig.add_axes([0.53, 0.38, 0.44, 0.44])
    axr.plot(pos_r, acc_r, "-o", color=S.INK, ms=3.8, lw=1.5,
             markerfacecolor=S.INK, markeredgecolor=S.INK,
             label="slice-random split")
    axr.plot(pos_g, acc_g, "--s", color=S.MUTED, ms=3.8, lw=1.5,
             markerfacecolor="white", markeredgecolor=S.INK, markeredgewidth=1.0,
             label="patient-grouped split")
    axr.axvline(best, color=S.INK, lw=0.8, ls=(0, (2, 2)))
    axr.annotate(f"position {best}: the highest grouped accuracy", xy=(best, hi_g),
                 xytext=(best - 14.5, hi_g + 0.012), fontsize=6.2, color=S.INK)
    axr.set_xlabel("slice position (JPEG index)", fontsize=7)
    axr.set_ylabel("accuracy", fontsize=7)
    axr.tick_params(labelsize=6.6)
    axr.legend(fontsize=6.4, frameon=False, loc="lower right")
    S.clean(axr, grid_axis="y")

    fig.text(0.53, 0.255,
             f"position moves accuracy {lo_g:.3f} to {hi_g:.3f} "
             f"(a spread of {(hi_g - lo_g) * 100:.1f} points) under the grouped split",
             fontsize=6.9, color=S.INK)
    fig.text(0.53, 0.195,
             f"the split moves it {claims['L10']['estimate']}, and balanced accuracy "
             f"{claims['L11']['estimate']}: position is real, and it is not the leak",
             fontsize=6.9, color=S.INK)
    fig.text(0.53, 0.130,
             f"random split {lo_r:.3f} to {hi_r:.3f} across the same positions; the two "
             "curves share a shape, so the position effect is not an artefact of the split",
             fontsize=6.4, color=S.MUTED)
    fig.text(0.035, 0.128,
             f"read from {POS_CSV}, which holds one row per position and "
             "split:\nno subject identifier and no per-slice label leaves the script that "
             "writes it", fontsize=6.4, color=S.MUTED)

    S.footer(fig, f"Data: {POS_CSV} (32 rows); claim_table.csv L10, L11. "
                  "No patient image is shown.", y=0.0)
    png, svg = S.save(fig, out, "fig_pos_curve")
    print("wrote", png)
    print("wrote", svg)


def drift(root, out):
    import textwrap
    rows, _ = load(root)
    pos = sorted({int(r["position"]) for r in rows})
    n_slice = int(rows[0]["slices"])
    n_subj = rows[0]["subjects"]
    assert len(pos) == 16

    fig = plt.figure(figsize=(9.2, 4.6))
    fig.text(0.012, 0.945, "The same index in two people: the check that needs the images",
             fontsize=13, fontweight="bold", color=S.INK)
    fig.text(0.012, 0.888,
             f"the export puts every series on the same {len(pos)}-position grid, so an "
             "index is a grid slot, not a registered anatomical position · every panel here "
             "is a schematic, not a scan",
             fontsize=7.4, color=S.MUTED)

    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    hot = 132
    for k, label in enumerate(["person A", "person B"]):
        x0 = 14 + k * 32
        ax.text(x0, 82.5, label, fontsize=7.2, fontweight="bold", color=S.INK)
        ax.text(x0, 78.5, "one series, 16 sampled positions · schematic, not a scan",
                fontsize=6.2, color=S.MUTED)
        for i, p_ in enumerate(pos):
            y = 74 - i * 2.55
            is_hot = p_ == hot
            schematic_tile(ax, x0, y, 24, 1.9, S.INK if is_hot else S.FAINT,
                           face=S.HOT_FACE if is_hot else "white", lw=1.3 if is_hot else 0.8,
                           glyph=False)
            ax.text(x0 - 1.6, y + 0.95, str(p_), fontsize=5.6,
                    color=S.INK if is_hot else S.MUTED, ha="right", va="center")

    ax.text(14, 33.0, "both stacks are schematic, drawn to no subject's anatomy: the "
                      "outlined position is index 132 in each, the same grid slot and, as far "
                      "as these files can say, nothing more",
            fontsize=6.2, color=S.MUTED, style="italic")

    ax.text(6, 27.5, "WHAT THE COMMITTED FILES CAN SAY", fontsize=6.6, color=S.MUTED,
            fontweight="bold")
    ax.text(6, 21.0, textwrap.fill(
        f"every series contributes the same {len(pos)} positions, {n_slice:,} slices at each "
        f"across {n_subj} subjects, so the curve in fig_pos_curve compares like with like "
        "position by position.", 150), fontsize=6.6, color=S.INK, va="top", linespacing=1.5)
    ax.text(6, 11.5, "WHAT THEY CANNOT", fontsize=6.6, color=S.MUTED, fontweight="bold")
    ax.text(6, 6.0, textwrap.fill(
        "whether index 132 lands on the same anatomy in two people; that needs the images, "
        "and a real side-by-side is withheld under the rule.", 150),
        fontsize=6.6, color=S.INK, va="top", linespacing=1.5)

    S.footer(fig, f"Data: {POS_CSV} (positions and counts). The anatomical "
                  "check needs the Kaggle JPEG tree and is not reproducible from this "
                  "repository by design: docs/data-availability.md.", y=0.0)
    png, svg = S.save(fig, out, "fig_pos_drift")
    print("wrote", png)
    print("wrote", svg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = args.out or os.path.join(args.root, "docs", "figures")
    S.repo_file(args.root, "docs/data-availability.md")
    curve(args.root, out)
    drift(args.root, out)


if __name__ == "__main__":
    main()
