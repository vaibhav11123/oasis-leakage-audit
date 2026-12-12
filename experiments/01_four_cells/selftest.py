#!/usr/bin/env python3
"""Unit tests on hand-computed values. Runs with no data present.

These check the arithmetic of the metrics, not the paper's numbers: a repository
that cannot compute a known answer on six rows cannot be trusted on 347 subjects.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from oasis_audit import metrics as M  # noqa: E402

FAILS = []


def check(name, got, want, tol=1e-9):
    ok = abs(got - want) <= tol
    print(f"{'PASS' if ok else 'FAIL'} {name}: got {got:.6f} want {want:.6f}")
    if not ok:
        FAILS.append(name)


def main() -> int:
    y = np.array(["A", "A", "A", "B", "B", "B"])
    yhat = np.array(["A", "A", "B", "B", "B", "A"])
    M.CLASSES = ("A", "B")

    check("accuracy", M.accuracy(y, yhat), 4 / 6)
    check("balanced_accuracy", M.balanced_accuracy(y, yhat), 2 / 3)
    check("macro_f1", M.macro_f1(y, yhat), 2 / 3)

    p_a = np.array([0.9, 0.8, 0.4, 0.2, 0.1, 0.3])
    prob = np.column_stack([p_a, 1 - p_a])
    check("macro_auc_separable", M.auc_ovr(y, prob, classes=("A", "B")), 1.0)

    # A never-predicted class must stay in the average at F1 = 0.
    y2 = np.array(["A", "A", "B", "B"])
    yhat2 = np.array(["A", "A", "A", "A"])
    # Class A: tp=2, fp=2, fn=0 -> F1 = 4/6. Class B: never predicted -> 0.
    check("macro_f1_keeps_dead_class", M.macro_f1(y2, yhat2), (4 / 6) / 2)
    check("balanced_accuracy_dead_class", M.balanced_accuracy(y2, yhat2), 0.5)

    # McNemar: one discordant pair each way is p = 1.0 exactly.
    a = np.array([True, True, False, True, True, False])
    b = np.array([True, False, False, True, False, True])
    n1, n2, p = M.mcnemar_exact(a, b)
    check("mcnemar_counts", float(n1), 2.0)
    check("mcnemar_counts_other", float(n2), 1.0)
    check("mcnemar_p", p, 1.0)

    print()
    if FAILS:
        print(f"{len(FAILS)} failing: {FAILS}")
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
