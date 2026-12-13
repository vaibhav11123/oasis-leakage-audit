#!/usr/bin/env python3
"""Emit the do-nothing baseline next to each arm's subject-level cell (artifacts/baseline.json).

The do-nothing classifier answers non_demented for every subject. Its accuracy is the share of
non_demented subjects; its balanced accuracy is 1/4 by construction. Comparing each arm to it is
what shows whether an arm is a model or a collapse.

Usage: python3 code/baseline_check.py [run_dir]
"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

RUN = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
CLASSES = ("non_demented", "very_mild", "mild", "moderate")

man = pd.read_csv(RUN / "manifest" / "sample.csv")
counts = man.groupby("class")["subject"].nunique().to_dict()
n_subj = int(man["subject"].nunique())
base_correct = int(counts.get("non_demented", 0))

out = {"run_id": RUN.name,
       "subject_counts": {c: int(counts.get(c, 0)) for c in CLASSES},
       "n_subjects": n_subj,
       "do_nothing": {"rule": "answer non_demented for every subject",
                      "correct": base_correct,
                      "accuracy": base_correct / n_subj,
                      "balanced_accuracy": 1.0 / len(CLASSES)},
       "arms": {}}

for arm in ("random", "grouped"):
    if not (RUN / "artifacts" / f"{arm}_0" / "slices.npz").exists():
        continue
    P, Y, S = [], [], []
    for f in range(5):
        z = np.load(RUN / "artifacts" / f"{arm}_{f}" / "slices.npz", allow_pickle=True)
        P.append(z["probs"]); Y.append(z["keys_y"]); S.append(z["keys_subject"])
    p, y, s = np.concatenate(P), np.concatenate(Y), np.concatenate(S)
    yy, pp = [], []
    for sub in sorted(set(s.tolist())):
        m = s == sub
        yy.append(int(y[m][0]))
        pp.append(int(p[m].mean(axis=0).argmax()))
    yy, pp = np.array(yy), np.array(pp)
    correct = int((yy == pp).sum())
    out["arms"][arm] = {
        "correct": correct,
        "accuracy": float((yy == pp).mean()),
        "balanced_accuracy": float(np.mean([(pp[yy == c] == c).mean() if (yy == c).any() else 0.0
                                            for c in range(len(CLASSES))])),
        "per_class_correct": {CLASSES[c]: int((pp[yy == c] == c).sum()) for c in range(len(CLASSES))},
        "correct_minus_do_nothing": correct - base_correct,
        "balanced_minus_do_nothing": float(np.mean([(pp[yy == c] == c).mean() if (yy == c).any() else 0.0
                                                   for c in range(len(CLASSES))]) - 1.0 / len(CLASSES)),
    }

(RUN / "artifacts" / "baseline.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
