#!/usr/bin/env python3
"""Run one's declared sweep: one fit of the CNN for one (population, seed, arm, fold).

Same recipe as code/run1_fit.py, unchanged, with the two sweep knobs of SWEEP.md:
the population the naive folds were drawn on, and the torch seed. The patient-grouped
fold assignment does not depend on the population (it is subject-level), so a grouped
fit is reused across both populations.

  --pop  full    naive folds from manifest/splits/folds_slice_random.csv
                 (make_splits.py on the 86,437-row manifest, seed 20261212)
  --pop  sample  naive folds from manifest/splits_sample/ (make_splits.py on the
                 22,672-row sample, seed 20261212)

Output: work/sweep/state/{pop}_{seed}_{arm}_{fold}.pt
        work/sweep/state/probs_{pop}_{seed}_{arm}_{fold}.npz  (idx + float32 probs)
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

torch.set_num_threads(1)

RUN = Path(__file__).resolve().parents[1]
REPO = Path(__file__).resolve().parent  # make_splits.py is shipped beside this script
WORK = RUN / "work"
STATE = WORK / "sweep/state"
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


def folds_for(pop):
    """fold column for the naive arm under `pop`, and the grouped column (shared)."""
    man = RUN / "manifest"
    sample = np.load(WORK / "idx.npz", allow_pickle=True)
    grouped = sample["fold_grouped"]
    if pop == "full":
        return grouped, sample["fold_random"]
    out = man / "splits_sample"
    if not (out / "folds_slice_random.csv").exists():
        subprocess.run([sys.executable, str(REPO / "make_splits.py"),
                        "--manifest", str(man / "sample.csv"), "--out", str(out),
                        "--folds", "5", "--seed", "20261212"], check=True)
    import pandas as pd
    f = pd.read_csv(out / "folds_slice_random.csv")
    assert (f["path"].to_numpy() == sample["path"]).all(), "sample fold file is not row-aligned"
    g = pd.read_csv(out / "folds_patient_grouped.csv")
    assert (g["fold"].to_numpy() == grouped).all(), "grouped folds differ between populations"
    return grouped, f["fold"].to_numpy().astype(np.int64)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fold", type=int, required=True)
    ap.add_argument("--arm", required=True, choices=["grouped", "random"])
    ap.add_argument("--pop", required=True, choices=["full", "sample"])
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--budget", type=float, default=100.0)
    ap.add_argument("--epochs", type=int, default=3)
    a = ap.parse_args()
    F, ARM, POP, SEED = a.fold, a.arm, a.pop, a.seed

    X = np.load(WORK / "X.npy", mmap_mode="r")
    d = np.load(WORK / "idx.npz", allow_pickle=True)
    grouped, naive = folds_for(POP)
    fold = grouped if ARM == "grouped" else naive
    train_idx = np.where(fold != F)[0]
    eval_idx = np.where(fold == F)[0]

    torch.manual_seed(SEED)
    net = Net()
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    lossf = nn.CrossEntropyLoss()
    perm = np.random.RandomState(1000 + F).permutation(len(train_idx))
    n = len(train_idx)
    B, EPOCHS = 64, a.epochs
    st = STATE / ("%s_%d_%s_%d_e%d.pt" % (POP, SEED, ARM, F, EPOCHS))
    pos = 0
    if st.exists():
        ck = torch.load(st, weights_only=False)
        net.load_state_dict(ck["model"])
        opt.load_state_dict(ck["opt"])
        pos = ck["pos"]
    import time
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
        if pos % (B * 40) < B:
            torch.save({"model": net.state_dict(), "opt": opt.state_dict(), "pos": pos}, st)
    torch.save({"model": net.state_dict(), "opt": opt.state_dict(), "pos": pos}, st)
    done = pos >= n * EPOCHS
    el = time.time() - t0
    print("%s %s s%d e%d fold %d pos=%d/%d (%.0f%%) %.0fs %.1f ms/batch done=%s"
          % (POP, ARM, SEED, EPOCHS, F, pos, n * EPOCHS, 100.0 * pos / (n * EPOCHS), el,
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
        np.savez_compressed(STATE / ("probs_%s_%d_%s_%d_e%d.npz" % (POP, SEED, ARM, F, EPOCHS)),
                            idx=eval_idx, probs=probs)
        json.dump({"pop": POP, "seed": SEED, "arm": ARM, "fold": F, "epochs": EPOCHS,
                   "train": int(n), "eval": int(len(eval_idx)), "pos": int(pos),
                   "recipe": "run1_fit.py, unchanged", "secs_this_call": round(el, 1)},
                  open(STATE / ("meta_%s_%d_%s_%d_e%d.json" % (POP, SEED, ARM, F, EPOCHS)), "w"), indent=1)
        print("DONE %s %s s%d e%d fold %d: %d eval slices scored" % (POP, ARM, SEED, EPOCHS, F, len(eval_idx)),
              flush=True)


if __name__ == "__main__":
    main()
