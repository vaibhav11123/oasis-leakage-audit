#!/usr/bin/env python3
"""Declared capacity probe: same recipe, different convolutional widths.

The architecture is recorded in the delivered material only as "three convolutional
blocks" (experiments/02_accuracy_cancellation/README.md); the 16/32/64 widths come
from the frozen 09 spec, which calls the recipe "the audit's rebuild spec" rather
than the arm's own code. So capacity is unrecorded, and SWEEP.md declares it as a
factor before any of these fits ran.

  --capacity 16-32-64        the default used by every run above (not re-fitted here)
  --capacity 32-64-128       three blocks, double widths
  --capacity 16-32-64-128    four blocks

Everything else identical: population full, seed 1234, 3 epochs, batch 64, Adam 1e-3,
unweighted cross-entropy, the same folds, the same evaluation slices.

Output: work/capacity/state/{cap}_{arm}_{fold}.pt / probs_{cap}_{arm}_{fold}.npz
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

torch.set_num_threads(1)

RUN = Path(__file__).resolve().parents[1]
WORK = RUN / "work"
STATE = WORK / "capacity/state"
STATE.mkdir(parents=True, exist_ok=True)
WIDTHS = {"32-64-128": (32, 64, 128), "16-32-64-128": (16, 32, 64, 128)}


class Net(nn.Module):
    def __init__(s, widths):
        super().__init__()
        blocks, cin = [], 1
        for w in widths:
            blocks += [nn.Conv2d(cin, w, 3, padding=1), nn.BatchNorm2d(w), nn.ReLU(), nn.MaxPool2d(2)]
            cin = w
        s.body = nn.Sequential(*blocks)
        s.head = nn.Linear(cin, 4)

    def forward(s, x):
        h = s.body(x)
        return s.head(h.mean(dim=(2, 3)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fold", type=int, required=True)
    ap.add_argument("--arm", required=True, choices=["grouped", "random"])
    ap.add_argument("--capacity", required=True, choices=sorted(WIDTHS))
    ap.add_argument("--seed", type=int, default=1234)
    ap.add_argument("--budget", type=float, default=110.0)
    a = ap.parse_args()
    F, ARM, CAP = a.fold, a.arm, a.capacity
    widths = WIDTHS[CAP]

    X = np.load(WORK / "X.npy", mmap_mode="r")
    d = np.load(WORK / "idx.npz", allow_pickle=True)
    fold = d["fold_grouped"] if ARM == "grouped" else d["fold_random"]
    train_idx = np.where(fold != F)[0]
    eval_idx = np.where(fold == F)[0]

    torch.manual_seed(a.seed)
    net = Net(widths)
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    lossf = nn.CrossEntropyLoss()
    perm = np.random.RandomState(1000 + F).permutation(len(train_idx))
    n = len(train_idx)
    B, EPOCHS = 64, 3
    st = STATE / ("%s_%s_%d.pt" % (CAP, ARM, F))
    pos = 0
    if st.exists():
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
        xb = torch.from_numpy(X[rows].astype(np.float32) / 255.0).unsqueeze(1)
        yb = torch.from_numpy(d["y"][rows])
        opt.zero_grad()
        loss = lossf(net(xb), yb)
        loss.backward()
        opt.step()
        pos += len(bidx)
        nb += 1
        if pos % (B * 20) < B:
            torch.save({"model": net.state_dict(), "opt": opt.state_dict(), "pos": pos}, st)
    torch.save({"model": net.state_dict(), "opt": opt.state_dict(), "pos": pos}, st)
    done = pos >= n * EPOCHS
    el = time.time() - t0
    print("cap %s %s fold %d pos=%d/%d (%.0f%%) %.0fs %.0f ms/batch done=%s"
          % (CAP, ARM, F, pos, n * EPOCHS, 100.0 * pos / (n * EPOCHS), el,
             1000 * el / max(nb, 1), done), flush=True)
    if done:
        net.eval()
        probs = []
        with torch.no_grad():
            for s in range(0, len(eval_idx), 512):
                ii = eval_idx[s:s + 512]
                xb = torch.from_numpy(X[ii].astype(np.float32) / 255.0).unsqueeze(1)
                probs.append(torch.softmax(net(xb), dim=1).numpy())
        probs = np.concatenate(probs).astype(np.float32)
        np.savez_compressed(STATE / ("probs_%s_%s_%d.npz" % (CAP, ARM, F)), idx=eval_idx, probs=probs)
        meta = {"capacity": CAP, "widths": list(widths), "arm": ARM, "fold": F, "seed": a.seed,
                "epochs": EPOCHS, "train": int(n), "eval": int(len(eval_idx)),
                "pop": "full", "pos": int(pos)}
        (STATE / ("meta_%s_%s_%d.json" % (CAP, ARM, F))).write_text(json.dumps(meta, indent=1) + "\n")
        with open(WORK / "resume.jsonl", "a") as fh:
            fh.write(json.dumps({"stage": "capacity", **meta, "at": time.strftime("%H:%M:%S")}) + "\n")
        print("DONE cap %s %s fold %d: %d eval slices scored" % (CAP, ARM, F, len(eval_idx)), flush=True)


if __name__ == "__main__":
    main()
