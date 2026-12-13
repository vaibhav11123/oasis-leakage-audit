#!/usr/bin/env python3
"""The neighbour replay as a static puzzle: what the fifth vote does.

The interactive at `docs/interactive/vote_trace.html` lets a reader step k from 1 to 5.
This is the static version of the step that matters: at four neighbours the vote ties
for 26 of the 65 targeted people, and the fifth neighbour breaks those ties. The three
groups below are counts, not tracked people, so no dot's position implies that a
particular person stayed in a particular place between k=4 and k=5.

Every count is read from the vote trace's own data file and asserted, so the figure
cannot drift from the interactive it explains.

    python3 experiments/03_wrong_label_adoption/fig_neighbour_replay.py --root .

Writes docs/figures/fig_neighbour_replay.png and .pdf.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fig_frozen_scan import GROUND, INK, MUTED, NAVY, RULE  # noqa: E402

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "text.color": INK,
    "figure.dpi": 110,
    "savefig.dpi": 220,
})

DOT_STEP = 1.45
DOT_X0 = 21.0


def trace(root):
    with open(os.path.join(root, "docs", "interactive", "vote_trace.json")) as fh:
        return json.load(fh)


def counts(data):
    curves = data["curves"]
    four, five = curves["4"], curves["5"]
    at_four_wrong = int(four["adopted"])
    tied = int(four["tied"])
    at_five_wrong = int(five["adopted"])
    n = int(four["n"])
    broke_to_wrong = at_five_wrong - at_four_wrong
    broke_to_recorded = tied - broke_to_wrong
    assert n == int(five["n"]) == 65, n
    assert (at_four_wrong, tied) == (39, 26), (at_four_wrong, tied)
    assert (broke_to_wrong, broke_to_recorded) == (10, 16), (broke_to_wrong, broke_to_recorded)
    shares = {k: float(v["adoption_share"]) for k, v in curves.items()}
    return dict(n=n, at_four_wrong=at_four_wrong, tied=tied, at_five_wrong=at_five_wrong,
                broke_to_wrong=broke_to_wrong, broke_to_recorded=broke_to_recorded,
                shares=shares)


def dot_row(ax, y, count, filled):
    for i in range(count):
        ax.plot([DOT_X0 + i * DOT_STEP], [y], marker="o", markersize=5.0,
                color=NAVY, markerfacecolor=NAVY if filled else GROUND,
                markeredgecolor=NAVY, markeredgewidth=1.1, zorder=3)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = args.out or os.path.join(args.root, "docs", "figures")
    os.makedirs(out, exist_ok=True)

    v = counts(trace(args.root))

    fig = plt.figure(figsize=(9.2, 5.4))
    fig.patch.set_facecolor(GROUND)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 92)
    ax.set_ylim(0, 54)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text(3.2, 50.4,
            "At four neighbours, 26 of the 65 votes end in a tie.",
            fontsize=12.8, fontweight="bold", color=INK, va="center")
    ax.text(3.2, 47.4,
            "65-swap arm. The fifth neighbour breaks every one of them: 10 fall to the wrong "
            "label, 16 to the recorded one.",
            fontsize=8.4, color=MUTED, va="center")
    ax.text(3.2, 45.4,
            "The 39 majorities already there do not move.",
            fontsize=8.4, color=MUTED, va="center")
    import json as _json
    _vf = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                       "vote_fractions.json"), encoding="utf-8"))
    for _arm, _v in _vf["arms"].items():
        assert round(_v["votes"] / _v["of"], 3) == _v["fraction"], (_arm, _v)
    _f65 = _vf["arms"]["65-swap"]["fraction"]; _f140 = _vf["arms"]["140-swap"]["fraction"]
    ax.text(3.2, 43.4,
            "This is a vote count, not adoption: adoption is the per-subject label decision, "
            "1.000 at 1-NN on the 65 targeted subjects.",
            fontsize=8.4, color=MUTED, va="center")
    ax.text(3.2, 41.4,
            "Mean changed-class vote fraction: %.3f in the 65-swap arm, %.3f in the 140-swap arm "
            "(vote_fractions.json)." % (_f65, _f140),
            fontsize=8.4, color=INK, va="center")
    ax.plot([3.2, 88.8], [39.4, 39.4], color=RULE, linewidth=1.0)

    groups = [
        (37.0, v["at_four_wrong"], True,
         f"{v['at_four_wrong']}  wrong label at four",
         "unchanged at five: the majority was already there"),
        (29.0, v["broke_to_wrong"], True,
         f"{v['broke_to_wrong']}  tied at four",
         "the fifth vote falls to the wrong label"),
        (21.0, v["broke_to_recorded"], False,
         f"{v['broke_to_recorded']}  tied at four",
         "the fifth vote falls to the recorded label"),
    ]
    for y, count, filled, label, sub in groups:
        ax.text(3.2, y + 0.9, label, fontsize=8.6, color=INK, va="center")
        ax.text(3.2, y - 1.0, sub, fontsize=7.0, color=MUTED, va="center")
        dot_row(ax, y, count, filled)

    ax.plot([3.2, 88.8], [16.6, 16.6], color=RULE, linewidth=1.0)

    # the arc across k, so the two unpacked steps sit in their place
    ax.text(3.2, 13.4, "share on the partner's label by neighbour count",
            fontsize=7.2, color=MUTED, va="center")
    for i, k in enumerate(("1", "2", "3", "4", "5")):
        x = 3.2 + i * 17.0
        share = v["shares"][k]
        ax.text(x, 10.4, f"k = {k}", fontsize=7.4, color=INK if k in ("4", "5") else MUTED,
                va="center", fontweight="bold" if k in ("4", "5") else "normal")
        ax.plot([x, x + 12.0], [8.4, 8.4], color=RULE, linewidth=2.4, solid_capstyle="round")
        ax.plot([x, x + 12.0 * share], [8.4, 8.4], color=NAVY, linewidth=2.4,
                solid_capstyle="round")
        ax.text(x, 6.6, f"{share:.3f}", fontsize=7.4, color=MUTED, va="center")

    ax.text(3.2, 3.4,
            f"{v['n']} targeted people  ·  one person, one vote over their k nearest training "
            "scans  ·  1-NN at k = 1, so k = 1 is the readout's own decision",
            fontsize=6.9, color=MUTED, va="center")
    ax.text(3.2, 1.5,
            "How it was measured  ·  Trace the result  ·  the interactive steps through every k",
            fontsize=6.9, color=NAVY, va="center")

    for ext in ("png", "pdf"):
        path = os.path.join(out, f"fig_neighbour_replay.{ext}")
        fig.savefig(path, facecolor=GROUND, dpi=220)
        print("wrote", path)
    plt.close(fig)
    return 0


if __name__ == "__main__":
    sys.exit(main())
