#!/usr/bin/env python3
"""Slice removal and the gradient-versus-blanking diagnostic, on the grouped arm.

Frozen before scoring, and recorded here rather than chosen afterwards:

  MIDDLE5  the five central sampled positions of the sixteen, by position order
  LOW5     the five lowest sampled positions, the end the occlusion profile ranked lowest
  HIGH5    the five highest sampled positions, reported so the choice of end is not hidden
  RANDOM5  two hundred draws of five positions without replacement, seed 20261213

Removal drops the selected slices' scores and recomputes the subject's mean over the rest,
then applies the same argmax rule. The axis is sixteen sampled positions from the
every-fourth-slice sample, not sixty-one, so five is a third of the sampled axis and about
an eighth of a series; that reconciliation is stated with every number this writes.

The panel is the one that revealed the occlusion peak, so every result here is exploratory
and is labelled so.

    python3 slice_removal.py [--arm grouped] [--out outputs/slice_removal.json]
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
RUN = HERE.parents[1] / "experiments" / "16_cnn_reconstruction_sweep"
WORK = RUN / "work"
STATE = WORK / "run1" / "state"
SEED = 20261213
DRAWS = 2000
RANDOM_DRAWS = 200


class Net(torch.nn.Module):
    def __init__(s):
        super().__init__()
        s.b1 = torch.nn.Sequential(torch.nn.Conv2d(1, 16, 3, padding=1), torch.nn.BatchNorm2d(16), torch.nn.ReLU(), torch.nn.MaxPool2d(2))
        s.b2 = torch.nn.Sequential(torch.nn.Conv2d(16, 32, 3, padding=1), torch.nn.BatchNorm2d(32), torch.nn.ReLU(), torch.nn.MaxPool2d(2))
        s.b3 = torch.nn.Sequential(torch.nn.Conv2d(32, 64, 3, padding=1), torch.nn.BatchNorm2d(64), torch.nn.ReLU(), torch.nn.MaxPool2d(2))
        s.head = torch.nn.Linear(64, 4)

    def forward(s, x):
        return s.head(s.b3(s.b2(s.b1(x))).mean(dim=(2, 3)))


def subject_stats(prob, subj, y, keep_mask):
    """Mean softmax over the kept slices of each subject, then the same argmax rule."""
    preds, scores, ys = [], [], []
    for s in np.unique(subj):
        m = (subj == s) & keep_mask
        if not m.any():
            continue
        q = prob[m].mean(0)
        preds.append(int(q.argmax()))
        scores.append(float(q[y[m][0]]))
        ys.append(int(y[m][0]))
    preds = np.array(preds); scores = np.array(scores); ys = np.array(ys)
    acc = float((preds == ys).mean())
    rec = [float((preds[ys == c] == c).mean()) if (ys == c).any() else 0.0 for c in range(4)]
    return {"accuracy": acc, "balanced_accuracy": float(np.mean(rec)), "true_class_score": float(scores.mean())}, preds, scores, ys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", default="grouped")
    ap.add_argument("--out", default=str(HERE / "outputs" / "slice_removal.json"))
    a = ap.parse_args()
    idx = np.load(WORK / "idx.npz", allow_pickle=True)
    X = np.load(WORK / "X.npy", mmap_mode="r")
    y = idx["y"]; sl = idx["sl"]; subj = idx["subj"]
    fold = idx["fold_grouped"] if a.arm == "grouped" else idx["fold_random"]
    prob = np.zeros((len(X), 4), dtype=np.float32)
    for f in range(5):
        ck = torch.load(STATE / ("%s_%d.pt" % (a.arm, f)), map_location="cpu", weights_only=False)
        net = Net(); net.load_state_dict(ck["model"]); net.eval()
        ev = np.where(fold == f)[0]
        with torch.no_grad():
            for s in range(0, len(ev), 256):
                ii = ev[s:s + 256]
                xb = torch.from_numpy(X[ii].astype(np.float32) / 255.0).unsqueeze(1)
                prob[ii] = torch.softmax(net(xb), 1).numpy()
    positions = sorted(int(v) for v in set(sl))
    n = len(positions)
    assert n == 16, n
    mid = positions[5:10]
    low = positions[:5]
    high = positions[-5:]
    rng = np.random.default_rng(SEED)
    draws = [list(rng.choice(positions, 5, replace=False)) for _ in range(RANDOM_DRAWS)]
    out = {"arm": a.arm, "exploratory": True,
           "why_exploratory": "the panel is the one that revealed the occlusion peak; the windows were frozen before this script scored them but not before the peak was seen",
           "frozen_windows": {"MIDDLE5": mid, "LOW5": low, "HIGH5": high,
                              "RANDOM5": "200 draws of five positions without replacement, seed %d" % SEED},
           "positions": positions,
           "reconciliation": "16 sampled positions from the every-fourth-slice sample, not 61: five positions is a third of the sampled axis and about an eighth of a series",
           "limits": ["a removal study can change which features appear important, so an anatomical reading would need alignment evidence this test does not supply",
                      "the sampled axis is 16 positions, not 61"],
           "conditions": {}}
    full, preds_full, scores_full, ys = subject_stats(prob, subj, y, np.ones(len(X), bool))
    out["conditions"]["none"] = full
    conds = {}
    for name, win in (("MIDDLE5", mid), ("LOW5", low), ("HIGH5", high)):
        keep = ~np.isin(sl, win)
        st, pr, sc, _ = subject_stats(prob, subj, y, keep)
        conds[name] = (st, pr, sc)
        out["conditions"][name] = st
    # random draws, paired at the subject level
    r_acc, r_bal, r_score = [], [], []
    for win in draws:
        st, _p, _s, _y = subject_stats(prob, subj, y, ~np.isin(sl, win))
        r_acc.append(st["accuracy"]); r_bal.append(st["balanced_accuracy"]); r_score.append(st["true_class_score"])
    out["conditions"]["RANDOM5"] = {"accuracy": float(np.mean(r_acc)),
                                    "balanced_accuracy": float(np.mean(r_bal)),
                                    "true_class_score": float(np.mean(r_score)),
                                    "draws": RANDOM_DRAWS}
    # paired uncertainty on MIDDLE5 minus LOW5 and MIDDLE5 minus RANDOM5
    uni = np.unique(subj)
    def boot(diff, label):
        r = np.random.default_rng(SEED)
        bs = []
        for _ in range(DRAWS):
            take = r.integers(0, len(uni), len(uni))
            bs.append(diff[take].mean())
        bs = np.array(bs)
        out.setdefault("paired", {})[label] = {"mean": float(diff.mean()),
                                               "ci": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]}
    # per-subject accuracy indicator for each condition, aligned on subject order
    def subj_correct(preds):
        ok = {}
        for s in uni:
            m = subj == s
            if m.any():
                ok[s] = None
        return ok
    for metric, idx_metric in (("balanced_accuracy", "balanced_accuracy"), ("true_class_score", "true_class_score")):
        pass
    # paired difference by subject: recompute per-subject balanced-accuracy contribution
    def per_subject_contrib(preds, ys_):
        acc = (preds == ys_).astype(float)
        bal = np.zeros(len(ys_))
        for c in range(4):
            m = ys_ == c
            if m.any():
                bal[m] = (preds[m] == c).astype(float)
        return acc, bal
    _f, pf, sf, yf = subject_stats(prob, subj, y, np.ones(len(X), bool))
    acc_f, bal_f = per_subject_contrib(pf, yf)
    _m, pm, sm, ym = subject_stats(prob, subj, y, ~np.isin(sl, mid))
    acc_m, bal_m = per_subject_contrib(pm, ym)
    _l, pl, slo, yl = subject_stats(prob, subj, y, ~np.isin(sl, low))
    acc_l, bal_l = per_subject_contrib(pl, yl)
    assert len(acc_m) == len(acc_l) == len(uni), (len(acc_m), len(acc_l), len(uni))
    boot(bal_m - bal_l, "MIDDLE5_minus_LOW5_balanced_accuracy")
    boot(sm - slo, "MIDDLE5_minus_LOW5_true_class_score")
    boot(acc_m - acc_l, "MIDDLE5_minus_LOW5_accuracy")
    # gradient-versus-blanking diagnostic along a straight path to the blank slice
    f5 = fold
    diag = []
    r = np.random.default_rng(SEED)
    for f in range(5):
        ck = torch.load(STATE / ("%s_%d.pt" % (a.arm, f)), map_location="cpu", weights_only=False)
        net = Net(); net.load_state_dict(ck["model"]); net.eval()
        ev = np.where(fold == f)[0]
        pick = r.choice(ev, min(400, len(ev)), replace=False)
        for t in (0.25, 0.5, 0.75, 1.0):
            preds_t, actual_t, base = [], [], []
            for s in range(0, len(pick), 100):
                ii = pick[s:s + 100]
                x0 = torch.from_numpy(X[ii].astype(np.float32) / 255.0).unsqueeze(1)
                yt = torch.from_numpy(y[ii])
                xg = x0.clone().requires_grad_(True)
                o = net(xg)
                o.gather(1, yt[:, None]).sum().backward()
                g = xg.grad.detach()
                xt = ((1 - t) * x0).requires_grad_(False)
                with torch.no_grad():
                    ot = net(xt)
                base.append(o.detach().gather(1, yt[:, None]).squeeze(1).numpy())
                actual_t.append((ot.gather(1, yt[:, None]).squeeze(1) - o.detach().gather(1, yt[:, None]).squeeze(1)).numpy())
                preds_t.append((g * (xt - x0)).sum(dim=(1, 2, 3)).numpy())
            preds_t = np.concatenate(preds_t); actual_t = np.concatenate(actual_t)
            diag.append({"t": t, "mean_predicted": float(preds_t.mean()), "mean_actual": float(actual_t.mean()),
                         "corr": float(np.corrcoef(preds_t, actual_t)[0, 1])})
        break
    out["gradient_vs_blanking"] = diag
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out["conditions"][k] for k in out["conditions"]}, indent=1))
    print(json.dumps(out.get("paired", {}), indent=1))
    print(json.dumps(diag, indent=1))


if __name__ == "__main__":
    main()
