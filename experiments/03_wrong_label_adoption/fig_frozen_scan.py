#!/usr/bin/env python3
"""README centrepiece: the same held-out scan, under three training labels.

One person's evaluation acquisition is scored three times. The image never changes;
what changes is the label attached to the person's own training acquisitions. The
figure reads left to right: training tiles with their label tags, the fixed test scan
in the same column in every row, and the decision it produces on one shared scale.

Every number is read from claims/claim_table.csv and checked against the label the
figure prints, so a change in the table that the figure does not reflect fails here
rather than shipping a stale picture.

    python3 experiments/03_wrong_label_adoption/fig_frozen_scan.py --root .

Writes docs/figures/fig_frozen_scan.png and .pdf.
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
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Ellipse

INK = "#16181d"
MUTED = "#6b7280"
RULE = "#e6e3db"
GROUND = "#fbfaf7"
TILE = "#eceae4"
TILE_EDGE = "#b9b5aa"
NAVY = "#1f3a5f"
AMBER_FACE = "#fbe6c4"
AMBER_EDGE = "#a8620c"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "text.color": INK,
    "figure.dpi": 110,
    "savefig.dpi": 220,
})


def claims(root):
    with open(os.path.join(root, "claims", "claim_table.csv"), newline="") as fh:
        return {r["claim_id"]: r for r in csv.DictReader(fh)}


def numbers(rows):
    """The values this figure prints, read from the claim table and checked."""
    n14 = rows["N14"]["estimate"]
    pairs = int(re.search(r"(\d+) disjoint pairs", n14).group(1))
    targeted = int(re.search(r"(\d+) targeted", n14).group(1))
    untouched = int(re.search(r"(\d+) untouched", n14).group(1))
    cdr0 = int(re.search(r"(\d+) at CDR 0", n14).group(1))
    cdr05 = int(re.search(r"(\d+) at CDR 0\.5", n14).group(1))

    parts = [p.strip() for p in rows["N15"]["estimate"].split("/")]
    on_target, on_unrelated = float(parts[0]), float(parts[1])

    lo, hi = (float(v) for v in rows["T02"]["estimate"].split("-"))
    clo, chi = (float(v) for v in rows["T03"]["estimate"].split("-"))

    assert (pairs, targeted, untouched) == (70, 65, 75), (pairs, targeted, untouched)
    assert (cdr0, cdr05) == (135, 70), (cdr0, cdr05)
    assert (on_target, on_unrelated) == (1.0, 0.0), (on_target, on_unrelated)
    assert (lo, hi) == (0.738, 0.985), (lo, hi)
    assert (clo, chi) == (0.040, 0.227), (clo, chi)
    return dict(pairs=pairs, targeted=targeted, untouched=untouched, cdr0=cdr0,
                cdr05=cdr05, on_target=on_target, on_unrelated=on_unrelated,
                lo=lo, hi=hi, clo=clo, chi=chi)


def scan_tile(ax, cx, cy, size, edge, edge_w):
    """A small grayscale schematic of one acquisition. No anatomy is implied."""
    x0, y0 = cx - size / 2, cy - size / 2
    body = FancyBboxPatch((x0, y0), size, size,
                          boxstyle="round,pad=0,rounding_size=%.2f" % (size * 0.10),
                          facecolor=TILE, edgecolor=edge, linewidth=edge_w, zorder=2)
    ax.add_patch(body)
    for i, frac in enumerate((0.66, 0.46, 0.27)):
        e = Ellipse((cx, cy - size * 0.03), size * frac, size * frac * 0.84,
                    facecolor="none", edgecolor="#cbc7bd" if i else "#c2beb3",
                    linewidth=0.9, zorder=3)
        e.set_clip_path(body)
        ax.add_patch(e)
    ax.plot([cx], [cy - size * 0.03], marker="o", markersize=1.1,
            color="#bcb8ae", zorder=3)


def label_tag(ax, cx, cy, text, changed, width, height=2.3, size=6.6):
    """The training label, outside the tile. Striped amber means deliberately changed."""
    x0, y0 = cx - width / 2, cy - height / 2
    box = "round,pad=0,rounding_size=0.35"
    if changed:
        ax.add_patch(FancyBboxPatch((x0, y0), width, height, boxstyle=box,
                                    facecolor=AMBER_FACE, edgecolor="#e6c294",
                                    linewidth=0.0, hatch="///", zorder=4))
        ax.add_patch(FancyBboxPatch((x0, y0), width, height, boxstyle=box,
                                    facecolor="none", edgecolor=AMBER_EDGE,
                                    linewidth=1.1, zorder=5))
        colour = "#6f4007"
    else:
        ax.add_patch(FancyBboxPatch((x0, y0), width, height, boxstyle=box,
                                    facecolor="#ffffff", edgecolor="#9c988e",
                                    linewidth=1.0, zorder=4))
        colour = INK
    pill = dict(boxstyle="round,pad=0.22", facecolor="#fffdf7", edgecolor="none")
    ax.text(cx, cy, text, ha="center", va="center", fontsize=size,
            color=colour, zorder=6, bbox=pill if changed else None)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = args.out or os.path.join(args.root, "docs", "figures")
    os.makedirs(out, exist_ok=True)

    v = numbers(claims(args.root))

    fig = plt.figure(figsize=(9.2, 6.6))
    fig.patch.set_facecolor(GROUND)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 92)
    ax.set_ylim(0, 66)
    ax.set_aspect("equal")
    ax.axis("off")

    # ---- level 1: the sentence ------------------------------------------------
    ax.text(3.2, 62.6,
            "The scan never changes. Only the label on the person's training images does.",
            fontsize=13.2, fontweight="bold", color=INK, va="center")
    ax.text(3.2, 59.2,
            "One held-out acquisition of one person, scored three times by the same readout. "
            "The evaluation image is identical in every row.",
            fontsize=8.6, color=MUTED, va="center")
    ax.text(88.8, 59.2, "", fontsize=7.2, color=MUTED, va="center", ha="right")
    rows = [
        dict(yc=47.0, name="recorded labels",
             sub=["the person's own label,", "unchanged"],
             tag="non-demented", changed=False,
             pred="predicts non-demented: the person's own class",
             predsub="the nearest training scan is the person's own, carrying their own label",
             value=0.0, filled=False, note="holds by construction: no wrong label exists"),
        dict(yc=33.0, name="targeted change",
             sub=["the label swapped with the", "matched partner's"],
             tag="very mild", changed=True,
             pred="predicts very mild: the partner's class",
             predsub="the nearest scan is still the person's own; its tag now says very mild",
             value=v["on_target"], filled=True, note="1-NN adoption on the 65 targeted"),
        dict(yc=19.0, name="unrelated change",
             sub=["a label drawn from an", "unrelated person"],
             tag="unrelated", changed=True,
             pred="predicts that unrelated class, not the partner's",
             predsub="the same number of labels change; none of them belongs to the partner",
             value=v["on_unrelated"], filled=True, note="1-NN adoption on the 65 targeted"),
    ]

    guide_x, tile_y_off = 40.0, 1.4
    ax.text(27.0, 53.6, "training acquisitions", fontsize=7.0, color=MUTED,
            ha="center", va="center")
    ax.plot([guide_x, guide_x], [12.6, 53.4], color=RULE, linewidth=1.1, zorder=0)

    for r in rows:
        yc = r["yc"]
        ax.text(3.2, yc + 4.3, r["name"], fontsize=10.4, fontweight="bold",
                color=INK, va="center")
        ax.text(3.2, yc + 2.4, r["sub"][0], fontsize=7.4, color=MUTED, va="center")
        ax.text(3.2, yc + 0.7, r["sub"][1], fontsize=7.4, color=MUTED, va="center")

        for tx in (23.0, 31.0):
            scan_tile(ax, tx, yc + tile_y_off, 4.8, edge=TILE_EDGE, edge_w=0.9)
            label_tag(ax, tx, yc - 2.7, r["tag"], r["changed"], width=7.4)

        scan_tile(ax, guide_x, yc + tile_y_off, 7.6, edge=NAVY, edge_w=1.7)
        ax.text(guide_x, yc + 5.5, "FIXED TEST SCAN", fontsize=7.2, color=NAVY,
                ha="center", va="center", fontweight="bold")

        ax.add_patch(FancyArrowPatch((guide_x + 4.6, yc + tile_y_off),
                                     (guide_x + 6.6, yc + tile_y_off),
                                     arrowstyle="-|>", mutation_scale=9,
                                     color=MUTED, linewidth=1.0, zorder=3))

        ax.text(47.0, yc + 3.3, r["pred"], fontsize=8.6, color=INK, va="center")
        ax.text(47.0, yc + 1.5, r["predsub"], fontsize=7.2, color=MUTED, va="center")

        # one shared 0-1 scale, drawn per row so the three values line up
        y = yc - 2.7
        ax.plot([47.0, 83.0], [y, y], color=RULE, linewidth=1.6, zorder=1)
        xv = 47.0 + 36.0 * r["value"]
        if r["filled"]:
            ax.plot([xv], [y], marker="o", markersize=6.4, color=NAVY, zorder=6)
        else:
            ax.plot([xv], [y], marker="o", markersize=6.4, markerfacecolor=GROUND,
                    markeredgecolor=NAVY, markeredgewidth=1.3, zorder=6)
        left = r["value"] < 0.5
        ax.text(xv + (1.0 if left else -1.0), y + 1.35, f"{r['value']:.3f}",
                ha="left" if left else "right", va="center", fontsize=7.8, color=INK)
        ax.text(xv + (1.0 if left else -1.0), y - 1.45, r["note"],
                ha="left" if left else "right", va="center", fontsize=6.9, color=MUTED)

    # ---- the shared scale, labelled once --------------------------------------
    y_axis = 11.2
    ax.plot([47.0, 83.0], [y_axis, y_axis], color="#b8b4a9", linewidth=1.2)
    for t in (0.0, 0.5, 1.0):
        x = 47.0 + 36.0 * t
        ax.plot([x, x], [y_axis, y_axis - 0.6], color="#b8b4a9", linewidth=1.0)
        ax.text(x, y_axis - 1.6, f"{t:.1f}", ha="center", va="center",
                fontsize=7.2, color=MUTED)
    ax.text(47.0, y_axis - 3.3,
            "share of the same 65 targeted people whose decision lands on the partner's label",
            fontsize=7.2, color=MUTED, ha="left", va="center")

    # ---- footer: cohort, scoring unit, evidence -------------------------------
    ax.plot([3.2, 88.8], [6.9, 6.9], color=RULE, linewidth=1.0)
    ax.text(3.2, 5.2,
            f"{v['cdr0'] + v['cdr05']} subjects at CDR 0 or 0.5, {v['pairs']} matched pairs, "
            f"{v['targeted']} targeted and {v['untouched']} untouched  ·  one decision per person, "
            "1-NN on 16×32×32 features, nothing fitted",
            fontsize=6.9, color=MUTED, va="center")
    ax.text(3.2, 3.3,
            f"the person shown is CDR 0 and the partner CDR 0.5  ·  learned readouts adopt at "
            f"{v['lo']:.3f} to {v['hi']:.3f} under the targeted change and {v['clo']:.3f} to "
            f"{v['chi']:.3f} under the unrelated change",
            fontsize=6.9, color=MUTED, va="center")
    ax.text(3.2, 1.5, "How it was measured  ·  Trace the result", fontsize=6.9,
            color=NAVY, va="center")
    ax.text(88.8, 1.5, "plain tag = the recorded label   ·   amber striped = deliberately changed",
            fontsize=6.9, color=MUTED, va="center", ha="right")

    for ext in ("png", "pdf"):
        path = os.path.join(out, f"fig_frozen_scan.{ext}")
        fig.savefig(path, facecolor=GROUND, dpi=220)
        print("wrote", path)
    plt.close(fig)
    return 0


if __name__ == "__main__":
    sys.exit(main())
