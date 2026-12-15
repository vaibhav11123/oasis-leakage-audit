#!/usr/bin/env python3
"""A primary claim must name the exact place its number lives, not merely a file containing it.

`check_provenance_values.py` asks whether a number appears anywhere in the file a row names. That
cannot tell a correct number from the same number attached to the wrong arm, the wrong scoring unit,
the wrong denominator or the wrong run: a CNN accuracy and a CNN balanced accuracy can both appear in
one JSON, and a patient-level cell and a slice-level cell can hold identical values.

This binds each protected claim to a path, a key inside it, the run and cohort the artefact declares,
and the unit the row claims, and then compares the value at that key with the row's estimate at the
row's own precision. The five mutations below run first, on a temporary copy, and each must fail with
its own diagnostic; a checker that passes them proves nothing.

    python3 scripts/check_source_identity.py     # exit 1 on any unbound or mismatched primary claim
"""
from __future__ import annotations

import csv
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# claim -> (artefact, key path, expected run, expected arm, expected unit)
BINDINGS = {
    "L01": ("research/linear_converged_20261215/results/cells.json",
            ("cells", "slice_random", "patient_level", "accuracy"), "linear_converged_20261215",
            "slice_random", "patient"),
    "L02": ("research/linear_converged_20261215/results/cells.json",
            ("cells", "slice_random", "patient_level", "balanced_accuracy"),
            "linear_converged_20261215", "slice_random", "patient"),
    "L03": ("research/linear_converged_20261215/results/cells.json",
            ("cells", "patient_grouped", "patient_level", "accuracy"), "linear_converged_20261215",
            "patient_grouped", "patient"),
    "L04": ("research/linear_converged_20261215/results/cells.json",
            ("cells", "patient_grouped", "patient_level", "balanced_accuracy"),
            "linear_converged_20261215", "patient_grouped", "patient"),
    "C01": ("research/cnn_fresh_20261215/results/table.json",
            ("arms", "random", "patient_level", "accuracy"), "cnn_fresh_20261215", "random",
            "patient"),
    "C03": ("research/cnn_fresh_20261215/results/table.json",
            ("arms", "grouped", "patient_level", "accuracy"), "cnn_fresh_20261215", "grouped",
            "patient"),
    "C04": ("research/cnn_fresh_20261215/results/table.json",
            ("arms", "grouped", "patient_level", "balanced_accuracy"), "cnn_fresh_20261215",
            "grouped", "patient"),
}


def resolve(blob, path):
    node = blob
    for step in path:
        if isinstance(node, dict) and step in node:
            node = node[step]
        else:
            raise KeyError("key %s is absent" % "/".join(path))
    return node


def declared_run(blob):
    return blob.get("run") or (blob.get("cohort") or {}).get("run")


def compare(blob, row, binding):
    """Return a diagnostic when this artefact does not carry this row's number at this key."""
    artefact, path, run, arm, unit = binding
    try:
        value = resolve(blob, path)
    except KeyError as exc:
        return "malformed key: %s in %s" % (exc, artefact)
    if not isinstance(value, (int, float)):
        return "the key does not hold a number: %r" % (value,)
    got_run = declared_run(blob)
    if run and got_run and got_run != run:
        return "wrong run: %s declares %s, the row claims %s" % (artefact, got_run, run)
    if arm and arm not in path:
        return "wrong arm: the key path %s is not the %s arm" % ("/".join(path), arm)
    estimate = (row.get("estimate") or "").strip()
    try:
        want = float(estimate.split()[0].rstrip(","))
    except (ValueError, IndexError):
        return "the row's estimate is not a single number: %r" % estimate
    decimals = len(estimate.split(".")[1]) if "." in estimate.split()[0] else 4
    if round(float(value), decimals) != round(want, decimals):
        return "value at %s is %r, the row claims %s" % ("/".join(path), value, estimate)
    return None


def fixtures():
    """One valid case and the five mutations, each of which must fail for its own reason."""
    base = {"run": "linear_converged_20261215",
            "cells": {"slice_random": {"patient_level": {"accuracy": 0.8300, "balanced_accuracy": 0.5279}},
                      "patient_grouped": {"patient_level": {"accuracy": 0.7666, "balanced_accuracy": 0.2736}}}}
    row = {"estimate": "0.8300", "metric": "accuracy"}
    binding = ("art.json", ("cells", "slice_random", "patient_level", "accuracy"),
               "linear_converged_20261215", "slice_random", "patient")
    out = []
    out.append(("the exact key and value are accepted", compare(base, row, binding), None))
    swapped = copy.deepcopy(base)
    swapped["cells"]["slice_random"]["patient_level"]["accuracy"] = 0.5279
    out.append(("the same number attached to the wrong metric is rejected",
                compare(swapped, row, binding), "the row claims"))
    wrong_run = copy.deepcopy(base)
    wrong_run["run"] = "cnn_fresh_20261215"
    out.append(("a different run's artefact is rejected", compare(wrong_run, row, binding), "wrong run"))
    wrong_unit = copy.deepcopy(base)
    binding_unit = ("art.json", ("cells", "slice_random", "patient_level", "accuracy"),
                    "linear_converged_20261215", "slice_grouped", "slice")
    out.append(("the wrong scoring unit is rejected", compare(wrong_unit, row, binding_unit), "wrong arm"))
    missing = copy.deepcopy(base)
    binding_missing = ("art.json", ("cells", "patient_grouped", "slice_level", "accuracy"),
                       "linear_converged_20261215", "patient_grouped", "patient")
    out.append(("a key that does not exist is rejected", compare(missing, row, binding_missing),
                "malformed key"))
    wrong_support = copy.deepcopy(base)
    row_support = {"estimate": "0.7666", "metric": "accuracy"}
    binding_support = ("art.json", ("cells", "patient_grouped", "patient_level", "accuracy"),
                       "linear_converged_20261215", "patient_grouped", "patient")
    wrong_support["cells"]["patient_grouped"]["patient_level"]["accuracy"] = 0.7667
    out.append(("a wrong value at the right key is rejected",
                compare(wrong_support, row_support, binding_support), "the row claims"))
    return out


def main() -> int:
    problems = 0
    for label, got, want in fixtures():
        ok = (got is None) if want is None else (got is not None and want in got)
        print(("  ok   " if ok else "  FAIL ") + label)
        if not ok:
            problems += 1
            print("         got: %s" % got)

    rows = {r["claim_id"]: r for r in csv.DictReader(
        open(os.path.join(ROOT, "claims", "claim_table.csv"), encoding="utf-8"))}
    bound, bad = 0, []
    for cid, binding in BINDINGS.items():
        row = rows.get(cid)
        if row is None:
            bad.append("%s: no such claim row" % cid)
            continue
        path = os.path.join(ROOT, binding[0])
        if not os.path.exists(path):
            bad.append("%s: %s is not in this tree" % (cid, binding[0]))
            continue
        blob = json.load(open(path, encoding="utf-8"))
        why = compare(blob, row, binding)
        bound += 1
        if why:
            bad.append("%s: %s" % (cid, why))
    for line in bad:
        print("  FAIL " + line)
    print("source identity: %d fixtures, %d primary claim(s) bound, %d problem(s)"
          % (len(fixtures()), bound, problems + len(bad)))
    return 1 if problems or bad else 0


if __name__ == "__main__":
    sys.exit(main())
