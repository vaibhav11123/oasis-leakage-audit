#!/usr/bin/env python3
"""Decode the 22,672-slice sample to 64x64 grayscale uint8, resumably.

Same preprocessing as experiments/09_exposure_control/prep.py: PIL convert('L'),
BILINEAR resize to 64x64, uint8. Pixels are divided by 255 at training time.

Writes work/X.npy (22672,64,64) uint8 and work/idx.npz (subj, y, session, series,
slice, path), plus work/prep_progress.json so the decode can be resumed.
"""
import io
import json
import os
import sys
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

RUN = Path(__file__).resolve().parents[1]
WORK = RUN / "work"
WORK.mkdir(exist_ok=True)
DATA = Path(os.environ.get("OASIS_ZIP", "/downloads/data/imagesoasis.zip"))
CLASSES = ("non_demented", "very_mild", "mild", "moderate")
BUDGET = float(sys.argv[1]) if len(sys.argv) > 1 else 100.0

sample = pd.read_csv(RUN / "manifest/sample.csv")
N = len(sample)
X = WORK / "X.npy"
prog = WORK / "prep_progress.json"
done = json.loads(prog.read_text())["done"] if prog.exists() else 0
if not X.exists():
    np.lib.format.open_memmap(X, mode="w+", dtype=np.uint8, shape=(N, 64, 64))
    done = 0

mm = np.load(X, mmap_mode="r+")
z = zipfile.ZipFile(DATA)
t0 = time.time()
i = done
while i < N and time.time() - t0 < BUDGET:
    row = sample.iloc[i]
    im = Image.open(io.BytesIO(z.read(row["path"]))).convert("L").resize((64, 64), Image.BILINEAR)
    mm[i] = np.asarray(im, dtype=np.uint8)
    i += 1
mm.flush()
prog.write_text(json.dumps({"done": i, "n": N}) + "\n")

if i >= N:
    y = np.array([CLASSES.index(c) for c in sample["class"]], dtype=np.int64)
    np.savez(WORK / "idx.npz",
             subj=sample["subject"].to_numpy(),
             y=y,
             session=sample["session"].to_numpy(),
             series=sample["series"].to_numpy(),
             sl=sample["slice"].to_numpy().astype(np.int64),
             path=sample["path"].to_numpy(),
             fold_grouped=sample["fold_grouped"].to_numpy().astype(np.int64),
             fold_random=sample["fold_random"].to_numpy().astype(np.int64))
    arr = np.load(X, mmap_mode="r")
    print("decode complete: %d images in %.0fs total; mean %.2f std %.2f"
          % (N, time.time() - t0, float(arr.mean()), float(arr.std())))
else:
    print("decoded %d/%d in %.0fs" % (i, N, time.time() - t0))

