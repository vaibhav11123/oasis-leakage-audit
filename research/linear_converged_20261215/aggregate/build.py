#!/usr/bin/env python3
"""Build the aggregate verification package from the retained predictions, and fit nothing.

    python3 research/linear_converged_20261215/aggregate/build.py --work /tmp/w03-work --out DIR

Inputs are the converged run's own retained probabilities (probs_<arm>_<fold>.npz, each carrying the
slice index it scored) and the slice manifest that names each slice's class and subject. Output is four
4x4 confusion matrices, one per split policy and scoring unit, plus paired correctness counts. No
subject identifier leaves this script.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os

import numpy as np

CLASSES = ["non_demented", "very_mild", "mild", "moderate"]


def load(work, arm):
    idx, probs = [], []
    state = os.path.join(work, "state1000")
    for f in range(5):
        z = np.load(os.path.join(state, "probs_%s_%d.npz" % (arm, f)))
        idx.append(z["idx"]); probs.append(z["probs"])
    idx = np.concatenate(idx); probs = np.concatenate(probs)
    order = np.argsort(idx)
    return idx[order], probs[order]


def matrix(y, p, k=4):
    m = np.zeros((k, k), dtype=int)
    for t, q in zip(y, p):
        m[int(t), int(q)] += 1
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    rows = list(csv.DictReader(open(os.path.join(a.work, "manifest", "images.csv"), encoding="utf-8")))
    y_slice = np.array([CLASSES.index(r["class"]) for r in rows])
    subj = np.array([r["subject"] for r in rows])
    subs = sorted(set(subj.tolist()))
    sidx = {s: i for i, s in enumerate(subs)}

    out = {"classes": CLASSES, "n_slices": int(len(rows)), "n_subjects": len(subs), "matrices": {}, "paired": {}}
    slice_pred, patient_pred = {}, {}
    for arm in ("slice_random", "patient_grouped"):
        idx, probs = load(a.work, arm)
        assert np.array_equal(idx, np.arange(len(rows))), "the retained predictions do not cover every slice in order"
        sp = probs.argmax(1)
        slice_pred[arm] = sp
        sums = np.zeros((len(subs), 4)); counts = np.zeros(len(subs))
        for i, s in enumerate(subj):
            sums[sidx[s]] += probs[i]; counts[sidx[s]] += 1
        pp = sums.argmax(1)
        patient_pred[arm] = pp
        y_pat = np.array([y_slice[np.where(subj == s)[0][0]] for s in subs])
        out["matrices"]["%s.slice_level" % arm] = matrix(y_slice, sp).tolist()
        out["matrices"]["%s.patient_level" % arm] = matrix(y_pat, pp).tolist()

    y_pat = np.array([y_slice[np.where(subj == s)[0][0]] for s in subs])
    for unit, truth, pred in (("slice_level", y_slice, slice_pred), ("patient_level", y_pat, patient_pred)):
        a_ok = pred["slice_random"] == truth
        b_ok = pred["patient_grouped"] == truth
        out["paired"][unit] = {
            "both_correct": int((a_ok & b_ok).sum()),
            "only_slice_random": int((a_ok & ~b_ok).sum()),
            "only_patient_grouped": int((~a_ok & b_ok).sum()),
            "neither_correct": int((~a_ok & ~b_ok).sum()),
            "n": int(len(truth)),
        }
    json.dump(out, open(os.path.join(a.out, "aggregate.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps({k: out["paired"][k] for k in out["paired"]}, indent=1))
    print("matrices:", ", ".join(sorted(out["matrices"])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
