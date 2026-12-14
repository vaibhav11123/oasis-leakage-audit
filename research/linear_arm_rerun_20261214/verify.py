#!/usr/bin/env python3
"""Check research/linear_arm_rerun_20261214 against its spec, and fail on any drift.

Reads the `## Declared values` table in spec.md, resolves each value in the output file it
names, and compares at the precision the spec writes it. Also checks that every file under
delivered/ still has the sha256 pinned in config.json, so a delivered archive cannot be
edited in place.

    python3 research/linear_arm_rerun_20261214/verify.py    # exit 1 on any drift

Extra checks go in EXTRA: a list of (description, callable) pairs, where the callable takes
(probe_dir, config) and raises on failure.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402

EXTRA = []


if __name__ == "__main__":
    sys.exit(run_verify(HERE, EXTRA))
