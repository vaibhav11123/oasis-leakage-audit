#!/usr/bin/env python3
"""Build the refit notebook with the repository's own code inlined as cells.

    python3 deploy/kaggle/cnn_refit_20261215/build_notebook.py

The notebook has to carry the code because the account's notebooks may not fetch anything mid-run and
the code dataset could not be uploaded. Inlining is only honest if the bytes are the committed bytes, so
each file is embedded base64 with the SHA-256 the repository holds, and the cell that writes it asserts
that hash and stops the notebook if it differs. A stripped or edited copy would fail its own assertion.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = os.path.join(ROOT, "deploy", "kaggle", "cnn_refit_20261215", "notebook.ipynb")
SINGLE = None            # "arm:fold" for a one-step notebook; None for the whole run
if "--single" in sys.argv:
    SINGLE = sys.argv[sys.argv.index("--single") + 1]
DEVICE_DEFAULT = "cpu"   # the retained arrays are CPU arrays; --device cuda is a separate measurement
if "--device" in sys.argv:
    DEVICE_DEFAULT = sys.argv[sys.argv.index("--device") + 1]
if "--out" in sys.argv:
    OUT = sys.argv[sys.argv.index("--out") + 1]
COMMIT = "7ede4c7"

FILES = [
    ("repo/research/cnn_arm_rerun_20261214/run.py", "research/cnn_arm_rerun_20261214/run.py"),
    ("repo/experiments/16_cnn_reconstruction_sweep/code/manifest_from_zip.py",
     "experiments/16_cnn_reconstruction_sweep/code/manifest_from_zip.py"),
    ("repo/experiments/16_cnn_reconstruction_sweep/code/run1_folds.py",
     "experiments/16_cnn_reconstruction_sweep/code/run1_folds.py"),
    ("repo/experiments/16_cnn_reconstruction_sweep/code/make_splits.py",
     "experiments/16_cnn_reconstruction_sweep/code/make_splits.py"),
    ("repo/experiments/16_cnn_reconstruction_sweep/code/run1_prep.py",
     "experiments/16_cnn_reconstruction_sweep/code/run1_prep.py"),
    ("repo/experiments/16_cnn_reconstruction_sweep/code/run1_fit.py",
     "experiments/16_cnn_reconstruction_sweep/code/run1_fit.py"),
    ("repo/experiments/16_cnn_reconstruction_sweep/code/run1_collect.py",
     "experiments/16_cnn_reconstruction_sweep/code/run1_collect.py"),
    ("repo/experiments/16_cnn_reconstruction_sweep/code/metrics.py",
     "experiments/16_cnn_reconstruction_sweep/code/metrics.py"),
    ("repo/experiments/16_cnn_reconstruction_sweep/code/frame_check.py",
     "experiments/16_cnn_reconstruction_sweep/code/frame_check.py"),
]


def cells():
    out = []

    def md(src):
        out.append({"cell_type": "markdown", "metadata": {}, "source": src.splitlines(True)})

    def code(src):
        out.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
                    "source": src.splitlines(True)})

    md("""# cnn_refit_20261215: the CNN arm, refitted on the verified export

Run id `cnn_refit_20261215`. Route: a new version of `notebookab8fa5af0c` on the iitd28 account, which
already mounts the dataset "OASIS Alzheimer's Detection". Internet is off, and the repository code could
not be uploaded as a dataset, so the code travels **inside these cells**: the next cells write it to disk
and each one asserts the SHA-256 the repository holds for that file, so a single altered byte stops the
notebook before it runs anything.

The rule this run is held to: a completed notebook is not evidence. Nothing is labelled replay verified
until the bundle written here is retrieved from outside the notebook and replayed from an empty directory.
""")

    code(("""import base64, hashlib, json, os, platform, shutil, subprocess, sys, time
print("python", platform.python_version(), "| platform", platform.platform())
import torch
print("torch", torch.__version__, "| cuda build", torch.version.cuda,
      "| cuda available", torch.cuda.is_available(), "| devices", torch.cuda.device_count())
DEVICE = os.environ.get("REFIT_DEVICE", "__DEVICE__")
print("fit device:", DEVICE, "|", "cuda" if DEVICE == "cuda" else
      "cpu on purpose: the retained arrays are CPU arrays, and a GPU fit is a different computation")
