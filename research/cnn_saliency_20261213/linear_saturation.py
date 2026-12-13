#!/usr/bin/env python3
"""The linear arm's confidence profile on the same 22,672 slices, for a like-for-like comparison.

The tree holds no linear-arm code and no linear per-slice export: the four-cell table starts
from predictions made outside it, on a 16 by 16 export. So this refits the linear arm here,
on the same slices and the same folds the CNN arm used, at the recipe the tree names for its
linear readout, 16 by 16 grayscale and a multinomial logistic with L2 1e-3 fitted by L-BFGS.
It is a refit, not the published run, and the published cells it does or does not reproduce
are recorded beside its confidence statistic.

    python3 linear_saturation.py [--out outputs/linear_saturation.json]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "experiments" / "16_cnn_reconstruction_sweep" / "work"


def fit(X, y, k=4, l2=1e-3):
    n, d = X.shape
    Y = np.zeros((n, k))
    Y[np.arange(n), y] = 1.0

    def obj(w):
        W = w.reshape(d + 1, k)
        Z = X @ W[:-1] + W[-1]
        Z -= Z.max(1, keepdims=True)
        E = np.exp(Z)
        P = E / E.sum(1, keepdims=True)
        loss = -np.mean(np.log(P[np.arange(n), y] + 1e-12)) + l2 * np.sum(W[:-1] ** 2)
        G = (P - Y) / n
        gW = X.T @ G + 2 * l2 * W[:-1]
        gb = G.sum(0)
        return loss, np.concatenate([gW.ravel(), gb])

    r = minimize(obj, np.zeros((d + 1) * k), jac=True, method="L-BFGS-B",
                 options={"maxiter": 500})
    W = r.x.reshape(d + 1, k)
    return lambda Xe: (lambda Z: np.exp(Z - Z.max(1, keepdims=True)) / np.exp(Z - Z.max(1, keepdims=True)).sum(1, keepdims=True))(Xe @ W[:-1] + W[-1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "outputs" / "linear_saturation.json"))
    a = ap.parse_args()
    idx = np.load(WORK / "idx.npz", allow_pickle=True)
    X = np.load(WORK / "X.npy", mmap_mode="r")
    y = idx["y"]
    # 16 by 16 by averaging each 4x4 block of the 64x64 slice
    Xs = np.asarray(X, dtype=np.float32).reshape(len(X), 16, 4, 16, 4).mean(axis=(2, 4)).reshape(len(X), 256)
    Xs = (Xs / 255.0).astype(np.float32)
    out = {"note": "refit of the linear arm on the CNN arm's 22,672-slice sample; the tree holds "
                   "no linear per-slice export, so this is not the published run",
           "slices": int(len(X)), "splits": {}}
    for split, key in (("slice_random", "fold_random"), ("patient_grouped", "fold_grouped")):
        fold = idx[key]
        prob = np.zeros((len(X), 4), dtype=np.float32)
        for f in range(5):
            tr = fold != f
            ev = fold == f
            pred = fit(Xs[tr], y[tr])
            prob[ev] = pred(Xs[ev])
        mx = prob.max(1)
        subj = idx["subj"]
        # subject-level cells, mean softmax within subject then argmax
        order = {}
        for i, s in enumerate(subj):
            order.setdefault(s, []).append(i)
        correct, rec = 0, {c: [0, 0] for c in range(4)}
        for s, ii in order.items():
            q = prob[ii].mean(0)
            p = int(q.argmax())
            t = int(y[ii[0]])
            correct += int(p == t)
            rec[t][0] += int(p == t)
            rec[t][1] += 1
        acc = correct / len(order)
        bal = float(np.mean([rec[c][0] / rec[c][1] if rec[c][1] else 0.0 for c in range(4)]))
        out["splits"][split] = {
            "accuracy": float(acc), "balanced_accuracy": bal,
            "mean_max_prob": float(mx.mean()), "median_max_prob": float(np.median(mx)),
            "p5_max_prob": float(np.percentile(mx, 5)), "p95_max_prob": float(np.percentile(mx, 95)),
            "frac_above_0_99": float((mx > 0.99).mean())}
        print(split, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in out["splits"][split].items()})
    Path(a.out).write_text(json.dumps(out, indent=1))
    print("wrote", a.out)


if __name__ == "__main__":
    main()
