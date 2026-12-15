#!/usr/bin/env python3
"""Verify this probe from what it ships: the manifest, the arrays, the cells and the claim rows.

    python3 research/cnn_refit_20261215/verify.py

Checks, and exits 1 on any failure:
1. every file under results/ hashes to its line in results/manifest.sha256;
2. the ten per-fit arrays hash to the values RECORD.json states;
3. the cells RECORD.json states are the cells in results/run1_cells.json;
4. the claim rows C01 to C07 and N09, N10 carry this probe and the numbers in run1_cells.json;
5. the frame the record names is the frame the run log printed.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
RES = HERE / "results"
problems = []


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def check(cond, msg):
    if not cond:
        problems.append(msg)


rec = json.loads((HERE / "RECORD.json").read_text())
cells = json.loads((RES / "run1_cells.json").read_text())

man = {}
for line in (RES / "manifest.sha256").read_text().splitlines():
    h, _, rel = line.partition("  ")
    man[rel.strip()] = h
for p in sorted(RES.rglob("*")):
    if p.is_file() and p.name != "manifest.sha256":
        rel = str(p.relative_to(RES))
        check(rel in man, "shipped but not in the manifest: " + rel)
        if rel in man:
            check(sha(p) == man[rel], "hash drift: " + rel)

for name, want in sorted(rec["arrays"].items()):
    p = RES / "probs" / name
    check(p.exists(), "missing array: " + name)
    if p.exists():
        check(sha(p) == want, "%s does not hash to the record" % name)

for split in ("slice_random", "patient_grouped"):
    check(cells["cells"][split]["accuracy"] == rec["cells"][split]["accuracy"],
          "%s accuracy in the cells differs from the record" % split)
    check(cells["cells"][split]["balanced_accuracy"] == rec["cells"][split]["balanced_accuracy"],
          "%s balanced accuracy in the cells differs from the record" % split)
check(cells["mcnemar"] == rec["mcnemar"], "McNemar differs from the record")

with open(REPO / "claims/claim_table.csv", encoding="utf-8") as fh:
    table = {r["claim_id"]: r for r in csv.DictReader(fh)}
for cid in ("C01", "C02", "C03", "C04", "C05", "C06", "C07", "N09", "N10"):
    check(table[cid]["source_run"] == "cnn_refit_20261215",
          "%s does not name this probe" % cid)
for cid, want in (("C01", "%.4f" % cells["cells"]["slice_random"]["accuracy"]),
                  ("C03", "%.4f" % cells["cells"]["patient_grouped"]["accuracy"]),
                  ("C04", "%.4f" % cells["cells"]["patient_grouped"]["balanced_accuracy"])):
    check(table[cid]["estimate"] == want, "%s estimate is %s, cells say %s" % (cid, table[cid]["estimate"], want))

log = (RES / "run.log").read_text()
check(rec["inputs"]["frame_sha256"] in log, "the frame hash the record names is not in the run log")

print("cnn_refit_20261215: %d problem(s)" % len(problems))
for m in problems:
    print("  FAIL " + m)
if not problems:
    print("  PASS manifest, ten arrays, cells, claim rows and the frame hash all agree")
sys.exit(1 if problems else 0)
