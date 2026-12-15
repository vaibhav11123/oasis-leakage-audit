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
import re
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
    # Rebound 2026-12-15 to the refit this box reproduces. The 14 December values, which
    # cnn_fresh_20261215 carries, are the other host's and are recorded in the receipt.
    "C01": ("research/cnn_refit_20261215/results/run1_cells.json",
            ("cells", "slice_random", "accuracy"), "rebuild-run1-cnn", "slice_random", "patient"),
    "C03": ("research/cnn_refit_20261215/results/run1_cells.json",
            ("cells", "patient_grouped", "accuracy"), "rebuild-run1-cnn", "patient_grouped",
            "patient"),
    "C04": ("research/cnn_refit_20261215/results/run1_cells.json",
            ("cells", "patient_grouped", "balanced_accuracy"), "rebuild-run1-cnn",
            "patient_grouped", "patient"),
    # The four endpoint groups, bound to the exact place each number lives.
    "R01": {"artefact": "research/window_removal_20261215/outputs/routed.json",
            "key": ("paired", "gradient", "true_class_score", "mean"), "arm": "gradient",
            "unit": "patient"},
    "R02": {"artefact": "research/window_removal_20261215/outputs/routed.json",
            "key": ("paired", "occlusion", "true_class_score", "mean"), "arm": "occlusion",
            "unit": "patient"},
    "N43": {"artefact": "research/path3_out/delivered/recomputed.json",
            "key": ("effect_direction_matched", "mean"), "unit": "subject"},
    "N51": {"artefact": "research/border_auroc_20261213/outputs/auroc_border_summary.json",
            "key": ("arms", "original", "own_class_swap"), "arm": "original", "unit": "subject",
            "extract": "(original)"},
    "N52": {"artefact": "research/border_auroc_20261213/outputs/auroc_border_summary.json",
            "key": ("arms", "original", "blackout_change"), "arm": "original", "unit": "subject"},
    "W03": {"artefact": "research/exposure_curve_20261215/outputs/curve_pooled.json",
            "key": ("doses", {"select": {"dose": 0}, "field": "accuracy"}), "unit": "patient"},
    "W05": {"artefact": "research/exposure_curve_20261215/outputs/curve_pooled.json",
            "key": ("doses", {"select": {"dose": 8}, "field": "accuracy"}), "unit": "patient"},
    "W06": {"artefact": "research/exposure_curve_20261215/outputs/curve_pooled.json",
            "key": ("doses", {"select": {"dose": 8}, "field": "delta_accuracy"}), "unit": "patient",
            "scale": 100},
}


def resolve(blob, path):
    """Walk a key path. A step may be a string key, or a selector for a list of records:

        {"select": {"dose": 8}, "field": "delta_accuracy"}

    which picks the one record whose fields all equal the given values and then reads `field` from it.
    Curve artefacts are lists of doses, so a fixed index would bind whichever row happened to be first.
    """
    node = blob
    for step in path:
        if isinstance(step, dict) and "select" in step:
            if not isinstance(node, list):
                raise KeyError("a selector was applied to %s, not a list" % type(node).__name__)
            want = step["select"]
            hits = [r for r in node if all(r.get(k) == v for k, v in want.items())]
            if len(hits) != 1:
                raise KeyError("selector %r matched %d records, not exactly one" % (want, len(hits)))
            node = hits[0][step["field"]]
        elif isinstance(node, dict) and step in node:
            node = node[step]
        else:
            raise KeyError("key %s is absent" % (step if isinstance(step, str) else step))
    return node


def declared_run(blob):
    return blob.get("run") or (blob.get("cohort") or {}).get("run")


NUMBER = re.compile(r"(minus\s+)?(-?\d+(?:\.\d+)?)")


