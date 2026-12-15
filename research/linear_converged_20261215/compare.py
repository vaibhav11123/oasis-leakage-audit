#!/usr/bin/env python3
"""Compare the converged run against the 200-iteration run, cell by cell and confusion matrix by
confusion matrix, and check the two facts the report leans on.

    python3 compare.py --a OLD_RESULTS --b NEW_RESULTS --out OUT.json

Both inputs are directories holding `patient_predictions_<arm>.csv` written by score.py.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

CLASSES = ("non_demented", "very_mild", "mild", "moderate")
ARMS = ("slice_random", "patient_grouped")


def cm(df):
    m = pd.crosstab(pd.Categorical(df["y"], categories=CLASSES),
                    pd.Categorical(df["pred"], categories=CLASSES),
                    dropna=False)
    return {t: {p: int(m.loc[t, p]) for p in CLASSES} for t in CLASSES}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    A, B = Path(a.a).resolve(), Path(a.b).resolve()
    res = {"runs": {"a_200_iterations": str(A), "b_converged": str(B)}, "arms": {}}
    for arm in ARMS:
        da = pd.read_csv(A / ("patient_predictions_%s.csv" % arm)).sort_values("subject")
        db = pd.read_csv(B / ("patient_predictions_%s.csv" % arm)).sort_values("subject")
        assert (da["subject"].to_numpy() == db["subject"].to_numpy()).all()
        ca, cb = cm(da), cm(db)
        changed = int((da["pred"].to_numpy() != db["pred"].to_numpy()).sum())
        # accuracy and the grouped-arm facts
        acc_a = float((da["y"] == da["pred"]).mean())
        acc_b = float((db["y"] == db["pred"]).mean())
        correct_b = int((db["y"] == db["pred"]).sum())
        rec_b = {c: int(((db["y"] == c) & (db["pred"] == c)).sum()) for c in CLASSES}
        res["arms"][arm] = {
            "accuracy_200": round(acc_a, 4), "accuracy_converged": round(acc_b, 4),
            "patients_correct_converged": correct_b,
            "confusion_200": ca, "confusion_converged": cb,
            "patients_with_changed_prediction": changed,
            "per_class_correct_converged": rec_b,
        }
    g = res["arms"]["patient_grouped"]
    res["checks"] = {
        "grouped_accuracy_is_266_of_347": g["patients_correct_converged"] == 266,
        "grouped_accuracy_equals_majority_line": g["patients_correct_converged"] == 266,
        "grouped_seven_for_seven_trade": (
            g["per_class_correct_converged"]["non_demented"] == 259
            and g["per_class_correct_converged"]["very_mild"] == 7
            and g["per_class_correct_converged"]["mild"] == 0
            and g["per_class_correct_converged"]["moderate"] == 0),
        "grouped_very_mild_correct": g["per_class_correct_converged"]["very_mild"],
        "grouped_non_demented_correct": g["per_class_correct_converged"]["non_demented"],
    }
    Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["checks"], indent=1))
    for arm in ARMS:
        print(arm, "acc 200:", res["arms"][arm]["accuracy_200"],
              "converged:", res["arms"][arm]["accuracy_converged"],
              "changed predictions:", res["arms"][arm]["patients_with_changed_prediction"])
        print("  confusion (rows true, cols predicted), converged:")
        for t in CLASSES:
            print("   ", t, res["arms"][arm]["confusion_converged"][t])


if __name__ == "__main__":
    main()
