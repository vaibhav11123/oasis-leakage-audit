#!/usr/bin/env python3
"""Check research/gate_wronglabel_20261213 against its spec, and fail on any drift.

The declared values are the sweep's own cells. Two things the table cannot say are checked
as extras: the rerun wrote byte-identical outputs, and the reproduction's printed block is
the delivered one. Both are read from `delivered/`, so neither needs a data root.

    python3 research/gate_wronglabel_20261213/verify.py
"""
from __future__ import annotations

import filecmp
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402


def rerun_is_identical(probe_dir, config):
    # The per-subject score file is withheld from the repository, so the rerun's copy of it
    # is withheld too and cannot be compared here. The four pairs below are the rest of the
    # rerun, and the sweep is the one that carries the numbers.
    pairs = [("delivered/gate_results.json", "delivered/rerun_out/gate_results.json"),
             ("delivered/config.json", "delivered/rerun_out/config.json"),
             ("delivered/manifest.csv", "delivered/rerun_out/manifest.csv"),
             ("delivered/reproduction/output.txt", "delivered/reproduction/output_rerun.txt")]
    for a, b in pairs:
        pa, pb = os.path.join(probe_dir, a), os.path.join(probe_dir, b)
        if not (os.path.exists(pa) and os.path.exists(pb)):
            raise AssertionError("missing %s or %s" % (a, b))
        if not filecmp.cmp(pa, pb, shallow=False):
            raise AssertionError("%s and %s differ" % (a, b))
    return "%d file pairs byte-identical" % len(pairs)


def reproduction_block_is_delivered(probe_dir, config):
    """The MAIN block of output.txt must equal the block kept in main_block.txt."""
    out = os.path.join(probe_dir, "delivered", "reproduction", "output.txt")
    blk = os.path.join(probe_dir, "delivered", "reproduction", "main_block.txt")
    with open(out, encoding="utf-8") as fh:
        text = fh.read()
    with open(blk, encoding="utf-8") as fh:
        block = fh.read()
    head = block.split("== POSITIVE CONTROL")[0].rstrip("\n")
    if head not in text:
        raise AssertionError("main_block.txt is not the MAIN block of output.txt")
    if "mlp {'d3m': 0.956" not in text or "'diff': 0.954" not in text:
        raise AssertionError("the reproduction's MLP cells are not the delivered ones")
    return "MAIN block found, MLP d3m 0.956 diff 0.954"


EXTRA = [
    ("the rerun is byte-identical to the sweep", rerun_is_identical),
    ("the reproduction block is the delivered one", reproduction_block_is_delivered),
]


if __name__ == "__main__":
    sys.exit(run_verify(HERE, EXTRA))