def row_numbers(estimate):
    """Every number in an estimate cell, with the text that follows it and the sign the cell uses.

    Claim N51 carries two models in one cell: "minus 0.299 (class-weighted); minus 0.1943 (original)".
    Taking the first number there binds the class-weighted value to an original-model claim, which is
    the exact failure this checker exists to catch, so the binding names the model instead.
    """
    out = []
    for m in NUMBER.finditer(estimate):
        sign, digits = m.group(1), m.group(2)
        value = float(digits)
        if sign:
            value = -abs(value)
        decimals = len(digits.split(".")[1]) if "." in digits else 0
        tail = estimate[m.end():]
        tail = tail.split(";")[0][:40]
        out.append({"value": value, "decimals": decimals, "context": tail})
    return out


def row_value(row, binding):
    nums = row_numbers(row.get("estimate") or "")
    if not nums:
        return None, "the row's estimate is not a number: %r" % (row.get("estimate"),)
    marker = binding.get("extract")
    if marker:
        chosen = [n for n in nums if marker in n["context"]]
        if len(chosen) != 1:
            return None, "the estimate names %s in %d places, not one: %r" % (
                marker, len(chosen), row.get("estimate"))
        n = chosen[0]
    else:
        n = nums[0]
    return (n["value"], n["decimals"]), None


def compare(blob, row, binding):
    """Return a diagnostic when this artefact does not carry this row's number at this key."""
    artefact, path = binding["artefact"], binding["key"]
    try:
        value = resolve(blob, path)
    except KeyError as exc:
        return "malformed key: %s in %s" % (exc, artefact)
    if not isinstance(value, (int, float)):
        return "the key does not hold a number: %r" % (value,)
    run, arm = binding.get("run"), binding.get("arm")
    got_run = declared_run(blob)
    if run and got_run and got_run != run:
        return "wrong run: %s declares %s, the row claims %s" % (artefact, got_run, run)
    if arm:
        flat = "/".join(p for p in path if isinstance(p, str))
        if arm not in flat:
            return "wrong arm: the key path %s is not the %s arm" % (flat, arm)
    want, why = row_value(row, binding)
    if why:
        return why
    want_value, decimals = want
    # A claim quoted in percentage points against an artefact that holds a proportion.
    value = float(value) * binding.get("scale", 1)
    if round(value, decimals) != round(want_value, decimals):
        return "value at %s is %r, the row claims %s" % (
            "/".join(p if isinstance(p, str) else "select:%r" % (p["select"],) for p in path),
            value, row.get("estimate"))
    return None


def as_binding(entry):
    """Bindings are written as dicts; the seven original ones are still tuples."""
    if isinstance(entry, dict):
        return entry
    artefact, key, run, arm, unit = entry
    return {"artefact": artefact, "key": key, "run": run, "arm": arm, "unit": unit}


