#!/usr/bin/env python3
"""Check the frame actually loaded, before any fit.

Input : work/idx.npz and work/X.npy  (written by run1_prep.py)
Output: work/frame_check.json, and one line to stdout

A run should state what it read, not what it expected. This loads the decoded
sample and its index, prints the row count, the subject count and the sha256 of
the frame as loaded, and fails if the images and the index disagree or if the
sample is not the documented 22,672 slices.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
WORK = RUN / "work"
EXPECT_ROWS = 22672
CLASSES = ("non_demented", "very_mild", "mild", "moderate")
COLS = ("subj", "y", "session", "series", "sl", "path", "fold_grouped", "fold_random")

X = WORK / "X.npy"
IDX = WORK / "idx.npz"
for p in (X, IDX):
    if not p.exists():
        sys.exit("frame_check: %s is missing, so prep has not finished" % p)

idx = np.load(IDX, allow_pickle=True)  # string columns are written as object arrays
Xm = np.load(X, mmap_mode="r")
n_img = int(Xm.shape[0])
n_idx = int(len(idx["y"]))
if n_img != n_idx:
    sys.exit("frame_check: X has %d rows but the index has %d" % (n_img, n_idx))
if n_idx != EXPECT_ROWS:
    sys.exit("frame_check: %d rows loaded, the documented sample is %d" % (n_idx, EXPECT_ROWS))

pix = hashlib.sha256(np.ascontiguousarray(Xm).tobytes()).hexdigest()
h = hashlib.sha256(",".join(COLS).encode())
for c in COLS:
    col = idx[c]
    if col.dtype.kind in "OUS":          # path, subject, session, series
        h.update(("\x1f".join(str(v) for v in col.tolist())).encode())
    else:
        h.update(np.ascontiguousarray(col).tobytes())
index = h.hexdigest()
frame = hashlib.sha256(("%s %s" % (pix, index)).encode()).hexdigest()

out = {"rows": n_idx, "cols": list(COLS), "shape": [n_img, int(Xm.shape[1]), int(Xm.shape[2])],
       "dtype": str(Xm.dtype), "subjects": int(len(set(idx["subj"].tolist()))),
       "series": int(len(set(zip(idx["subj"].tolist(), idx["session"].tolist(), idx["series"].tolist())))),
       "per_class": {c: int((idx["y"] == i).sum()) for i, c in enumerate(CLASSES)},
       "pixels_sha256": pix, "index_sha256": index, "frame_sha256": frame}
(WORK / "frame_check.json").write_text(json.dumps(out, indent=1) + "\n")
print("frame_check: rows=%d cols=%d shape=%dx%dx%d dtype=%s subjects=%d frame_sha256=%s"
      % (n_idx, len(COLS), n_img, Xm.shape[1], Xm.shape[2], Xm.dtype, out["subjects"], frame))
