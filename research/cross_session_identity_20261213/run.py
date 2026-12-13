#!/usr/bin/env python3
"""Cross-session identity, shuffled-label arms A/B/D, on the 20 OASIS-1 reliability subjects.

Regenerates outputs/identity_grid.json. Reads every parameter from config.json, builds the
three feature sets from the staged release volumes if they are not already built, and reports
every cell of the declared grid.

    python3 research/cross_session_identity_20261213/run.py [--out DIR]

Inputs (staged under OASIS_AUDIT_DATA_ROOT, not redistributable):
    relvol/*.nii.gz   160 raw acquisitions, 20 subjects x {MR1,MR2} x mpr-1..4
    t88/*.nii.gz       40 t88_masked_gfc volumes, one per session
    sessions.parquet   the release manifest (sha256 968d8574...d944ff)
"""
import argparse
import glob
import json
import os
import sys
import time

import numpy as np
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "config.json"), encoding="utf-8"))
P = CFG["params"]
ROOT = os.environ.get(CFG["inputs"]["data_root"], "")
FEAT = os.path.join(ROOT, "feat_identity")
OUT = os.path.join(HERE, "outputs")
SEEDS = range(P["seeds"])
READOUTS = tuple(P["readouts"])
MASKS = tuple(P["masks"])
PROBES = tuple(P["probes"])
SPACES = tuple(P["spaces"])
FOLDS = P["folds"]


