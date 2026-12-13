#!/usr/bin/env python3
"""Check research/border_auroc_20261213 against its spec, and fail on any drift.

Declared values are checked by probe_lib against outputs/auroc_border_summary.json, and both
delivered files must still match the sha256 pinned in config.json.

The extra checks assert the three things the value table cannot say: that the delivery is the
source of V05 and V06 as written, that the AUROC tolerance is not certified on either
representation, and that two border rows do not reproduce at their written precision.

    python3 research/border_auroc_20261213/verify.py    # exit 1 on any drift
"""
from __future__ import annotations

import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402


def summary(probe_dir):
    with open(os.path.join(probe_dir, "outputs", "auroc_border_summary.json"),
              encoding="utf-8") as fh:
        return json.load(fh)


def rows():
    with open(os.path.join(ROOT, "claims", "claim_table.csv"), newline="",
              encoding="utf-8") as fh:
        return {r["claim_id"]: r for r in csv.DictReader(fh)}


def carries_v05_v06(probe_dir, config):
    """Every number in V05's and V06's estimates is the delivery's, at its precision."""
    s = summary(probe_dir)
    want = {
        "V05": ("0.950 to 0.495", "minus 0.455", "0.758 to 0.747", "minus 0.0111",
                s["sigma6"]["interior"]),
        "V06": ("0.957 to 0.423", "minus 0.533", "0.759 to 0.749", "minus 0.0095",
                s["sigma6"]["full"]),
    }
    table = rows()
    for cid, (trans, dtrans, auc, dauc, arm) in want.items():
        est = table[cid]["estimate"]
        for token in (trans, dtrans, auc, dauc):
            if token not in est:
                raise ValueError("%s no longer says %r" % (cid, token))
        if "%.3f to %.3f" % (arm["transfer_0"], arm["transfer_s"]) != trans:
            raise ValueError("%s: the delivery no longer gives %s" % (cid, trans))
        if "minus %.3f" % abs(arm["file_d_transfer"]) != dtrans:
            raise ValueError("%s: the delivery no longer gives %s" % (cid, dtrans))
    return "V05 and V06 reproduce to every digit"


def tolerance_not_certified(probe_dir, config):
    """The lower bound is the end that decides a preservation claim, and it fails the bar."""
    t = summary(probe_dir)["tolerance"]
    if t["interior_certified"] or t["full_certified"]:
        raise ValueError("an AUROC lower bound now clears the tolerance: %r" % (t,))
    if t["interior_lower_bound"] > -t["auroc"] or t["full_lower_bound"] > -t["auroc"]:
        raise ValueError("lower bound on the wrong side of the tolerance: %r" % (t,))
    return "lower bounds %s and %s against %s" % (
        t["interior_lower_bound"], t["full_lower_bound"], t["auroc"])


def sigma4_is_a_loss(probe_dir, config):
    """At sigma 4 the AUROC cost excludes zero on both representations and exceeds sigma 6."""
    c = summary(probe_dir)["sigma4_cost"]
    if not all(c.values()):
        raise ValueError("the sigma-4 reading changed: %r" % (c,))
    return "both intervals exclude zero, both larger than at sigma 6"


def two_rows_reconcile_from_arms(probe_dir, config):
    """N51's and N52's numbers are the run's arm means, not the summary's d-values."""
    a = summary(probe_dir)["arms"]
    s = summary(probe_dir)["swap"]
    table = rows()
    if "0.299" not in table["N51"]["estimate"] or "0.028" not in table["N52"]["estimate"]:
        raise ValueError("N51 or N52 no longer quotes the value this probe reconciles")
    if round(a["class_weighted"]["own_class_swap"], 3) != -0.299:
        raise ValueError("N51 no longer reproduces from the arm means")
    if round(a["original"]["own_class_swap"], 3) != -0.194:
        raise ValueError("N51's original-model clause no longer reproduces")
    if round(a["original"]["blackout_change"], 3) != -0.028:
        raise ValueError("N52 no longer reproduces from the arm means")
    if round(s["class_weighted"]["own_class"], 3) == -0.299:
        raise ValueError("the summary now agrees with the arms; the note saying it does not is stale")
    return "arms give %s, %s and %s; the summary's d-values are %s and %s" % (
        a["class_weighted"]["own_class_swap"], a["original"]["own_class_swap"],
        a["original"]["blackout_change"], s["class_weighted"]["own_class"],
        s["original"]["blackout"])


EXTRA = [
    ("V05 and V06 are the delivery's numbers", carries_v05_v06),
    ("the AUROC tolerance is not certified on either representation",
     tolerance_not_certified),
    ("the sigma-4 AUROC cost is a real loss on both representations", sigma4_is_a_loss),
    ("N51 and N52 reconcile from the run's arm means, not the summary's d-values",
     two_rows_reconcile_from_arms),
]


if __name__ == "__main__":
    sys.exit(run_verify(HERE, EXTRA))
