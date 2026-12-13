#!/usr/bin/env python3
"""Side-by-side of the CPU and GPU runs of the same pinned recipe."""
import json, sys
from pathlib import Path
a = json.load(open(Path(sys.argv[1])/"artifacts/metrics.json"))
b = json.load(open(Path(sys.argv[2])/"artifacts/metrics.json"))
rows = []
for arm in ("random", "grouped"):
    for k in ("accuracy", "balanced_accuracy"):
        rows.append((arm, k, round(a["cells"][arm][k], 4), round(b["cells"][arm][k], 4),
                     round(b["cells"][arm][k] - a["cells"][arm][k], 4)))
    for c in ("non_demented", "very_mild", "mild", "moderate"):
        rows.append((arm, "recall_" + c, round(a["cells"][arm]["recall_" + c], 4),
                     round(b["cells"][arm]["recall_" + c], 4),
                     round(b["cells"][arm]["recall_" + c] - a["cells"][arm]["recall_" + c], 4)))
for k in ("accuracy_points", "balanced_points"):
    rows.append(("both", "inflation_" + k, a["inflation"][k], b["inflation"][k], round(b["inflation"][k] - a["inflation"][k], 2)))
print(f"{'arm':8s} {'quantity':22s} {'CPU':>8s} {'GPU':>8s} {'GPU-CPU':>9s}")
for r in rows:
    print(f"{r[0]:8s} {r[1]:22s} {r[2]:8} {r[3]:8} {r[4]:9}")
agree = all(abs(r[4]) < 1e-9 for r in rows)
print("\nidentical:", agree)
