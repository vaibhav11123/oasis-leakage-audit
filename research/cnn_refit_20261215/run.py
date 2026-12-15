#!/usr/bin/env python3
"""Rerun the refit: the repository's own runner, with the frame check and the checkpoint guard.

    python3 research/cnn_refit_20261215/run.py --zip /path/to/imagesoasis.zip --work /tmp/refit

This delegates to research/cnn_arm_rerun_20261214/run.py, which copies the repository's pipeline into
the work directory and runs it unmodified. The two additions this probe carries live in that pipeline
now: code/frame_check.py prints the row count and the hash of the frame actually loaded before any
fit, and code/run1_fit.py refuses to start from an existing checkpoint without --resume.
"""
import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNNER = HERE.parent / "cnn_arm_rerun_20261214" / "run.py"

ap = argparse.ArgumentParser()
ap.add_argument("--zip", required=True)
ap.add_argument("--work", required=True)
ap.add_argument("--budget", default="600")
a = ap.parse_args()
sys.exit(subprocess.run([sys.executable, str(RUNNER), "--zip", a.zip, "--work", a.work,
                         "--stage", "all", "--budget", a.budget]).returncode)
