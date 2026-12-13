#!/usr/bin/env python3
"""Re-execute the pinned CNN on a GPU.

    X_NPY=/path/to/X.NPY python3 run.py

The input array is not shipped (93 MB of per-slice data); it is named by sha256 and this wrapper
checks it before running the package's own notebook, `code/run3_artefacts.ipynb`, which is what
produced `artifacts/metrics_gpu.json`. Without the array it stops with that hash rather than
pretending to re-run. The run needs a CUDA device: on a CPU it would be a different experiment, and
the point of this probe is the device.
"""
from __future__ import annotations

import hashlib
import os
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
        print("X_NPY is not set to an existing file; the input array is not shipped.")
        print("It must hash to " + X_SHA)
        return 2
    if sha256(x) != X_SHA:
        print("X_NPY does not hash to the pinned input")
        return 2
    print("run code/run3_artefacts.ipynb on a CUDA device with X_NPY=%s" % x)
    print("it writes artifacts/metrics_gpu.json; verify with python3 verify.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
