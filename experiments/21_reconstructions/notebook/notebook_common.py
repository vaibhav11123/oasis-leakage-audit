#!/usr/bin/env python3
"""Shared plumbing for the Kaggle-notebook reconstructions in this directory.

Written 2026-12-13 for the results whose original code was never delivered. Nothing
here is the code that ran; it is the machinery the reconstructions share so that each
script can stay short enough to read.

Where the images come from. The scripts look, in order, at:

    1. $OASIS_AUDIT_IMAGES, if set;
    2. $OASIS_AUDIT_DATA_ROOT/kaggle/Data, the layout docs/data-availability.md names;
    3. /kaggle/input/datasets/ninadaithal/imagesoasis/Data, the mounted path in the
       Kaggle notebook the images live in.

The third is the only absolute path in the tree and it is a documented mount, not a
working directory: it exists so the notebook can run these without an export step.

What the tree is. 86,437 JPEG slices, 347 subjects, 1,417 series of 61 slices. A
filename carries the subject, the series and the slice index, for example
OAS1_<id>_MR1_mpr-1_<slice>.jpg. Four class directories hold the labels, and the class a
slice sits in is the label of the person it came from, not of the slice.

What is deliberately absent. No CNN training here, no torch: the notebook is CPU only
and the CNN arm has its own script. Everything in this module is numpy, PIL and
scikit-learn.
"""
from __future__ import annotations

import os
import re
import sys

import numpy as np
import pandas as pd
from PIL import Image

CLASSES = ("non_demented", "very_mild", "mild", "moderate")
# Both trees this module runs against, because their directory names differ:
#   the OASIS release vocabulary:  NonDemented, VeryMildDemented, MildDemented, ModerateDemented
#   the Kaggle mirror's wording:   Non Demented, Very mild Dementia, Mild Dementia, Moderate Dementia
# _label_for() below falls back to a tolerant match so a third spelling does not silently
# drop a class; these keys are the two known spellings, normalised.
CLASS_DIRS = {
    "nondemented": "non_demented",
    "verymilddemented": "very_mild",
    "milddemented": "mild",
    "moderatedemented": "moderate",
    "verymilddementia": "very_mild",
    "milddementia": "mild",
    "moderatedementia": "moderate",
}
SUBJECT_RE = re.compile(r"(OAS1_\d+)")
SERIES_RE = re.compile(r"(mpr-\d+)")
SESSION_RE = re.compile(r"_(MR\d+)(?:_|$)")
SLICE_RE = re.compile(r"_(\d+)\.[A-Za-z]+$")


def data_root(*parts):
    base = os.environ.get("OASIS_AUDIT_DATA_ROOT") or os.path.expanduser("~/oasis-audit-data")
    return os.path.join(base, *parts)


def resolve_images_dir(explicit=None):
    candidates = []
    if explicit:
        candidates.append(explicit)
    if os.environ.get("OASIS_AUDIT_IMAGES"):
        candidates.append(os.environ["OASIS_AUDIT_IMAGES"])
    candidates.append(data_root("kaggle", "Data"))
    candidates.append("/kaggle/input/datasets/ninadaithal/imagesoasis/Data")
    for path in candidates:
        if os.path.isdir(path):
            print(f"images: {path}")
            return path
    print("no image tree found. Looked in:")
    for path in candidates:
        print(f"  {path}")
    print("Set OASIS_AUDIT_IMAGES to the directory that holds the four class directories.")
    raise SystemExit(2)


def _label_for(dirname):
    """Map a class directory name to a class, tolerating the two spellings in the wild."""
    key = re.sub(r"[^a-z]", "", dirname.lower())
    if key in CLASS_DIRS:
        return CLASS_DIRS[key]
    # Tolerant fallback, ordered so that "very mild" is not caught by "mild".
    if "dement" in key:
        if key.startswith("non"):
            return "non_demented"
        if "very" in key and "mild" in key:
            return "very_mild"
        if "moderate" in key:
            return "moderate"
        if "mild" in key:
            return "mild"
    return None


