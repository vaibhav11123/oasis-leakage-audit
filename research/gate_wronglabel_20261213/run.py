#!/usr/bin/env python3
"""Regenerate this probe from an empty root.

A wrapper, not a second implementation: the delivered `regenerate.sh` is the run, and this
adds the two things the repository needs from a probe entry point, which are a data root
that comes from the environment and a refusal when it is missing.

    python3 research/gate_wronglabel_20261213/run.py --target /path/to/empty-root

Needs network access, about 3.1 GB and about four minutes. `make check` never runs this.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "delivered", "regenerate.sh")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True, help="an empty directory to stage the run in")
    a = ap.parse_args()
    if not os.path.exists(SCRIPT):
        sys.exit("missing %s" % SCRIPT)
    os.makedirs(a.target, exist_ok=True)
    if os.listdir(a.target):
        sys.exit("%s is not empty; this run expects a fresh root" % a.target)
    env = dict(os.environ, OASIS_AUDIT_DATA_ROOT=os.path.abspath(a.target))
    print("staging in %s, then running the delivered regenerate.sh" % a.target)
    return subprocess.call(["bash", SCRIPT, os.path.abspath(a.target)], env=env)


if __name__ == "__main__":
    sys.exit(main())
