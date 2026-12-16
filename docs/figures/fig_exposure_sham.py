#!/usr/bin/env python3
"""Exposure matched sham at dose 8: same-person vs unrelated; ES01 10.95 vs display 10.96.

Reads research/exposure_curve_20261215/outputs/sham.json
Writes docs/figures/fig_exposure_sham.png/.pdf
"""
from __future__ import annotations

import json
import os
import sys

from matplotlib.patches import FancyBboxPatch

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "experiments", "03_wrong_label_adoption"))
from figstyle import (  # noqa: E402
    AMBER,
    AMBER_EDGE,
    AMBER_INK,
    GROUND,
    INK,
    MUTED,
    NAVY,
    RULE,
    SCALE,
    canvas,
    footer,
    rule,
    save,
)

SHAM = os.path.join(
    ROOT, "research", "exposure_curve_20261215", "outputs", "sham.json"
)
OUT_DIR = os.path.join(ROOT, "docs", "figures")


def main():
    with open(SHAM) as fh:
        d = json.load(fh)
    same = float(d["arms"]["same_person"]["accuracy"])
    unr = float(d["arms"]["unrelated"]["accuracy"])
    pts = float(d["contrasts"]["same_minus_unrelated"]["accuracy_points"])
    lo, hi = d["contrasts"]["same_minus_unrelated"]["accuracy_interval"]
    patients = int(d.get("patients", 347))
    dose = int(d.get("dose", 8))

    same_pct = same * 100
    unr_pct = unr * 100
    display_diff = round(same_pct, 2) - round(unr_pct, 2)

    fig, ax = canvas(92.0, 42.0)
    ax.text(2.0, 38.5, "Matched exposure sham at dose 8",
            fontsize=SCALE["display"], fontweight="bold", color=INK, va="center")
    ax.text(2.0, 35.8,
            f"{patients} patients · 5-NN · nothing fitted · Inspect sham.json",
            fontsize=SCALE["body"], color=MUTED, va="center")
    rule(ax, 2.0, 90.0, 33.8)

    # two bars
    def bar(x, h, label, value, color):
        ax.add_patch(FancyBboxPatch((x, 10.0), 22.0, h,
                                    boxstyle="round,pad=0,rounding_size=0.4",
                                    facecolor=color, edgecolor=NAVY,
                                    linewidth=1.0, zorder=3))
        ax.text(x + 11.0, 10.0 + h + 1.4, label, ha="center",
                fontsize=SCALE["title"], color=INK)
        ax.text(x + 11.0, 10.0 + h / 2.0, f"{value:.2f}%", ha="center", va="center",
                fontsize=SCALE["value"], color=INK, fontweight="bold", zorder=4)

    bar(12.0, same * 22.0, "same-person", same_pct, "#dfe6ef")
    bar(42.0, unr * 22.0, "unrelated", unr_pct, "#eeece5")

    ax.add_patch(FancyBboxPatch((68.0, 14.0), 20.0, 14.0,
                                boxstyle="round,pad=0,rounding_size=0.5",
                                facecolor=AMBER, edgecolor=AMBER_EDGE,
                                linewidth=1.2, zorder=3))
    ax.text(78.0, 24.5, "ES01", ha="center", fontsize=SCALE["label"],
            color=AMBER_INK, fontweight="bold")
    ax.text(78.0, 21.0, f"+{pts:.2f} pp", ha="center",
            fontsize=SCALE["value"], color=AMBER_INK, fontweight="bold")
    ax.text(78.0, 17.0, f"[{lo:.2f}, {hi:.2f}]", ha="center",
            fontsize=SCALE["footer"], color=AMBER_INK)

    ax.text(46.0, 6.8,
            f"Displayed {same_pct:.2f}% − {unr_pct:.2f}% = {display_diff:.2f} after rounding "
            f"the two percents (ES02); claim uses unrounded contrast {pts:.2f}.",
            ha="center", fontsize=SCALE["label"], color=MUTED)
    footer(ax, 2.0, 2.2,
           f"exposure_curve_20261215/outputs/sham.json · dose {dose} · ES01 / ES02",
           mono=True)
    paths = save(fig, OUT_DIR, "fig_exposure_sham")
    print("wrote", paths)


if __name__ == "__main__":
    main()