def build_features():
    import nibabel as nib
    from multiprocessing import Pool
    os.makedirs(FEAT, exist_ok=True)

    def chain(d, q, mask_frac=None):
        if mask_frac is not None:
            d = np.where(d > mask_frac * q, d, 0).astype(np.float32)
        z = np.clip(d / max(q, 1e-6), 0, 1)
        s = z.shape
        b = z.reshape(s[0] // 8, 8, s[1] // 8, 8, s[2] // 8, 8).mean(axis=(1, 3, 5))
        return (b * 255).astype(np.uint8).ravel()

    def one(p):
        d = np.asanyarray(nib.load(p).dataobj).astype(np.float32)
        pos = d[d > 0]
        q = float(np.percentile(pos, 99.5)) if pos.size else 1.0
        base = os.path.basename(p).replace(".nii.gz", "")
        for k, frac in (("none", None), ("threshold", P["mask_fraction"])):
            np.save(os.path.join(FEAT, "%s__%s.npy" % (base, k)), chain(d, q, frac))

    def one_t88(p):
        d = np.asanyarray(nib.load(p).dataobj).astype(np.float32)
        pos = d[d > 0]
        q = float(np.percentile(pos, 99.5)) if pos.size else 1.0
        base = os.path.basename(p).replace(".nii.gz", "")
        np.save(os.path.join(FEAT, "%s__t88.npy" % base), chain(d, q))

    with Pool(P["feature_workers"]) as pool:
        list(pool.imap_unordered(one, sorted(glob.glob(os.path.join(ROOT, "relvol", "*.nii.gz")))))
        list(pool.imap_unordered(one_t88, sorted(glob.glob(os.path.join(ROOT, "t88", "*.nii.gz")))))


def load():
    """feat[mask][(subject, visit, mpr)] -> vector; the t88 arm has one volume per session."""
    feat = {m: {} for m in MASKS}
    for p in sorted(glob.glob(os.path.join(FEAT, '*.npy'))):
        name = os.path.basename(p)[:-4]
        base, mask = name.split('__')
        v = np.load(p).astype(np.float32)
        t = base.split('_')
        sub, visit = t[0] + '_' + t[1], t[2]
        mpr = 'mpr-1' if mask == 't88' else t[3]
        feat[mask][(sub, visit, mpr)] = v
    return feat


def prep(X):
    X = np.asarray(X, dtype=np.float32).copy()
    X /= np.maximum(X.mean(1), 1e-6)[:, None]
    np.log1p(X, out=X)
    return X


def fit_space(gall, probes, mode):
    """z-score + PCA + component z-score. mode 'gallery-only' fits on the gallery rows alone."""
    Gp = prep(gall)
    if mode == 'gallery-only':
        mu, sd = Gp.mean(0), Gp.std(0) + 1e-6
        Z = (Gp - mu) / sd
        k = max(1, min(120, Z.shape[0] - 1))
        pca = PCA(n_components=k, random_state=0).fit(Z)
        A = pca.transform(Z)
        am, asd = A.mean(0), A.std(0) + 1e-9
    else:
        Pp = prep(probes)
        both = np.vstack([Gp, Pp])
        mu, sd = both.mean(0), both.std(0) + 1e-6
        Zb = (both - mu) / sd
        k = max(1, min(120, Zb.shape[0] - 1))
        pca = PCA(n_components=k, random_state=0).fit(Zb)
        Ab = pca.transform(Zb)
        am, asd = Ab.mean(0), Ab.std(0) + 1e-9
        A = Ab[:Gp.shape[0]]
    return (mu, sd, pca, am, asd), ((A - am) / asd).astype(np.float32)


def apply_space(sp, X):
    mu, sd, pca, am, asd = sp
    Z = (prep(X) - mu) / sd
    return ((pca.transform(Z).astype(np.float32)) - am) / asd


def score(Z_g, y_g, Z_q, seed):
    """Four readouts. Returns dict name -> predicted label per query row."""
    out = {}
    d = ((Z_q[:, None, :] - Z_g[None, :, :]) ** 2).sum(2)
    out['1nn'] = y_g[d.argmin(1)]
    cls = np.unique(y_g)
    cent = np.stack([Z_g[y_g == c].mean(0) for c in cls])
    out['centroid'] = cls[((Z_q[:, None, :] - cent[None, :, :]) ** 2).sum(2).argmin(1)]
    for name, clf in (('logistic', LogisticRegression(C=1.0, max_iter=2000)),
                      ('mlp', MLPClassifier(hidden_layer_sizes=(256,), alpha=1e-3,
                                            max_iter=800, random_state=seed))):
        clf.fit(Z_g, y_g)
        out[name] = clf.predict(Z_q)
    return out


def run_cell(feat, mask, gallery, probe, space_mode):
    subs = sorted({k[0] for k in feat[mask]})
    def rows(s, visit):
        if probe == 'mean' and visit == 'MR2':
            ks = [k for k in feat[mask] if k[0] == s and k[1] == visit]
            return [np.mean([feat[mask][k] for k in ks], axis=0)]
        if gallery == 'one':
            mprs = ['mpr-1']
        else:
            mprs = ['mpr-1', 'mpr-2', 'mpr-3', 'mpr-4']
        if visit == 'MR2':
            mprs = [probe] if probe != 'mean' else ['mpr-1']
        return [feat[mask][(s, visit, m)] for m in mprs if (s, visit, m) in feat[mask]]

    gall = {s: np.stack(rows(s, 'MR1')) for s in subs}
    prb = {s: np.stack(rows(s, 'MR2'))[0] for s in subs}
    acc = {arm: {r: [] for r in READOUTS} for arm in ('A', 'B', 'D')}
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        lab = np.array([0] * (len(subs) // 2) + [1] * (len(subs) - len(subs) // 2))
        rng.shuffle(lab)
        y = {s: int(lab[i]) for i, s in enumerate(subs)}
        # derangement of the person -> label mapping, no fixed point
        perm = rng.permutation(len(subs))
        while np.any(perm == np.arange(len(subs))):
            perm = rng.permutation(len(subs))
        yd = {subs[i]: y[subs[perm[i]]] for i in range(len(subs))}
        order = list(subs)
        rng.shuffle(order)
        fold = {s: i % FOLDS for i, s in enumerate(order)}

        def gallery_matrix(which, labels):
            X = np.concatenate([gall[s] for s in which])
            yy = np.array([labels[s] for s in which for _ in range(len(gall[s]))])
            return X, yy

        # arm A: everyone present, own labels
        which = subs
        Xg, yg = gallery_matrix(which, y)
        Xq = np.stack([prb[s] for s in which])
        sp, Zg = fit_space(Xg, Xq, space_mode)
        pred = score(Zg, yg, apply_space(sp, Xq), seed)
        for r in READOUTS:
            acc['A'][r].append(float(np.mean(pred[r] == np.array([y[s] for s in which]))))

        # arm D: everyone present, each carrying another person's label
        Xg, yg = gallery_matrix(which, yd)
        sp, Zg = fit_space(Xg, Xq, space_mode)
        pred = score(Zg, yg, apply_space(sp, Xq), seed)
        for r in READOUTS:
            acc['D'][r].append(float(np.mean(pred[r] == np.array([y[s] for s in which]))))

        # arm B: the same people withheld from training, person-level folds
        hits = {r: 0 for r in READOUTS}
        for f in range(FOLDS):
            held = [s for s in subs if fold[s] == f]
            train = [s for s in subs if fold[s] != f]
            Xg, yg = gallery_matrix(train, y)
            Xq = np.stack([prb[s] for s in held])
            sp, Zg = fit_space(Xg, Xq, space_mode)
            pred = score(Zg, yg, apply_space(sp, Xq), seed)
            for r in READOUTS:
                hits[r] += int(np.sum(pred[r] == np.array([y[s] for s in held])))
        for r in READOUTS:
            acc['B'][r].append(hits[r] / len(subs))
    return acc


def run_cell_all(feat):
    cells = []
    for mask in MASKS:
        galleries = ("one",) if mask == "t88" else ("one", "four")
        probes = ("mpr-1",) if mask == "t88" else PROBES
        for g in galleries:
            for p in probes:
                for sp in SPACES:
                    t0 = time.time()
                    acc = run_cell(feat, mask, g, p, sp)
                    cell = dict(mask=mask, gallery=g, probe=p, space=sp)
                    for arm in ("A", "B", "D"):
                        for r in READOUTS:
                            v = np.array(acc[arm][r])
                            cell["%s.%s" % (arm, r)] = dict(mean=round(float(v.mean()), 4),
                                                            min=round(float(v.min()), 4),
                                                            max=round(float(v.max()), 4),
                                                            sd=round(float(v.std(ddof=1)), 4))
                    cells.append(cell)
                    print("%-9s %-4s %-5s %-12s A: 1nn %.3f mlp %.3f cen %.3f log %.3f (%.0fs)"
                          % (mask, g, p, sp, cell["A.1nn"]["mean"], cell["A.mlp"]["mean"],
                             cell["A.centroid"]["mean"], cell["A.logistic"]["mean"],
                             time.time() - t0), flush=True)
    return cells


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    if not ROOT or not os.path.isdir(ROOT):
        sys.exit("%s is not set to a staged data root holding relvol/, t88/ and the "
                 "release manifest" % CFG["inputs"]["data_root"])
    if not os.path.exists(os.path.join(FEAT, "OAS1_0001_MR1_mpr-1_anon__none.npy")):
        build_features()
    feat = load()
    cells = run_cell_all(feat)
    cells.sort(key=lambda c: (c["mask"], c["gallery"], c["probe"], c["space"]))
    F = READOUTS
    def view(c):
        return {arm: {r: c["%s.%s" % (arm, r)] for r in F} for arm in ("A", "B", "D")}
    faith = [c for c in cells if c["mask"] == "t88" and c["space"] == "gallery-only"][0]
    best = max(cells, key=lambda c: c["A.1nn"]["mean"])
    out = {"seeds": P["seeds"], "subjects": 20, "readouts": list(F),
           "grid": {"mask": list(MASKS), "gallery": ["one", "four"], "probe": list(PROBES),
                    "space": list(SPACES)},
           "published": CFG["published"], "cells_completed": len(cells),
           "faithful_cell": dict(mask=faith["mask"], gallery=faith["gallery"],
                                 probe=faith["probe"], space=faith["space"],
                                 arms=view(faith)),
           "best_A_1nn_cell": dict(mask=best["mask"], gallery=best["gallery"],
                                   probe=best["probe"], space=best["space"],
                                   arms=view(best)),
           "cells": cells}
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "identity_grid.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("wrote %s" % path)


if __name__ == "__main__":
    main()
