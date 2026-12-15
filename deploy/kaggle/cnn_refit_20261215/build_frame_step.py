#!/usr/bin/env python3
"""Build a one-step notebook that loads the prepared frame from a mounted dataset.

    python3 deploy/kaggle/cnn_refit_20261215/build_frame_step.py --arm random --fold 0 [--device cuda] --out /tmp/nb.ipynb

Why this exists: the first step notebooks rebuilt a zip from 86,437 mounted images on every
version, so a 57-second fold cost about 19 minutes. The frame is now its own private dataset
(X.npy and idx.npz, hashes in its description), so a step is: assert the two file hashes, run
the frame check, fit one fold, write the array.

The repository code still travels inside the cells and is still hash-checked before anything
runs, so an edited copy stops the notebook.
"""
from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = None  # set from build_notebook below

spec = importlib.util.spec_from_file_location("bn", os.path.join(HERE, "build_notebook.py"))
bn = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0]] + [a for a in sys.argv[1:]]
spec.loader.exec_module(bn)
ROOT = bn.ROOT

FILES = bn.FILES
COMMIT = bn.COMMIT
FRAME_DATASET = "vaibhavsinghismysir/oasis-cnn-frame-20261215"
FRAME_HASHES = {
    "X.npy": "a6b2013ad0d02305b81bd63797165b9417ef28d915f9d24ce0ec0bead9b25695",
    "idx.npz": "77012f08d965c2d53287665a69b8a73720c2e30fc63d666c29811cc2c8019268",
}
RUNDIR = "repo/experiments/16_cnn_reconstruction_sweep"


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def main():
    all_folds = "--all" in sys.argv
    arm = arg("--arm", "random")
    fold = int(arg("--fold", "0"))
    device = arg("--device", "cpu")
    out = arg("--out", os.path.join(HERE, "notebook_frame_step.ipynb"))

    cells = []

    def md(src):
        cells.append({"cell_type": "markdown", "metadata": {}, "source": src.splitlines(True)})

    def code(src):
        cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
                      "source": src.splitlines(True)})

    md("""# cnn_refit_20261215: one step, on the prepared frame

Run id `cnn_refit_20261215`. This version does one thing: it loads the prepared frame from the private
dataset `%s`, checks the two file hashes against the ones recorded there, runs the frame check, fits
exactly one (arm, fold) and writes its array to `/kaggle/working/step/`.

The frame is mounted rather than rebuilt: the earlier shape re-zipped 86,437 images on every version,
which is where the time went. Nothing here prepares the frame, so nothing here can change it - if the
hashes do not match, the notebook stops before the fit.

The repository code travels inside the cells and each file asserts its SHA-256 before anything runs.
""" % FRAME_DATASET)

    code("""import base64, hashlib, json, os, platform, shutil, subprocess, sys, time
print("python", platform.python_version(), "| platform", platform.platform())
import torch
print("torch", torch.__version__, "| cuda build", torch.version.cuda,
      "| cuda available", torch.cuda.is_available(), "| devices", torch.cuda.device_count())
DEVICE = os.environ.get("REFIT_DEVICE", "%s")
print("fit device:", DEVICE, "|", "cuda" if DEVICE == "cuda" else
      "cpu on purpose: the retained arrays are CPU arrays, and a GPU fit is a different computation")
assert DEVICE != "cuda" or torch.cuda.is_available(), "REFIT_DEVICE=cuda but cuda is not available"
T_START = time.time()
""" % device)

    code("""# The frame: found under /kaggle/input, hashed as files, then placed where the run reads it.
import hashlib
def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()

WANT = __WANTH__
found = {}
for root, dirs, files in os.walk("/kaggle/input"):
    for f in files:
        if f in WANT and f not in found:
            found[f] = os.path.join(root, f)
print("mounted frame files:", found)
assert set(found) == set(WANT), "the frame dataset did not mount: found %s, wanted %s" % (sorted(found), sorted(WANT))
bad = []
for name, want in WANT.items():
    got = sha256(found[name])
    print("frame", name, os.path.getsize(found[name]), "bytes sha256", got)
    if got != want:
        bad.append((name, got, want))
assert not bad, "the mounted frame is not the recorded frame: %s" % (bad,)

RUNDIR = "/kaggle/working/__RUNDIR__"
FRAME = os.path.join(RUNDIR, "work")
os.makedirs(FRAME, exist_ok=True)
for name in WANT:
    shutil.copy2(found[name], os.path.join(FRAME, name))
print("frame placed in", FRAME, "at", "%.0f s" % (time.time() - T_START))
""".replace("__WANTH__", json.dumps(FRAME_HASHES, indent=1)).replace("__RUNDIR__", RUNDIR))

    md("""## The repository code, inlined and hash-checked

The same files, at commit `%s`, each one asserting the SHA-256 the repository holds for it.""" % COMMIT)

    for target, rel in FILES:
        raw = open(os.path.join(ROOT, rel), "rb").read()
        digest = hashlib.sha256(raw).hexdigest()
        blob = base64.b64encode(raw).decode()
        chunks = [blob[i:i + 120] for i in range(0, len(blob), 120)]
        body = "B64 = (\n" + "\n".join('    "%s"' % c for c in chunks) + "\n)\n"
        code(body + """import base64, hashlib, os
PATH = "/kaggle/working/%s"
WANT = "%s"
os.makedirs(os.path.dirname(PATH), exist_ok=True)
data = base64.b64decode(B64)
open(PATH, "wb").write(data)
got = hashlib.sha256(data).hexdigest()
assert got == WANT, "%%s: wrote %%s, the repository holds %%s" %% (PATH, got, WANT)
print("wrote", PATH, len(data), "bytes, sha256", got[:16])
""" % (target, digest))

    code("""# Every file present and unchanged before anything runs.
import hashlib, os
EXPECT = %s
bad = []
for rel, want in EXPECT.items():
    p = "/kaggle/working/" + rel
    got = hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None
    if got != want:
        bad.append((rel, got, want))
assert not bad, bad
print("all", len(EXPECT), "files verified byte-identical to the repository")
""" % json.dumps({t: hashlib.sha256(open(os.path.join(ROOT, r), "rb").read()).hexdigest()
                 for t, r in FILES}, indent=1))

    code("""# The step: frame check first, then exactly one fit, then its artefacts out where they can be pulled.
STEP = "/kaggle/working/step"
os.makedirs(STEP, exist_ok=True)
ARM, FOLD = "%s", %d

t0 = time.time()
p = subprocess.run([sys.executable, os.path.join(RUNDIR, "code/frame_check.py")], cwd=RUNDIR,
                   capture_output=True, text=True)
print(p.stdout.strip())
if p.stderr.strip():
    print(p.stderr.strip())
print("frame_check exit", p.returncode, "in %%.0f s" %% (time.time() - t0), flush=True)
assert p.returncode == 0, "the frame check failed; nothing below is evidence"

t0 = time.time()
cmd = [sys.executable, os.path.join(RUNDIR, "code/run1_fit.py"), "--fold", str(FOLD), "--arm", ARM,
       "--budget", "3000", "--device", DEVICE]
p = subprocess.run(cmd, cwd=RUNDIR, capture_output=True, text=True)
print(p.stdout.strip())
if p.stderr.strip():
    print(p.stderr.strip())
FIT_SECONDS = time.time() - t0
print(" ".join(cmd), "exit", p.returncode, "in %%.0f s" %% FIT_SECONDS, flush=True)
assert p.returncode == 0, "the fit failed; nothing below is evidence"

state = os.path.join(FRAME, "run1/state")
for name in ("probs_%%s_%%d.npz" %% (ARM, FOLD), "meta_%%s_%%d.json" %% (ARM, FOLD)):
    src = os.path.join(state, name)
    assert os.path.exists(src), "the fit wrote no " + name
    shutil.copy2(src, os.path.join(STEP, name))
    print("step artefact", name, "sha256", sha256(src))
print("TIMING arm=%%s fold=%%d device=%%s fit=%%.1f s total=%%.1f s"
      %% (ARM, FOLD, DEVICE, FIT_SECONDS, time.time() - T_START))
print("STEP %%s fold %%d done on %%s" %% (ARM, FOLD, DEVICE))
""" % (arm, fold))

    if all_folds:
        cells.pop()  # drop the single-step cell; the loop cell below replaces it
        code("""# All ten fits, one at a time, each one printed and hashed before the next starts.
# Every fit is its own checkable step: its array is on disk and its sha256 is in the log before the
# next fold begins, so a wrong start dies at fold one rather than after the last one.
STEP = "/kaggle/working/step"
os.makedirs(STEP, exist_ok=True)

t0 = time.time()
p = subprocess.run([sys.executable, os.path.join(RUNDIR, "code/frame_check.py")], cwd=RUNDIR,
                   capture_output=True, text=True)
print(p.stdout.strip())
print("frame_check exit", p.returncode, "in %%.0f s" %% (time.time() - t0), flush=True)
assert p.returncode == 0, "the frame check failed; nothing below is evidence"

state = os.path.join(FRAME, "run1/state")
fit_times = {}
for ARM in ("random", "grouped"):
    for FOLD in range(5):
        t0 = time.time()
        cmd = [sys.executable, os.path.join(RUNDIR, "code/run1_fit.py"), "--fold", str(FOLD),
               "--arm", ARM, "--budget", "3000", "--device", DEVICE]
        p = subprocess.run(cmd, cwd=RUNDIR, capture_output=True, text=True)
        print(p.stdout.strip())
        if p.stderr.strip():
            print(p.stderr.strip())
        el = time.time() - t0
        fit_times["%%s_%%d" %% (ARM, FOLD)] = round(el, 1)
        print("FIT %%s %%d device=%%s exit=%%d %%.1f s" %% (ARM, FOLD, DEVICE, p.returncode, el), flush=True)
        assert p.returncode == 0, "the fit %%s %%d failed; nothing below is evidence" %% (ARM, FOLD)
        src = os.path.join(state, "probs_%%s_%%d.npz" %% (ARM, FOLD))
        assert os.path.exists(src), "the fit wrote no array for %%s %%d" %% (ARM, FOLD)
        print("ARRAY %%s_%%d sha256 %%s" %% (ARM, FOLD, sha256(src)), flush=True)

t0 = time.time()
p = subprocess.run([sys.executable, os.path.join(RUNDIR, "code/run1_collect.py")], cwd=RUNDIR,
                   capture_output=True, text=True)
print(p.stdout.strip()[-3000:])
if p.stderr.strip():
    print(p.stderr.strip())
print("collect exit", p.returncode, "in %%.0f s" %% (time.time() - t0), flush=True)
assert p.returncode == 0, "the collector failed; the fits above are still evidence, the cells are not"

for name in sorted(os.listdir(state)):
    if name.startswith("probs_") or name.startswith("meta_"):
        shutil.copy2(os.path.join(state, name), os.path.join(STEP, name))
for name in sorted(os.listdir(os.path.join(RUNDIR, "results"))):
    shutil.copy2(os.path.join(RUNDIR, "results", name), os.path.join(STEP, "results_" + name))
print("TIMING device=%%s total=%%.1f s fits=%%s" %% (DEVICE, time.time() - T_START, json.dumps(fit_times)))
print("STEP all folds done on %%s" %% DEVICE)
""")
        # that cell is written without %-formatting, so its %% escapes must collapse to single %
        cells[-1]["source"] = [ln.replace("%%", "%") for ln in cells[-1]["source"]]

    code("""# What ran, recorded beside the array: the device, the frame it read, and the code it used.
record = {"run_id": "cnn_refit_20261215", "step": {"arm": ARM, "fold": FOLD, "device": DEVICE},
          "repo_commit": "%s", "frame_dataset": "%s", "frame_sha256": %s,
          "code_inlined": EXPECT, "versions": {"python": platform.python_version(),
          "torch": torch.__version__, "numpy": __import__("numpy").__version__},
          "cuda_available": torch.cuda.is_available(),
          "fit_seconds": round(globals().get("FIT_SECONDS", sum(globals().get("fit_times", {}).values())), 1),
          "total_seconds": round(time.time() - T_START, 1)}
json.dump(record, open(os.path.join(STEP, "step_record.json"), "w"), indent=1)
print(json.dumps(record, indent=1))
""" % (COMMIT, FRAME_DATASET, json.dumps(FRAME_HASHES)))

    md("""## After this notebook

Pull `/kaggle/working/step/` from outside and compare `probs_%s_%d.npz` against the array the
repository records. A green run here proves a notebook finished; the array is what the run says.
""" % (arm, fold))

    nb = {"cells": cells,
          "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                       "language_info": {"name": "python"}},
          "nbformat": 4, "nbformat_minor": 5}
    json.dump(nb, open(out, "w"), indent=1)
    print("wrote", out, len(cells), "cells,", os.path.getsize(out), "bytes, device", device)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
