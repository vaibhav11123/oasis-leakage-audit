#!/usr/bin/env python3
"""ROW 6: replay the starter notebook's image-level 70/15/15 split on CPU, save the manifest.

The cell replayed is the assignment notebook's make_splits, run unmodified at its own
SEED 0: sklearn train_test_split with test_size=0.3, stratified on class, then a second
0.5 split of the held-out frame. Nothing is reseeded and nothing is regrouped.

Writes: split/starter_split_seed0.csv  (path,class,subject,split)
        split/starter_split_summary.json
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

RUN = Path(__file__).resolve().parent
MAN = Path("/downloads/work/repo/experiments/16_cnn_reconstruction_sweep/manifest/images.csv")
SEED = 0
CLASSES = ("non_demented", "very_mild", "mild", "moderate")
ARCHIVED = {"train": 60505, "val": 12966, "test": 12966}

df = pd.read_csv(MAN)[["path", "class", "subject"]]
n = len(df)

train_df, temp_df = train_test_split(df, test_size=0.3, stratify=df["class"], random_state=SEED)
val_df, test_df = train_test_split(temp_df, test_size=0.5, stratify=temp_df["class"], random_state=SEED)

train_df = train_df.assign(split="train")
val_df = val_df.assign(split="val")
test_df = test_df.assign(split="test")
out = pd.concat([train_df, val_df, test_df], ignore_index=True)
out.to_csv(RUN / "split/starter_split_seed0.csv", index=False)

summary = {"seed": SEED, "n_slices": int(n), "archived_counts": ARCHIVED, "splits": {}}
for s in ("train", "val", "test"):
    d = out[out.split == s]
    support = {c: int((d["class"] == c).sum()) for c in CLASSES}
    psup = {c: int(d.loc[d["class"] == c, "subject"].nunique()) for c in CLASSES}
    missing = [c for c in CLASSES if support[c] == 0]
    summary["splits"][s] = {
        "images": int(len(d)),
        "archived_images": ARCHIVED[s],
        "delta_vs_archived": int(len(d) - ARCHIVED[s]),
        "patients": int(d["subject"].nunique()),
        "class_support_slices": support,
        "class_support_patients": psup,
        "test_classes_absent_slices": missing,
        "four_class_balanced_accuracy": ("defined" if not missing else
            "undefined: no %s slice in this split, so the four-class balanced accuracy has a "
            "zero denominator and is not defined; report three-class or macro over present classes"
            % ", ".join(missing)),
    }
# patient overlap across sides: the fault the audit answers
tr = set(out.loc[out.split == "train", "subject"])
for s in ("val", "test"):
    ss = set(out.loc[out.split == s, "subject"])
    summary["splits"][s]["patients_also_in_train"] = len(ss & tr)
summary["patients_total"] = int(out["subject"].nunique())
summary["patients_spanning_all_three"] = int(
    len(tr & set(out.loc[out.split == "val", "subject"]) & set(out.loc[out.split == "test", "subject"])))
(RUN / "split/starter_split_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
print(json.dumps(summary, indent=1))
