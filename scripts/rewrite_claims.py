#!/usr/bin/env python3
"""Rewrite the CNN claim rows so they state the portable claim, not one host's point estimate.

    python3 scripts/rewrite_claims.py

Why: four runs of one recipe on one frame produced four arrays. A row that quotes a single number as
"the" result would be a number a reader cannot reproduce on their own machine. Each row therefore keeps
a concrete value (so it still resolves to a file) but states the claim that does travel - the leak is
large and survives every host and device tried - and the observed range across the rows of
research/cnn_refit_20261215/run_table.json.

Provenance moves to the table for C01-C07, because that file carries both the row values and the range.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "research/cnn_refit_20261215/run_table.json"
CLAIMS = ROOT / "claims/claim_table.csv"

ROWS = {
    "C01": ("slice_random_accuracy", "slice-random accuracy"),
    "C02": ("slice_random_balanced", "slice-random balanced accuracy"),
    "C03": ("patient_grouped_accuracy", "patient-grouped accuracy"),
    "C04": ("patient_grouped_balanced", "patient-grouped balanced accuracy"),
    "C05": (None, "McNemar, slice-random-only right against patient-grouped-only right"),
    "C06": ("accuracy_gap_points", "accuracy inflation"),
    "C07": ("balanced_gap_points", "balanced-accuracy inflation"),
}


def main():
    table = json.loads(TABLE.read_text())
    rows = table["rows"]
    rng = table["range"]
    n = len(rows)
    hosts = "; ".join("%s (%s)" % (r["host"], r["device"]) for r in rows)
    def col_range(key, fmt):
        vals = [r[key] for r in rows]
        return fmt % (min(vals), max(vals))
    spans = {
        "slice_random_accuracy": col_range("slice_random_accuracy", "%.4f to %.4f"),
        "slice_random_balanced": col_range("slice_random_balanced", "%.4f to %.4f"),
        "patient_grouped_accuracy": col_range("patient_grouped_accuracy", "%.4f to %.4f"),
        "patient_grouped_balanced": col_range("patient_grouped_balanced", "%.4f to %.4f"),
        "accuracy_gap_points": col_range("accuracy_gap_points", "%.2f to %.2f points"),
        "balanced_gap_points": col_range("balanced_gap_points", "%.2f to %.2f points"),
    }
    mcn = "; ".join("%d vs %d" % (r["mcnemar_slice_only"], r["mcnemar_grouped_only"]) for r in rows)

    anchor = next((r for r in rows if r["run"] == "local-cpu-20261215"), rows[0])
    claim_rows = list(csv.DictReader(CLAIMS.open(newline="")))
    fieldnames = list(claim_rows[0].keys())
    changed = []
    for row in claim_rows:
        key = row["claim_id"]
        if key not in ROWS:
            continue
        col, label = ROWS[key]
        if col is None:
            row["estimate"] = "%d vs %d" % (anchor["mcnemar_slice_only"], anchor["mcnemar_grouped_only"])
            span = "every run: " + mcn
        elif col.endswith("_points"):
            row["estimate"] = "%.2f points" % anchor[col]
            span = spans[col]
        else:
            row["estimate"] = "%.4f" % anchor[col]
            span = spans[col]
        row["provenance"] = "path:research/cnn_refit_20261215/run_table.json"
        if key in ("C01", "C02"):
            head = ("portable claim: %s stays well above the patient-grouped number on every host and "
                    "device tried, so the leak is not a property of one machine" % label)
        elif key in ("C03", "C04"):
            head = ("portable claim: %s stays far below the slice-random number on every host and device "
                    "tried, so the drop is not a property of one machine" % label)
        elif key == "C05":
            head = ("portable claim: the McNemar asymmetry holds on every host and device tried, with "
                    "slice-random-only-right far exceeding grouped-only-right")
        else:
            head = ("portable claim: %s is large and survives every host and device tried" % label)
        row["note"] = ("%s (%s); observed %s across %d runs. The value in this row is this box's own run, "
                       "one row of the table, not a result on its own; the table is the source."
                       % (head, hosts, span, n))
        changed.append(key)

    # Every run other than the anchor gets its own rows, so a number the paper quotes for another
    # host resolves to a row like any other. These are regenerated, never hand-written.
    claim_rows = [r for r in claim_rows if r.get("source_kind") != "run-table"]
    next_id = 20
    template = next(r for r in claim_rows if r["claim_id"] == "C01")
    for run in rows:
        if run is anchor:
            continue
        tag = run["run"]
        for split, acc_key, bal_key, label in (
                ("slice_random", "slice_random_accuracy", "slice_random_balanced", "slice-random"),
                ("patient_grouped", "patient_grouped_accuracy", "patient_grouped_balanced", "patient-grouped")):
            for key, metric in ((acc_key, "accuracy"), (bal_key, "balanced_accuracy")):
                row = dict(template)
                row.update({
                    "claim_id": "C%d" % next_id,
                    "outcome": "%s, %s split, subject level, from-scratch CNN, %s (%s)" % (
                        metric, label, run["host"], run["device"]),
                    "estimate": "%.4f" % run[key],
                    "interval": "",
                    "source_run": tag,
                    "source_kind": "run-table",
                    "checkable": "yes",
                    "split": split,
                    "metric": metric,
                    "note": "one run's own value from the table; the paper quotes it with the host and "
                            "device named, and the range across runs is what it claims",
                    "provenance": "path:research/cnn_refit_20261215/run_table.json",
                })
                claim_rows.append(row); next_id += 1
        row = dict(template)
        row.update({
            "claim_id": "C%d" % next_id,
            "outcome": "accuracy and balanced-accuracy inflation, %s (%s)" % (run["host"], run["device"]),
            "estimate": "%.2f / %.2f points" % (run["accuracy_gap_points"], run["balanced_gap_points"]),
            "interval": "", "source_run": tag, "source_kind": "run-table", "checkable": "yes",
            "split": "slice_random vs patient_grouped", "metric": "inflation_points",
            "note": "one run's own gaps from the table",
            "provenance": "path:research/cnn_refit_20261215/run_table.json",
        })
        claim_rows.append(row); next_id += 1
        row = dict(template)
        row.update({
            "claim_id": "C%d" % next_id,
            "outcome": "McNemar counts, %s (%s)" % (run["host"], run["device"]),
            "estimate": "%d vs %d" % (run["mcnemar_slice_only"], run["mcnemar_grouped_only"]),
            "interval": "", "source_run": tag, "source_kind": "run-table", "checkable": "yes",
            "split": "slice_random vs patient_grouped", "metric": "mcnemar",
            "note": "one run's own paired counts from the table",
            "provenance": "path:research/cnn_refit_20261215/run_table.json",
        })
        claim_rows.append(row); next_id += 1

    # The census row counts the table it lives in, so it is recomputed here rather than drifting.
    counts = {"path": 0, "archive": 0, "quoted": 0, "no artefact in repo": 0, "unsupported": 0}
    for r in claim_rows:
        form = (r.get("provenance") or "").strip().split(":", 1)[0]
        if form in counts:
            counts[form] += 1
    census_text = "%d path, %d archive, %d quoted, %d no artefact in repo, %d unsupported" % (
        counts["path"], counts["archive"], counts["quoted"], counts["no artefact in repo"],
        counts["unsupported"])
    for r in claim_rows:
        if r["claim_id"] == "N42":
            r["estimate"] = census_text
    print("census:", census_text)

    with CLAIMS.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(claim_rows)
    print("rewrote %s from %d table rows (%s)" % (CLAIMS.relative_to(ROOT), n, ", ".join(changed)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
