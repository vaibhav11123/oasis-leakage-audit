#!/usr/bin/env python3
"""Task 3 hero: frozen four-arm border refit (ORIGINAL, SELF-PASTE, SAME-CLASS, OPPOSITE).

Reads research/border_refit_20261215/outputs/scores.json → auroc.unweighted.
Writes docs/figures/fig_task3_frozen_four.png/.pdf

Shell and mask are forbidden on this canvas.
"""
from __future__ import annotations

import json
import os
import sys

from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "experiments", "03_wrong_label_adoption"))
from figstyle import (  # noqa: E402
    AMBER,
    AMBER_EDGE,
    AMBER_INK,
    FRAME,
    GROUND,
    INK,
    MUTED,
    NAVY,
    RULE,
    SCALE,
    TILE_EDGE,
    TILE_FACE,
    canvas,
    footer,
    rule,
    save,
    scan_tile,
)

SCORES = os.path.join(
    ROOT, "research", "border_refit_20261215", "outputs", "scores.json"
)
OUT_DIR = os.path.join(ROOT, "docs", "figures")


def load_aurocs():
    with open(SCORES) as fh:
        data = json.load(fh)
    uw = data["auroc"]["unweighted"]
    return {
        "original": float(uw["original"]),
        "self_paste": float(uw["self_paste"]),
        "same_class_donor": float(uw["same_class_donor"]),
        "opposite_class_donor": float(uw["opposite_class_donor"]),
    }


def fmt(x: float) -> str:
    return f"{x:.3f}"


def draw_panel(ax, cx, cy, size, title, subtitle, auroc, border_mode):
    """border_mode: none | self | same | opposite"""
    ax.text(cx, cy + size / 2 + 3.6, title, ha="center", va="center",
            fontsize=SCALE["title"], fontweight="bold", color=INK)
    ax.text(cx, cy + size / 2 + 1.8, subtitle, ha="center", va="center",
            fontsize=SCALE["label"], color=MUTED)

    scan_tile(ax, cx, cy, size, edge=TILE_EDGE, face=TILE_FACE)
    half = size / 2.0
    x0, y0 = cx - half, cy - half
    ring_w = size * 0.08

    if border_mode == "none":
        ax.add_patch(Rectangle((x0, y0), size, size, fill=False,
                               edgecolor=NAVY, linewidth=1.4, zorder=5))
    elif border_mode == "self":
        ax.add_patch(Rectangle((x0, y0), size, size, fill=False,
                               edgecolor=NAVY, linewidth=1.4, zorder=5))
        ax.add_patch(Rectangle(
            (x0 + ring_w * 0.35, y0 + ring_w * 0.35),
            size - ring_w * 0.7, size - ring_w * 0.7,
            fill=False, edgecolor=MUTED, linewidth=1.0,
            linestyle=(0, (2.5, 2.0)), zorder=6))
        ax.text(cx, cy - half - 1.35, "edit control", ha="center",
                fontsize=SCALE["footer"], color=MUTED)
    elif border_mode == "same":
        ax.add_patch(Rectangle((x0, y0), size, size, fill=False,
                               edgecolor=NAVY, linewidth=1.2, zorder=5))
        ax.add_patch(FancyBboxPatch(
            (x0 - 0.15, y0 - 0.15), size + 0.3, size + 0.3,
            boxstyle="round,pad=0,rounding_size=0.35",
            facecolor="none", edgecolor=TILE_EDGE, linewidth=2.2, zorder=6))
        ax.text(cx, cy - half - 1.35, "donor border", ha="center",
                fontsize=SCALE["footer"], color=MUTED)
    elif border_mode == "opposite":
        ax.add_patch(Rectangle((x0, y0), size, size, fill=False,
                               edgecolor=NAVY, linewidth=1.2, zorder=5))
        ax.add_patch(FancyBboxPatch(
            (x0 - 0.2, y0 - 0.2), size + 0.4, size + 0.4,
            boxstyle="round,pad=0,rounding_size=0.35",
            facecolor="none", edgecolor=INK, linewidth=2.6, zorder=6))
        # solid corner mark: what changed (shape + fill, not hue)
        ax.add_patch(Rectangle((x0 + size - ring_w * 1.6, y0 + size - ring_w * 1.6),
                               ring_w * 1.4, ring_w * 1.4,
                               facecolor=INK, edgecolor=INK,
                               linewidth=0.8, zorder=7))
        ax.text(cx, cy - half - 1.35, "donor border · what changed", ha="center",
                fontsize=SCALE["footer"], color=INK)

    ax.text(cx, cy - half - 3.0, f"AUROC {fmt(auroc)}", ha="center", va="center",
            fontsize=SCALE["value"], color=INK, fontweight="bold")


def main():
    a = load_aurocs()
    assert abs(a["original"] - a["self_paste"]) < 1e-12
    assert abs(a["original"] - 0.7876171911259631) < 1e-9
    assert abs(a["opposite_class_donor"] - 0.5819177573563539) < 1e-9

    fig, ax = canvas(92.0, 52.0)
    ax.text(2.0, 48.5,
            "Frozen border refit: four arms, one protocol",
            fontsize=SCALE["display"], fontweight="bold", color=INK, va="center")
    ax.text(2.0, 45.8,
            "self-paste tests the edit; donor arms substitute the border ring · "
            "unweighted AUROC · 347 patients",
            fontsize=SCALE["body"], color=MUTED, va="center")
    rule(ax, 2.0, 90.0, 43.6, color=RULE, width=0.8)

    size = 7.2
    y = 28.0
    panels = [
        (14.0, "ORIGINAL", "unedited", a["original"], "none"),
        (36.0, "SELF-PASTE", "edit-operation control", a["self_paste"], "self"),
        (58.0, "SAME-CLASS DONOR", "substituted border, same CDR",
         a["same_class_donor"], "same"),
        (80.0, "OPPOSITE-CLASS DONOR", "substituted border, opposite class",
         a["opposite_class_donor"], "opposite"),
    ]
    for cx, title, sub, val, mode in panels:
        draw_panel(ax, cx, y, size, title, sub, val, mode)

    # hero contrast callout
    ax.text(46.0, 12.5,
            f"Headline contrast  {fmt(a['original'])}  →  {fmt(a['opposite_class_donor'])}"
            f"   (written 0.788 → 0.582)",
            ha="center", va="center", fontsize=SCALE["body"], color=INK)
    ax.text(46.0, 10.2,
            "same-class rises; opposite-class falls; self-paste Δ = 0",
            ha="center", va="center", fontsize=SCALE["label"], color=MUTED)

    footer(
        ax, 2.0, 3.2,
        "RF01–RF04 · border_refit_20261215 · unweighted AUROC · "
        f"{fmt(a['original'])} / {fmt(a['self_paste'])} / "
        f"{fmt(a['same_class_donor'])} / {fmt(a['opposite_class_donor'])}",
        mono=True,
    )
    footer(ax, 2.0, 1.6,
           "schematic tiles only · shell and mask are separate experiments",
           color=MUTED)

    paths = save(fig, OUT_DIR, "fig_task3_frozen_four")
    print("wrote", paths)


if __name__ == "__main__":
    main()
