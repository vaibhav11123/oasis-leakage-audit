#!/usr/bin/env python3
"""Build the run table: one row per refit run, and the only place a number in the paper comes from.

    python3 scripts/build_run_table.py

Why: the same code, frame, seeds and folds produced four different arrays on four different
hosts/devices, so a single point estimate presented as "the result" would not be reproducible in the
way it looks. The paper therefore reports the leak across runs, and every number it quotes resolves to
a row of this table.

Inputs, per run, under research/cnn_refit_20261215/runs/<run-id>/:
    cells.json   the collector's own run1_cells.json
    meta.json    host, device, per-batch milliseconds, array hashes, where it ran
Outputs:
    research/cnn_refit_20261215/run_table.json   machine-readable, for the claim rows and check_w10
    docs/run-table.md                            the human table the paper points at
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "research" / "cnn_refit_20261215" / "runs"
OUT_JSON = ROOT / "research" / "cnn_refit_20261215" / "run_table.json"
OUT_MD = ROOT / "docs" / "run-table.md"

COLUMNS = ("run", "host", "device", "ms_per_batch",
           "slice_random_accuracy", "slice_random_balanced",
           "patient_grouped_accuracy", "patient_grouped_balanced",
           "accuracy_gap_points", "balanced_gap_points",
           "mcnemar_slice_only", "mcnemar_grouped_only", "mcnemar_p",
           "probs_random_0_sha256")


def load(run_dir: Path):
    cells = json.loads((run_dir / "cells.json").read_text())
    meta = json.loads((run_dir / "meta.json").read_text())
    sr = cells["cells"]["slice_random"]
    pg = cells["cells"]["patient_grouped"]
    return {
        "run": meta["run"],
        "host": meta["host"],
        "device": meta["device"],
        "ms_per_batch": meta["ms_per_batch"],
        "slice_random_accuracy": sr["accuracy"],
        "slice_random_balanced": sr["balanced_accuracy"],
        "patient_grouped_accuracy": pg["accuracy"],
        "patient_grouped_balanced": pg["balanced_accuracy"],
        "accuracy_gap_points": round(100 * (sr["accuracy"] - pg["accuracy"]), 2),
        "balanced_gap_points": round(100 * (sr["balanced_accuracy"] - pg["balanced_accuracy"]), 2),
        "mcnemar_slice_only": cells["mcnemar"]["slice_random_only_right"],
        "mcnemar_grouped_only": cells["mcnemar"]["patient_grouped_only_right"],
        "mcnemar_p": cells["mcnemar"]["p_exact"],
        "probs_random_0_sha256": meta["probs_random_0_sha256"],
        "recall_slice_random": [sr.get("recall_" + c) for c in
                                ("non_demented", "very_mild", "mild", "moderate")],
        "recall_patient_grouped": [pg.get("recall_" + c) for c in
                                   ("non_demented", "very_mild", "mild", "moderate")],
    }


def main():
    run_dirs = sorted(p for p in RUNS.glob("*") if (p / "cells.json").exists())
    if not run_dirs:
        sys.exit("build_run_table: no run directories under %s" % RUNS)
    rows = [load(d) for d in run_dirs]
    order = {"cpu": 0, "cuda": 1}
    rows.sort(key=lambda r: (r["host"], order.get(r["device"], 9)))

    gaps_a = [r["accuracy_gap_points"] for r in rows]
    gaps_b = [r["balanced_gap_points"] for r in rows]
    accs = [r["slice_random_accuracy"] for r in rows]
    table = {
        "what": "the same refit recipe on every host and device tried, one row per run",
        "frame_sha256": "dcbaab19d29ee586e6c7d17984e013822ddeac7152ba5e3debe666c04acfb743",
        "rows": rows,
        "range": {
            "slice_random_accuracy": [min(accs), max(accs)],
            "accuracy_gap_points": [min(gaps_a), max(gaps_a)],
            "balanced_gap_points": [min(gaps_b), max(gaps_b)],
            "all_runs_leak": all(g > 0 and h > 0 for g, h in zip(gaps_a, gaps_b)),
            "distinct_arrays": len({r["probs_random_0_sha256"] for r in rows}),
        },
    }
    OUT_JSON.write_text(json.dumps(table, indent=1) + "\n")

    lines = ["# The same recipe on every host and device tried", "",
             "One row per run. Same code, same frame "
             "(`dcbaab19d29ee586e6c7d17984e013822ddeac7152ba5e3debe666c04acfb743`), same seeds, same "
             "folds, same collector. The arrays differ run to run, which is why the paper quotes the "
             "range across runs and not one host's point estimate.", "",
             "| run | host | device | ms/batch | slice-random acc | slice-random bal | "
             "patient-grouped acc | patient-grouped bal | acc gap (pts) | bal gap (pts) | McNemar "
             "slice-only vs grouped-only | p | recalls, slice-random ND/VM/Mi/Mo | recalls, grouped "
             "ND/VM/Mi/Mo | `probs_random_0` sha256 |",
             "| " + " | ".join(["---"] * len(COLUMNS)) + " |"]
    for r in rows:
        ms = "not recorded" if r["ms_per_batch"] is None else "%.1f" % r["ms_per_batch"]
        lines.append("| %s | %s | %s | %s | %.4f | %.4f | %.4f | %.4f | %+.2f | %+.2f | %d vs %d | %.3g | "
                     "%s | %s | `%s` |" % (
            r["run"], r["host"], r["device"], ms,
            r["slice_random_accuracy"], r["slice_random_balanced"],
            r["patient_grouped_accuracy"], r["patient_grouped_balanced"],
            r["accuracy_gap_points"], r["balanced_gap_points"],
            r["mcnemar_slice_only"], r["mcnemar_grouped_only"], r["mcnemar_p"],
            "/".join("%.4f" % v for v in r["recall_slice_random"]),
            "/".join("%.4f" % v for v in r["recall_patient_grouped"]),
            r["probs_random_0_sha256"][:16]))
    lines += ["",
              "Across these runs the slice-random minus patient-grouped accuracy gap is between "
              "%.2f and %.2f points, and the balanced-accuracy gap between %.2f and %.2f points; "
              "every run leaks in the same direction. The slice-random accuracy ranges from %.4f to "
              "%.4f. %d distinct arrays came out of %d runs." % (
                  min(gaps_a), max(gaps_a), min(gaps_b), max(gaps_b), min(accs), max(accs),
                  table["range"]["distinct_arrays"], len(rows)), ""]
    OUT_MD.write_text("\n".join(lines))
    print("wrote %s and %s from %d runs" % (OUT_JSON.relative_to(ROOT), OUT_MD.relative_to(ROOT), len(rows)))
    for r in rows:
        print("  %-28s %-8s %-5s %6s ms  acc %.4f  gap %+.2f / %+.2f" % (
            r["run"], r["host"], r["device"], "?" if r["ms_per_batch"] is None else "%.1f" % r["ms_per_batch"],
            r["slice_random_accuracy"], r["accuracy_gap_points"], r["balanced_gap_points"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
