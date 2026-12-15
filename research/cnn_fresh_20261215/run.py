#!/usr/bin/env python3
"""The probe's entry point: `--stage fit` runs FIT, `--stage score` runs SCORE.

    python3 research/cnn_fresh_20261215/run.py --stage fit   --work DIR [--zip ZIP]
    python3 research/cnn_fresh_20261215/run.py --stage score --work DIR [--out results/table.json]

FIT and SCORE are separate files on purpose, so a reviewer can see that the second one cannot fit
anything: `score.py` imports no torch and reads no image. This wrapper only forwards.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

ap = argparse.ArgumentParser()
ap.add_argument("--stage", required=True, choices=("fit", "score", "fold-metrics", "self-test"))
ap.add_argument("--work")
ap.add_argument("--zip")
ap.add_argument("--out")
ap.add_argument("--arms")
ap.add_argument("--folds")
ap.add_argument("--budget")
rest, _ = ap.parse_known_args()

if rest.stage == "fit":
    cmd = [sys.executable, HERE / "fit.py", "--work", rest.work]
    for flag, value in (("--zip", rest.zip), ("--arms", rest.arms), ("--folds", rest.folds),
                        ("--budget", rest.budget)):
        if value:
            cmd += [flag, value]
elif rest.stage == "self-test":
    cmd = [sys.executable, HERE / "score.py", "--self-test"]
else:
    cmd = [sys.executable, HERE / "score.py", "--work", rest.work]
    if rest.stage == "fold-metrics":
        cmd.append("--fold-metrics")
    if rest.out:
        cmd += ["--out", rest.out]
sys.exit(subprocess.run(cmd).returncode)