assert DEVICE != "cuda" or torch.cuda.is_available(), "REFIT_DEVICE=cuda but cuda is not available"
for root, dirs, files in os.walk("/kaggle/input"):
    if root.count("/") - 2 > 2:
        continue
    print(" ", root, "->", len(files), "file(s)")
""").replace("__DEVICE__", DEVICE_DEFAULT))

    code("""# 1. The mount. A dataset that did not attach must fail here, with a message that says so,
# and never later as a hash mismatch on a file that was never there.
import os
tree, total = [], 0
for root, dirs, files in os.walk("/kaggle/input"):
    if files:
        tree.append((root, len(files)))
        total += len(files)
for root, n in tree[:20]:
    print("%6d  %s" % (n, root))
print("mounted files under /kaggle/input:", total)
assert total > 0, ("the dataset did not mount: /kaggle/input holds no files. "
                   "This is a mount failure, not a hash failure, and nothing below can run.")
""")

    code(r"""# 2. The dataset's own manifest, computed from what is actually mounted and recorded in the run.
# The lookalike rule stays: the manifest below is what this run used, and it is printed and stored so a
# reader can compare it with any other copy.
import hashlib
def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()

entries = []
for root, dirs, files in os.walk("/kaggle/input"):
    for f in sorted(files):
        full = os.path.join(root, f)
        entries.append((os.path.relpath(full, "/kaggle/input"), os.path.getsize(full), sha256(full)))
entries.sort()
lines = "".join("%s\t%d\t%s\n" % e for e in entries)
DATASET_MANIFEST = hashlib.sha256(lines.encode()).hexdigest()
open("/kaggle/working/dataset_manifest.tsv", "w").write(lines)
print("dataset files:", len(entries), "| total bytes:", sum(e[1] for e in entries))
print("dataset manifest sha256:", DATASET_MANIFEST)
MIN_FILES = int(os.environ.get("REFIT_MIN_FILES", "1000"))
assert len(entries) > MIN_FILES, "only %d files mounted; that is not the image set" % len(entries)
""")

    code(r"""# 3. The zip the runner needs, built from the mounted images rather than assumed to exist.
# The runner takes a zip with Data/<class>/OAS1_..._mpr-<acq>_<pos>.jpg inside it, so the zip is built
# from the directory that holds Data/, and the hash of what was built is what the run records.
import re, zipfile
PAT = re.compile(r"OAS1_\d+_MR\d+_mpr-\d+_\d+\.jpg$", re.I)
roots = []
for root, dirs, files in os.walk("/kaggle/input"):
    if "Data" in dirs:
        roots.append(root)
print("candidate roots holding Data/:", roots)
assert roots, "no directory under /kaggle/input holds a Data/ folder"
ROOT = sorted(roots)[0]
ZIP = "/kaggle/working/imagesoasis.zip"
n = 0
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_STORED) as z:
    for dirpath, dirnames, filenames in os.walk(os.path.join(ROOT, "Data")):
        for f in sorted(filenames):
            if not PAT.match(f):
                continue
            full = os.path.join(dirpath, f)
            z.write(full, os.path.relpath(full, ROOT))
            n += 1
print("zip written:", ZIP, "images:", n, "bytes:", os.path.getsize(ZIP))
MIN_IMAGES = int(os.environ.get("REFIT_MIN_IMAGES", "80000"))
assert n > MIN_IMAGES, "only %d images zipped; the export carries 86,437" % n
ZIP_SHA = sha256(ZIP)
print("built zip sha256:", ZIP_SHA)
""")

    md("""## The repository code, inlined and hash-checked

