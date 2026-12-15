#!/usr/bin/env python3
"""The same linear arm at a higher iteration cap, with convergence recorded per fold.

Everything except max_iter is held at the value used by research/linear_fresh_20261215:
16x16 grayscale /255, multinomial logistic regression, lbfgs, C = 1.0, tol = 1e-4,
n_jobs 1, the same manifest, the same folds, the same software.

    python3 run.py fit   --work DIR --state DIR --max-iter 1000 --budget 100
    python3 run.py check --state DIR --max-iter 1000

`fit` writes one probability array and one diagnostics file per arm and fold. The diagnostics
carry n_iter_, the stopping tolerance, the iteration cap and every warning raised during the fit.
`check` fails if any fold stopped at the cap or raised a ConvergenceWarning.

A fold is never reused across caps: the diagnostics record the cap, and a state directory holding
arrays from a different cap is refused rather than silently mixed.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import warnings
from pathlib import Path

import numpy as np

CLASSES = ("non_demented", "very_mild", "mild", "moderate")
ARMS = ("slice_random", "patient_grouped")
SIDE = 16


def fit(a):
    import pandas as pd
    from sklearn.exceptions import ConvergenceWarning
    from sklearn.linear_model import LogisticRegression

    work = Path(a.work).resolve()
    state = Path(a.state).resolve()
    state.mkdir(parents=True, exist_ok=True)
    man = pd.read_csv(work / "manifest" / "images.csv")
    X = np.load(work / ("X%d.npy" % SIDE), mmap_mode="r")
    y = np.array([CLASSES.index(c) for c in man["class"]])
    t0 = time.time()
    for arm, fname in (("slice_random", "folds_slice_random.csv"),
                       ("patient_grouped", "folds_patient_grouped.csv")):
        folds = pd.read_csv(work / "manifest" / "splits" / fname)["fold"].to_numpy()
        for f in range(5):
            dst = state / ("probs_%s_%d.npz" % (arm, f))
            meta = state / ("meta_%s_%d.json" % (arm, f))
            if dst.exists() and meta.exists():
                old = json.loads(meta.read_text())
                if old.get("max_iter") != a.max_iter:
                    sys.exit("state directory holds a fit at max_iter=%s, refusing to mix caps"
                             % old.get("max_iter"))
                continue
            if time.time() - t0 > a.budget:
                print("budget reached before %s fold %d" % (arm, f), flush=True)
                return
            tr = np.where(folds != f)[0]
            ev = np.where(folds == f)[0]
            kw = dict(C=1.0, max_iter=a.max_iter, tol=a.tol, solver="lbfgs", n_jobs=1)
            try:
                clf = LogisticRegression(multi_class="multinomial", **kw)
            except TypeError:
                clf = LogisticRegression(**kw)
            t1 = time.time()
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                clf.fit(np.asarray(X[tr], dtype=np.float32) / 255.0, y[tr])
            pr = clf.predict_proba(np.asarray(X[ev], dtype=np.float32) / 255.0)
            n_iter = int(np.atleast_1d(clf.n_iter_)[0])
            conv_warn = [str(w.message) for w in caught
                         if issubclass(w.category, ConvergenceWarning)]
            other_warn = [str(w.message) for w in caught
                          if not issubclass(w.category, ConvergenceWarning)]
            np.savez_compressed(dst, idx=ev, probs=pr.astype(np.float32))
            json.dump({"arm": arm, "fold": f, "train": int(len(tr)), "eval": int(len(ev)),
                       "fit_seconds": round(time.time() - t1, 1),
                       "max_iter": a.max_iter, "tol": a.tol,
                       "n_iter": n_iter,
                       "stopped_below_cap": bool(n_iter < a.max_iter),
                       "convergence_warnings": conv_warn,
                       "other_warnings": other_warn,
                       "converged": bool(n_iter < a.max_iter and not conv_warn),
                       "classes": list(clf.classes_.tolist()),
                       "params": {"C": 1.0, "max_iter": a.max_iter, "tol": a.tol,
                                  "solver": "lbfgs", "multi_class": "multinomial", "n_jobs": 1,
                                  "input": "16x16 grayscale /255 float32"}},
                      open(meta, "w"), indent=1)
            print("DONE %s fold %d: n_iter=%d/%d converged=%s in %.0fs"
                  % (arm, f, n_iter, a.max_iter, bool(n_iter < a.max_iter and not conv_warn),
                     time.time() - t1), flush=True)
    print("fits present: %d/10" % len(list(state.glob("probs_*.npz"))), flush=True)


def check(a):
    state = Path(a.state).resolve()
    rows = []
    for arm in ARMS:
        for f in range(5):
            meta = state / ("meta_%s_%d.json" % (arm, f))
            if not meta.exists():
                print("MISSING %s fold %d" % (arm, f))
                return 1
            d = json.loads(meta.read_text())
            rows.append(d)
            print("%-15s fold %d  n_iter %4d / %4d  tol %g  warnings %d  converged %s"
                  % (arm, f, d["n_iter"], d["max_iter"], d["tol"],
                     len(d["convergence_warnings"]), d["converged"]))
    bad = [r for r in rows if not r["converged"]]
    (state / "convergence.json").write_text(json.dumps(
        {"cap": a.max_iter, "tol": a.tol, "folds": len(rows),
         "all_converged": not bad,
         "max_n_iter": max(r["n_iter"] for r in rows),
         "min_n_iter": min(r["n_iter"] for r in rows),
         "per_fold": [{k: r[k] for k in ("arm", "fold", "n_iter", "max_iter", "tol",
                                         "converged", "convergence_warnings",
                                         "stopped_below_cap")} for r in rows]}, indent=1) + "\n")
    if bad:
        print("\nNOT CONVERGED: %d of %d folds; raise the cap for both arms and rerun" % (len(bad), len(rows)))
        return 2
    print("\nall %d fits stopped below the %d-iteration cap with no convergence warning"
          % (len(rows), a.max_iter))
    return 0


ap = argparse.ArgumentParser()
ap.add_argument("stage", choices=("fit", "check"))
ap.add_argument("--work")
ap.add_argument("--state", required=True)
ap.add_argument("--max-iter", type=int, default=1000)
ap.add_argument("--tol", type=float, default=1e-4)
ap.add_argument("--budget", type=float, default=95.0)
a = ap.parse_args()
if a.stage == "fit":
    if not a.work:
        sys.exit("--work required for fit")
    fit(a)
else:
    sys.exit(check(a))