def index_images(images_dir, limit_subjects=None, every=1):
    """One row per slice: path, subject, session, series, position, label.

    The series key carries the session as well as the acquisition number, because a
    subject with a second visit has an MR2 mpr-1 as well as an MR1 mpr-1. Keying on
    the acquisition alone merges those two series into one and undercounts the tree:
    on the Kaggle export it turns 1,417 series into 1,341, the 76 missing ones being
    19 subjects with an MR2 visit times four acquisitions.
    """
    rows = []
    resolved = {}
    skipped = []
    seen = 0
    unparsed = 0
    for dirname in sorted(os.listdir(images_dir)):
        full = os.path.join(images_dir, dirname)
        if not os.path.isdir(full):
            continue
        label = _label_for(dirname)
        if label is None:
            skipped.append(dirname)
            continue
        resolved[label] = dirname
        names = sorted(n for n in os.listdir(full) if n.lower().endswith((".jpg", ".jpeg", ".png")))
        for name in names:
            seen += 1
            subject = SUBJECT_RE.search(name)
            series = SERIES_RE.search(name)
            session = SESSION_RE.search(name)
            position = SLICE_RE.search(name)
            if not subject or not position:
                unparsed += 1
                continue
            series_key = "|".join(p for p in (session.group(1) if session else "",
                                               series.group(1) if series else "") if p)
            rows.append({
                "path": os.path.join(full, name),
                "subject": subject.group(1),
                "session": session.group(1) if session else "",
                "series": series_key,
                "position": int(position.group(1)),
                "label": label,
            })

    # A partial class set is worse than no run: three of four classes trains on one class
    # and every downstream number is wrong without anything failing. Refuse instead.
    missing = [c for c in CLASSES if c not in resolved]
    if missing:
        print(f"class directories resolved under {images_dir}:")
        for c in CLASSES:
            print(f"  {c:14s} {'<- ' + resolved[c] if c in resolved else 'MISSING'}")
        if skipped:
            print("  directories not recognised as a class: " + ", ".join(skipped))
        print(f"refusing to run: {len(missing)} of {len(CLASSES)} classes are missing "
              f"({', '.join(missing)}). A three-class run would produce a number nobody questions.")
        raise SystemExit(1)

    frame = pd.DataFrame(rows)
    if frame.empty:
        print(f"no slices found under {images_dir}")
        raise SystemExit(1)
    if unparsed:
        print(f"  WARNING: {unparsed} of {seen} files carry no parseable subject or slice index and are"
              f" not indexed; a whole series with an unreadable name would disappear silently")
    if every > 1:
        before = len(frame)
        frame = frame[frame["position"] % every == 0].reset_index(drop=True)
        print(f"  sampling: every {every}th slice by position, {len(frame)} of {before} slices kept "
              f"({100.0 * len(frame) / before:.1f} per cent)")
    if limit_subjects:
        keep = sorted(frame["subject"].unique())[:limit_subjects]
        frame = frame[frame["subject"].isin(keep)].reset_index(drop=True)
    print(f"slices {len(frame)} of {seen} files, subjects {frame['subject'].nunique()}, "
          f"series {frame.groupby(['subject', 'series']).ngroups}")
    counts = frame.drop_duplicates("subject")["label"].value_counts()
    print("subjects by class: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    return frame


def load_gray(path, size=32):
    with Image.open(path) as img:
        img = img.convert("L").resize((size, size), Image.BILINEAR)
        return np.asarray(img, dtype=np.float32) / 255.0


def pixel_features(frame, size=32):
    return np.stack([load_gray(p, size).ravel() for p in frame["path"]])


def geometry_features(frame):
    """Head-geometry features: what a scanner and a positioning protocol leave behind.

    These are the features task 3's probe is about: how much of the head is in frame,
    where its centroid sits, how wide it is, how bright the background is. None of
    them is brain anatomy, and if they predict the label the dataset carries a
    shortcut.
    """
    out = []
    for path in frame["path"]:
        with Image.open(path) as img:
            g = np.asarray(img.convert("L").resize((64, 64), Image.BILINEAR), dtype=np.float32) / 255.0
        head = g > 0.15
        total = float(head.sum()) or 1.0
        ys, xs = np.nonzero(head)
        out.append([
            total / head.size,                                   # head area fraction
            (ys.mean() / 64.0) if len(ys) else 0.5,              # centroid row
            (xs.mean() / 64.0) if len(xs) else 0.5,              # centroid column
            (ys.max() - ys.min()) / 64.0 if len(ys) else 0.0,    # head height
            (xs.max() - xs.min()) / 64.0 if len(xs) else 0.0,    # head width
            float(g[head].mean()) if len(ys) else 0.0,           # interior brightness
            float(g[~head].mean()),                              # background brightness
            float(g.std()),
        ])
    return np.asarray(out, dtype=np.float32)


def accuracy(y, yhat):
    return float(np.mean(np.asarray(y) == np.asarray(yhat)))


def balanced_accuracy(y, yhat):
    """Per-class recall averaged over the classes present, as metrics.py defines it."""
    y = np.asarray(y)
    yhat = np.asarray(yhat)
    present = [c for c in CLASSES if (y == c).any()]
    return float(np.mean([(yhat[y == c] == c).mean() for c in present]))


def subject_labels(frame):
    """One label per subject, and a guard that a subject has exactly one."""
    per = frame.groupby("subject")["label"].nunique()
    if int(per.max()) != 1:
        bad = per[per > 1].index.tolist()[:5]
        print(f"subjects with more than one label: {bad}")
        raise SystemExit(1)
    return frame.drop_duplicates("subject")[["subject", "label"]]


def split_by_subject(subjects, seed=0, fractions=(0.7, 0.15, 0.15)):
    """The audit's grouped assignment: people first, then their slices."""
    rng = np.random.default_rng(seed)
    ids = np.array(sorted(subjects))
    rng.shuffle(ids)
    n = len(ids)
    n_train = int(round(fractions[0] * n))
    n_val = int(round(fractions[1] * n))
    return (set(ids[:n_train]), set(ids[n_train:n_train + n_val]), set(ids[n_train + n_val:]))


def split_by_slice(frame, seed=0, fractions=(0.7, 0.15, 0.15)):
    """The fault the audit answers: slices drawn one at a time, people on both sides."""
    rng = np.random.default_rng(seed)
    n = len(frame)
    order = rng.permutation(n)
    n_train = int(round(fractions[0] * n))
    n_val = int(round(fractions[1] * n))
    return (set(order[:n_train]), set(order[n_train:n_train + n_val]), set(order[n_train + n_val:]))


def summarise(frame, assignment, name):
    """How many people appear in more than one part, the number the audit is about."""
    train, val, test = assignment
    def subjects_of(idx):
        return set(frame.iloc[sorted(idx)]["subject"])
    s_train, s_val, s_test = subjects_of(train), subjects_of(val), subjects_of(test)
    overlap = len(s_train & s_val) + len(s_train & s_test) + len(s_val & s_test)
    print(f"  {name}: train {len(train)} slices / {len(s_train)} subjects, "
          f"val {len(val)} / {len(s_val)}, test {len(test)} / {len(s_test)}, "
          f"people in more than one part {overlap}")
    return overlap


def write_json(path, payload):
    import json
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, sort_keys=True)
    print(f"wrote {path}")


if __name__ == "__main__":
    print(__doc__)
    sys.exit(0)
