#!/usr/bin/env python3
"""Regenerate this probe's outputs.

This is a stub. Replace the body with the run, and keep three things:

- it reads every parameter from config.json, so the config is the only place a seed or a
  threshold is written down;
- it writes only the files named in config.json's `outputs`, under outputs/;
- it is deterministic: same inputs and same config, same bytes out.

    python3 research/{{NAME}}/run.py [--out DIR]

`make check` never runs this. It runs verify.py, which checks the outputs this wrote.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "outputs"))
    a = ap.parse_args()

    with open(os.path.join(HERE, "config.json"), encoding="utf-8") as fh:
        config = json.load(fh)

    data_root = os.environ.get(config["inputs"]["data_root"], "")
    if not data_root or not os.path.isdir(data_root):
        sys.exit("%s is not set to a staged data root; this probe needs the inputs its "
                 "config.json names" % config["inputs"]["data_root"])

    os.makedirs(a.out, exist_ok=True)
    # TODO: replace this block with the run.
    result = {"seed": config["params"]["seed"], "status": "stub, not a result"}
    with open(os.path.join(a.out, "result.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(result, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("wrote %s" % os.path.join(a.out, "result.json"))


if __name__ == "__main__":
    main()
