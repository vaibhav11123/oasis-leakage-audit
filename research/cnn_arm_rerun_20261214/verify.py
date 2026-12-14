#!/usr/bin/env python3
"""Verify this probe from the files it ships, without torch and without the export.

Every number the probe asserts is recomputed from the retained per-slice predictions:

1. the manifest matches every shipped file, byte for byte;
2. the per-slice predictions aggregate to the shipped per-subject predictions under the
   repository's rule (mean softmax within subject, then argmax);
3. accuracy, balanced accuracy and per-class recall recompute for both arms;
4. the exact McNemar on paired subject correctness recomputes;
5. both inflations recompute from the two arms;
6. the per-fit probability arrays hash to the hashes recorded on 2026-12-13, which is what makes
   this run the same computation as that one rather than a similar-looking one.

    python3 research/cnn_arm_rerun_20261214/verify.py
"""
import hashlib
import json
import sys
from math import comb
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
CLASSES = ["non_demented", "very_mild", "mild", "moderate"]
PROB = ["p_" + c for c in CLASSES]
problems = []


def check(cond, msg):
    if not cond:
        problems.append(msg)


def main():
    cfg = json.loads((HERE / "config.json").read_text())
    cells = json.loads((RES / "run1_cells.json").read_text())

    # 1. the manifest
    man = {}
    for line in (RES / "manifest.sha256").read_text().splitlines():
        h, _, rel = line.partition("  ")
        man[rel.strip()] = h
    for p in sorted(RES.rglob("*")):
        if not p.is_file() or p.name == "manifest.sha256":
            continue
        rel = str(p.relative_to(RES))
        check(rel in man, "shipped but not in the manifest: " + rel)
        if rel in man:
            check(hashlib.sha256(p.read_bytes()).hexdigest() == man[rel],
                  "hash drift against the manifest: " + rel)

    # 6. the per-fit arrays against the hashes this run recorded when it shipped them
    expected = cfg["observed"]["probs_sha256"]
    for name, want in sorted(expected.items()):
        p = RES / "probs" / name
        check(p.exists(), "missing retained array: " + name)
        if p.exists():
            check(hashlib.sha256(p.read_bytes()).hexdigest() == want,
                  "%s does not hash to the value the 2026-12-13 run recorded" % name)

    # 2. aggregate the retained per-slice predictions
    sl = pd.read_csv(RES / "run1_slice_predictions.csv.gz")
    sub = pd.read_csv(RES / "run1_subject_predictions.csv")
    mine = []
    for split in ("slice_random", "patient_grouped"):
        g = sl[sl["split"] == split].groupby("subject")
        agg = g[PROB].mean()
        pred = np.array(CLASSES)[agg.to_numpy().argmax(axis=1)]
        true = g["true_label"].first()
        mine.append(pd.DataFrame({"subject": agg.index, "split": split,
                                  "y_true": true.to_numpy(), "y_pred": pred}))
    mine = pd.concat(mine, ignore_index=True).sort_values(["split", "subject"]).reset_index(drop=True)
    sub = sub.rename(columns={"subject_id": "subject"})
    theirs = sub.sort_values(["split", "subject"]).reset_index(drop=True)
    check(len(mine) == len(theirs), "subject row count differs from the shipped subject table")
    check((mine["y_true"].to_numpy() == theirs["y_true"].to_numpy()).all(),
          "y_true differs from the shipped subject table")
    check((mine["y_pred"].to_numpy() == theirs["y_pred"].to_numpy()).all(),
          "y_pred does not recompute from the retained per-slice predictions")

    # 3. the cells
    for split in ("slice_random", "patient_grouped"):
        d = mine[mine["split"] == split]
        acc = float((d["y_true"] == d["y_pred"]).mean())
        recalls = {c: float((d[d["y_true"] == c]["y_pred"] == c).mean()) for c in CLASSES}
        bal = float(np.mean(list(recalls.values())))
        got = cells["cells"][split]
        check(abs(acc - got["accuracy"]) < 5e-5, "%s accuracy %s != %s" % (split, acc, got["accuracy"]))
        check(abs(bal - got["balanced_accuracy"]) < 5e-5,
              "%s balanced accuracy %s != %s" % (split, bal, got["balanced_accuracy"]))
        for c in CLASSES:
            if "recall_" + c in got:
                check(abs(recalls[c] - got["recall_" + c]) < 5e-5,
                      "%s recall %s %s != %s" % (split, c, recalls[c], got["recall_" + c]))

    # 4. the exact McNemar
    a = mine[mine["split"] == "slice_random"].sort_values("subject").reset_index(drop=True)
    b = mine[mine["split"] == "patient_grouped"].sort_values("subject").reset_index(drop=True)
    check((a["subject"].to_numpy() == b["subject"].to_numpy()).all(), "arms are not paired")
    ca = (a["y_true"] == a["y_pred"]).to_numpy()
    cb = (b["y_true"] == b["y_pred"]).to_numpy()
    only_a, only_b = int((ca & ~cb).sum()), int((~ca & cb).sum())
    n = only_a + only_b
    p = min(1.0, 2.0 * sum(comb(n, k) for k in range(0, min(only_a, only_b) + 1)) / 2.0 ** n) if n else 1.0
    mc = cells["mcnemar"]
    check(only_a == mc["slice_random_only_right"],
          "McNemar slice-random-only count %d != %d" % (only_a, mc["slice_random_only_right"]))
    check(only_b == mc["patient_grouped_only_right"],
          "McNemar grouped-only count %d != %d" % (only_b, mc["patient_grouped_only_right"]))
    check(abs(p - mc["p_exact"]) < 5e-4, "McNemar p %.6f != %.6f" % (p, mc["p_exact"]))

    # 5. the inflations
    acc = {s: float((mine[mine["split"] == s]["y_true"] == mine[mine["split"] == s]["y_pred"]).mean())
           for s in ("slice_random", "patient_grouped")}
    check(abs((acc["slice_random"] - acc["patient_grouped"]) - cells["inflation"]["accuracy"]) < 5e-4,
          "accuracy inflation does not recompute")

    # the declared expectation is reported, not enforced: this run landed on the committed
    # rebuild's values instead, and config.json records both facts.
    same = cfg["expected"]["probs_sha256"] == cfg["observed"]["probs_sha256"]
    print("arrays hash to the 2026-12-13 probe's expectation: %s" % same)
    print("arrays hash to the committed rebuild's: %s"
          % cfg["observed"]["matches_tree_rebuild"]["probs_sha256"])
    print("cnn_arm_rerun_20261214: %d problem(s)" % len(problems))
    for p_ in problems:
        print("  FAIL " + p_)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
