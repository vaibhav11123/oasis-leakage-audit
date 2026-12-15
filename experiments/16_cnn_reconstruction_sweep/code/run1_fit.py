#!/usr/bin/env python3
"""Run one: one fit of the from-scratch CNN for one (arm, fold).

The recipe is the one the repository documents for the CNN arm
(experiments/02_accuracy_cancellation/README.md and docs/withheld.md): 64x64
grayscale, three conv blocks 16/32/64 with batch norm and max pool, global average
pool, linear to 4 classes, Adam 1e-3, batch 64, 3 epochs, unweighted cross-entropy,
no pretraining. It is the same frozen recipe experiments/09_exposure_control used,
which records it as "the audit's rebuild spec".

Nothing is tuned. Seeds: torch 1234, batch order 1000+fold, identical in both arms.
Train = every sampled slice whose fold != F, eval = every sampled slice whose fold
== F, under that arm's own fold column.

Resumable: a checkpoint holds model, optimiser and position, so the fit can be run
in chunks under a wall-clock budget (the machine has one CPU and no GPU).

Output: work/run1/state/{arm}_{fold}.pt
        work/run1/state/probs_{arm}_{fold}.npz  (row index + 4 class probabilities
                                                 for every eval slice)
"""
import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

torch.set_num_threads(1)

RUN = Path(__file__).resolve().parents[1]
WORK = RUN / "work"
STATE = WORK / "run1/state"
STATE.mkdir(parents=True, exist_ok=True)


class Net(nn.Module):
    def __init__(s):
        super().__init__()
        s.b1 = nn.Sequential(nn.Conv2d(1, 16, 3, padding=1), nn.BatchNorm2d(16), nn.ReLU(), nn.MaxPool2d(2))
        s.b2 = nn.Sequential(nn.Conv2d(16, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2))
        s.b3 = nn.Sequential(nn.Conv2d(32, 64, 3, padding=1), nn.BatchNorm2d(64), nn.ReLU(), nn.MaxPool2d(2))
        s.head = nn.Linear(64, 4)

    def forward(s, x):
        h = s.b3(s.b2(s.b1(x)))
        return s.head(h.mean(dim=(2, 3)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fold", type=int, required=True)
    ap.add_argument("--arm", required=True, choices=["grouped", "random"])
    ap.add_argument("--budget", type=float, default=100.0)
    ap.add_argument("--device", default="cpu",
                    help="cpu by default: the retained numbers are CPU numbers, and a GPU fit is a different computation")
    ap.add_argument("--resume", action="store_true",
                    help="continue from an existing checkpoint; without this a fit refuses to start from one")
    a = ap.parse_args()
    F, ARM = a.fold, a.arm

    X = np.load(WORK / "X.npy", mmap_mode="r")
    d = np.load(WORK / "idx.npz", allow_pickle=True)
    fold = d["fold_%s" % ("grouped" if ARM == "grouped" else "random")]
    train_idx = np.where(fold != F)[0]
    eval_idx = np.where(fold == F)[0]

    dev = torch.device(a.device)
    if dev.type == "cuda" and not torch.cuda.is_available():
        sys.exit("%s fold %d: --device cuda was asked for but cuda is not available" % (ARM, F))
    torch.manual_seed(1234)
    net = Net().to(dev)
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    lossf = nn.CrossEntropyLoss()
    perm = np.random.RandomState(1000 + F).permutation(len(train_idx))
    n = len(train_idx)
    B, EPOCHS = 64, 3
    st = STATE / ("%s_%d.pt" % (ARM, F))
    pos = 0
    started_from = "seed"
    if st.exists() and not a.resume:
        sys.exit("%s fold %d: a checkpoint already exists at %s, so this fit would start from an earlier "
                 "state rather than from the seed. Pass --resume to continue it deliberately." % (ARM, F, st))
    if st.exists():
        started_from = hashlib.sha256(st.read_bytes()).hexdigest()
        ck = torch.load(st, weights_only=False)
        net.load_state_dict(ck["model"])
        opt.load_state_dict(ck["opt"])
        pos = ck["pos"]
    t0 = time.time()
    net.train()
    nb = 0
    while time.time() - t0 < a.budget and pos < n * EPOCHS:
        i = pos % n
        bidx = perm[i:i + B] if i + B <= n else np.concatenate([perm[i:], perm[:(i + B) - n]])
        rows = train_idx[bidx]
        xb = torch.from_numpy(X[rows].astype(np.float32) / 255.0).unsqueeze(1).to(dev)
        yb = torch.from_numpy(d["y"][rows]).to(dev)
        opt.zero_grad()
        loss = lossf(net(xb), yb)
        loss.backward()
        opt.step()
        pos += len(bidx)
        nb += 1
        if pos % (B * 40) < B:
            torch.save({"model": net.state_dict(), "opt": opt.state_dict(), "pos": pos}, st)
    torch.save({"model": net.state_dict(), "opt": opt.state_dict(), "pos": pos}, st)
    done = pos >= n * EPOCHS
    el = time.time() - t0
    print("%s fold %d device=%s pos=%d/%d (%.0f%%) %.0fs %d batches %.1f ms/batch done=%s"
          % (ARM, F, dev, pos, n * EPOCHS, 100.0 * pos / (n * EPOCHS), el, nb,
             1000 * el / max(nb, 1), done), flush=True)

    if done:
        net.eval()
        probs = []
        with torch.no_grad():
            for s in range(0, len(eval_idx), 512):
                ii = eval_idx[s:s + 512]
                xb = torch.from_numpy(X[ii].astype(np.float32) / 255.0).unsqueeze(1).to(dev)
                probs.append(torch.softmax(net(xb), dim=1).cpu().numpy())
        probs = np.concatenate(probs).astype(np.float32)
        np.savez_compressed(STATE / ("probs_%s_%d.npz" % (ARM, F)),
                            idx=eval_idx, probs=probs)
        json.dump({"arm": ARM, "fold": F, "train": int(n), "eval": int(len(eval_idx)),
                   "epochs": EPOCHS, "batch": B, "lr": 1e-3, "torch_seed": 1234,
                   "perm_seed": 1000 + F, "pos": int(pos), "started_from": started_from, "device": str(dev),
                   "secs_total_this_call": round(el, 1)},
                  open(STATE / ("meta_%s_%d.json" % (ARM, F)), "w"), indent=1)
        print("DONE %s fold %d: %d eval slices scored" % (ARM, F, len(eval_idx)), flush=True)


if __name__ == "__main__":
    main()