Seven files, %d bytes in total, at commit `%s`. Each cell below writes one file and refuses to continue if
its SHA-256 differs from the repository's.""" % (
        sum(os.path.getsize(os.path.join(ROOT, rel)) for _, rel in FILES), COMMIT))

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

    if SINGLE:
        arm, fold = SINGLE.split(":")
        code("""# One step: prepare once, then fit exactly one (arm, fold) and leave its artefacts retrievable.
# This is the chunked form. A version that runs one step finishes in about a minute and its output
# can be pulled and compared before the next step is pushed, so a wrong start dies at step one.
WORK = "/kaggle/working/work"
STEP = "/kaggle/working/step"
os.makedirs(WORK, exist_ok=True); os.makedirs(STEP, exist_ok=True)
ARM, FOLD = "__ARM__", __FOLD__
for stage in (["code/manifest_from_zip.py"], ["code/run1_folds.py"], ["code/run1_prep.py", "3000"],
              ["code/frame_check.py"]):
    t0 = time.time()
    p = subprocess.run([sys.executable] + stage, cwd=WORK, env=dict(os.environ, OASIS_ZIP=ZIP))
    print(" ".join(stage), "exit", p.returncode, "in %.0f s" % (time.time() - t0), flush=True)
    assert p.returncode == 0, "prepare stage %s failed; nothing below is evidence" % stage[0]
t0 = time.time()
cmd = [sys.executable, "code/run1_fit.py", "--fold", str(FOLD), "--arm", ARM, "--budget", "3000",
       "--device", DEVICE]
p = subprocess.run(cmd, cwd=WORK, env=dict(os.environ, OASIS_ZIP=ZIP))
print(" ".join(cmd), "exit", p.returncode, "in %.0f s" % (time.time() - t0), flush=True)
assert p.returncode == 0, "the fit failed; nothing below is evidence"
state = os.path.join(WORK, "work/run1/state")
for name in ("probs_%s_%d.npz" % (ARM, FOLD), "meta_%s_%d.json" % (ARM, FOLD)):
    src = os.path.join(state, name)
    assert os.path.exists(src), "the fit wrote no " + name
    shutil.copy2(src, os.path.join(STEP, name))
    print("step artefact", name, "sha256", sha256(src))
print("STEP %s fold %d done on %s" % (ARM, FOLD, DEVICE))
""".replace("__ARM__", arm).replace("__FOLD__", str(fold)))
    else:
        code("""# The run: the repository's own runner, unmodified.
WORK = "/kaggle/working/work"
os.makedirs(WORK, exist_ok=True)
t0 = time.time()
cmd = [sys.executable, "/kaggle/working/repo/research/cnn_arm_rerun_20261214/run.py",
       "--zip", ZIP, "--work", WORK, "--stage", "all", "--budget", "3000"]
print(" ".join(cmd), flush=True)
p = subprocess.run(cmd, cwd="/kaggle/working/repo")
print("exit", p.returncode, "in %.0f s" % (time.time() - t0))
assert p.returncode == 0, "the run failed; nothing below is evidence"
""")

    code("""# The bundle: every artefact hashed, with the versions and the input hash beside it.
BUNDLE = "/kaggle/working/bundle"
os.makedirs(BUNDLE, exist_ok=True)
src = "/kaggle/working/repo/research/cnn_arm_rerun_20261214/results"
if os.path.isdir(src):
    shutil.copytree(src, os.path.join(BUNDLE, "results"), dirs_exist_ok=True)
shutil.copytree(WORK, os.path.join(BUNDLE, "work"), dirs_exist_ok=True)
files = {}
for root, _, fs in os.walk(BUNDLE):
    for f in fs:
        full = os.path.join(root, f)
        files[os.path.relpath(full, BUNDLE)] = sha256(full)
import numpy, pandas
manifest = {"run_id": "cnn_refit_20261215", "route": "notebookab8fa5af0c, iitd28 account",
            "repo_commit": "%s", "code_inlined": {k: v for k, v in EXPECT.items()},
            "export": {"path": ZIP, "sha256": ZIP_SHA, "built_in_notebook": True,
                       "dataset_manifest_sha256": DATASET_MANIFEST, "dataset_files": len(entries)}, "files": files,
            "versions": {"python": platform.python_version(), "torch": torch.__version__,
                         "numpy": numpy.__version__, "pandas": pandas.__version__},
            "cuda": torch.cuda.is_available()}
json.dump(manifest, open(os.path.join(BUNDLE, "manifest.json"), "w"), indent=1)
print(len(files), "files hashed; manifest at", os.path.join(BUNDLE, "manifest.json"))
""" % COMMIT)

    md("""## After this notebook

1. Download `/kaggle/working/bundle` into the authorized data store beside its `manifest.json`.
2. From an empty directory, outside the notebook, verify every hash and re-run the scorer on the
   retrieved artefacts.
3. Only then does the run carry a replay receipt, and only then may its numbers be quoted.

A green run here proves a notebook finished. Nothing more.
""")
    return out


def main():
    nb = {"cells": cells(),
          "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                       "language_info": {"name": "python"}},
          "nbformat": 4, "nbformat_minor": 5}
    json.dump(nb, open(OUT, "w"), indent=1)
    size = os.path.getsize(OUT)
    print("wrote", OUT, len(nb["cells"]), "cells,", size, "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
