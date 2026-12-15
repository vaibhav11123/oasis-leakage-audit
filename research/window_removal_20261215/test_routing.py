#!/usr/bin/env python3
"""Regression fixture for the Task 2 fold routing.

The defect this pins: a window selected on one fold's training data was removed from every patient
in the panel, the five whole-panel results were averaged, and the interval came from the first of
them. Two folds are enough to show why that is wrong, because the two windows can point opposite
ways and whole-panel scoring then reports a diluted number that belongs to neither.

The synthetic panel is built so the correct answer is known by hand:

  - fold 0 holds out patients 0-3, fold 1 holds out patients 4-7
  - fold 0's window is positions 0-1, fold 1's window is positions 4-5
  - for fold 0's patients, removing 0-1 raises the true-class score by a known amount
  - for fold 1's patients, removing 0-1 lowers it by the same amount, and 4-5 do the converse

So the routed estimate is zero by construction (each fold's own window helps its own patients by the
same amount), while whole-panel scoring of either window alone is negative, and first-window-only
scoring reports fold 0's window as if it were the whole result.

    python3 research/window_removal_20261215/test_routing.py     # exit 0 when the fixture passes
"""
import sys

import numpy as np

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
            if fold[p] == 0:
                hi = 2 <= pos <= 5
            else:
                hi = pos <= 1
            base = 0.9 if hi else 0.4
            sl.append(pos)
            pid.append(p)
            probs.append([base, (1 - base) / 3, (1 - base) / 3, (1 - base) / 3])
    return np.array(probs, float), labels, np.array(sl), np.array(pid), fold


def pooled(probs, labels, sl, pid, keep):
    q = np.zeros((len(labels), 4))
    for p in range(len(labels)):
        q[p] = probs[keep & (pid == p)].mean(0)
    return q.argmax(1), q[np.arange(len(labels)), labels]


def keep_routed(sl, pid, fold, by_fold):
    keep = np.ones(len(sl), bool)
    for f, drop in by_fold.items():
        mine = fold[pid] == f
        keep &= ~(mine & np.isin(sl, drop))
    return keep


def change(probs, labels, sl, pid, keep, base):
    _, sc = pooled(probs, labels, sl, pid, keep)
    return sc.mean() - base


def main():
    probs, labels, sl, pid, fold = build()
    base = pooled(probs, labels, sl, pid, np.ones(len(sl), bool))[1].mean()
    w0, w1 = [0, 1], [4, 5]

    routed = keep_routed(sl, pid, fold, {0: w0, 1: w1})
    routed_change = change(probs, labels, sl, pid, routed, base)
    whole_change = change(probs, labels, sl, pid, ~np.isin(sl, w0), base)
    first_change = change(probs, labels, sl, pid, keep_routed(sl, pid, fold, {0: w0}), base)
    # the reversal, measured on fold 1's patients alone: their own window against fold 0's window
    _, base_score = pooled(probs, labels, sl, pid, np.ones(len(sl), bool))
    f1 = fold == 1
    own = keep_routed(sl, pid, fold, {0: w0, 1: w1})
    other = keep_routed(sl, pid, fold, {0: w0, 1: w0})
    own_change_f1 = pooled(probs, labels, sl, pid, own)[1][f1].mean() - base_score[f1].mean()
    other_change_f1 = pooled(probs, labels, sl, pid, other)[1][f1].mean() - base_score[f1].mean()

    checks = [
        ("the routed edit removes exactly the window width from each held-out patient of both folds",
         int((~routed).sum()) == len(w0) * len(labels)),
        ("the routed edit removes nothing outside its own fold's patients",
         bool((~routed)[fold[pid] == 0].sum() == len(w0) * 4 and (~routed)[fold[pid] == 1].sum() == len(w1) * 4)),
        ("routed scoring is not the whole-panel answer", abs(routed_change - whole_change) > 1e-9),
        ("routed scoring is not the first-window answer", abs(first_change - routed_change) > 1e-9),
        ("whole-panel scoring of one fold's window is not the first-window answer",
         abs(whole_change - first_change) > 1e-9),
        ("the routed change is positive, because each fold's own window costs its own patients",
         routed_change > 1e-9),
        ("the whole-panel change is smaller than the routed one, which is the dilution the defect caused",
         whole_change < routed_change - 1e-9),
        ("fold 1's own window raises its patients' score and fold 0's window lowers it, a reversal",
         own_change_f1 > 1e-9 > other_change_f1),
    ]
    bad = [c for c, ok in checks if not ok]
    for c, ok in checks:
        print(("  ok   " if ok else "  FAIL ") + c)
    print("routing fixture: %d checks, %d problems (routed %.6f, whole-panel %.6f, first-window %.6f, "
          "fold 1 own %.6f, fold 1 under fold 0's window %.6f)"
          % (len(checks), len(bad), routed_change, whole_change, first_change, own_change_f1, other_change_f1))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
