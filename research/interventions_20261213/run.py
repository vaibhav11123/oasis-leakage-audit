#!/usr/bin/env python3
"""Regenerate this probe's three result files.

A wrapper around the delivered scripts: build the two feature sets, then run the three
modes. `variant.py` re-executes the delivered `exp2.py` up to the arm call with the feature
directory swapped, which is why `exp2.py` has to sit beside it.

    OASIS_AUDIT_DATA_ROOT=/path/to/root python3 research/interventions_20261213/run.py

Needs the staged volumes and no network. `make check` never runs this.
"""
from __future__ import annotations

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DELIVERED = os.path.join(HERE, "delivered")


def main():
    root = os.environ.get("OASIS_AUDIT_DATA_ROOT", "")
    if not root or not os.path.isdir(root):
        sys.exit("OASIS_AUDIT_DATA_ROOT is not set to a staged data root")
    if not os.path.exists(os.path.join(root, "out")):
        os.makedirs(os.path.join(root, "out"), exist_ok=True)
    env = dict(os.environ, OASIS_AUDIT_DATA_ROOT=os.path.abspath(root))
    steps = [
        [sys.executable, os.path.join(DELIVERED, "feat_v.py"), "bbox", "2000"],
        [sys.executable, os.path.join(DELIVERED, "feat_v.py"), "masked", "2000"],
        [sys.executable, os.path.join(DELIVERED, "variant.py"), "baseline"],
        [sys.executable, os.path.join(DELIVERED, "variant.py"), "bbox"],
        [sys.executable, os.path.join(DELIVERED, "variant.py"), "masked"],
    ]
    for cmd in steps:
        print("$ " + " ".join(cmd))
        rc = subprocess.call(cmd, env=env)
        if rc:
            return rc
    print("\nWrote results_variant_*.json into %s/out/. Compare against delivered/."
          % os.path.abspath(root))
    return 0


if __name__ == "__main__":
    sys.exit(main())
