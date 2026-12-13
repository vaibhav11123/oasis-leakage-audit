#!/usr/bin/env python3
"""Re-execute the instrumented pinned CNN on both arms.

    X_NPY=/path/to/X.NPY python3 run.py

The input array is not shipped: it is every fourth slice of the verified Kaggle export, 22,672 of
them, and it is named here by sha256 rather than carried in the tree. This wrapper checks that hash
and then runs the package's own code, `code/instr_fit.py` per fold per arm followed by
`code/score_run.py`, which is what produced `artifacts/metrics.json`. Without the array it stops
with that message rather than pretending to re-run.

Two things this wrapper does not do: it does not re-download the export, and it does not rebuild
the folds. Both come from `scripts/make_splits.py` at seed 20261212 and are recorded in the ten
`meta.json` files.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
X_SHA = "df8dcfff80667b1eef38cc841f6ecd614cedbec4950d2804421ac6eed8952e76"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    x = os.environ.get("X_NPY")
    if not x or not os.path.exists(x):
        print("X_NPY is not set to an existing file: the input array is not shipped with this tree,")
        print("and the run needs it. The hash it must have is")
        print("  " + X_SHA)
        return 2
    got = sha256(x)
    if got != X_SHA:
        print("X_NPY does not hash to the pinned input: %s" % got)
        return 2
    for arm in ("random", "grouped"):
        for fold in range(5):
            subprocess.run([sys.executable, os.path.join(HERE, "code", "instr_fit.py"),
                            "--x", x, "--arm", arm, "--fold", str(fold)], check=True)
    subprocess.run([sys.executable, os.path.join(HERE, "code", "score_run.py")], check=True)
    print("wrote artifacts/metrics.json; verify with python3 verify.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
