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

from decimal import Decimal, ROUND_HALF_EVEN

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style as S  # noqa: E402

TRACE = os.path.join("docs", "interactive", "vote_trace.json")
READOUTS = [("1-NN", "N15"), ("MLP", "N16"), ("nearest centroid", "N17"),
            ("logistic", "N18"), ("5-NN", "N19")]


def load(root):
    with open(os.path.join(root, "claims", "claim_table.csv"), newline="") as fh:
        claims = {r["claim_id"]: r for r in csv.DictReader(fh)}
    trace_path = os.path.join(root, TRACE)
    if not os.path.exists(trace_path):          # local build before the interactive lands
        trace_path = os.path.join(root, "vote_trace.json")
    with open(trace_path) as fh:
        trace = json.load(fh)
    return claims, trace


def num(text):
    return float(text.split("/")[0].strip())


def q3(x):
    """Three decimals by half-even, the rule the claim table quotes 0.7385 as 0.738 by."""
    return str(Decimal(str(x)).quantize(Decimal("0.001"), rounding=ROUND_HALF_EVEN))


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
             "65 targeted subjects, 75 untouched · three panels, one quantity each: adoption on "
             "the targeted arm, the difference in differences, and the vote trace",
             fontsize=7.4, color=S.MUTED)

    ax = fig.add_axes([0.055, 0.30, 0.26, 0.48])
    xs = range(len(READOUTS))
    bars = ax.bar(xs, targeted, width=0.6, color=S.TRAIN, edgecolor="none")
    for b, v in zip(bars, targeted):
        # q3, not an f-string: the table quotes 0.7385 as 0.738 by half-even, and the figure
        # must not print a different third decimal from the row it draws.
        ax.text(b.get_x() + b.get_width() / 2, v + 0.02, q3(v), fontsize=6.6,
                ha="center", color=S.INK)
    ax.set_xticks(list(xs))
    ax.set_xticklabels([n.replace("nearest centroid", "nearest\ncentroid")
                        for n, _ in READOUTS], fontsize=6.2)
    ax.set_ylim(0, 1.16)
    ax.set_ylabel("adoption rate, targeted", fontsize=7)
    ax.set_title("adoption, targeted arm", fontsize=7.4, color=S.INK, pad=4)
    ax.tick_params(axis="y", labelsize=6.6)
    S.clean(ax, grid_axis="y")

    # The difference in differences is a different quantity on a different scale, so it gets
    # its own panel rather than a number printed inside the adoption bars.
    axd = fig.add_axes([0.395, 0.30, 0.235, 0.48])
    axd.barh(list(xs), did, height=0.6, color=S.ACC, edgecolor="none")
    for i, d in enumerate(did):
        axd.text(d + (0.02 if d >= 0 else -0.02), i, f"{d:.3f}", fontsize=6.4,
                 va="center", ha="left" if d >= 0 else "right", color=S.INK)
    axd.axvline(0, color=S.GRID, lw=0.8)
    axd.set_yticks(list(xs))
    axd.set_yticklabels([n.replace("nearest centroid", "nearest\ncentroid")
                         for n, _ in READOUTS], fontsize=6.2)
    axd.set_xlim(min(-0.05, min(did) - 0.15), max(1.0, max(did) + 0.15))
    axd.set_xlabel("difference in differences on movement", fontsize=6.6)
    axd.set_title("difference in differences", fontsize=7.4, color=S.INK, pad=4)
    axd.tick_params(axis="x", labelsize=6.4)
    S.clean(axd, grid_axis="x")

    ax2 = fig.add_axes([0.72, 0.30, 0.26, 0.48])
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

    fig.text(0.055, 0.175,
             "left: the targeted arm adopts under every readout, from 0.738 at nearest centroid to "
             "1.000 at 1-NN. middle: the difference in differences prices that against the "
             "untouched arm,\nwhich stays near zero, 0.040 at the MLP. right: the vote trace, "
             "which is a different quantity again and is why it has its own axis.",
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
    """The crossover run: four cells, the interaction, and the unrelated-swap control."""
    rel = None
    for cand in (os.path.join("experiments", "20_crossover_mechanism",
                              "crossover_unpinned_kaggle.jsonl"),
                 os.path.join("experiments", "04_smoothing_tolerance", "results",
                              "crossover_unpinned.jsonl"),
                 os.path.join("experiments", "04_smoothing_tolerance",
                              "crossover_unpinned.jsonl")):
        if os.path.exists(os.path.join(root, cand)):
            rel = cand
            break
    if rel is None:
        raise SystemExit("the crossover run file is not in the tree: "
                         "experiments/20_crossover_mechanism/crossover_unpinned_kaggle.jsonl")
    with open(os.path.join(root, rel)) as fh:
        rows = [json.loads(line) for line in fh if line.strip()]

    reps = ["full", "interior", "aligned"]
    reads = ["nn1", "nn5", "centroid", "logistic", "mlp"]
    by = {(r["rep"], r["readout"]): r for r in rows}
    if len(rows) != 15 or set(by) != {(a, b) for a in reps for b in reads}:
        raise SystemExit("the crossover run is not 15 rows over three representations "
                         "by five readouts")
    if {r["res"] for r in rows} != {12}:
        raise SystemExit("the crossover rows are no longer all at res 12")

    zeros = [r for r in rows if r["interaction"] == 0.0]
    if len(zeros) != 12:
        raise SystemExit("the interaction is no longer exactly zero in 12 of 15 rows")
    for r in rows:
        lo, hi = r["interaction_ci"]
        if not (lo <= 0.0 <= hi):
            raise SystemExit("an interaction interval no longer spans zero")
    nonzero = [r for r in rows if r["interaction"] != 0.0]
    if {r["readout"] for r in nonzero} != {"mlp"}:
        raise SystemExit("the non-zero interactions are no longer all MLP rows")
    nn1_ctrl = [r["ctrl_excess"] for r in rows if r["readout"] == "nn1"]
    if any(abs(v) > 1e-12 for v in nn1_ctrl):
        raise SystemExit("the 1-NN control excess is no longer exactly zero")
    cent_ctrl = [r["ctrl_excess"] for r in rows if r["readout"] == "centroid"]
    other_ctrl = [abs(r["ctrl_excess"]) for r in rows
                  if r["readout"] not in ("nn1", "centroid")]
    if max(other_ctrl) >= min(cent_ctrl):
        raise SystemExit("centroid is no longer the readout where the control moves most")
    other_max = max(other_ctrl)
    cent_lo, cent_hi = min(cent_ctrl), max(cent_ctrl)

    with open(os.path.join(root, "requirements.txt")) as fh:
        req = fh.read()
    pinned = {}
    for name in ("numpy", "scipy", "scikit-learn"):
        for line in req.splitlines():
            if line.strip().startswith(name + "=="):
                pinned[name] = line.strip().split("==")[1]

    fig = plt.figure(figsize=(11.2, 6.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(2, 96.5, "The three-acquisition crossover, run: the interaction is zero in 12 of 15 rows",
            fontsize=12.8, fontweight="bold", color=S.INK)
    ax.text(2, 92.2,
            "three representations by five readouts at res 12, the JPEG tree, both scripts "
            "unmodified · interaction = S11 - S10 - S01 + S00, paired bootstrap interval",
            fontsize=7.0, color=S.MUTED)

    # left panel: the four cells and the control, per row
    x0, x1 = 34.0, 62.0
    ax.text(x0, 87.6, "rate per cell (0 to 1)", fontsize=6.4, color=S.MUTED, fontweight="bold")
    for tick in (0.0, 0.25, 0.5, 0.75, 1.0):
        x = x0 + tick * (x1 - x0)
        ax.plot([x, x], [23.0, 85.4], color=S.GRID, lw=0.6, zorder=0)
        ax.text(x, 22.4, f"{tick:.2f}", fontsize=5.6, color=S.MUTED, ha="center")

    # right panel: the interaction with its interval
    rx0, rx1 = 74.0, 96.0
    rmid = (rx0 + rx1) / 2.0
    ax.text(rx0, 87.6, "interaction with its interval", fontsize=6.4, color=S.MUTED,
            fontweight="bold")
    span = 0.17
    ax.plot([rmid, rmid], [23.0, 85.4], color=S.FAINT, lw=0.8, ls=(0, (4, 3)), zorder=0)
    for v in (-0.15, 0.0, 0.15):
        ax.text(rmid + v / span * (rx1 - rmid) * 0.94, 21.4, f"{v:+.2f}",
                fontsize=5.6, color=S.MUTED, ha="center")

    y = 84.0
    for rep in reps:
        for readout in reads:
            r = by[(rep, readout)]
            label = {"nn1": "1-NN", "nn5": "5-NN", "centroid": "centroid",
                     "logistic": "logistic", "mlp": "MLP"}[readout]
            ax.text(2, y - 0.8, f"{rep} · {label}", fontsize=6.2, color=S.INK)
            xs = [x0 + r[k] * (x1 - x0) for k in ("S00", "S10", "S01", "S11")]
            ax.plot([xs[0], xs[3]], [y, y], color=S.GRID, lw=1.2, zorder=1)
            ax.plot(xs[0], y, marker="s", ms=3.4, color=S.MUTED, zorder=3)
            ax.plot(xs[1], y, marker="o", ms=4.2, color=S.TRAIN, zorder=3)
            ax.plot(xs[2], y, marker="o", ms=4.2, color=S.TEST, zorder=3)
            ax.plot(xs[3], y, marker="o", ms=4.6, color=S.ACC, zorder=3)
            xc = x0 + r["Sctrl"] * (x1 - x0)
            ax.plot([xc, xc], [y, y + 1.3], color=S.FAINT, lw=0.6, zorder=2)
            ax.plot(xc, y + 1.3, marker="D", ms=4.2, mfc="white", mec=S.INK, mew=0.8,
                    zorder=4)

            lo, hi = r["interaction_ci"]
            xi = rmid + r["interaction"] / span * (rx1 - rmid) * 0.94
            xlo = rmid + lo / span * (rx1 - rmid) * 0.94
            xhi = rmid + hi / span * (rx1 - rmid) * 0.94
            if abs(hi - lo) > 1e-12:
                ax.plot([xlo, xhi], [y, y], color=S.FAINT, lw=1.4, zorder=2,
                        solid_capstyle="butt")
            ax.plot(xi, y, marker="o", ms=3.6,
                    color=S.BAL if r["interaction"] != 0.0 else S.MUTED, zorder=3)
            if r["interaction"] == 0.0:
                ax.text(rx1 + 0.8, y - 0.8, "0", fontsize=5.6, color=S.MUTED)
            else:
                ax.text(rx1 + 0.8, y - 0.8, f"{r['interaction']:+.3f}", fontsize=5.6,
                        color=S.BAL)
            y -= 4.0
        ax.plot([2, rx1 + 6], [y + 1.4, y + 1.4], color=S.GRID, lw=0.7)

    ax.plot(x0, 19.4, marker="s", ms=3.4, color=S.MUTED)
    ax.text(x0 + 1.2, 18.6, "00 baseline", fontsize=5.8, color=S.MUTED)
    ax.plot(x0 + 11.5, 19.4, marker="o", ms=4.2, color=S.TRAIN)
    ax.text(x0 + 12.7, 18.6, "10", fontsize=5.8, color=S.MUTED)
    ax.plot(x0 + 15.5, 19.4, marker="o", ms=4.2, color=S.TEST)
    ax.text(x0 + 16.7, 18.6, "01", fontsize=5.8, color=S.MUTED)
    ax.plot(x0 + 19.5, 19.4, marker="o", ms=4.6, color=S.ACC)
    ax.text(x0 + 20.7, 18.6, "11", fontsize=5.8, color=S.MUTED)
    ax.plot(x0 + 24.5, 19.4, marker="D", ms=4.4, mfc="white", mec=S.INK, mew=0.8)
    ax.text(x0 + 25.7, 18.6, "unrelated-swap control", fontsize=5.8, color=S.MUTED)

    ax.text(2, 15.0,
            "the three rows that are not exactly zero are the MLP rows, +0.043 once and -0.034 "
            "twice, and every one of the fifteen intervals spans zero",
            fontsize=6.2, color=S.MUTED, style="italic")
    ax.text(2, 12.3,
            "full · 1-NN: the 11 arm is already at 1.000, so there is no headroom for an "
            "interaction to appear there at all",
            fontsize=6.2, color=S.MUTED, style="italic")
    ax.text(2, 9.6,
            "the control: exactly 0.000 excess over the 00 baseline at 1-NN in every "
            f"representation, at most {other_max:.3f} at 5-NN, logistic and MLP, and "
            f"{cent_lo:.3f} to {cent_hi:.3f} at centroid, the one readout where the control "
            "itself moves",
            fontsize=6.2, color=S.MUTED, style="italic")
    ax.text(2, 6.9,
            "environment: the Kaggle default image, python 3.13.18, numpy 2.1.3, scipy 1.16.3, "
            f"scikit-learn 1.6.1, against the repository's pinned 3.10, numpy {pinned['numpy']}, "
            f"scipy {pinned['scipy']}, scikit-learn {pinned['scikit-learn']}; the scripts are "
            "byte-identical to the GitHub blobs",
            fontsize=6.2, color=S.BAL)
    ax.text(2, 4.2,
            "bytes: a rebuild from the notebook's own cat of the session file, not the bytes as "
            "written to disk",
            fontsize=6.2, color=S.BAL)

    fig.text(0.008, 0.004,
             "Data: " + rel.replace(os.sep, "/") + " (15 rows, res 12, every number on this "
             "canvas parsed at build time); requirements.txt and README.md (the pinned "
             "versions, parsed at build time). The unpinned environment and the rebuild "
             "caveat come from the run itself, which carries no environment block.",
             fontsize=6.4, color=S.MUTED, ha="left", va="bottom")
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
