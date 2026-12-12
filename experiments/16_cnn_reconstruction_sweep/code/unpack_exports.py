#!/usr/bin/env python3
"""Restore the per-slice probability files from predictions/slices/*.npz.

The shipped exports are float16 copies of the float32 arrays the fits wrote; this
puts them back under work/<stage>/state/ with the names the scorers expect, so the
tables can be regenerated without re-training.
"""
import numpy as np
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
SRC = RUN / "predictions/slices"
for stage, dest in (("run1", "work/run1/state"), ("sweep", "work/sweep/state"),
                    ("capacity", "work/capacity/state")):
    (RUN / dest).mkdir(parents=True, exist_ok=True)
    z = np.load(SRC / f"{stage}.npz")
    keys = sorted({k[6:] for k in z.files if k.startswith("probs_")})
    for k in keys:
        probs = z[f"probs_{k}"].astype(np.float32)
        idx = z[f"idx_{k}"]
        if stage == "run1":
            name = f"probs_{k}.npz"
        elif stage == "sweep":
            name = f"probs_{k}.npz"
        else:
            name = f"probs_{k}.npz"
        np.savez_compressed(RUN / dest / name, idx=idx, probs=probs)
    print(stage, len(keys), "files restored to", dest)
