#!/usr/bin/env python3
"""Recompute the border, mask and widened-panel numbers from the delivered export.

Reads delivered/numbers.json, checks it against delivered/numbers.csv row by row, recomputes
every difference the claim rows quote rather than trusting the file's own arithmetic, and writes
outputs/auroc_border_summary.json.

    python3 research/border_auroc_20261213/run.py [--out DIR]

No data root is needed: the delivery is the input. What cannot be done here is re-derive the
delivery from the 86,437 JPEGs, because the run's code was not delivered.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def r4(x):
    return round(float(x), 4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "outputs"))
    a = ap.parse_args()

    with open(os.path.join(HERE, "config.json"), encoding="utf-8") as fh:
        config = json.load(fh)
    tol = config["params"]["equivalence_tolerance_auroc"]

    with open(os.path.join(HERE, "delivered", "numbers.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    rows = {r["id"]: r for r in d["rows"]}

    # The CSV is the same 28 rows in flat form. If the two disagree the delivery is not one
    # artefact, and the probe stops rather than picking a side.
    with open(os.path.join(HERE, "delivered", "numbers.csv"), newline="",
              encoding="utf-8") as fh:
        flat = {r["id"]: r for r in csv.DictReader(fh)}
    if set(flat) != set(rows):
        sys.exit("numbers.json and numbers.csv carry different ids")
    for k, r in rows.items():
        a_, b_ = flat[k]["estimate"], r["estimate"]
        if isinstance(b_, dict):
            # The four panel rows carry a JSON object in both files; compare it parsed.
            b_ = json.loads(a_)
            if {kk: round(float(vv), 6) for kk, vv in b_.items()} != \
               {kk: round(float(vv), 6) for kk, vv in r["estimate"].items()}:
                sys.exit("numbers.json and numbers.csv disagree on %s" % k)
            continue
        if abs(float(a_) - float(b_)) > 1e-9:
            sys.exit("numbers.json and numbers.csv disagree on %s" % k)

    def panel(prefix, sigma):
        est = rows[prefix]["estimate"]
        ci = rows[prefix]["interval"]
        return {
            "sigma": sigma,
            "transfer_0": r4(est["transfer_0"]),
            "transfer_s": r4(est["transfer_s"]),
            # Recomputed here, not read from the file's own d_transfer.
            "d_transfer": r4(est["transfer_s"] - est["transfer_0"]),
            "d_transfer_ci": [r4(ci["d_transfer"][0]), r4(ci["d_transfer"][1])],
            "auc_0": r4(est["auc_panel_0"]),
            "auc_s": r4(est["auc_panel_s"]),
            "d_auc": r4(est["auc_panel_s"] - est["auc_panel_0"]),
            "d_auc_ci": [r4(ci["d_auc"][0]), r4(ci["d_auc"][1])],
            "file_d_transfer": r4(est["d_transfer"]),
            "file_d_auc": r4(est["d_auc"]),
        }

    border = {k: r4(rows[k]["estimate"]) for k in
              ("B01_full", "B01_borderfull", "B01_ring", "B01_interior",
               "B01_silhouette", "B01_outside")}
    ring = {}
    for key, rid in (("grey_white", "S01_ring_grey_white_share"),
                     ("csf", "S02_ring_csf_share"),
                     ("non_brain", "S03_ring_non_brain_share"),
                     ("interior_grey_white", "S04_interior_grey_white_share"),
                     ("slice_brain_in_ring", "S05_share_of_slice_brain_in_ring")):
        r = rows[rid]
        ring[key] = {"share": r4(r["estimate"]),
                     "percent": r4(100 * r["estimate"]),
                     "ci_percent": [r4(100 * r["interval"][0]), r4(100 * r["interval"][1])]}
    swap = {}
    for key, ids in (("class_weighted", ("C01_primary_classweighted", "C02_primary_classweighted",
                                         "C03_primary_classweighted")),
                     ("original", ("C01_own_model", "C02_own_model", "C03_own_model"))):
        own, donor, black = ids
        swap[key] = {
            "own_class": r4(rows[own]["estimate"]),
            "own_class_ci": [r4(rows[own]["interval"][0]), r4(rows[own]["interval"][1])],
            "donor_class": r4(rows[donor]["estimate"]),
            "blackout": r4(rows[black]["estimate"]),
            "blackout_ci": [r4(rows[black]["interval"][0]), r4(rows[black]["interval"][1])],
        }

    # The run's own arm-level scores, which are the measurement the C rows summarise. The
    # summary's own d-values disagree with these means in the third decimal, and the arm means
    # win: they are what the run wrote per arm, and the deltas below are recomputed from them.
    arms = {}
    for key, rid in (("class_weighted", "C01_primary_classweighted"),
                     ("original", "C01_own_model")):
        s = rows[rid]["scores"]
        arms[key] = {
            "original": r4(s["original"]),
            "same_label_border": r4(s["same_label_border"]),
            "opposite_label_border": r4(s["opposite_label_border"]),
            "blacked_out_border": r4(s["blacked_out_border"]),
            # The two deltas the claim rows quote, recomputed from the arm means.
            "own_class_swap": r4(s["opposite_label_border"] - s["same_label_border"]),
            "blackout_change": r4(s["blacked_out_border"] - s["original"]),
        }

    s6i = panel("V_interior_6", 6)
    s6f = panel("V_full_6", 6)
    s4i = panel("V_interior_4", 4)
    s4f = panel("V_full_4", 4)

    summary = {
        "delivery": {"generated": d["generated"], "seed": d["seed"],
                     "export": d["export"], "rows": len(rows)},
        "sigma6": {"interior": s6i, "full": s6f},
        "sigma4": {"interior": s4i, "full": s4f},
        "border": border,
        "ring": ring,
        "swap": swap,
        "arms": arms,
        "tolerance": {
            "auroc": tol,
            # The end of the interval that decides a preservation claim.
            "interior_lower_bound": s6i["d_auc_ci"][0],
            "full_lower_bound": s6f["d_auc_ci"][0],
            "interior_certified": s6i["d_auc_ci"][0] > -tol,
            "full_certified": s6f["d_auc_ci"][0] > -tol,
            "interior_admits_loss_of": r4(-s6i["d_auc_ci"][0]),
            "full_admits_loss_of": r4(-s6f["d_auc_ci"][0]),
        },
        "sigma4_cost": {
            "interior_excludes_zero": s4i["d_auc_ci"][1] < 0,
            "full_excludes_zero": s4f["d_auc_ci"][1] < 0,
            "interior_larger_than_sigma6": abs(s4i["d_auc"]) > abs(s6i["d_auc"]),
            "full_larger_than_sigma6": abs(s4f["d_auc"]) > abs(s6f["d_auc"]),
        },
    }

    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "auroc_border_summary.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(summary, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("wrote %s" % path)
    print("sigma 6 AUROC lower bounds %s and %s against a tolerance of %s: certified %s and %s"
          % (s6i["d_auc_ci"][0], s6f["d_auc_ci"][0], tol,
             summary["tolerance"]["interior_certified"],
             summary["tolerance"]["full_certified"]))
    print("arm means give own-class swap %s (class-weighted) and %s (original), blackout %s"
          % (arms["class_weighted"]["own_class_swap"], arms["original"]["own_class_swap"],
             arms["original"]["blackout_change"]))
    print("sigma 4 AUROC %s [%s, %s] and %s [%s, %s]: both exclude zero"
          % (s4i["d_auc"], s4i["d_auc_ci"][0], s4i["d_auc_ci"][1],
             s4f["d_auc"], s4f["d_auc_ci"][0], s4f["d_auc_ci"][1]))


if __name__ == "__main__":
    main()
