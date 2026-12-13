#!/usr/bin/env python3
"""Reproduce this probe from the verified export, end to end.

Runs the tree's own pipeline rather than a copy of it: the manifest from the zip listing, the
fold generator, the every-fourth-slice decode, ten fits (five folds in each of the two splits),
the aggregate cells, then both attributions on every held-out slice. Writes the probe's three
output files.

    OASIS_ZIP=/path/to/imagesoasis.zip python3 run.py

About fifteen minutes on one CPU. The fits are resumable: each is checkpointed under
experiments/16_cnn_reconstruction_sweep/work/run1/state/ and a re-run continues from there.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parents[1] / "experiments" / "16_cnn_reconstruction_sweep"
CODE = EXP / "code"
WORK = EXP / "work" / "run1"
OUT = HERE / "outputs"


def run(*args, **kw):
    print("$", " ".join(str(a) for a in args), flush=True)
    subprocess.run([sys.executable, *[str(a) for a in args]], check=True, **kw)


def main() -> int:
    if not os.environ.get("OASIS_ZIP"):
        print("set OASIS_ZIP to the verified Kaggle export")
        return 2
    run(CODE / "manifest_from_zip.py")
    run(CODE / "run1_folds.py")
    run(CODE / "run1_prep.py", "110")
    for arm in ("random", "grouped"):
        for fold in range(5):
            run(CODE / "run1_fit.py", "--fold", fold, "--arm", arm, "--budget", "600")
    run(CODE / "run1_collect.py")
    for arm in ("random", "grouped"):
        run(CODE / "run1_saliency.py", "--arm", arm, "--out", WORK / ("saliency_%s.json" % arm))
    run(HERE / "linear_saturation.py", "--out", OUT / "linear_saturation.json")
    OUT.mkdir(parents=True, exist_ok=True)
    for arm in ("random", "grouped"):
        shutil.copyfile(WORK / ("saliency_%s.json" % arm), OUT / ("saliency_%s.json" % arm))
    import json
    cells = json.load(open(EXP / "results" / "run1_cells.json"))
    json.dump({"run": "cnn_saliency_20261213", "n_subjects": cells["n_subjects"],
               "slice_rows": cells["slice_rows"],
               "cells": {k: {"accuracy": cells["cells"][k]["accuracy"],
                             "balanced_accuracy": cells["cells"][k]["balanced_accuracy"]}
                         for k in cells["cells"]}},
              open(OUT / "cells.json", "w"), indent=1)
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
