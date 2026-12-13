#!/usr/bin/env python3
"""Build the 22,672-slice sample: every fourth slice of each of the 1,417 series, with both
fold assignments joined on path. Same sample the runbook documents (1,417 x 16 = 22,672)."""
from pathlib import Path
import pandas as pd

RUN = Path(__file__).resolve().parents[1]
REPO = Path("/downloads/work/repo/experiments/16_cnn_reconstruction_sweep")
img = pd.read_csv(REPO / "manifest/images.csv")
gp = pd.read_csv(REPO / "splits/folds_patient_grouped.csv")[["path", "fold"]].rename(columns={"fold": "fold_grouped"})
rn = pd.read_csv(REPO / "splits/folds_slice_random.csv")[["path", "fold"]].rename(columns={"fold": "fold_random"})
img = img.sort_values(["subject", "session", "series", "slice"]).reset_index(drop=True)
img["pos"] = img.groupby(["subject", "session", "series"]).cumcount()
s = img[img["pos"] % 4 == 0].drop(columns=["pos"]).copy()
s = s.merge(gp, on="path", how="left").merge(rn, on="path", how="left")
s = s.sort_values(["subject", "session", "series", "slice"]).reset_index(drop=True)
s.to_csv(RUN / "manifest/sample.csv", index=False)
print("sample", len(s), "series", s.groupby(["subject","session","series"]).ngroups,
      "per-series", s.groupby(["subject","session","series"]).size().value_counts().to_dict())
print("class slices", s["class"].value_counts().reindex(["non_demented","very_mild","mild","moderate"]).to_dict())
print("fold_grouped", s["fold_grouped"].value_counts().sort_index().to_dict())
print("fold_random", s["fold_random"].value_counts().sort_index().to_dict())
