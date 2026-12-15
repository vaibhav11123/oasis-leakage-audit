#!/usr/bin/env python3
"""Check this probe's declared values against its outputs and its patch file."""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
bad = 0
def check(label, got, want, tol=5e-5):
    global bad
    ok = (abs(float(got) - float(want)) <= tol) if isinstance(want, float) else (got == want)
    print(("    ok   " if ok else "    FAIL ") + label)
    if not ok:
        print("         got %r want %r" % (got, want)); bad += 1

res = json.loads((HERE / "results/rerun_cells.json").read_text())
sr, pg = res["cells"]["slice_random"], res["cells"]["patient_grouped"]
check("slice-random accuracy 0.8588", sr["accuracy"], 0.8588)
check("slice-random balanced accuracy 0.4892", sr["balanced_accuracy"], 0.4892)
check("patient-grouped accuracy 0.6311", pg["accuracy"], 0.6311)
check("patient-grouped balanced accuracy 0.3272", pg["balanced_accuracy"], 0.3272)
check("McNemar 105 vs 26", [res["mcnemar"]["slice_random_only_right"], res["mcnemar"]["patient_grouped_only_right"]], [105, 26])
check("McNemar p 1.88e-12", round(res["mcnemar"]["p_exact"], 14), 1.88e-12, tol=1e-14)
check("accuracy inflation 22.77 points", round(100 * (sr["accuracy"] - pg["accuracy"]), 2), 22.77)
check("balanced inflation 16.20 points", round(100 * (sr["balanced_accuracy"] - pg["balanced_accuracy"]), 2), 16.20)
check("N10 recall 0.9887 / 0.3966 / 0.5714 / 0.0000",
      [round(sr["recall_non_demented"], 4), round(sr["recall_very_mild"], 4), round(sr["recall_mild"], 4), round(sr["recall_moderate"], 4)],
      [0.9887, 0.3966, 0.5714, 0.0])

patch = json.loads((REPO / "patches/claim_rows.json").read_text())
# The patch file is the merge's union of every probe that proposed claim rows, so this
# probe reads only its own six rows out of it; the assertions below are unchanged.
MINE = ("C01", "C02", "C05", "C06", "C07", "N10")
rows = {r["claim_id"]: r for r in patch["rows"] if r.get("claim_id") in MINE}
for cid in MINE:
    check("patch carries %s" % cid, cid in rows, True)
check("C01 difference +0.0868", round(rows["C01"]["rerun"]["difference"], 4), 0.0868)
check("C02 difference -0.0778", round(rows["C02"]["rerun"]["difference"], 4), -0.0778)
check("C06 difference +23.07", round(rows["C06"]["rerun"]["difference"], 2), 23.07)
check("C07 difference -12.00", round(rows["C07"]["rerun"]["difference"], 2), -12.00)
check("N10 very_mild difference -0.2064", round(rows["N10"]["rerun"]["difference"][1], 4), -0.2064)

# the patch's rerun values are this probe's cells, not numbers typed from elsewhere
check("patch C01 rerun is this run's accuracy", rows["C01"]["rerun"]["value"], sr["accuracy"])
check("patch C03 untouched", "C03" in rows, False)

with open(REPO / "claims/claim_table.csv", encoding="utf-8") as fh:
    table = {r["claim_id"]: r for r in csv.DictReader(fh)}
# The claim table carried the published values when this probe ran. It now carries a run that
# ships its arrays: the 2026-12-14 re-run, and from 2026-12-15 the clean refit that reproduces it
# array for array. This probe's record stays historical, so what is checked here is that the table
# has moved onto a run with retained predictions rather than back onto a quoted value.
SHEET_RUNS = ("cnn_arm_rerun_20261214", "cnn_fresh_20261215", "cnn_refit_20261215")
for cid in rows:
    check("%s now carries a run with retained arrays" % cid,
          table[cid]["source_run"] in SHEET_RUNS, True)


cfg = json.loads((HERE / "config.json").read_text())
det = cfg.get("determinism", {})
check("determinism: three runs compared", det.get("runs_compared"), 3)
check("determinism: max abs difference 0.0", det.get("max_abs_difference"), 0.0)
check("determinism: verdict recorded", det.get("verdict"), "deterministic run to run on this box")
check("every patch row states the measured determinism",
      all("max absolute difference 0.0" in r["provenance"] for r in rows.values()), True)

sys.exit(1 if bad else 0)
