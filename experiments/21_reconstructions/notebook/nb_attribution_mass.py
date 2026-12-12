#!/usr/bin/env python3
"""RECONSTRUCTION (notebook): the attribution mass, by slice position.

Written 2026-12-13 for a result whose original code was never delivered. It is a
re-implementation, not the code that ran.

The result it reconstructs, from RESULTS_TO_CODE.md:

    The toolbox: attribution, aggregation and ranking
    attribution mass 0.089 to 0.108

The row names the quantity and nothing else, so this script states the definition it
uses rather than implying the document's. Attribution here is the absolute value of
the linear readout's contribution per slice, |w . x| for the predicted class, summed
over slices at each of the 61 positions and divided by the total: the share of the
model's evidence that sits at a given position. A model reading anatomy would spread
that share; a model reading a handful of slices would concentrate it.

If the document's 0.089 to 0.108 is a share of mass rather than a share of positions,
it is comparable to what this prints. If it is something else, the two numbers are
different quantities and the script says so.

    export OASIS_AUDIT_DATA_ROOT=/path/to/oasis-audit-data
    python3 experiments/21_reconstructions/nb_attribution_mass.py
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd
from sklearn.linear_model import SGDClassifier
from sklearn.preprocessing import StandardScaler

import notebook_common as C

DOC_RANGE = (0.089, 0.108)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--images", default=None)
    ap.add_argument("--size", type=int, default=16)
    ap.add_argument("--every", type=int, default=1, help="keep every Nth slice (default 1: the full 61-position grid)")
    ap.add_argument("--seed", type=int, default=20261212)
    ap.add_argument("--band", type=float, nargs=2, default=(0.30, 0.40),
                    help="the position band the document's peak sits in, as a fraction of the stack")
    ap.add_argument("--out", default="attribution_mass.json")
    args = ap.parse_args()

    frame = C.index_images(C.resolve_images_dir(args.images), every=args.every)
    X = C.pixel_features(frame, size=args.size)
    y = frame["label"].to_numpy()

    train_ids, val_ids, _ = C.split_by_subject(frame["subject"].unique(), seed=args.seed)
    train_mask = frame["subject"].isin(train_ids | val_ids).to_numpy()
    scaler = StandardScaler().fit(X[train_mask])
    model = SGDClassifier(loss="log_loss", alpha=1e-3, max_iter=30, tol=1e-3, random_state=args.seed)
    model.fit(scaler.transform(X[train_mask]), y[train_mask])

    Z = scaler.transform(X)
    classes = list(model.classes_)
    predicted = model.predict(Z)
    weights = model.coef_
    if len(classes) == 2:
        weights = np.vstack([-weights[0], weights[0]])
    contribution = np.abs(np.einsum("ij,ij->i", Z, weights[[classes.index(p) for p in predicted]]))
    frame = frame.assign(contribution=contribution)

    by_position = (frame.groupby("position")["contribution"].sum().sort_index())
    share = by_position / by_position.sum()
    positions = share.index.to_numpy(dtype=float)
    lo, hi = min(positions), max(positions)
    # the band is a fraction of the stack, not of the slice numbering: the grid starts at
    # whatever index the export used, so a fraction has to be mapped through the observed range
    frac = (positions - lo) / (hi - lo) if hi > lo else np.zeros_like(positions)
    in_band = share[(frac >= args.band[0]) & (frac <= args.band[1])].sum()
    peak = share.idxmax()

    print(f"slices {len(frame)}, positions {len(share)}, peak position {int(peak)}")
    print(f"share of attribution mass between {args.band[0]:.2f} and {args.band[1]:.2f} of the stack: "
          f"{in_band:.4f}")
    print(f"share at the single peak position: {share.max():.4f}")
    top5 = share.sort_values(ascending=False).head(5)
    print("five heaviest positions: " + ", ".join(f"{int(p)} {v:.4f}" for p, v in top5.items()))

    print()
    print("document against reconstruction")
    print(f"  document:        attribution mass {DOC_RANGE[0]:.3f} to {DOC_RANGE[1]:.3f}")
    print(f"  reconstruction:  {in_band:.4f} in the peak band, {share.max():.4f} at the single peak")
    print("  verdict:         compare only if the document's quantity is a share of mass over a")
    print("                   position band; the row does not say, and this script does not pretend")
    print("                   its definition is the document's.")
    C.write_json(args.out, {"share_by_position": {int(k): float(v) for k, v in share.items()},
                            "band_share": float(in_band), "peak_position": int(peak)})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
