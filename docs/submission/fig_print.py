#!/usr/bin/env python3
"""Print-width B&W vector figures for the LaTeX 3-pager.

Writes docs/submission/figures/fig{1,2,3}.pdf
Uses DejaVu Sans, insertion-width layouts, no hue-only encoding.
Labels must remain readable at final print width (no overlap/clipping).
"""
from __future__ import annotations

import csv
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "figures")
INK = "#111111"
MUTED = "#555555"
RULE = "#bbbbbb"
FACE = "#ffffff"
FILL = "#222222"
HATCH_FACE = "#d0d0d0"
WONG_BLUE = "#0072B2"  # Nature Methods Wong palette; dashed line still B&W-safe

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "axes.linewidth": 0.8,
})


def save(fig, stem: str) -> str:
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, stem + ".pdf")
    fig.savefig(path, bbox_inches="tight", facecolor=FACE, pad_inches=0.04)
    plt.close(fig)
    print("wrote", path)
    return path


def fig1():
    n_slices = 8
    rng_left = [
        [1, 0, 1, 1, 0, 1, 0, 1],
        [0, 1, 0, 1, 1, 0, 1, 0],
        [1, 1, 0, 0, 1, 0, 1, 1],
        [0, 0, 1, 1, 0, 1, 0, 1],
        [1, 0, 1, 0, 1, 1, 0, 0],
    ]
    rng_right = [
        [1] * n_slices,
        [1] * n_slices,
        [0] * n_slices,
        [0] * n_slices,
        [1] * n_slices,
    ]

    fig = plt.figure(figsize=(7.0, 1.55))
    ax = fig.add_axes([0.02, 0.08, 0.96, 0.84])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.text(50, 97, "Illustrative fold", ha="center", va="top",
            fontsize=7.5, color=MUTED, fontweight="bold")

    def draw_grid(x0, pattern, title, count):
        ax.text(x0 + 18, 88, title, ha="center", fontsize=7.5, color=INK, fontweight="bold")
        cell_w, cell_h = 4.0, 8.0
        for i, row in enumerate(pattern):
            for j, train in enumerate(row):
                x = x0 + j * (cell_w + 0.55)
                y = 72 - i * (cell_h + 1.2)
                if train:
                    ax.add_patch(Rectangle((x, y), cell_w, cell_h, facecolor=FILL,
                                           edgecolor=INK, linewidth=0.6))
                else:
                    ax.add_patch(Rectangle((x, y), cell_w, cell_h, facecolor=FACE,
                                           edgecolor=INK, linewidth=0.9))
        ax.text(x0 + 18, 12, count, ha="center", va="center",
                fontsize=9.5, fontweight="bold", color=INK)

    draw_grid(4, rng_left, "Random slice split", "347/347 patients overlap")
    draw_grid(54, rng_right, "Patient-grouped split", "0/347 patients overlap")
    save(fig, "fig1")


