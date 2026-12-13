#!/usr/bin/env python3
"""Split-half movement: is a person's wrong-label movement a property of the person?

Fits the wrong-label model twice on disjoint halves of the same people's scans. Fit A
trains on every person's mpr-1, fit B on their mpr-2, and both are scored on the same
held-out third acquisition. Movement is the sign-adjusted change toward the wrong label,
swapped-arm score minus correct-arm score, exactly the quantity exp2.py's stats() reports.
The statistic is the correlation of a person's movement under fit A with their movement
under fit B, with a bootstrap interval resampling matched pairs.

The panel, the readouts and the fit are experiments/03_wrong_label_adoption/exp2.py's. The
panel block below is copied from that file rather than imported, because importing it runs
its five arms; the copy is line-for-line and fitpred() is identical.

    OASIS_AUDIT_DATA_ROOT=... python3 run.py [--out outputs/splithalf_movement.json]
"""
from __future__ import annotations

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
OAS = _root("wrong_label")
# --- end shim ---

import argparse
import json
import os

import numpy as np
import pandas as pd
from scipy.optimize import minimize

S = pd.read_parquet(OAS + "/sessions.parquet")
F = OAS + "/feat/"


def bn(p):
    return os.path.basename(p).replace(".nii.gz", "")


def vols(r):
    pl = json.loads(r) if isinstance(r, str) else list(r)
    return sorted(pl, key=lambda p: int(p.split("mpr-")[-1].split("_")[0]))


doc = S[(S.cdr.isin([0.0, 0.5])) & (S.n_raw_mprage_scans >= 3)].copy()
doc["v"] = doc.raw_mprage_paths.apply(lambda r: [bn(x) for x in vols(r)])
doc["y"] = (doc.cdr == 0.5).astype(int)
idx = doc.set_index("subject_id")
imp = doc[doc.y == 1].sort_values("age")
ctl = doc[doc.y == 0]
used = set()
pairs = []
for _, r in imp.iterrows():
    c = ctl[(ctl.sex == r.sex) & (~ctl.subject_id.isin(used))]
    if not len(c):
        c = ctl[~ctl.subject_id.isin(used)]
    j = (c.age - r.age).abs().idxmin()
    used.add(c.loc[j, "subject_id"])
    pairs.append((r.subject_id, c.loc[j, "subject_id"]))
pset = [x for p in pairs for x in p]
assert len(pset) == len(set(pset))
V = {b: np.load(F + b + ".npy").astype(np.float32).ravel() for _, r in doc.iterrows() for b in r.v}


def fitpred(X, y, seed=0):
    mu = X.mean(0)
    sd = X.std(0) + 1e-6
    Z = (X - mu) / sd
    Zn = Z / (np.linalg.norm(Z, axis=1, keepdims=True) + 1e-9)
    U, s, Vt = np.linalg.svd(Z - Z.mean(0), full_matrices=False)
    k = min(64, len(s))
    P = Vt[:k].T
    sc = s[:k] / np.sqrt(len(Z))
    zm = Z.mean(0)
    Xp = ((Z - zm) @ P) / sc
    c0 = Xp[y == 0].mean(0)
    c1 = Xp[y == 1].mean(0)

    def nll(w):
        p = 1 / (1 + np.exp(-np.clip(Xp @ w[1:] + w[0], -30, 30)))
        return -np.mean(y * np.log(p + 1e-9) + (1 - y) * np.log(1 - p + 1e-9)) + 1e-3 * np.sum(w[1:] ** 2)

    wl = minimize(nll, np.zeros(Xp.shape[1] + 1), method="L-BFGS-B").x
    r = np.random.default_rng(seed)
    W1 = r.normal(0, 1 / np.sqrt(Xp.shape[1]), (Xp.shape[1], 64))
    b1 = np.zeros(64)
    W2 = r.normal(0, 1 / np.sqrt(64), (64, 1))
    b2 = np.zeros(1)
    Pa = [W1, b1, W2, b2]
    m = [np.zeros_like(q) for q in Pa]
    v = [np.zeros_like(q) for q in Pa]
    for t in range(1, 401):
        h = np.tanh(Xp @ W1 + b1)
        p = 1 / (1 + np.exp(-np.clip(h @ W2 + b2, -30, 30))).ravel()
        dz = (p - y)[:, None] / len(y)
        g2 = h.T @ dz + 1e-3 * W2
        gb2 = dz.sum(0)
        dh = dz @ W2.T * (1 - h ** 2)
        g1 = Xp.T @ dh + 1e-3 * W1
        gb1 = dh.sum(0)
        for i, g in enumerate([g1, gb1, g2, gb2]):
            m[i] = 0.9 * m[i] + 0.1 * g
            v[i] = 0.999 * v[i] + 0.001 * g ** 2
            Pa[i] -= 1e-2 * (m[i] / (1 - 0.9 ** t)) / (np.sqrt(v[i] / (1 - 0.999 ** t)) + 1e-8)
        W1, b1, W2, b2 = Pa

    def pred(Xe):
        Ze = (Xe - mu) / sd
        Xpe = ((Ze - zm) @ P) / sc
        out = {}
        Zne = Ze / (np.linalg.norm(Ze, axis=1, keepdims=True) + 1e-9)
        sim = Zne @ Zn.T
        for kk in (1, 5):
            top = np.argsort(-sim, axis=1)[:, :kk]
            out["%dnn" % kk] = y[top].mean(1)
        d0 = ((Xpe - c0) ** 2).sum(1)
        d1 = ((Xpe - c1) ** 2).sum(1)
        out["centroid"] = 1 / (1 + np.exp(-2 * (d0 - d1) / (np.median(np.abs(d0 - d1)) + 1e-9)))
        out["logistic"] = 1 / (1 + np.exp(-np.clip(Xpe @ wl[1:] + wl[0], -30, 30)))
        out["mlp"] = (1 / (1 + np.exp(-np.clip(np.tanh(Xpe @ W1 + b1) @ W2 + b2, -30, 30)))).ravel()
        return out

    return pred


