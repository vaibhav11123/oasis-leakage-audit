#!/usr/bin/env python3
"""Check research/smoothing_crossover_20261213 against its spec, and fail on any drift.

Declared values are checked by `probe_lib` against the four outputs in `outputs/`. The extra
checks assert what a value table cannot say:

- that the six claim rows this probe re-measures still say what the probe found, so a silent
  edit of `claims/claim_table.csv` fails here rather than passing quietly;
- that the four scripts the run called are still the ones pinned in `config.json`, so the
  numbers cannot have come from a different analysis;
- that the sigma-4 AUROC cost is larger than the sigma-6 cost on both representations, which is
  the ordering V03 and V04 depend on;
- that the withdrawn 0.343 endpoint is not what the arms give.

    python3 research/smoothing_crossover_20261213/verify.py    # exit 1 on any drift
"""
from __future__ import annotations

import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify, sha256  # noqa: E402

import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location("sc_run", os.path.join(HERE, "run.py"))
_run = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_run)


def load(name):
    with open(os.path.join(HERE, "outputs", name), encoding="utf-8") as fh:
        return json.load(fh)


def rows():
    with open(os.path.join(ROOT, "claims", "claim_table.csv"), newline="",
              encoding="utf-8") as fh:
        return {r["claim_id"]: r for r in csv.DictReader(fh)}


def six_rows_still_reproduce(probe_dir, config):
    claims = load("claim_rows.json")
    table = rows()
    for cid, result in sorted(claims.items()):
        if result["verdict"] != "reproduced":
            raise ValueError("%s is recorded as %r" % (cid, result["verdict"]))
        row = table[cid]
        for clause in result["clauses"]:
            if "key" not in clause:
                continue
            tokens = _run.claim_tokens(row[clause["field"]])
            if clause["index"] >= len(tokens) or tokens[clause["index"]] != clause["claimed"]:
                raise ValueError("%s no longer writes %r in its %s"
                                 % (cid, clause["claimed"], clause["field"]))
    return "six rows, %d scored clauses, every one at the value the table writes" % sum(
        len([c for c in r["clauses"] if "key" in c]) for r in claims.values())


def code_is_the_pinned_code(probe_dir, config):
    pins = config["params"]["code_sha256"]
    for rel, want in sorted(pins.items()):
        got = sha256(os.path.join(ROOT, rel))
        if got != want:
            raise ValueError("%s changed: %s" % (rel, got))
    return "4 scripts unchanged"


def sigma4_costs_more_than_sigma6(probe_dir, config):
    boot = load("boot.json")
    route = load("route_a.json")
    for node, where in ((boot, "boot"), (route, "route_a")):
        for rep in ("interior", "full"):
            four = abs(node["%s_4" % rep]["d_auc"])
            six = abs(node["%s_6" % rep]["d_auc"])
            if not four > six:
                raise ValueError("%s %s: sigma 4 cost %r is not larger than sigma 6 %r"
                                 % (where, rep, four, six))
    return "boot and route_a, both representations: |dAUC| larger at sigma 4"


def the_withdrawn_endpoint_is_not_what_the_arms_give(probe_dir, config):
    arms = load("arms.json")
    value = round(arms["full.blur8"]["transfer_w"], 3)
    if value != 0.411:
        raise ValueError("full-frame transfer at sigma 8 is now %r, not 0.411" % value)
    if value == 0.343:
        raise ValueError("the arms now give the withdrawn 0.343 endpoint")
    return "full-frame sigma-8 transfer %.3f, so 0.411 and not the withdrawn 0.343" % value


EXTRA = [
    ("the six claim rows still say what this probe found", six_rows_still_reproduce),
    ("the run called the four pinned scripts", code_is_the_pinned_code),
    ("the sigma-4 AUROC cost is larger than the sigma-6 cost on both representations",
     sigma4_costs_more_than_sigma6),
    ("the withdrawn 0.343 endpoint is not what the arms give",
     the_withdrawn_endpoint_is_not_what_the_arms_give),
]


if __name__ == "__main__":
    sys.exit(run_verify(HERE, EXTRA))
