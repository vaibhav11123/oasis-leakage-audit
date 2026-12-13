#!/usr/bin/env python3
"""Re-run the ten fits of this probe on a staged export.

    OASIS_ZIP=/path/to/imagesoasis.zip python3 research/cnn_rerun_20261213/run.py --work DIR

Runs the repository's own code, unmodified: manifest_from_zip.py, run1_folds.py,
run1_prep.py, then run1_fit.py for 2 arms x 5 folds at 3 epochs, then run1_collect.py.
It needs torch. The ten fits took 11 minutes on one CPU at about 65 s each.
"""
import argparse, os, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SRC = REPO / "experiments/16_cnn_reconstruction_sweep"

ap = argparse.ArgumentParser()
ap.add_argument("--work", help="scratch directory; a copy of the run folder is built here")
ap.add_argument("--zip", default=os.environ.get("OASIS_ZIP"), help="the Kaggle export")
a = ap.parse_args()
if not a.zip or not Path(a.zip).exists():
    sys.exit("set OASIS_ZIP or pass --zip")
work = Path(a.work or tempfile.mkdtemp(prefix="cnn-rerun-"))
work.mkdir(parents=True, exist_ok=True)
if not (work / "code/run1_fit.py").exists():
    shutil.copytree(SRC, work, dirs_exist_ok=True)
env = dict(os.environ, OASIS_ZIP=str(a.zip))
def run(cmd, cwd=work):
    print("+", " ".join(map(str, cmd)), flush=True)
    subprocess.run([sys.executable] + [str(c) for c in cmd], cwd=cwd, env=env, check=True)
run(["code/manifest_from_zip.py"])
run(["code/run1_folds.py"])
run(["code/run1_prep.py", "600"])
for arm in ("random", "grouped"):
    for f in range(5):
        run(["code/run1_fit.py", "--fold", str(f), "--arm", arm, "--budget", "600"])
run(["run1_collect.py"], cwd=work / "code")
print("results in", work / "results/run1_cells.json")