Xe = np.stack([V[idx.loc[s, "v"][-1]] for s in pset])
yps = np.array([idx.loc[s, "y"] for s in pset], float)
sign = np.where(yps == 0, 1.0, -1.0)


def build(volidx, swapped):
    rows = []
    for _, r in doc.iterrows():
        if len(r.v) <= volidx:
            continue
        rows.append((r.subject_id, r.v[volidx]))
    X = np.stack([V[b] for _, b in rows])
    y = np.array([idx.loc[s, "y"] for s, _ in rows], float)
    if swapped:
        pset_set = set(pset)
        for i, (s, _b) in enumerate(rows):
            if s in pset_set:
                y[i] = 1 - idx.loc[s, "y"]
    return X, y, rows


def arm(volidx, swapped, seeds=(0, 1, 2)):
    X, y, rows = build(volidx, swapped)
    ps = [fitpred(X, y, seed=sd)(Xe) for sd in seeds]
    return {k: np.mean([p[k] for p in ps], 0) for k in ps[0]}, len(rows)


def pear(x, y):
    x = x - x.mean()
    y = y - y.mean()
    den = np.sqrt((x * x).sum() * (y * y).sum())
    return float("nan") if den == 0 else float((x * y).sum() / den)


def spearman(x, y):
    return pear(np.argsort(np.argsort(x)).astype(float), np.argsort(np.argsort(y)).astype(float))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(_HERE, "outputs", "splithalf_movement.json"))
    ap.add_argument("--draws", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=20261213)
    args = ap.parse_args()

    A0, rows_a = arm(0, 0)
    A1, _ = arm(0, 1)
    B0, _ = arm(1, 0)
    B1, _ = arm(1, 1)
    npair = len(pairs)
    rng = np.random.default_rng(args.seed)
    out = {"n_people": int(len(pset)), "n_pairs": int(npair), "train_rows_per_fit": int(rows_a),
           "draws": args.draws, "bootstrap_seed": args.seed, "readouts": {}}
    for k in ["1nn", "5nn", "centroid", "logistic", "mlp"]:
        mA = sign * (A1[k] - A0[k])
        mB = sign * (B1[k] - B0[k])
        rec = {"movement_mean_fitA": float(mA.mean()), "movement_mean_fitB": float(mB.mean()),
               "movement_sd_fitA": float(mA.std()), "movement_sd_fitB": float(mB.std()),
               "r_correct_arms": pear(A0[k], B0[k]), "r_swapped_arms": pear(A1[k], B1[k])}
        if mA.std() == 0 or mB.std() == 0:
            rec.update({"r": None, "r_ci": [None, None], "rho": None, "degenerate": True})
        else:
            bs = []
            for _ in range(args.draws):
                pi = rng.integers(0, npair, npair)
                ii = np.concatenate([[2 * j, 2 * j + 1] for j in pi])
                bs.append(pear(mA[ii], mB[ii]))
            bs = np.array(bs)
            perm = rng.permutation(npair)
            ii = np.concatenate([[2 * j, 2 * j + 1] for j in perm])
            rec.update({"r": pear(mA, mB), "rho": spearman(mA, mB),
                        "r_ci": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                        "r_permutation_null": pear(mA, mB[ii]), "degenerate": False})
        out["readouts"][k] = rec
        print(k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in rec.items()})
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w") as fh:
        json.dump(out, fh, indent=1)
    print("wrote", args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
