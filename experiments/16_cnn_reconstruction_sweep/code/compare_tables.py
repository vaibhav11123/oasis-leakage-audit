#!/usr/bin/env python3
"""Compare a regenerated all_combinations.csv against the shipped reference.

The shipped per-slice exports are float16 (the only way to keep 125 fits inside a
shippable archive), so a table recomputed from them can differ in the last digits of a
slice-level cell when two slice probabilities were near a tie. Subject-level cells are
argmax-stable and must match exactly; slice-level cells are accepted within 1e-3 and the
observed difference is printed either way.
"""
import sys
from pathlib import Path

import pandas as pd

ref = Path(sys.argv[1]) / "all_combinations.csv"
new = Path(sys.argv[2]) / "all_combinations.csv"
a, b = pd.read_csv(ref), pd.read_csv(new)
key = ["factor", "population", "seed", "epochs", "capacity", "aggregation"]
if len(a) != len(b):
    print(f"MISMATCH: {len(a)} reference rows vs {len(b)} regenerated"); sys.exit(1)
a = a.sort_values(key).reset_index(drop=True)
b = b.sort_values(key).reset_index(drop=True)
if (a[key].astype(str).values != b[key].astype(str).values).any():
    print("MISMATCH: combination keys differ"); sys.exit(1)

subject_cols = [c for c in a.columns if c.startswith(("random_", "grouped_"))
                and not c.startswith(("random_pred", "grouped_pred"))
                and "slice" not in c and a[c].dtype.kind in "fi"]
slice_cols = [c for c in a.columns if c.startswith("slice_")]
ds = (a[subject_cols] - b[subject_cols]).abs().to_numpy().max()
dl = (a[slice_cols] - b[slice_cols]).abs().to_numpy().max()
print(f"rows {len(a)}; subject-level max abs difference {ds:.2e} over {len(subject_cols)} columns")
print(f"slice-level max abs difference {dl:.2e} over {len(slice_cols)} columns "
      f"(float16 exports, tolerance 1e-3)")
ok = ds < 1e-12 and dl < 1e-3
print("PASS: tables reproduce" if ok else "FAIL: tables differ")
sys.exit(0 if ok else 1)
