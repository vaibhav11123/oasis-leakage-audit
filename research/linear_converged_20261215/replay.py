#!/usr/bin/env python3
"""Replay the converged linear cells from the authorised bundle, in one command, and say what matched.

This is a score replay: it reads the ten retained per-fold probability arrays and the fold manifests,
fits nothing, and re-derives the four cells, the per-class counts, the paired intervals and the
McNemar pairing. It is not a refit, and it says so in its own output.

    python3 research/linear_converged_20261215/replay.py --bundle /path/to/state1000_and_score_inputs.tgz

The bundle is not in this repository: it holds per-slice probabilities keyed to OASIS subject ids, and
it travels with the authorised inputs rather than in Git. Its sha256 is checked before anything runs.

Writes `results/replay_receipt.json` and prints the receipt.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BUNDLE_SHA = "8c7d080bfba39e94b2d101358a61d0b11a0f3cdcb0d6e7e8281e9c5c376c5764"


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--out", default=os.path.join(HERE, "results", "replay_receipt.json"))
    a = ap.parse_args()

    got = sha(a.bundle)
    if got != BUNDLE_SHA:
        sys.exit("replay: the bundle hashes to %s, not the recorded %s" % (got, BUNDLE_SHA))

    work = tempfile.mkdtemp(prefix="linear-replay-")
    try:
        with tarfile.open(a.bundle) as tf:
            tf.extractall(work)
        root = os.path.join(work, "linear_converged_score_inputs")
        state = os.path.join(root, "state1000")
        out = os.path.join(work, "results_converged")
        commands = []
        for cmd in ([sys.executable, os.path.join(HERE, "run.py"), "check", "--state", state,
                     "--max-iter", "1000"],
                    [sys.executable, os.path.join(HERE, "score.py"), "--work", root,
                     "--state", state, "--out", out]):
            p = subprocess.run(cmd, capture_output=True, text=True)
            commands.append({"command": " ".join(os.path.basename(c) if i == 1 else c
                                                  for i, c in enumerate(cmd)),
                             "exit": p.returncode})
            if p.returncode != 0:
                sys.exit("replay: %s failed\n%s" % (cmd[1], p.stderr[-800:]))

        replayed = json.load(open(os.path.join(out, "cells.json"), encoding="utf-8"))
        recorded = json.load(open(os.path.join(HERE, "results", "cells.json"), encoding="utf-8"))
        boot_new = json.load(open(os.path.join(out, "bootstrap.json"), encoding="utf-8"))
        boot_old = json.load(open(os.path.join(HERE, "results", "bootstrap.json"), encoding="utf-8"))

        diffs = []

        def walk(x, y, path=""):
            if isinstance(x, dict) and isinstance(y, dict):
                for k in sorted(set(x) | set(y)):
                    if k not in x or k not in y:
                        diffs.append("%s/%s missing on one side" % (path, k))
                    else:
                        walk(x[k], y[k], path + "/" + k)
            elif isinstance(x, list) and isinstance(y, list):
                if len(x) != len(y):
                    diffs.append(path + " length")
                else:
                    for i, (u, v) in enumerate(zip(x, y)):
                        walk(u, v, path + "[%d]" % i)
            elif isinstance(x, (int, float)) and isinstance(y, (int, float)):
                if abs(x - y) > 1e-12:
                    diffs.append("%s %r vs %r" % (path, x, y))
            elif x != y:
                diffs.append("%s %r vs %r" % (path, x, y))

        walk(replayed, recorded, "cells")
        walk(boot_new, boot_old, "bootstrap")

        receipt = {
            "what": "score replay of the converged linear run from the authorised bundle; fits nothing",
            "bundle": {"sha256": got, "verified": True},
            "commands": commands,
            "environment": {"python": platform.python_version(), "platform": platform.platform()},
            "compared": ["cells", "bootstrap"],
            "differences": len(diffs),
            "first_differences": diffs[:5],
            "refit": "not run: a refit needs the export build recipe and the ten fits, and this is a "
                     "score replay of retained predictions",
        }
        os.makedirs(os.path.dirname(a.out), exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(receipt, indent=1) + "\n")
        print(json.dumps(receipt, indent=1))
        return 0 if not diffs else 1
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
