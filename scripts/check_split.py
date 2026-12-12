#!/usr/bin/env python3
"""check_split.py - is this split leaking people or acquisitions? Label-free.

Point it at a dataset and a split definition. It trains nothing, reads no labels, and
answers three questions:

    1. how many evaluation items have another item of the same subject as their nearest
       neighbour in the training set, against the chance rate for that gallery;
    2. whether training and evaluation share any subject at all;
    3. how many evaluation items have a near-duplicate of themselves in training at a
       correlation threshold you can see and set.

Then it prints a verdict and the thresholds the verdict used. Nothing here needs the
diagnosis column, which is the point: a split can be checked before a model is trained,
before a result is believed, and without the labels the split is supposed to protect.

Usage, on an image tree and a split file:

    python3 check_split.py --data /path/to/images --split split.csv
    python3 check_split.py --data /path/to/images --split split.csv --dup-threshold 0.99

The split file is a CSV with two columns, item and split, where item is a path, a
relative path or a filename, and split is train, val or test (val is scored with test):

    item,split
    OAS1_0001_MR1_mpr-1_101.jpg,train
    OAS1_0002_MR1_mpr-1_101.jpg,test

Or a JSON object of the form {"train": [...], "test": [...]}. Items in the data that
the split file does not mention are ignored and counted in the report.

On exported features instead of images:

    python3 check_split.py --features feats.npy --ids ids.txt --split split.csv

with one identifier per row in ids.txt, or a CSV whose first column is the identifier
and whose remaining columns are the features.

Subjects come from the path by regular expression. The default is the OASIS pattern
OAS1_0000; pass --subject-regex for another corpus. A path that does not match falls
back to its parent directory name, so a tree laid out as <subject>/<image>.jpg works
without a regex at all. The report says how many items needed the fallback.

Thresholds, all flags, all printed in the report:

    --nn-threshold    0.05   a same-subject nearest-neighbour rate above this is leaking
    --dup-threshold   0.98   Pearson correlation at which two items are near-duplicates
    --dup-rate       0.01    a near-duplicate rate above this is leaking
    --overlap        0       shared subjects between train and evaluation; 0 means any is a leak

Exit status is 0 when the split is clean, 1 when it is leaking, 2 when the inputs are
unusable. That makes it usable in a build.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

import numpy as np

DEFAULT_SUBJECT = r"OAS1_\d+"
IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff")


# ----------------------------------------------------------------------------- inputs

def image_items(root):
    """Every image under root, with its path and its subject."""
    paths = []
    for base, _, names in os.walk(root):
        for name in names:
            if name.lower().endswith(IMAGE_SUFFIXES):
                paths.append(os.path.join(base, name))
    return sorted(paths)


def subject_of(path, pattern, root=None):
    """The subject an item belongs to: the regex, else the parent directory."""
    match = re.search(pattern, os.path.basename(path)) or re.search(pattern, path)
    if match:
        return match.group(0), False
    parent = os.path.basename(os.path.dirname(os.path.abspath(path)))
    if root:
        rel = os.path.relpath(os.path.abspath(path), os.path.abspath(root)).split(os.sep)
        if len(rel) > 1:
            parent = rel[0]
    return parent, True


def embed_images(paths, size):
    """A deterministic descriptor: the greyscale image, downsampled and standardised.

    No model, no training, no randomness: two runs on the same bytes give the same
    vector, which is what makes a verdict reproducible by someone else.
    """
    from PIL import Image

    out = np.empty((len(paths), size * size), dtype=np.float32)
    for i, path in enumerate(paths):
        with Image.open(path) as img:
            arr = np.asarray(img.convert("L").resize((size, size), Image.BILINEAR), dtype=np.float32)
        out[i] = arr.ravel() / 255.0
    return out


def load_features(path, ids_path):
    """Features from .npy plus an id file, or from a CSV whose first column is the id."""
    if path.lower().endswith(".npy"):
        if not ids_path:
            raise SystemExit("--features with .npy needs --ids, one identifier per row")
        feats = np.load(path).astype(np.float32)
        with open(ids_path, encoding="utf-8") as fh:
            ids = [line.strip() for line in fh if line.strip()]
        if len(ids) != len(feats):
            raise SystemExit(f"{path} has {len(feats)} rows but {ids_path} has {len(ids)} identifiers")
        return ids, feats
    # the csv module rather than a fixed-width parser: identifiers are paths, and paths
    # contain spaces ("Data/Non Demented/OAS1_0001_MR1_mpr-1_101.jpg") often enough that
    # anything which splits on whitespace silently truncates them.
    import csv

    ids, rows = [], []
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader, None)
        if header is None or len(header) < 2:
            raise SystemExit(f"{path}: expected a header row and at least two columns")
        for record in reader:
            if not record:
                continue
            ids.append(record[0])
            rows.append([float(v) for v in record[1:]])
    return ids, np.asarray(rows, dtype=np.float32)


def load_split(path):
    """A mapping item -> split, from a two-column CSV or a JSON object of lists."""
    if path.lower().endswith(".json"):
        with open(path, encoding="utf-8") as fh:
            blob = json.load(fh)
        mapping = {}
        for split, items in blob.items():
            for item in items:
                mapping[str(item)] = str(split)
        return mapping
    mapping = {}
    with open(path, encoding="utf-8") as fh:
        header = fh.readline().strip().split(",")
        if len(header) < 2:
            raise SystemExit(f"{path}: expected two columns, item and split")
        for line in fh:
            line = line.strip()
            if not line:
                continue
            parts = line.split(",")
            if len(parts) < 2:
                continue
            mapping[parts[0]] = parts[1]
    return mapping


def assign(paths, mapping, root):
    """Attach each item to a split by path, relative path or filename."""
    by_name = {}
    for key in mapping:
        by_name.setdefault(os.path.basename(key), key)
    splits, unmatched = [], 0
    for path in paths:
        key = None
        for candidate in (path, os.path.relpath(os.path.abspath(path), os.path.abspath(root)) if root else None,
                          os.path.basename(path)):
            if candidate and candidate in mapping:
                key = candidate
                break
        if key is None:
            base = os.path.basename(path)
            if base in by_name:
                key = by_name[base]
        if key is None:
            unmatched += 1
            splits.append("")
        else:
            splits.append(mapping[key].strip().lower())
    return np.array(splits), unmatched


# ----------------------------------------------------------------------------- checks

def normalise(x):
    """Rows unit-length, so a dot product is a cosine."""
    norms = np.linalg.norm(x, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return x / norms


def nearest_neighbour_stats(eval_vecs, eval_subjects, train_vecs, train_subjects, chunk=512):
    """For every evaluation item: its best cosine in training, and whether that is its own subject."""
    train_unit = normalise(train_vecs)
    eval_unit = normalise(eval_vecs)
    same_subject = 0
    dup = np.zeros(len(eval_unit), dtype=np.float32)
    for start in range(0, len(eval_unit), chunk):
        block = eval_unit[start:start + chunk]
        sims = block @ train_unit.T
        best = sims.argmax(axis=1)
        best_sim = sims[np.arange(len(block)), best]
        dup[start:start + chunk] = best_sim
        same_subject += int(sum(train_subjects[j] == eval_subjects[start + i]
                                for i, j in enumerate(best)))
    return same_subject, dup


def pearson_duplicates(eval_vecs, train_vecs, threshold, chunk=256):
    """Count evaluation items whose best Pearson correlation with training clears the threshold."""
    train = train_vecs - train_vecs.mean(axis=1, keepdims=True)
    train = normalise(train)
    count = 0
    best = np.zeros(len(eval_vecs), dtype=np.float32)
    for start in range(0, len(eval_vecs), chunk):
        block = eval_vecs[start:start + chunk]
        block = normalise(block - block.mean(axis=1, keepdims=True))
        sims = block @ train.T
        best[start:start + chunk] = sims.max(axis=1)
        count += int((sims.max(axis=1) >= threshold).sum())
    return count, best


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", help="directory of images, searched recursively")
    ap.add_argument("--features", help="exported features: .npy (with --ids) or .csv")
    ap.add_argument("--ids", help="identifiers for --features .npy, one per row")
    ap.add_argument("--split", required=True, help="CSV item,split or JSON {train: [...], test: [...]}")
    ap.add_argument("--subject-regex", default=DEFAULT_SUBJECT,
                    help=f"regex for the subject in a path (default {DEFAULT_SUBJECT})")
    ap.add_argument("--size", type=int, default=16, help="pixel side for the image descriptor (default 16)")
    ap.add_argument("--nn-threshold", type=float, default=0.05,
                    help="same-subject nearest-neighbour rate above this is leaking (default 0.05)")
    ap.add_argument("--dup-threshold", type=float, default=0.98,
                    help="Pearson correlation for a near-duplicate (default 0.98)")
    ap.add_argument("--dup-rate", type=float, default=0.01,
                    help="near-duplicate rate above this is leaking (default 0.01)")
    ap.add_argument("--overlap", type=int, default=0,
                    help="shared subjects allowed between train and evaluation (default 0)")
    ap.add_argument("--max-eval", type=int, default=2000, help="cap on evaluation items (default 2000)")
    ap.add_argument("--max-train", type=int, default=20000, help="cap on training items (default 20000)")
    ap.add_argument("--seed", type=int, default=0, help="sampling seed (default 0)")
    ap.add_argument("--json", dest="as_json", action="store_true", help="print the report as JSON")
    args = ap.parse_args()

    if not args.data and not args.features:
        print("give --data (an image tree) or --features (an exported array)")
        return 2

    root = args.data
    if args.features:
        # the feature file owns the item list and the order: its identifiers are the items,
        # and --data, when given, is only the root that makes relative paths resolvable.
        paths, vectors = load_features(args.features, args.ids)
    else:
        paths = image_items(args.data)
        vectors = None
        if not paths:
            print(f"no images under {args.data}")
            return 2

    mapping = load_split(args.split)
    splits, unmatched = assign(paths, mapping, root)
    if unmatched == len(paths):
        print(f"none of the {len(paths)} items matched a split file entry; check the item column")
        return 2

    subjects = []
    fallbacks = 0
    for path in paths:
        subject, fell_back = subject_of(path, args.subject_regex, root)
        subjects.append(subject)
        fallbacks += int(fell_back)
    subjects = np.array(subjects)

    train_idx = np.nonzero((splits == "train"))[0]
    eval_idx = np.nonzero((splits == "test") | (splits == "val"))[0]
    if len(train_idx) == 0 or len(eval_idx) == 0:
        print(f"need both sides: {len(train_idx)} training items and {len(eval_idx)} evaluation items")
        return 2

    rng = np.random.default_rng(args.seed)
    if len(eval_idx) > args.max_eval:
        eval_idx = np.sort(rng.choice(eval_idx, args.max_eval, replace=False))
    if len(train_idx) > args.max_train:
        train_idx = np.sort(rng.choice(train_idx, args.max_train, replace=False))

    if vectors is None:
        vectors = embed_images(paths, args.size)

    train_vecs, eval_vecs = vectors[train_idx], vectors[eval_idx]
    train_subj, eval_subj = subjects[train_idx], subjects[eval_idx]

    shared = sorted(set(train_subj) & set(eval_subj))
    same, nn_sim = nearest_neighbour_stats(eval_vecs, eval_subj, train_vecs, train_subj)
    nn_rate = same / len(eval_idx)
    chance = 1.0 / max(1, len(set(train_subj)))
    dups, dup_sim = pearson_duplicates(eval_vecs, train_vecs, args.dup_threshold)
    dup_rate = dups / len(eval_idx)

    leaking = []
    if len(shared) > args.overlap:
        leaking.append(f"{len(shared)} subjects in both sides")
    if nn_rate > args.nn_threshold:
        leaking.append(f"same-subject nearest neighbour {nn_rate:.3f} > {args.nn_threshold}")
    if dup_rate > args.dup_rate:
        leaking.append(f"near-duplicates {dup_rate:.3f} > {args.dup_rate}")
    verdict = "LEAKING" if leaking else "CLEAN"

    report = {
        "verdict": verdict,
        "reasons": leaking,
        "items": {"data": len(paths), "matched_to_split": len(paths) - unmatched, "unmatched": unmatched,
                  "train_used": int(len(train_idx)), "eval_used": int(len(eval_idx)),
                  "subject_fallbacks": int(fallbacks)},
        "subjects": {"train": int(len(set(train_subj))), "eval": int(len(set(eval_subj))),
                     "shared": int(len(shared)), "shared_examples": shared[:5]},
        "same_subject_nn": {"rate": nn_rate, "count": int(same), "of": int(len(eval_idx)),
                            "chance": chance, "threshold": args.nn_threshold,
                            "median_best_cosine": float(np.median(nn_sim))},
        "near_duplicates": {"rate": dup_rate, "count": int(dups), "of": int(len(eval_idx)),
                            "correlation_threshold": args.dup_threshold,
                            "rate_threshold": args.dup_rate,
                            "median_best_correlation": float(np.median(dup_sim))},
        "inputs": {"data": args.data, "features": args.features, "split": args.split,
                   "subject_regex": args.subject_regex, "seed": args.seed},
    }

    if args.as_json:
        print(json.dumps(report, indent=2))
    else:
        print("=" * 78)
        print(f"check_split  {verdict}")
        print("=" * 78)
        print(f"items        {len(paths)} in the data, {len(paths) - unmatched} matched to the split, "
              f"{unmatched} not mentioned")
        print(f"             {len(train_idx)} training and {len(eval_idx)} evaluation items used"
              + (" (sampled)" if len(train_idx) < len(mapping) and (len(train_idx) == args.max_train
                                                                    or len(eval_idx) == args.max_eval) else ""))
        print(f"subjects     {len(set(train_subj))} in training, {len(set(eval_subj))} in evaluation, "
              f"{len(shared)} shared"
              + (f" (e.g. {', '.join(shared[:3])})" if shared else ""))
        print(f"1. same-subject nearest neighbour   {nn_rate:6.3f}  ({same} of {len(eval_idx)}), "
              f"chance {chance:.4f}, flag above {args.nn_threshold}")
        print(f"   median best cosine in training   {np.median(nn_sim):6.3f}")
        print(f"2. subjects in both sides           {len(shared):6d}  flag above {args.overlap}")
        print(f"3. near-duplicates in training      {dup_rate:6.3f}  ({dups} of {len(eval_idx)} at "
              f"correlation {args.dup_threshold}), flag above {args.dup_rate}")
        print(f"   median best correlation          {np.median(dup_sim):6.3f}")
        if fallbacks:
            print(f"note         {fallbacks} items had no subject in the path and used their directory name")
        print("-" * 78)
        if leaking:
            print("verdict      LEAKING: " + "; ".join(leaking))
        else:
            print(f"verdict      CLEAN at thresholds nn {args.nn_threshold}, overlap {args.overlap}, "
                  f"duplicates {args.dup_rate} at correlation {args.dup_threshold}")
        print("=" * 78)

    return 1 if leaking else 0


if __name__ == "__main__":
    sys.exit(main())
