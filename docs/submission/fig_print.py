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
    # Shallow full-width strip: two grids, same patients/row order.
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

    fig = plt.figure(figsize=(7.0, 1.70))
    ax = fig.add_axes([0.02, 0.12, 0.96, 0.78])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.text(50, 98, "Illustrative fold", ha="center", va="top",
            fontsize=7.5, color=MUTED, fontweight="bold")

    def draw_grid(x0, pattern, title, count):
        ax.text(x0 + 18, 90, title, ha="center", fontsize=7.2, color=INK, fontweight="bold")
        cell_w, cell_h = 4.0, 7.8
        for i, row in enumerate(pattern):
            for j, train in enumerate(row):
                x = x0 + j * (cell_w + 0.55)
                y = 74 - i * (cell_h + 1.3)
                if train:
                    ax.add_patch(Rectangle((x, y), cell_w, cell_h, facecolor=FILL,
                                           edgecolor=INK, linewidth=0.6))
                else:
                    ax.add_patch(Rectangle((x, y), cell_w, cell_h, facecolor=FACE,
                                           edgecolor=INK, linewidth=0.9))
        ax.text(x0 + 18, 16, count, ha="center", va="center",
                fontsize=10, fontweight="bold", color=INK)

    draw_grid(4, rng_left, "Random slice split", "347/347 patients overlap")
    draw_grid(54, rng_right, "Patient-grouped split", "0/347")
    ax.text(50, 4.0,
            "filled = training · outlined = evaluation · same patients, same row order",
            ha="center", fontsize=6.0, color=MUTED)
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
        1, 2, figsize=(7.2, 2.45),
        gridspec_kw={"width_ratios": [1.05, 1.15], "wspace": 0.38})
    fig.patch.set_facecolor(FACE)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.86, bottom=0.18)

    # --- a ---
    axa.plot(pos, acc_r, "-", color=INK, lw=1.4, label="random slices")
    axa.plot(pos, acc_g, "--", color=MUTED, lw=1.4, label="grouped patients")
    axa.set_xlabel("stored slice index", fontsize=7.2, color=INK)
    axa.set_ylabel("slice-level accuracy (%)", fontsize=7.2, color=INK)
    axa.set_xlim(100, 160)
    axa.tick_params(labelsize=6.2, colors=MUTED)
    for s in ("top", "right"):
        axa.spines[s].set_visible(False)
    axa.spines["left"].set_color(RULE)
    axa.spines["bottom"].set_color(RULE)
    # Legend clear of both curves (lower-right dip is the open region).
    axa.legend(frameon=False, fontsize=6.2, loc="lower right",
               borderaxespad=0.4)
    axa.text(-0.08, 1.08, "a", transform=axa.transAxes, fontsize=10,
             fontweight="bold", color=INK, va="bottom", ha="left")
    axa.text(0.06, 1.08, "Linear slice accuracy", transform=axa.transAxes,
             fontsize=7.2, color=MUTED, va="bottom", ha="left")

    # --- b: y-tick labels outside the data axes (no clipping) ---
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
    axb.set_yticklabels(labs, fontsize=6.5, color=INK)
    # Pad past occlusion CI and random span so whiskers never clip.
    x_lo = min(g_lo, o_lo, r_lo) - 0.0012
    x_hi = max(g_hi, o_hi, r_hi) + 0.0012
    axb.set_xlim(x_lo, x_hi)
    axb.set_ylim(-0.55, 2.55)
    axb.set_xlabel("change in true-class score", fontsize=7.2, color=INK)
    axb.tick_params(axis="x", labelsize=6.0, colors=MUTED, pad=2)
    axb.tick_params(axis="y", length=0, pad=4)
    axb.set_xticks([-0.0075, -0.005, -0.0025, 0.0, 0.0025, 0.005])
    axb.set_xticklabels(["−0.0075", "−0.005", "−0.0025", "0", "0.0025", "0.005"],
                        fontsize=5.5)
    for s in ("top", "right"):
        axb.spines[s].set_visible(False)
    axb.spines["left"].set_visible(False)
    axb.spines["bottom"].set_color(RULE)
    axb.text(-0.02, 1.08, "b", transform=axb.transAxes, fontsize=10,
             fontweight="bold", color=INK, va="bottom", ha="left")
    axb.text(0.08, 1.08, "Window removal (CNN)", transform=axb.transAxes,
             fontsize=7.2, color=MUTED, va="bottom", ha="left")
    # Key sits below xlabel with room (not overlapping axis)
    axb.text(0.5, -0.28,
             "solid whiskers = paired 95% CI · dashed = random-window percentiles",
             transform=axb.transAxes, ha="center", fontsize=5.8, color=MUTED)

    save(fig, "fig2")


def fig3():
    labels = ["Original", "Self-paste", "Same-class donor", "Opposite-class donor"]
    scores = ["0.788", "0.788", "0.881", "0.582"]
    fig = plt.figure(figsize=(7.2, 1.85))
    ax = fig.add_axes([0.02, 0.06, 0.96, 0.88])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    for i, (lab, sc) in enumerate(zip(labels, scores)):
        x0 = 3.5 + i * 24.2
        # outer ring (edited) — stroke cue only; no in-tile "ring" word
        ax.add_patch(FancyBboxPatch((x0, 42), 20, 40,
                                    boxstyle="square,pad=0",
                                    facecolor=FACE, edgecolor=INK, linewidth=2.4))
        # identical interior
        ax.add_patch(FancyBboxPatch((x0 + 2.4, 44.5), 15.2, 35,
                                    boxstyle="square,pad=0",
                                    facecolor="#e8e8e8", edgecolor=MUTED, linewidth=0.7))
        # dedicated vertical slots for labels (gaps ≥ ~3 units)
        ax.text(x0 + 10, 34, lab, ha="center", va="top", fontsize=6.8, color=INK,
                fontweight="bold")
        ax.text(x0 + 10, 22, sc, ha="center", va="top", fontsize=11,
                color=INK, fontweight="bold")
        ax.text(x0 + 10, 10, "AUROC", ha="center", va="top", fontsize=5.8, color=MUTED)

    save(fig, "fig3")


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
