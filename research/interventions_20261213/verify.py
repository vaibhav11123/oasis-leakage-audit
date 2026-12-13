#!/usr/bin/env python3
"""Check research/interventions_20261213 against its spec, and fail on any drift.

The table covers the baseline column and both variant columns. One thing it cannot say is
checked as an extra: the baseline column agrees with the gate sweep's own cells, which is the
independent reconstruction the delivered README claims. The check is skipped, with a note,
when the gate probe is not in the tree.

    python3 research/interventions_20261213/verify.py
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402

GATE = os.path.join(os.path.dirname(HERE), "gate_wronglabel_20261213",
                    "delivered", "gate_results.json")
# readout here -> readout in the gate sweep
PAIRS = {"1nn": "1nn", "5nn": "5nn", "centroid": "centroid", "logistic": "logistic",
         "mlp": "mlp64"}


def baseline_agrees_with_gate(probe_dir, config):
    if not os.path.exists(GATE):
        return "gate probe absent, cross-check skipped"
    with open(os.path.join(probe_dir, "delivered", "results_variant_baseline.json"),
              encoding="utf-8") as fh:
        base = json.load(fh)
    with open(GATE, encoding="utf-8") as fh:
        gate = json.load(fh)
    for here, there in PAIRS.items():
        if abs(base[here]["diff"] - gate[there]["pull"]) > 1e-4:
            raise AssertionError("%s baseline %r, gate %s %r"
                                 % (here, base[here]["diff"], there, gate[there]["pull"]))
        if abs(base[here]["adopt_t"] - gate[there]["adoption_65"]) > 1e-4:
            raise AssertionError("%s adoption baseline %r, gate %r"
                                 % (here, base[here]["adopt_t"], gate[there]["adoption_65"]))
    return "%d readouts agree with the gate sweep to 1e-4" % len(PAIRS)


EXTRA = [("the baseline column is the gate sweep's cells", baseline_agrees_with_gate)]


if __name__ == "__main__":
    sys.exit(run_verify(HERE, EXTRA))
