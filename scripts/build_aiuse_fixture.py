#!/usr/bin/env python3
"""Build the fixture the AI-use assertion runs against, from the repository's own code.

    python3 scripts/build_aiuse_fixture.py --out /tmp/aiuse-fixture

The assertion it serves: the fit stage must refuse to start from an existing checkpoint unless
`--resume` is passed, because a fit that silently continues from a leftover checkpoint agrees with
itself. That is the failure the AI-use note names, and it is only a real assertion if it runs
somewhere other than the machine it was written on.

So the fixture is built here rather than committed as a blob: eight 64x64 slices and an index with
the two fold columns, then one short fit of the repository's own `run1_fit.py` at a 0.1 s budget,
which leaves a genuine checkpoint behind. Nothing is fabricated - if the fit stage does not produce
a checkpoint, this script fails.

Requires numpy and torch, the same two the fit stage itself needs.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIT = ROOT / "experiments/16_cnn_reconstruction_sweep/code/run1_fit.py"
N_ROWS = 8


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/tmp/aiuse-fixture")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        shutil.rmtree(out)
    (out / "code").mkdir(parents=True)
    (out / "work/run1/state").mkdir(parents=True)
    shutil.copy2(FIT, out / "code/run1_fit.py")

    import numpy as np
    rng = np.random.RandomState(7)
    X = rng.randint(0, 256, size=(N_ROWS, 64, 64), dtype=np.uint8)
    np.save(out / "work/X.npy", X)
    np.savez(out / "work/idx.npz",
             y=np.array([0, 1, 2, 3, 0, 1, 2, 3], dtype=np.int64),
             fold_random=np.array([0, 1, 2, 3, 4, 0, 1, 2], dtype=np.int64),
             fold_grouped=np.array([0, 1, 2, 3, 4, 0, 1, 2], dtype=np.int64))

    r = subprocess.run([sys.executable, "code/run1_fit.py", "--fold", "0", "--arm", "random",
                        "--budget", "0.1"], cwd=out, capture_output=True, text=True)
    ck = out / "work/run1/state/random_0.pt"
    if not ck.exists():
        sys.exit("build_aiuse_fixture: the fit stage wrote no checkpoint, so there is nothing to "
                 "refuse; stdout %r stderr %r" % (r.stdout[-400:], r.stderr[-400:]))
    total = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    print("fixture at %s: %d files, %.0f KB, checkpoint %s" % (
        out, sum(1 for p in out.rglob("*") if p.is_file()), total / 1024, ck.name))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
