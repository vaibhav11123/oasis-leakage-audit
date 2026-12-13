#!/usr/bin/env python3
"""Pooled out-of-fold patient balanced accuracy for the documented CNN recipe.

The published arm has no balanced accuracy on a fold that carries no moderate subject: a recall
of zero would mean the model missed cases that were present, and averaging the other three recalls
would measure a different quantity. So the moderate subjects are placed in different outer test
folds, every fit is checked to still see a moderate subject in training after the validation split,
one prediction per patient is held out, and the four-class confusion counts are pooled across
folds before any recall is computed.

    python3 run.py --fold 0        # one fit, writes outputs/fold0.npz
    python3 run.py --collect       # pool the folds and write outputs/pooled.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn

torch.set_num_threads(1)

HERE = Path(os.path.dirname(os.path.abspath(__file__)))
RUN = Path(os.path.normpath(os.path.join(str(HERE), "../../experiments/16_cnn_reconstruction_sweep")))
WORK = RUN / "work"
OUT = HERE / "outputs"
OUT.mkdir(exist_ok=True)
CLASSES = ("non_demented", "very_mild", "mild", "moderate")
MODERATE = 3
EPOCHS, LR, BATCH = 3, 1e-3, 64


class Net(nn.Module):
    def __init__(s):
        super().__init__()
        s.b1 = nn.Sequential(nn.Conv2d(1, 16, 3, padding=1), nn.BatchNorm2d(16), nn.ReLU(), nn.MaxPool2d(2))
        s.b2 = nn.Sequential(nn.Conv2d(16, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2))
        s.b3 = nn.Sequential(nn.Conv2d(32, 64, 3, padding=1), nn.BatchNorm2d(64), nn.ReLU(), nn.MaxPool2d(2))
        s.head = nn.Linear(64, 4)

    def forward(s, x):
        return s.head(s.b3(s.b2(s.b1(x))).mean(dim=(2, 3)))


def folds_table():
    idx = np.load(WORK / "idx.npz", allow_pickle=True)
    df = pd.DataFrame({"subj": idx["subj"], "y": idx["y"].astype(int), "path": idx["path"]})
    subs = df.groupby("subj")["y"].first().reset_index().sort_values(["y", "subj"]).reset_index(drop=True)
    # deterministic, class-stratified 5-fold assignment over subjects
    rng = np.random.default_rng(20261213)
    fold = {}
    for c in sorted(subs.y.unique()):
        s = list(subs.loc[subs.y == c, "subj"])
        rng.shuffle(s)
        for i, name in enumerate(s):
            fold[name] = i % 5
    # the two moderate subjects go to folds 0 and 2, which keeps a moderate in every
    # training set even after a validation fold is carved off
    mod = list(subs.loc[subs.y == MODERATE, "subj"])
    assert len(mod) == 2, mod
    fold[mod[0]], fold[mod[1]] = 0, 2
    df["fold"] = df["subj"].map(fold)
    return df, subs.assign(fold=subs.subj.map(fold))


def fit_fold(f):
    X = np.load(WORK / "X.npy", mmap_mode="r")
    df, subs = folds_table()
    val_fold = (f + 1) % 5
    tr = df[~df.fold.isin([f, val_fold])]
    va = df[df.fold == val_fold]
    te = df[df.fold == f]
    n_mod_tr = int((subs[subs.fold.isin(tr.fold.unique())].y == MODERATE).sum())
    if n_mod_tr < 1:
        raise SystemExit("fold %d has no moderate subject in training after the validation split" % f)
    torch.manual_seed(1234)
    np.random.seed(1000 + f)
    model = Net()
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    lossf = nn.CrossEntropyLoss()
    rows = np.array(tr.index)
    for ep in range(EPOCHS):
        perm = np.random.permutation(rows)
        for i in range(0, len(perm), BATCH):
            b = perm[i:i + BATCH]
            xb = torch.from_numpy(X[b].astype(np.float32) / 255.0).unsqueeze(1)
            yb = torch.from_numpy(tr.loc[b, "y"].to_numpy())
            opt.zero_grad()
            loss = lossf(model(xb), yb)
            loss.backward()
            opt.step()
        model.eval()
        with torch.no_grad():
            acc = []
            for i in range(0, len(va), 512):
                b = va.index[i:i + 512]
                xb = torch.from_numpy(X[b].astype(np.float32) / 255.0).unsqueeze(1)
                acc.append(model(xb).argmax(1).numpy() == va.loc[b, "y"].to_numpy())
        model.train()
        print("fold %d epoch %d val-acc %.4f" % (f, ep + 1, float(np.concatenate(acc).mean())), flush=True)
    model.eval()
    probs = []
    with torch.no_grad():
        for i in range(0, len(te), 512):
            b = te.index[i:i + 512]
            xb = torch.from_numpy(X[b].astype(np.float32) / 255.0).unsqueeze(1)
            probs.append(torch.softmax(model(xb), 1).numpy())
    probs = np.concatenate(probs)
    np.savez(OUT / ("fold%d.npz" % f), subj=te.subj.to_numpy(), y=te.y.to_numpy(), probs=probs,
             n_moderate_train=n_mod_tr, n_train=len(tr), n_val=len(va), n_test=len(te))
    print("fold %d written, moderate in training %d" % (f, n_mod_tr))


def collect():
    per_patient, fold_scores = [], []
    for f in range(5):
        d = np.load(OUT / ("fold%d.npz" % f), allow_pickle=True)
        p = pd.DataFrame({"subj": d["subj"], "y": d["y"]})
        for c in range(4):
            p["p%d" % c] = d["probs"][:, c]
        g = p.groupby("subj").agg(y=("y", "first"), p0=("p0", "mean"), p1=("p1", "mean"),
                                  p2=("p2", "mean"), p3=("p3", "mean")).reset_index()
        g["pred"] = g[["p0", "p1", "p2", "p3"]].to_numpy().argmax(1)
        rec = [(float((g.loc[g.y == c, "pred"] == c).mean()) if (g.y == c).any() else None) for c in range(4)]
        fold_scores.append({"fold": f, "n_patients": int(len(g)), "accuracy": float((g.pred == g.y).mean()),
                            "recall_by_class": rec,
                            "balanced_accuracy": (float(np.mean([r for r in rec if r is not None])) if all(r is not None for r in rec) else None),
                            "moderate_support": int((g.y == 3).sum())})
        per_patient.append(g)
    allp = pd.concat(per_patient, ignore_index=True)
    assert allp.subj.duplicated().sum() == 0, "a patient appears in more than one test fold"
    conf = np.zeros((4, 4), int)
    for t, p in zip(allp.y, allp.pred):
        conf[t, p] += 1
    sup = conf.sum(1)
    rec = [(float(conf[c, c] / sup[c]) if sup[c] else None) for c in range(4)]
    out = {"classes": list(CLASSES), "n_patients": int(len(allp)), "confusion": conf.tolist(),
           "support": sup.tolist(), "recall_pooled": rec,
           "pooled_oof_patient_balanced_accuracy": float(np.mean([r for r in rec if r is not None])),
           "pooled_accuracy": float(np.trace(conf) / sup.sum()),
           "moderate_recall_shown_as": "%d over %d" % (conf[3, 3], sup[3]),
           "per_fold": fold_scores,
           "note": "pooled out-of-fold patient balanced accuracy: one held-out prediction per patient, confusion counts summed across the five outer folds, each class's recall computed from the pooled counts, then the four recalls averaged. It measures the pooled cohort and is not an average of fold scores."}
    (OUT / "pooled.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("n_patients", "support", "recall_pooled",
                                          "pooled_oof_patient_balanced_accuracy", "pooled_accuracy",
                                          "moderate_recall_shown_as")}, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fold", type=int)
    ap.add_argument("--collect", action="store_true")
    a = ap.parse_args()
    if a.collect:
        collect()
    else:
        fit_fold(a.fold)
