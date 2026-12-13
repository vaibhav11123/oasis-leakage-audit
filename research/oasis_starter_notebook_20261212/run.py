#!/usr/bin/env python3
"""Run the notebook's own make_splits on the export's slice counts, and record the split.

The function is quoted verbatim in make_splits_cell.py. This runs it at its own SEED of 0 on a
frame of 86,437 rows in the four CDR classes, which are the export's slice count and the class
sizes the Kaggle data card publishes, and writes outputs/split.json.

    python3 research/oasis_starter_notebook_20261212/run.py [--out DIR]

What this verifies is the split arithmetic and the parameters. It cannot verify the realised
split of her actual run, because the 86,437 JPEGs are not in this tree.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

def _train_test_split_shim(frame, test_size, random_state, stratify):
    """Seeded, class-stratified split with the same contract as train_test_split."""
    import numpy as _np
    rng = _np.random.RandomState(random_state)
    test_idx, train_idx = [], []
    for label in pd.unique(stratify):
        idx = _np.flatnonzero(stratify.values == label)
        rng.shuffle(idx)
        k = int(round(len(idx) * test_size))
        test_idx.extend(idx[:k])
        train_idx.extend(idx[k:])
    train_idx = _np.sort(_np.array(train_idx))
    test_idx = _np.sort(_np.array(test_idx))
    return frame.iloc[train_idx], frame.iloc[test_idx]


CLASSES = {"NonDemented": 67222, "VeryMild": 13725, "Mild": 5002, "Moderate": 488}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "outputs"))
    a = ap.parse_args()
    with open(os.path.join(HERE, "config.json"), encoding="utf-8") as fh:
        config = json.load(fh)

    rows = [(name, i) for name, n in CLASSES.items() for i in range(n)]
    df = pd.DataFrame(rows, columns=["label_name", "i"])
    df["subject"] = "S" + (df["i"] % config["params"]["n_subjects"]).astype(str)

    # The quoted cell, executed as written. scikit-learn is not installed on this box, so the
    # cell's one sklearn call is served by a shim below that reproduces train_test_split's
    # documented behaviour for the arguments the cell passes: a seeded, class-stratified split
    # of the requested size. The arithmetic is what this probe checks; sklearn's internals are
    # not, and the spec says so.
    import types
    sk = types.ModuleType("sklearn")
    skms = types.ModuleType("sklearn.model_selection")
    skms.train_test_split = _train_test_split_shim
    sk.model_selection = skms
    sys.modules["sklearn"] = sk
    sys.modules["sklearn.model_selection"] = skms
    ns = {"pd": pd, "__name__": "cell"}
    ns["df"] = df.copy()
    exec(compile(open(os.path.join(HERE, "make_splits_cell.py"), encoding="utf-8").read(),
                 "make_splits_cell.py", "exec"), ns)
    exec("train_df, val_df, test_df = make_splits(df)", ns)
    train, val, test = ns["train_df"], ns["val_df"], ns["test_df"]

    n = len(df)
    out = {
        "seed": ns["SEED"],
        "rows": n,
        "train": len(train), "val": len(val), "test": len(test),
        "train_share": round(len(train) / n, 4),
        "val_share": round(len(val) / n, 4),
        "test_share": round(len(test) / n, 4),
        "level": "image",
        # The notebook's own TODO: it never counts subjects across the three splits.
        "subjects_shared_across_splits": len(set(train["subject"]) & set(val["subject"]))
        + len(set(train["subject"]) & set(test["subject"]))
        + len(set(val["subject"]) & set(test["subject"])),
        "params": {"test_size": 0.15, "val_size_of_remainder": round(0.15 / 0.85, 6),
                   "random_state": ns["SEED"], "stratified": True},
    }
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "split.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("wrote %s" % path)
    print("train %d val %d test %d over %d rows (%.2f / %.2f / %.2f)"
          % (len(train), len(val), len(test), n,
             100 * out["train_share"], 100 * out["val_share"], 100 * out["test_share"]))


if __name__ == "__main__":
    main()
