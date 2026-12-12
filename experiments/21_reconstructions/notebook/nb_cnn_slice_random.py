#!/usr/bin/env python3
"""RECONSTRUCTION (notebook): the CNN arm's slice-random and grouped cells.

Written 2026-12-13 for a result whose original code was never delivered, and whose
configuration was never recorded either. This is a reconstruction of an unsourced
configuration, not the code that ran, and the numbers it prints are its own.

The result it reconstructs, from RESULTS_TO_CODE.md:

    The CNN arm: slice-random cells
    0.772 accuracy and 0.567 balanced

and the row's note: "the arm's configuration is unsourced: no code, run record or log
exists, and its per-slice predictions were never delivered".

What the document does state about the arm, from the claim table's C01 note, and what
this script therefore implements: 64x64 input, three convolutional blocks, every
fourth slice (22,672 images), no pretraining. The optimizer, learning rate, batch
size, epoch count and augmentation are all unrecorded; the choices here are marked as
this script's own in the code and in the output.

It prints both cells the document reports for the arm, because the pair is the point:
slice-random accuracy 0.772 and balanced accuracy 0.567 against grouped 0.775 and
0.285, a McNemar of 49 against 50. A run that reproduces the pair's shape (accuracy
flat, balanced accuracy collapsing) is the claim; the levels are the instrument's.

CPU only. Kaggle's session dies if it loses its browser lease, so the script checkpoints
after every epoch, resumes from the checkpoint, and stops itself at --max-minutes.

    export OASIS_AUDIT_DATA_ROOT=/path/to/oasis-audit-data
    python3 experiments/21_reconstructions/nb_cnn_slice_random.py --epochs 3 --max-minutes 25
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset
from PIL import Image

import notebook_common as C

DOC = {"slice_random": (0.772, 0.567), "grouped": (0.775, 0.285)}
CLASS_INDEX = {c: i for i, c in enumerate(C.CLASSES)}


class SliceSet(Dataset):
    def __init__(self, frame, size=64):
        self.paths = frame["path"].tolist()
        self.labels = [CLASS_INDEX[c] for c in frame["label"]]
        self.size = size

    def __len__(self):
        return len(self.paths)

    def __getitem__(self, i):
        with Image.open(self.paths[i]) as img:
            g = np.asarray(img.convert("L").resize((self.size, self.size), Image.BILINEAR),
                           dtype=np.float32) / 255.0
        return torch.from_numpy(g)[None, :, :], self.labels[i]


class ThreeBlocks(nn.Module):
    """64x64 in, three conv blocks, one linear head. This script's own configuration."""

    def __init__(self, n_classes=4):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(32, 64, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        )
        self.head = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(64, n_classes))

    def forward(self, x):
        return self.head(self.features(x))


def evaluate(model, loader):
    model.eval()
    probs, labels = [], []
    with torch.no_grad():
        for x, y in loader:
            probs.append(torch.softmax(model(x), dim=1).numpy())
            labels.append(y.numpy())
    return np.concatenate(probs), np.concatenate(labels)


