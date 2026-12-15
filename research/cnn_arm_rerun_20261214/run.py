#!/usr/bin/env python3
"""Re-run the from-scratch CNN arm and retain everything a reviewer needs.

    python3 research/cnn_arm_rerun_20261214/run.py --zip /path/to/imagesoasis.zip --work DIR

Runs the repository's own code, unmodified: experiments/16_cnn_reconstruction_sweep's
manifest_from_zip.py, run1_folds.py, run1_prep.py, then run1_fit.py for 2 arms x 5 folds at three
epochs, then run1_collect.py. It needs torch and takes about half an hour on one CPU.

Where the 2026-12-13 probe hashed its per-fit arrays and shipped only the hashes, this one copies
the fitted state, the per-fit probabilities, the per-slice and per-subject predictions, the cells,
the log and the exact command into results/, so every number the probe asserts can be recomputed
from this tree alone.
"""
import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SRC = REPO / "experiments/16_cnn_reconstruction_sweep"
OUT = HERE / "results"

ap = argparse.ArgumentParser()
ap.add_argument("--work", required=True, help="scratch directory for the run")
ap.add_argument("--zip", default=os.environ.get("OASIS_ZIP"), help="the Kaggle export")
ap.add_argument("--budget", default="600", help="wall-clock seconds per fit call")
ap.add_argument("--stage", default="all", choices=("all", "fit", "retain"),
                help="all runs every stage; fit and retain let a slow box run the fits in chunks, "
                     "which is how this probe was run on one CPU under a wall-clock cap")
a = ap.parse_args()
if not a.zip or not Path(a.zip).exists():
    sys.exit("pass --zip or set OASIS_ZIP")
work = Path(a.work).resolve()
work.mkdir(parents=True, exist_ok=True)
OUT.mkdir(exist_ok=True)

if not (work / "code/run1_fit.py").exists():
    shutil.copytree(SRC, work, dirs_exist_ok=True)
env = dict(os.environ, OASIS_ZIP=str(Path(a.zip).resolve()))
log = open(OUT / "run.log", "a", buffering=1)
log.write("\n== invocation %s stage=%s budget=%s\n"
          % (time.strftime("%Y-%m-%dT%H:%M:%S%z"), a.stage, a.budget))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


zip_sha = sha256_file(Path(a.zip).resolve())
route = "data route: %s  sha256 %s" % (Path(a.zip).resolve(), zip_sha)
print(route, flush=True)
log.write(route + "\n")


def run(cmd, cwd=work):
    line = "+ " + " ".join(map(str, cmd))
    print(line, flush=True)
    log.write(line + "\n")
    subprocess.run([sys.executable] + [str(c) for c in cmd], cwd=work, env=env, check=True,
                   stdout=log, stderr=subprocess.STDOUT)


started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
state = work / "work/run1/state"
if a.stage in ("all", "fit"):
    if not (state / "probs_random_4.npz").exists() and a.stage == "all":
        run(["code/manifest_from_zip.py"])
        run(["code/run1_folds.py"])
        for _ in range(20):
            run(["code/run1_prep.py", a.budget])
            if (work / "work/idx.npz").exists():
                break
        else:
            sys.exit("prep did not finish after 20 budget calls")
    # what was actually loaded, stated before any fit runs
    run(["code/frame_check.py"])
    for arm in ("random", "grouped"):
        for f in range(5):
            if (state / ("probs_%s_%d.npz" % (arm, f))).exists():
                continue
            ck = state / ("%s_%d.pt" % (arm, f))
            extra = ["--resume"] if ck.exists() else []
            run(["code/run1_fit.py", "--fold", str(f), "--arm", arm, "--budget", a.budget] + extra)
    missing = [n for n in ("probs_%s_%d.npz" % (arm, f)
                           for arm in ("random", "grouped") for f in range(5))
               if not (state / n).exists()]
    if missing:
        print("not all fits done; still missing %d, run --stage fit again" % len(missing))
        sys.exit(0)
    run([work / "code/run1_collect.py"])
if a.stage == "fit":
    print("all fits done")
    sys.exit(0)
finished = time.strftime("%Y-%m-%dT%H:%M:%S%z")
for sub, pattern in (("probs", "probs_*.npz"), ("meta", "meta_*.json"), ("state", "*.pt")):
    d = OUT / sub
    d.mkdir(exist_ok=True)
    for p in sorted(state.glob(pattern)):
        shutil.copy2(p, d / p.name)
for name in ("run1_slice_predictions.csv.gz", "run1_subject_predictions.csv"):
    shutil.copy2(work / "predictions" / name, OUT / name)
shutil.copy2(work / "results/run1_cells.json", OUT / "run1_cells.json")
frame = json.loads((work / "work/frame_check.json").read_text())
(OUT / "frame_check.json").write_text(json.dumps(frame, indent=1) + "\n")

versions = {"python": platform.python_version(), "platform": platform.platform()}
for mod in ("numpy", "torch", "pandas", "PIL"):
    try:
        versions[mod] = __import__(mod).__version__
    except Exception:  # noqa: BLE001 - a missing module is reported, not fatal
        versions[mod] = "absent"
cmd = {"argv": sys.argv, "zip": str(Path(a.zip).resolve()), "zip_sha256": zip_sha,
       "input_frame_sha256": frame["frame_sha256"], "input_rows": frame["rows"],
       "work": str(work),
       "budget": a.budget, "started": started, "finished": finished,
       "nproc": os.cpu_count(), "versions": versions}
(OUT / "command.txt").write_text(json.dumps(cmd, indent=1) + "\n")

# the two inflations in the points the claim rows and the paper state, derived from the cells
cells = json.loads((OUT / "run1_cells.json").read_text())
points = {"accuracy_points": round(100 * cells["inflation"]["accuracy"], 2),
          "balanced_points": round(100 * cells["inflation"]["balanced_accuracy"], 2),
          "from": "results/run1_cells.json inflation, times 100, two decimals"}
(OUT / "inflation_points.json").write_text(json.dumps(points, indent=1) + "\n")

lines = []
for p in sorted(OUT.rglob("*")):
    if p.is_file() and p.name != "manifest.sha256":
        lines.append("%s  %s" % (hashlib.sha256(p.read_bytes()).hexdigest(), p.relative_to(OUT)))
(OUT / "manifest.sha256").write_text("\n".join(lines) + "\n")
print("retained %d files in %s" % (len(lines), OUT))
