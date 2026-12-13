#!/usr/bin/env python3
"""Check research/oasis_starter_notebook_20261212 against its spec."""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402


def cell_is_image_level(probe_dir, config):
    """The quoted cell splits df with no subject column and at seed 0."""
    src = open(os.path.join(probe_dir, "make_splits_cell.py"), encoding="utf-8").read()
    for token in ("test_size=0.15", "0.15 / 0.85", "random_state=seed", "SEED = 0",
                  'stratify=df["y"]'):
        if token not in src:
            raise ValueError("the quoted cell no longer contains %r" % token)
    body = src[src.index("def make_splits"):src.index("return train")]
    if "subject" in body or "group" in body:
        raise ValueError("the split function now uses a subject or group column")
    return "image-level, seed 0, 0.15 and 0.15/0.85"


EXTRA = [("the quoted cell is the naive image-level split", cell_is_image_level)]


if __name__ == "__main__":
    sys.exit(run_verify(HERE, EXTRA))
