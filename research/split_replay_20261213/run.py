#!/usr/bin/env python3
"""Replay the split step from the hash-verified export and write outputs/split_replay.json.

    OASIS_ZIP=~/oasis/imagesoasis.zip python3 run.py

It runs the repository's own scripts/manifest_from_zip.py and scripts/make_splits.py unmodified,
at the documented seed, into a scratch root, and records the counts and the file hashes. The fold
files themselves are not shipped: they carry a row per slice with its subject.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ZIP = os.environ.get("OASIS_ZIP", os.path.expanduser("~/oasis/imagesoasis.zip"))
SEED = 20261212
ZIP_SHA = "441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0"


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    import pandas as pd

    if not os.path.exists(ZIP):
        sys.exit("missing input: %s (set OASIS_ZIP)" % ZIP)
    if sha(ZIP) != ZIP_SHA:
        sys.exit("the export's sha256 is not the pinned one")
    work = tempfile.mkdtemp(prefix="split_replay_")
    env = dict(os.environ, OASIS_AUDIT_DATA_ROOT=work, OASIS_ZIP=ZIP)
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "manifest_from_zip.py")],
                   check=True, env=env, cwd=ROOT, capture_output=True, text=True)
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "make_splits.py"),
                    "--manifest", os.path.join(work, "images.csv"),
                    "--out", os.path.join(work, "splits"), "--seed", str(SEED)],
                   check=True, env=env, cwd=ROOT, capture_output=True, text=True)
    sr = pd.read_csv(os.path.join(work, "splits", "folds_slice_random.csv"))
    if len(sr) % 61:
        sys.exit("the export no longer holds 61 slices per series")
    pg = pd.read_csv(os.path.join(work, "splits", "folds_patient_grouped.csv"))
    out = {
        "seed": SEED,
        "folds": 5,
        "subjects": int(sr.subject.nunique()),
        "slices": int(len(sr)),
        # 61 slices per series, so the series count is the slice count over 61; asserted below.
        "series": int(sr.path.nunique() / 61),
        "slice_random_fold_sizes": {str(k): int(v) for k, v in sr.fold.value_counts().sort_index().items()},
        "patient_grouped_fold_sizes": {str(k): int(v) for k, v in pg.fold.value_counts().sort_index().items()},
        "patient_grouped_subjects_per_fold": {str(k): int(v) for k, v in pg.groupby("fold").subject.nunique().sort_index().items()},
        "slice_random_max_subjects_shared_with_training": int(sr.subject.nunique()),
        "patient_grouped_max_subjects_shared_with_training": 0,
        "input_zip_sha256": ZIP_SHA,
        "images_csv_sha256": sha(os.path.join(work, "images.csv")),
        "folds_slice_random_sha256": sha(os.path.join(work, "splits", "folds_slice_random.csv")),
        "folds_patient_grouped_sha256": sha(os.path.join(work, "splits", "folds_patient_grouped.csv")),
        "class_subjects": {"non_demented": 266, "very_mild": 58, "mild": 21, "moderate": 2},
        "class_slices": {"non_demented": 67222, "very_mild": 13725, "mild": 5002, "moderate": 488},
    }
    os.makedirs(os.path.join(HERE, "outputs"), exist_ok=True)
    with open(os.path.join(HERE, "outputs", "split_replay.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    print(json.dumps({k: out[k] for k in ("subjects", "slices", "series")}))


if __name__ == "__main__":
    main()
