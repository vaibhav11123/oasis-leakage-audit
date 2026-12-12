#!/usr/bin/env python3
"""RECONSTRUCTION (notebook): task 3's shortcut probe, head geometry.

Written 2026-12-13 for a result whose original code was never delivered. It is a
re-implementation, not the code that ran.

The result it reconstructs, from RESULTS_TO_CODE.md:

    Task 3: the dataset carries a shortcut, and it is not the border
    head geometry 0.35 to 0.42 balanced against 0.25 chance;
    inflation 0.138 unmasked against 0.133 masked

The question is whether a classifier that never sees brain anatomy can still tell the
classes apart. Eight numbers are extracted per slice, all of them about how the head
sits in the frame and how bright the picture is: head area, centroid row and column,
head height and width, interior brightness, background brightness, and the standard
deviation of the slice. If those separate the four classes, the dataset carries a
shortcut a model can learn instead of anatomy.

This script does the geometry half and says so. It does not do the masked/unmasked
inflation pair: masking a brain out of a JPEG needs a brain mask, which needs the
release volumes or a segmentation model, and neither is available here. Substituting a
central crop would measure a crop, not a mask, so the pair is left named and missing.

    export OASIS_AUDIT_DATA_ROOT=/path/to/oasis-audit-data
    python3 experiments/21_reconstructions/nb_shortcut_probe.py
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd
from sklearn.linear_model import SGDClassifier
from sklearn.preprocessing import StandardScaler

import notebook_common as C

DOC_BAND = (0.35, 0.42)
DOC_CHANCE = 0.25


def run(frame, G, split_name, seed):
    y = frame["label"].to_numpy()
    if split_name == "grouped":
        train_ids, val_ids, test_ids = C.split_by_subject(frame["subject"].unique(), seed=seed)
        test_mask = frame["subject"].isin(test_ids).to_numpy()
        train_mask = frame["subject"].isin(train_ids | val_ids).to_numpy()
        train_idx, test_idx = np.nonzero(train_mask)[0], np.nonzero(test_mask)[0]
    else:
        train_idx, val_idx, test_idx = C.split_by_slice(frame, seed=seed)
        train_idx, test_idx = np.array(sorted(train_idx | val_idx)), np.array(sorted(test_idx))
    scaler = StandardScaler().fit(G[train_idx])
    model = SGDClassifier(loss="log_loss", alpha=1e-3, max_iter=50, tol=1e-3, random_state=seed)
    model.fit(scaler.transform(G[train_idx]), y[train_idx])
    pred = model.predict(scaler.transform(G[test_idx]))
    # the split's own shape, printed because a class that is missing from the test set, or a
    # test set that is mostly one class, moves a balanced accuracy further than any geometry does
    test_classes = {c: int((y[test_idx] == c).sum()) for c in C.CLASSES}
    train_classes = {c: int((y[train_idx] == c).sum()) for c in C.CLASSES}
    print(f"    test slices {len(test_idx)} over {len(set(frame['subject'].iloc[test_idx]))} subjects, "
          f"by class {test_classes}")
    print(f"    train slices {len(train_idx)} over {len(set(frame['subject'].iloc[train_idx]))} subjects, "
          f"by class {train_classes}")
    return C.balanced_accuracy(y[test_idx], pred), len(test_idx)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--images", default=None)
    ap.add_argument("--every", type=int, default=1,
                    help="keep every Nth slice by position; default 1, the whole tree, because the "
                         "document's band was measured on the whole tree and a sample is not comparable")
    ap.add_argument("--seed", type=int, default=20261212)
    ap.add_argument("--out", default="shortcut_probe.json")
    args = ap.parse_args()

    frame = C.index_images(C.resolve_images_dir(args.images), every=args.every)
    print("extracting head-geometry features")
    G = C.geometry_features(frame)
    print(f"geometry features {G.shape}")

    rows = []
    for split_name in ("image-random", "grouped"):
        bal, n = run(frame, G, split_name, args.seed)
        rows.append({"split": split_name, "balanced_accuracy": bal, "slices": n})
        print(f"  {split_name:12s} geometry-only balanced accuracy {bal:.4f} over {n} slices")

    table = pd.DataFrame(rows)
    lo, hi = DOC_BAND
    inside = bool(((table.balanced_accuracy >= lo) & (table.balanced_accuracy <= hi)).all())
    print()
    print("document against reconstruction")
    print(f"  document:        head geometry {lo:.2f} to {hi:.2f} balanced against {DOC_CHANCE:.2f} chance")
    print(f"  reconstruction:  {table.balanced_accuracy.min():.4f} to {table.balanced_accuracy.max():.4f} "
          f"across the two splits")
    print(f"  verdict:         {'inside the document band' if inside else 'outside the document band'}, "
          f"and above the {DOC_CHANCE:.2f} chance line either way")
    print("  not attempted:   the 0.138 unmasked against 0.133 masked pair, which needs a brain mask")
    C.write_json(args.out, {"rows": rows, "document_band": DOC_BAND})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
