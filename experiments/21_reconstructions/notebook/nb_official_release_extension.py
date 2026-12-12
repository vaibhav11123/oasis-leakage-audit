#!/usr/bin/env python3
"""RECONSTRUCTION (notebook): the official-release extension, withdrawn image arm.

Written 2026-12-13 for a result whose original code was never delivered. It is a
re-implementation, not the code that ran, and the row itself says the arm was
withdrawn rather than current.

The result it reconstructs, from RESULTS_TO_CODE.md:

    Extension: what is clean on the official release
    pretrained image model 0.983 against 0.683, arm withdrawn

Two substitutions have to be said out loud before any number here is read, because
the row is about the official OASIS-1 release and neither the release nor its
pretrained instrument is reachable from this session:

* the cohort. The official release is the twelve discs, 205 subjects at CDR 0 or 0.5,
  under a data use agreement that does not let us ship them. The images mounted in
  this notebook are the Kaggle JPEG export: a different cohort on a different
  pipeline. This script therefore measures the design on the export and says so in
  every line that carries a number.
* the instrument. "Pretrained" needs weights, and the session has no internet. The
  script looks for a cached torchvision checkpoint and, when it finds none, trains
  the same three-block architecture from scratch and labels the result as
  not-pretrained rather than quietly presenting it as the arm.

So what this produces is the arm's design on the data we can reach, which is a
re-implementation of a withdrawn arm on a different cohort. It prints its own cells
beside the quoted pair and does not claim the pair.

    export OASIS_AUDIT_DATA_ROOT=/path/to/oasis-audit-data
    python3 experiments/21_reconstructions/nb_official_release_extension.py --epochs 3
"""
from __future__ import annotations

import argparse
import os
import time

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader
from PIL import Image

import notebook_common as C
from nb_cnn_slice_random import ThreeBlocks, SliceSet, evaluate, subject_scores

DOC = {"volume_random": 0.983, "patient_grouped": 0.683}


def try_pretrained():
    """A cached torchvision checkpoint, if this session has one. No download is attempted."""
    try:
        import torchvision.models as models
        cache = os.path.expanduser("~/.cache/torch/hub/checkpoints")
        if os.path.isdir(cache) and any(n.endswith(".pth") for n in os.listdir(cache)):
            net = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
            net.conv1 = nn.Conv2d(1, 64, 7, 2, 3, bias=False)
            net.fc = nn.Linear(net.fc.in_features, len(C.CLASSES))
            return net, True, "resnet18, ImageNet weights from the session's own cache"
    except Exception as exc:  # noqa: BLE001 - the reason is printed, not swallowed
        return None, False, f"torchvision unavailable: {exc}"
    return None, False, "no cached checkpoint and no internet in the session"


def train_and_score(model, frame, train, val, test, args, tag):
    train_loader = DataLoader(SliceSet(frame.iloc[sorted(train)]), batch_size=args.batch,
                              shuffle=True, num_workers=args.workers)
    val_loader = DataLoader(SliceSet(frame.iloc[sorted(val)]), batch_size=args.batch, num_workers=args.workers)
    test_loader = DataLoader(SliceSet(frame.iloc[sorted(test)]), batch_size=args.batch, num_workers=args.workers)
    opt = torch.optim.Adam(model.parameters(), lr=args.lr)
    loss_fn = nn.CrossEntropyLoss()
    started = time.time()
    for epoch in range(args.epochs):
        if (time.time() - started) / 60 > args.max_minutes:
            print(f"  {tag}: time budget reached before epoch {epoch + 1}")
            break
        model.train()
        for x, y in train_loader:
            opt.zero_grad()
            loss = loss_fn(model(x), y)
            loss.backward()
            opt.step()
        probs, labels = evaluate(model, val_loader)
        print(f"  {tag}: epoch {epoch + 1}, slice-level val accuracy "
              f"{float((probs.argmax(axis=1) == labels).mean()):.4f}")
    probs, labels = evaluate(model, test_loader)
    part = frame.iloc[sorted(test)].reset_index(drop=True)
    subjects = subject_scores(part, probs)
    return C.accuracy(subjects["label"], subjects["pred"]), len(subjects)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--images", default=None)
    ap.add_argument("--size", type=int, default=64)
    ap.add_argument("--every", type=int, default=4)
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--batch", type=int, default=64)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--max-slices", type=int, default=None)
    ap.add_argument("--max-minutes", type=float, default=20.0)
    ap.add_argument("--out", default="official_release_extension.json")
    args = ap.parse_args()

    torch.manual_seed(args.seed)
    frame = C.index_images(C.resolve_images_dir(args.images), every=args.every)
    if args.max_slices:
        frame = frame.sample(n=min(args.max_slices, len(frame)), random_state=args.seed).reset_index(drop=True)

    pretrained_model, pretrained, note = try_pretrained()
    print(f"pretrained instrument: {note}")

    results = {}
    for name in ("volume_random", "patient_grouped"):
        if name == "volume_random":
            train, val, test = C.split_by_slice(frame, seed=args.seed)
        else:
            ids_train, ids_val, ids_test = C.split_by_subject(frame["subject"].unique(), seed=args.seed)
            train = set(np.nonzero(frame["subject"].isin(ids_train).to_numpy())[0])
            val = set(np.nonzero(frame["subject"].isin(ids_val).to_numpy())[0])
            test = set(np.nonzero(frame["subject"].isin(ids_test).to_numpy())[0])
        C.summarise(frame, (train, val, test), name)
        model = pretrained_model if pretrained else ThreeBlocks()
        acc, n = train_and_score(model, frame, train, val, test, args, name)
        results[name] = {"accuracy": acc, "subjects": n}
        print(f"  {name}: subject-level accuracy {acc:.4f} over {n} subjects")

    print()
    print("document against reconstruction")
    print(f"  document:        volume-random {DOC['volume_random']:.3f} against patient-grouped "
          f"{DOC['patient_grouped']:.3f}, on the official release, arm withdrawn")
    print(f"  reconstruction:  volume-random {results['volume_random']['accuracy']:.3f} against "
          f"patient-grouped {results['patient_grouped']['accuracy']:.3f}, on the Kaggle export, "
          f"{'pretrained' if pretrained else 'from scratch'}")
    print("  verdict:         a different cohort and, without cached weights, a different")
    print("                   instrument. This is the arm's design, not the arm's number, and the")
    print("                   row stays withdrawn either way.")
    C.write_json(args.out, {"document": DOC, "reconstruction": results,
                            "pretrained": bool(pretrained), "instrument_note": note})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