def subject_scores(frame, probs):
    part = frame[["subject", "label"]].reset_index(drop=True).copy()
    for i, c in enumerate(C.CLASSES):
        part[f"p_{c}"] = probs[:, i]
    mean = part.groupby(["subject", "label"]).mean().reset_index()
    idx = mean[[f"p_{c}" for c in C.CLASSES]].to_numpy().argmax(axis=1)
    mean["pred"] = [C.CLASSES[i] for i in idx]
    return mean


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--images", default=None)
    ap.add_argument("--size", type=int, default=64)
    ap.add_argument("--every", type=int, default=4)
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--batch", type=int, default=64)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--workers", type=int, default=2, help="DataLoader workers (default 2)")
    ap.add_argument("--max-slices", type=int, default=None, help="smoke test on a subset")
    ap.add_argument("--max-minutes", type=float, default=25.0)
    ap.add_argument("--checkpoint", default="cnn_checkpoint.pt")
    ap.add_argument("--out", default="cnn_slice_random.json")
    args = ap.parse_args()

    torch.manual_seed(args.seed)
    np.random.seed(args.seed)
    started = time.time()

    frame = C.index_images(C.resolve_images_dir(args.images), every=args.every)
    if args.max_slices:
        frame = frame.sample(n=min(args.max_slices, len(frame)), random_state=args.seed).reset_index(drop=True)
        print(f"smoke test on {len(frame)} slices")

    split = {}
    for name in ("slice_random", "grouped"):
        if name == "slice_random":
            train, val, test = C.split_by_slice(frame, seed=args.seed)
        else:
            ids_train, ids_val, ids_test = C.split_by_subject(frame["subject"].unique(), seed=args.seed)
            train = set(np.nonzero(frame["subject"].isin(ids_train).to_numpy())[0])
            val = set(np.nonzero(frame["subject"].isin(ids_val).to_numpy())[0])
            test = set(np.nonzero(frame["subject"].isin(ids_test).to_numpy())[0])
        split[name] = (train, val, test)
        C.summarise(frame, split[name], name)

    results = {}
    per_split_budget = max(1.0, args.max_minutes / 2.0)
    for name, (train, val, test) in split.items():
        print(f"\n=== {name} (budget {per_split_budget:.0f} minutes; the checkpoint resumes a later session)")
        split_started = time.time()
        ckpt = f"{args.checkpoint}.{name}.pt"
        train_loader = DataLoader(SliceSet(frame.iloc[sorted(train)]), batch_size=args.batch,
                                  shuffle=True, num_workers=args.workers)
        val_loader = DataLoader(SliceSet(frame.iloc[sorted(val)]), batch_size=args.batch, num_workers=args.workers)
        test_loader = DataLoader(SliceSet(frame.iloc[sorted(test)]), batch_size=args.batch, num_workers=args.workers)
        model = ThreeBlocks()
        opt = torch.optim.Adam(model.parameters(), lr=args.lr)
        loss_fn = nn.CrossEntropyLoss()
        start_epoch = 0
        if os.path.isfile(ckpt):
            state = torch.load(ckpt, map_location="cpu")
            model.load_state_dict(state["model"])
            opt.load_state_dict(state["opt"])
            start_epoch = state["epoch"] + 1
            print(f"resumed from {ckpt} at epoch {start_epoch}")

        for epoch in range(start_epoch, args.epochs):
            if (time.time() - split_started) / 60 > per_split_budget:
                print(f"budget for {name} reached before epoch {epoch + 1}; stopping and reporting what is trained")
                break
            model.train()
            running = 0.0
            for x, y in train_loader:
                opt.zero_grad()
                loss = loss_fn(model(x), y)
                loss.backward()
                opt.step()
                running += float(loss) * len(y)
            probs, labels = evaluate(model, val_loader)
            pred = probs.argmax(axis=1)
            val_acc = float((pred == labels).mean())
            print(f"  epoch {epoch + 1}: train loss {running / max(1, len(train)):.4f}, "
                  f"slice-level val accuracy {val_acc:.4f}")
            torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "epoch": epoch}, ckpt)

        probs, labels = evaluate(model, test_loader)
        part = frame.iloc[sorted(test)].reset_index(drop=True)
        subjects = subject_scores(part, probs)
        acc = C.accuracy(subjects["label"], subjects["pred"])
        bal = C.balanced_accuracy(subjects["label"], subjects["pred"])
        slice_acc = float((probs.argmax(axis=1) == labels).mean())
        results[name] = {"subject_accuracy": acc, "subject_balanced_accuracy": bal,
                         "slice_accuracy": slice_acc, "subjects": int(len(subjects)),
                         "slices": int(len(part))}
        print(f"  held out: subject-level accuracy {acc:.4f}, balanced {bal:.4f} "
              f"over {len(subjects)} subjects; slice-level accuracy {slice_acc:.4f}")

    print()
    print("document against reconstruction")
    for name in ("slice_random", "grouped"):
        if name not in results:
            continue
        d = DOC[name]
        r = results[name]
        print(f"  {name:13s} document {d[0]:.3f} accuracy / {d[1]:.3f} balanced; "
              f"reconstruction {r['subject_accuracy']:.3f} / {r['subject_balanced_accuracy']:.3f}")
    if "slice_random" in results and "grouped" in results:
        d_acc = results["slice_random"]["subject_accuracy"] - results["grouped"]["subject_accuracy"]
        d_bal = results["slice_random"]["subject_balanced_accuracy"] - results["grouped"]["subject_balanced_accuracy"]
        print(f"  the pair: accuracy {d_acc:+.4f} (document -0.003), balanced {d_bal:+.4f} (document +0.282)")
    print()
    print("Read the pair, not the levels. The claim is that accuracy goes blind while balanced")
    print("accuracy does not, and a different configuration and epoch budget moves the levels")
    print("without deciding that. This is a reconstruction of an unsourced configuration and")
    print("its numbers belong to this script, not to the arm that produced the document's.")
    C.write_json(args.out, {"document": DOC, "reconstruction": results,
                            "configuration": {"size": args.size, "every": args.every,
                                              "epochs": args.epochs, "batch": args.batch,
                                              "lr": args.lr, "seed": args.seed}})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
