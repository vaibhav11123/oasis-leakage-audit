#!/usr/bin/env python3
"""README visual 3: the wrong-label design, and what each readout does with it.

Reads claim_table.csv rows N14-N20, N32, N33 (and T01-T04 as the re-run's range).
Writes docs/figures/fig3_wrong_label.png/.svg.

    python3 experiments/03_wrong_label_adoption/fig3_wrong_label.py --root .

Left: the three arms drawn against one frozen evaluation scan.  Right: the
control-adjusted movement each readout shows, with its bootstrap interval, and the
adoption share on either side of it.  Nothing is drawn from an image: the design is
a schematic and the numbers are claim rows.
"""
import argparse
import csv
import os
import re
from decimal import Decimal, ROUND_HALF_EVEN
import sys

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style as S  # noqa: E402

ROWS = [("N15", "1-NN"), ("N16", "MLP"), ("N17", "nearest centroid"),
        ("N18", "logistic"), ("N19", "5-NN")]


def load(root):
    with open(os.path.join(root, "claims", "claim_table.csv"), newline="") as fh:
        return {r["claim_id"]: r for r in csv.DictReader(fh)}


def q3(x):
    """Three decimals as the table quotes them: N17 is 0.7385, quoted as 0.738."""
    return str(Decimal(str(x)).quantize(Decimal("0.001"), rounding=ROUND_HALF_EVEN))


def parse_row(row):
    """estimate is "adoption targeted / adoption untouched / movement"."""
    parts = [p.strip() for p in row["estimate"].split("/")]
    adopt_t, adopt_u = float(parts[0]), float(parts[1])
    # A quoted row may carry a note after its movement value; the value is the
    # leading number.
    move = float(re.match(r"[-+]?\d+\.\d+", parts[2]).group(0))
    m = re.findall(r"[-+]?\d+\.\d+", row["interval"])
    lo, hi = (float(m[0]), float(m[1])) if len(m) >= 2 else (move, move)
    return adopt_t, adopt_u, move, lo, hi


def chip(ax, x, y, w, h, text, face="white", edge=S.FAINT, colour=S.INK, size=6.4):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0.008,rounding_size=0.03",
                                facecolor=face, edgecolor=edge, linewidth=0.8))
    ax.text(x, y, text, fontsize=size, color=colour, ha="center", va="center")


def arms(ax, claims):
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 10)
    ax.axis("off")

    chip(ax, 1.5, 9.42, 2.96, 0.72,
         "all three arms are scored on the same frozen scan E$_i$\n"
         "never trained on, never used to fit a transform",
         face="#eef2ff", edge="#c7d2fe", colour=S.INK, size=6.2)

    n_targ = int(re.search(r"(\d+) targeted", claims["N14"]["estimate"]).group(1))
    n_unt = int(re.search(r"(\d+) untouched", claims["N14"]["estimate"]).group(1))
    n_pairs = int(re.search(r"(\d+) disjoint pairs", claims["N14"]["estimate"]).group(1))
    cdr0 = int(re.search(r"(\d+) at CDR 0", claims["N14"]["estimate"]).group(1))
    cdr05 = int(re.search(r"(\d+) at CDR 0\.5", claims["N14"]["estimate"]).group(1))
    n_eval = 2 * n_pairs
    n_donor = cdr0 - n_pairs
    adopt_lo = min(parse_row(claims[c])[1] for c, _ in ROWS)
    adopt_hi = max(parse_row(claims[c])[1] for c, _ in ROWS)
    a_1nn = parse_row(claims["N15"])[0]
    a_cen = parse_row(claims["N17"])[0]

    rows = [
        dict(y=7.58, title="1 · recorded labels",
             sub=["each training scan carries its own recorded label"],
             lab="recorded class", edge=S.TRAIN,
             out=[("→ predicts the recorded class · the arm every other arm is subtracted from",
                   S.TRAIN)]),
        dict(y=5.45, title="2 · same-person swap",
             sub=[f"{n_targ} of the {n_eval} evaluation subjects take their partner's class",
                  "the partner keeps its own label: 65 labels change, not the 130 a two-way exchange would"],
             lab="the partner's class", edge=S.REF,
             out=[(f"→ adopts the wrong label · adoption {q3(a_1nn)} (1-NN) to {q3(a_cen)} "
                   f"(centroid) on the {n_targ} targeted", S.REF)]),
        dict(y=3.22, title="3 · unrelated-person swap, the control",
             sub=[f"{n_donor} unpaired controls' labels flipped, no evaluation subject touched"],
             lab="recorded class", edge=S.MUTED,
             out=[(f"→ the control, taken on those same {n_targ} targeted · {n_donor} flips "
                   f"against {n_targ}", S.MUTED)]),
    ]
    for r in rows:
        y = r["y"]
        ax.text(0.0, y + 0.62, r["title"], fontsize=8.0, fontweight="bold", color=S.INK)
        for j, line in enumerate(r["sub"]):
            ax.text(0.0, y + 0.26 - j * 0.26, line,
                    fontsize=6.3 if j == 0 else 6.0,
                    color=S.MUTED, style="normal" if j == 0 else "italic")
        yc = y - 0.30 - 0.26 * (len(r["sub"]) - 1)
        for j in range(2):
            chip(ax, 0.32 + j * 0.55, yc, 0.44, 0.40, f"mpr-{j + 1}", edge=r["edge"],
                 size=5.8)
        ax.text(1.12, yc, f"carries: {r['lab']}", fontsize=6.3, color=S.MUTED, va="center")
        ax.text(0.0, yc - 0.50, r["out"][0][0], fontsize=6.5, color=r["out"][0][1],
                fontweight="bold")

    ax.axhline(2.10, color=S.GRID, linewidth=0.8)
    ax.text(0.0, 1.90,
            f"design: {cdr0} CDR 0 + {cdr05} CDR 0.5 → {n_pairs} disjoint pairs "
            f"({n_eval} evaluation subjects) + {n_donor} unpaired controls",
            fontsize=5.8, color=S.INK)
    ax.text(0.0, 1.60,
            f"the unpaired {n_donor} are never evaluated: they are the donor and "
            "unrelated-swap pool",
            fontsize=5.8, color=S.MUTED, style="italic")
    ax.text(0.0, 1.30,
            f"targeted {n_targ} are the scored group and the control is taken on those same "
            f"{n_targ}",
            fontsize=5.8, color=S.MUTED, style="italic")
    ax.text(0.0, 1.00,
            f"untouched {n_unt} = the other {n_unt} of the {n_eval}, whose own labels are "
            "never changed",
            fontsize=5.8, color=S.MUTED, style="italic")
    ax.text(0.0, 0.70,
            "the readout is fitted on the two training scans only; every normalisation and "
            "projection per arm",
            fontsize=5.8, color=S.MUTED, style="italic")
    ax.text(0.0, 0.40,
            "no MRI image is shown: this panel is a schematic of the design",
            fontsize=5.8, color=S.MUTED, style="italic")