def fig2():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "results", "slice_position.csv"))))
    pos = [int(r["position"]) for r in rows]
    acc_r = [100 * float(r["accuracy_slice_random"]) for r in rows]
    acc_g = [100 * float(r["accuracy_patient_grouped"]) for r in rows]

    routed = json.load(open(os.path.join(
        ROOT, "research", "window_removal_20261215", "outputs", "routed.json")))
    g = routed["paired"]["gradient"]["true_class_score"]
    o = routed["paired"]["occlusion"]["true_class_score"]
    rnd = routed["random"]
    g_mean, g_lo, g_hi = g["mean"], g["ci"][0], g["ci"][1]
    o_mean, o_lo, o_hi = o["mean"], o["ci"][0], o["ci"][1]
    r_lo, r_hi = rnd["true_class_score_span"]

    fig, (axa, axb) = plt.subplots(
        1, 2, figsize=(7.2, 2.55),
        gridspec_kw={"width_ratios": [1.0, 1.2], "wspace": 0.42})
    fig.patch.set_facecolor(FACE)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.86, bottom=0.16)

    axa.plot(pos, acc_r, "-", color=INK, lw=1.4, label="Random slice split")
    axa.plot(pos, acc_g, "--", color=WONG_BLUE, lw=1.4, label="Patient-grouped split")
    axa.set_xlabel("Stored slice index", fontsize=7.5, color=INK)
    axa.set_ylabel("Slice accuracy (%)", fontsize=7.5, color=INK)
    axa.set_xlim(100, 160)
    axa.tick_params(labelsize=6.5, colors=MUTED)
    for s in ("top", "right"):
        axa.spines[s].set_visible(False)
    axa.spines["left"].set_color(RULE)
    axa.spines["bottom"].set_color(RULE)
    axa.legend(frameon=False, fontsize=6.2, loc="lower right", borderaxespad=0.4)
    axa.text(-0.08, 1.08, "a", transform=axa.transAxes, fontsize=8,
             fontweight="bold", color=INK, va="bottom", ha="left")

    axb.axvline(0, color=RULE, lw=0.9, ls=(0, (2, 2)), zorder=0)
    labs = ["Gradient window", "Occlusion window", "Random windows"]
    ys = [2, 1, 0]
    series = [
        (g_mean, g_lo, g_hi, "paired", "o"),
        (o_mean, o_lo, o_hi, "paired", "s"),
        (None, r_lo, r_hi, "span", None),
    ]
    for (mean, lo, hi, kind, mk), y in zip(series, ys):
        if kind == "paired":
            axb.plot([lo, hi], [y, y], color=INK, lw=1.8, solid_capstyle="butt",
                     clip_on=False)
            axb.plot([mean], [y], marker=mk, color=INK if mk == "o" else "white",
                     markeredgecolor=INK, markersize=5.5, markeredgewidth=1.2,
                     clip_on=False, zorder=3)
        else:
            axb.plot([lo, hi], [y, y], color=MUTED, lw=2.2, ls=(0, (3, 1.6)),
                     solid_capstyle="butt", clip_on=False)
            axb.plot([lo, lo], [y - 0.12, y + 0.12], color=MUTED, lw=1.2,
                     clip_on=False)
            axb.plot([hi, hi], [y - 0.12, y + 0.12], color=MUTED, lw=1.2,
                     clip_on=False)
    axb.set_yticks(ys)
    axb.set_yticklabels(labs, fontsize=7.0, color=INK)
    x_lo = min(g_lo, o_lo, r_lo) - 0.0012
    x_hi = max(g_hi, o_hi, r_hi) + 0.0012
    axb.set_xlim(x_lo, x_hi)
    axb.set_ylim(-0.55, 2.55)
    axb.set_xlabel("Change in mean true-class score", fontsize=7.5, color=INK)
    axb.tick_params(axis="x", labelsize=6.2, colors=MUTED, pad=2)
    axb.tick_params(axis="y", length=0, pad=4)
    axb.set_xticks([-0.0075, -0.005, -0.0025, 0.0, 0.0025, 0.005])
    axb.set_xticklabels(["−0.0075", "−0.005", "−0.0025", "0", "0.0025", "0.005"],
                        fontsize=5.8)
    for s in ("top", "right"):
        axb.spines[s].set_visible(False)
    axb.spines["left"].set_visible(False)
    axb.spines["bottom"].set_color(RULE)
    axb.text(-0.02, 1.08, "b", transform=axb.transAxes, fontsize=8,
             fontweight="bold", color=INK, va="bottom", ha="left")

    save(fig, "fig2")


def fig3():
    """Four arms: same square frame/interior; hatch pasted rings; labels show source."""
    arms = [
        ("Original", None, "0.788"),
        ("Self-paste", "Own ring", "0.788"),
        ("Same-class donor", "Same folder class", "0.881"),
        ("Different-class donor", "Different folder class", "0.582"),
    ]
    fig = plt.figure(figsize=(7.4, 2.15))
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.92])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.text(50, 97, "AUROC", ha="center", va="top", fontsize=8.0,
            color=MUTED, fontweight="bold")

    for i, (lab, source, sc) in enumerate(arms):
        x0 = 2.8 + i * 24.5
        # Outer ring frame
        ax.add_patch(Rectangle((x0, 42), 21, 40,
                               facecolor=FACE, edgecolor=INK, linewidth=2.2))
        if source is not None:
            # Hatched paste band (outer ring area)
            ax.add_patch(Rectangle((x0, 42), 21, 40,
                                   facecolor=HATCH_FACE, edgecolor=INK,
                                   linewidth=0, hatch="////"))
            # Clear interior so hatch only reads as the ring
            ax.add_patch(Rectangle((x0 + 2.6, 44.8), 15.8, 34.4,
                                   facecolor=FACE, edgecolor="none", linewidth=0))
        # Interior (model / image interior held fixed)
        ax.add_patch(Rectangle((x0 + 2.6, 44.8), 15.8, 34.4,
                               facecolor="#e8e8e8", edgecolor=MUTED, linewidth=0.7))
        ax.text(x0 + 10.5, 36, lab, ha="center", va="top", fontsize=8.0,
                color=INK, fontweight="bold")
        if source:
            ax.text(x0 + 10.5, 28.5, source, ha="center", va="top", fontsize=7.0,
                    color=MUTED)
        ax.text(x0 + 10.5, 15 if source else 24, sc, ha="center", va="top",
                fontsize=11, color=INK, fontweight="bold")

    save(fig, "fig3")


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
