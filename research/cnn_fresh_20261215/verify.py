#!/usr/bin/env python3
"""Verify this probe: the scorer's rejection cases always, the declared values once a run exists."""
from __future__ import annotations

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import probe_lib  # noqa: E402


def self_test(probe_dir, config):
    proc = subprocess.run([sys.executable, os.path.join(probe_dir, "score.py"), "--self-test"],
                          capture_output=True, text=True)
    if proc.returncode != 0:
        raise AssertionError("the scorer self-test fails: " + (proc.stdout + proc.stderr).strip())
    return proc.stdout.strip().splitlines()[-1]


def main():
    sys.exit(probe_lib.run_verify(HERE, extra=[("the scorer rejects what it must", self_test)]))


if __name__ == "__main__":
    main()