def forest(ax, claims):
    ys = list(range(len(ROWS)))[::-1]
    for y, (cid, name) in zip(ys, ROWS):
        adopt_t, adopt_u, move, lo, hi = parse_row(claims[cid])
        ax.plot([lo, hi], [y, y], color=S.MUTED, linewidth=1.3, solid_capstyle="round",
                zorder=2)
        ax.plot([move], [y], "o", color=S.REF, markersize=7.5, zorder=3,
                markeredgecolor="white", markeredgewidth=0.8)
        ax.text(1.05, y + 0.47, name, fontsize=7.4, color=S.INK, ha="left",
                va="center", fontweight="bold")
        ax.text(1.05, y + 0.18, f"{move:+.3f}  [{lo:+.3f}, {hi:+.3f}]", fontsize=6.6,
                color=S.INK, ha="left", va="center")
        # adoption is a different quantity on a different axis, so it is not printed here;
        # the mechanism figure draws it on its own panel.

    ax.axvline(0, color=S.INK, linewidth=0.9)
    ax.axvline(0.10, color=S.OK, linewidth=1.0, linestyle=(0, (4, 2)))
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.55, len(ROWS) - 0.35)
    ax.set_yticks([])
    ax.set_xlabel("control-adjusted movement toward the wrong label (probability points)")

    S.clean(ax, grid_axis="x")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = args.out or os.path.join(args.root, "docs", "figures")
    claims = load(args.root)

    fig = plt.figure(figsize=(8.2, 5.4))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.20, 1.0], wspace=0.30,
                          left=0.02, right=0.965, top=0.755, bottom=0.11)
    axL = fig.add_subplot(gs[0, 0])
    axR = fig.add_subplot(gs[0, 1])
    arms(axL, claims)
    forest(axR, claims)

    fig.text(0.02, 0.945, "A deliberately wrong label, on a scan the model never saw",
             fontsize=13, fontweight="bold", color=S.INK)
    fig.text(0.02, 0.900,
             "one label moved, one frozen scan, five readouts · 205 documented subjects, "
             "70 matched pairs, 65 targeted and 75 untouched",
             fontsize=7.6, color=S.MUTED)
    fig.text(0.545, 0.838, "paired effect by readout", fontsize=9.2, fontweight="bold",
             color=S.INK)
    fig.text(0.545, 0.806, "value and interval only · adoption is a different quantity and is "
             "drawn on its own axis in the mechanism figure",
             fontsize=6.3, color=S.MUTED)
    fig.text(0.545, 0.779,
             "solid line at 0 = no movement · dashed at 0.10 = the pre-registered "
             "threshold (N20)",
             fontsize=6.3, color=S.MUTED)
    fig.text(0.02, 0.862,
             "movement: targeted group's control-adjusted mean · intervals: 2,000 "
             "pair-bootstrap draws, seed 11",
             fontsize=6.9, color=S.MUTED, style="italic")
    S.footer(fig,
             "Data: claim_table.csv rows N14-N20, N32, N33 (intervals and adoption); the re-run "
             "against the public mirror reports the same adoption range, T01-T04. "
             "Design panel is a schematic; no MRI image is embedded.")
    png, svg = S.save(fig, out, "fig3_wrong_label")
    print("wrote", png)
    print("wrote", svg)


if __name__ == "__main__":
    main()