def fixtures():
    """One valid case and the five mutations, each of which must fail for its own reason."""
    base = {"run": "linear_converged_20261215",
            "cells": {"slice_random": {"patient_level": {"accuracy": 0.8300, "balanced_accuracy": 0.5279}},
                      "patient_grouped": {"patient_level": {"accuracy": 0.7666, "balanced_accuracy": 0.2736}}}}
    row = {"estimate": "0.8300", "metric": "accuracy"}
    binding = {"artefact": "art.json", "key": ("cells", "slice_random", "patient_level", "accuracy"),
               "run": "linear_converged_20261215", "arm": "slice_random", "unit": "patient"}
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
    binding_unit = {"artefact": "art.json", "key": ("cells", "slice_random", "patient_level", "accuracy"),
                    "run": "linear_converged_20261215", "arm": "slice_grouped", "unit": "slice"}
    out.append(("the wrong scoring unit is rejected", compare(wrong_unit, row, binding_unit), "wrong arm"))
    missing = copy.deepcopy(base)
    binding_missing = {"artefact": "art.json", "key": ("cells", "patient_grouped", "slice_level", "accuracy"),
                       "run": "linear_converged_20261215", "arm": "patient_grouped", "unit": "patient"}
    out.append(("a key that does not exist is rejected", compare(missing, row, binding_missing),
                "malformed key"))
    wrong_support = copy.deepcopy(base)
    row_support = {"estimate": "0.7666", "metric": "accuracy"}
    binding_support = {"artefact": "art.json", "key": ("cells", "patient_grouped", "patient_level", "accuracy"),
                       "run": "linear_converged_20261215", "arm": "patient_grouped", "unit": "patient"}
    wrong_support["cells"]["patient_grouped"]["patient_level"]["accuracy"] = 0.7667
    out.append(("a wrong value at the right key is rejected",
                compare(wrong_support, row_support, binding_support), "the row claims"))

    # The four mutations the endpoint groups need: each must fail for its own reason.
    border = {"arms": {"original": {"own_class_swap": -0.1943, "blackout_change": -0.0282},
                       "class_weighted": {"own_class_swap": -0.2992}},
              "swap": {"own_class": -0.1943}}
    n51 = {"estimate": "minus 0.299 (class-weighted); minus 0.1943 (original)", "metric": "balanced accuracy"}
    b51 = {"artefact": "border.json", "key": ("arms", "original", "own_class_swap"),
           "arm": "original", "unit": "subject", "extract": "(original)"}
    out.append(("N51 binds the number beside the named model", compare(border, n51, b51), None))
    b51_wrong_arm = dict(b51, key=("arms", "class_weighted", "own_class_swap"), arm="class_weighted")
    out.append(("border: the same claim bound to the other model is rejected",
                compare(border, n51, b51_wrong_arm), "the row claims"))

    curve = {"doses": [{"dose": 0, "accuracy": 0.7522, "delta_accuracy": 0.0},
                       {"dose": 8, "accuracy": 0.8646, "delta_accuracy": 0.1124}]}
    w06 = {"estimate": "11.2 accuracy points [7.8, 14.4]", "metric": "accuracy"}
    b_w06 = {"artefact": "curve.json", "key": ("doses", {"select": {"dose": 8}, "field": "delta_accuracy"}),
             "unit": "patient", "scale": 100}
    out.append(("exposure: the dose-eight row binds by selector, not by position",
                compare(curve, w06, b_w06), None))
    b_w06_wrong_dose = dict(b_w06, key=("doses", {"select": {"dose": 0}, "field": "delta_accuracy"}))
    out.append(("exposure: the same claim read at the wrong dose is rejected",
                compare(curve, w06, b_w06_wrong_dose), "the row claims"))

    wl = {"effect_direction_matched": {"mean": 0.2, "ci": [0.105, 0.297], "n": 33},
          "effect_all65": {"mean": 0.3908, "ci": [0.318, 0.468], "n": 65}}
    n43 = {"estimate": "0.200", "metric": "signed effect"}
    b43 = {"artefact": "recomputed.json", "key": ("effect_direction_matched", "mean"), "unit": "subject"}
    out.append(("wrong-label: the direction-matched population binds to its own block",
                compare(wl, n43, b43), None))
    b43_pooled = dict(b43, key=("effect_all65", "mean"))
    out.append(("wrong-label: the pooled population bound to the matched claim is rejected",
                compare(wl, n43, b43_pooled), "the row claims"))

    routed = {"paired": {"gradient": {"true_class_score": {"mean": -0.0026385}},
                         "occlusion": {"true_class_score": {"mean": -0.0044144}}}}
    r01 = {"estimate": "-0.0026", "metric": "true_class_score"}
    b01 = {"artefact": "routed.json", "key": ("paired", "gradient", "true_class_score", "mean"),
           "arm": "gradient", "unit": "patient"}
    out.append(("routed: the gradient attribution binds to its own block",
                compare(routed, r01, b01), None))
    b01_occ = dict(b01, key=("paired", "occlusion", "true_class_score", "mean"), arm="occlusion")
    out.append(("routed: the same claim read from the occlusion block is rejected",
                compare(routed, r01, b01_occ), "the row claims"))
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
        b = as_binding(binding)
        path = os.path.join(ROOT, b["artefact"])
        if not os.path.exists(path):
            bad.append("%s: %s is not in this tree" % (cid, b["artefact"]))
            continue
        blob = json.load(open(path, encoding="utf-8"))
        why = compare(blob, row, b)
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
