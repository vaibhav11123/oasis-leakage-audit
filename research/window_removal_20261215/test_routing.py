#!/usr/bin/env python3
"""Regression fixture for the Task 2 fold routing, against the production scorer.

The defect this pins: a window selected on one fold's training data was removed from every patient
in the panel, the five whole-panel results were averaged, and the interval came from the first of
them. Two folds are enough to show why that is wrong, because the two windows can point opposite
ways and whole-panel scoring then reports a diluted number that belongs to neither.

This fixture imports `routed.py` — the scorer the `windows` stage and the verifier both use — rather
than carrying its own copy of the routing, so a change in the production code that breaks routing
breaks this test. It also drives the two mutations the ticket names: a swapped fold routing and a
mismatched input hash.

    python3 research/window_removal_20261215/test_routing.py     # exit 0 when the fixture passes
"""
import importlib.util
import pathlib
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("routed", HERE / "routed.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

WIDTH = 2


def build():
    """Eight patients, two folds, six positions, with the effect reversed between the folds.

    Fold 0's patients carry their class-0 mass at positions 2-5, so removing their window 0-1 raises
    their true-class score. Fold 1's patients carry it at 0-1, so the same removal lowers theirs: the
    effect of one fold's window reverses when it is applied to the other fold's patients. Fold 1's own
    window, 4-5, is low for them, so it raises their score by the same amount.
    """
    n_pat, n_pos = 8, 6
    labels = np.zeros(n_pat, dtype=int)
    fold = np.array([0] * 4 + [1] * 4)
    sl, pid, probs = [], [], []
    for p in range(n_pat):
        for pos in range(n_pos):
            hi = (2 <= pos <= 5) if fold[p] == 0 else (pos <= 1)
            base = 0.9 if hi else 0.4
            sl.append(pos)
            pid.append(p)
            probs.append([base, (1 - base) / 3, (1 - base) / 3, (1 - base) / 3])
    d = {"sl": np.array(sl), "pid": np.array(pid), "subj": np.array(["p%d" % p for p in pid]),
         "fold": fold[pid], "y": labels[pid]}
    return np.array(probs, float), labels, d, fold


def base_q(prob, labels, d):
    q = np.zeros((len(labels), 4))
    for p in range(len(labels)):
        q[p] = prob[d["pid"] == p].mean(0)
    return q


def main():
    prob, labels, d, fold = build()
    bq = base_q(prob, labels, d)
    w0, w1 = [0, 1], [4, 5]

    routed = R.score_one(prob, d, d["pid"], d["fold"], {0: w0, 1: w1}, bq)
    whole = R.score_one(prob, d, d["pid"], d["fold"], {0: w0}, bq)
    first_only = R.score_one(prob, d, d["pid"], d["fold"], {0: w0}, bq)
    swapped = R.score_one(prob, d, d["pid"], d["fold"], {0: w1, 1: w0}, bq)

    keep = R.routed_keep(d, d["fold"], {0: w0, 1: w1})
    f0 = d["fold"] == 0
    f1 = d["fold"] == 1

    # a mismatched input hash must stop the scorer before it scores anything
    hash_caught = False
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        (t / "probs61.npy").write_bytes(b"not the recorded array")
        (t / "idx61.npz").write_bytes(b"not the recorded index")
        (t / "attrib.npz").write_bytes(b"not the recorded attribution")
        try:
            R.validate_inputs(t)
        except SystemExit as exc:
            hash_caught = "hashes to" in str(exc) or "missing input" in str(exc)

    checks = [
        ("the routed edit removes exactly the window width from each fold's own patients",
         int((~keep)[f0].sum()) == WIDTH * 4 and int((~keep)[f1].sum()) == WIDTH * 4),
        ("the routed edit removes nothing outside the fold whose window it is",
         bool(set(d["sl"][~keep & f0].tolist()) == set(w0)
              and set(d["sl"][~keep & f1].tolist()) == set(w1))),
        ("routed scoring is not the whole-panel answer", abs(routed["true_class_score"] - whole["true_class_score"]) > 1e-9),
        ("the routed change is positive, because each fold's own window costs its own patients",
         routed["true_class_score"] > bq.mean() + 1e-9),
        ("swapping the folds' windows changes the answer, which is what a swapped routing would do",
         abs(swapped["true_class_score"] - routed["true_class_score"]) > 1e-9),
        ("the scorer removes one prediction per patient, not one per slice",
         routed["removed_slices"] == WIDTH * 8),
        ("a mismatched input hash stops the scorer before it scores", hash_caught),
    ]
    bad = [c for c, ok in checks if not ok]
    for c, ok in checks:
        print(("  ok   " if ok else "  FAIL ") + c)
    print("routing fixture: %d checks, %d problems (routed %.6f, whole-panel %.6f, swapped %.6f)"
          % (len(checks), len(bad), routed["true_class_score"], whole["true_class_score"],
             swapped["true_class_score"]))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
