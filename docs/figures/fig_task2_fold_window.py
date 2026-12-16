#!/usr/bin/env python3
"""Task 2: fold-routed selected windows vs random-window spread (≠ paired CI).

Reads research/window_removal_20261215/outputs/routed.json
Writes docs/figures/fig_task2_fold_window.png/.pdf
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "experiments", "03_wrong_label_adoption"))
from figstyle import (  # noqa: E402
    INK,
    MUTED,
    RULE,
    SCALE,
    canvas,
    footer,
    rule,
    save,
)

ROUTED = os.path.join(
    ROOT, "research", "window_removal_20261215", "outputs", "routed.json"
)
OUT_DIR = os.path.join(ROOT, "docs", "figures")


def main():
    with open(ROUTED) as fh:
        d = json.load(fh)
    g = d["paired"]["gradient"]["true_class_score"]
    o = d["paired"]["occlusion"]["true_class_score"]
    r = d["random"]
    g_mean, g_lo, g_hi = g["mean"], g["ci"][0], g["ci"][1]
    o_mean, o_lo, o_hi = o["mean"], o["ci"][0], o["ci"][1]
    r_mean = r["true_class_score_change"]
    r_lo, r_hi = r["true_class_score_span"]

    fig, ax = canvas(92.0, 48.0)
    ax.text(2.0, 44.5, "Fold-routed removal: selected windows vs random spread",
            fontsize=SCALE["display"], fontweight="bold", color=INK, va="center")
    ax.text(2.0, 41.8,
            "paired CI = uncertainty of the selected contrast · "
            "random span = distribution of same-width deletions",
            fontsize=SCALE["body"], color=MUTED, va="center")
    rule(ax, 2.0, 90.0, 39.5)

    # horizontal axis for score change
    x0, x1, y = 18.0, 88.0, 22.0
    ax.plot([x0, x1], [y, y], color=RULE, linewidth=1.2, zorder=1)
    ax.plot([x0, x0], [y - 0.6, y + 0.6], color=MUTED, linewidth=1.0)
    # map change in [-0.01, 0.01] to x
    def X(v):
        return x0 + (v + 0.01) / 0.02 * (x1 - x0)

    ax.plot([X(0), X(0)], [y - 8, y + 10], color=RULE, linewidth=0.8, linestyle=(0, (2, 2)))
    ax.text(X(0), y + 11.2, "0", ha="center", fontsize=SCALE["footer"], color=MUTED)

    # random spread band (hatch = not a CI; grayscale-safe)
    ax.fill_between([X(r_lo), X(r_hi)], y - 6.5, y + 6.5,
                    facecolor="#dddddd", edgecolor=MUTED, hatch="///",
                    linewidth=0.6, zorder=2)
    ax.plot([X(r_mean), X(r_mean)], [y - 6.5, y + 6.5], color=MUTED,
            linewidth=1.4, zorder=3)
    ax.text(X(r_mean), y - 8.2, "random-window spread\n(not a CI)",
            ha="center", va="top", fontsize=SCALE["label"], color=MUTED)

    # occlusion paired — filled circle
    yo = y + 4.5
    ax.plot([X(o_lo), X(o_hi)], [yo, yo], color=INK, linewidth=2.2, zorder=4)
    ax.plot([X(o_mean)], [yo], marker="o", color=INK, markersize=6, zorder=5)
    ax.text(4.0, yo, "occlusion\npaired CI", va="center", fontsize=SCALE["label"], color=INK)

    # gradient paired — open square (shape, not hue)
    yg = y - 4.5
    ax.plot([X(g_lo), X(g_hi)], [yg, yg], color=INK, linewidth=2.2,
            linestyle=(0, (3, 1.5)), zorder=4)
    ax.plot([X(g_mean)], [yg], marker="s", color="white", markersize=6,
            markeredgecolor=INK, markeredgewidth=1.4, zorder=5)
    ax.text(4.0, yg, "gradient\npaired CI", va="center", fontsize=SCALE["label"], color=INK)

    ax.text(46.0, 8.5,
            f"occlusion Δ {o_mean:+.4f}  [{o_lo:+.4f}, {o_hi:+.4f}]   ·   "
            f"gradient Δ {g_mean:+.4f}  [{g_lo:+.4f}, {g_hi:+.4f}]",
            ha="center", fontsize=SCALE["body"], color=INK)
    ax.text(46.0, 6.2,
            f"random mean {r_mean:+.4f}; span [{r_lo:+.4f}, {r_hi:+.4f}]  ·  R01–R03",
            ha="center", fontsize=SCALE["label"], color=MUTED)

    footer(ax, 2.0, 2.5,
           "window_removal_20261215/outputs/routed.json · spread ≠ paired CI",
           mono=True)
    paths = save(fig, OUT_DIR, "fig_task2_fold_window")
    print("wrote", paths)


if __name__ == "__main__":
    main()
