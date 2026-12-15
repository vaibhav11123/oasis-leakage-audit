#!/usr/bin/env python3
"""The GPU run, as one script: meant to be pasted into a Kaggle notebook with internet off.

Two datasets are attached to the kernel and nothing is downloaded:

  1. this probe's code, uploaded once as a dataset (about 60 kB), which carries
     `experiments/16_cnn_reconstruction_sweep/code/` and this file;
  2. `ninadaithal/imagesoasis`, the public OASIS JPEG export, already on Kaggle.

The export is verified by hash before anything is decoded. The pipeline is the repository's own,
unmodified, and the recipe is the one frozen in the spec. Every fold writes its out-of-fold
predictions, its checkpoint and its meta into /kaggle/working/run, and the whole directory is
zipped for download at the end so SCORE can regenerate the table on the box.

    python3 kernel_run.py --inputs /kaggle/input --out /kaggle/working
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
import time
import zipfile
from pathlib import Path

ZIP_SHA256 = "441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0"
ZIP_BYTES = 1322017985
CLASSES = ("non_demented", "very_mild", "mild", "moderate")
SLICE_SUPPORT = {"non_demented": 17632, "very_mild": 3600, "mild": 1312, "moderate": 128}
SUPPORT = {"non_demented": 266, "very_mild": 58, "mild": 21, "moderate": 2}
ARMS = ("random", "grouped")
N_FOLDS = 5


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def find_zip(inputs):
    """The OASIS export, either as the raw zip or as an already-unpacked Data/ tree."""
    inputs = Path(inputs)
    for p in sorted(inputs.rglob("imagesoasis.zip")):
        return p, None
    for p in sorted(inputs.rglob("Data")):
        if p.is_dir() and any((p / c).is_dir() for c in
                              ("Non Demented", "Very mild Dementia", "Mild Dementia", "Moderate Dementia")):
            return None, p
    raise SystemExit("no OASIS export under %s: attach ninadaithal/imagesoasis to this kernel" % inputs)


def repack(images_dir, out_zip):
    """The dataset is often mounted unpacked. Rebuild the zip the pipeline expects, then hash it."""
    folders = {"Non Demented": "Non Demented", "Very mild Dementia": "Very mild Dementia",
               "Mild Dementia": "Mild Dementia", "Moderate Dementia": "Moderate Dementia"}
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_STORED) as z:
        for name in folders:
            for p in sorted((Path(images_dir) / name).glob("*.jpg")):
                z.write(p, "Data/%s/%s" % (name, p.name))
    return out_zip


def run(cmd, cwd, env, log):
    line = "+ " + " ".join(map(str, cmd))
    print(line, flush=True)
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")
    subprocess.run([sys.executable] + [str(c) for c in cmd], cwd=str(cwd), env=env, check=True,
                   stdout=open(log, "a"), stderr=subprocess.STDOUT)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", default="/kaggle/input")
    ap.add_argument("--out", default="/kaggle/working")
    ap.add_argument("--folds", default="0,1,2,3,4")
    ap.add_argument("--arms", default="random,grouped")
    a = ap.parse_args()

    out = Path(a.out)
    work = out / "run"
    work.mkdir(parents=True, exist_ok=True)
    log = work / "fit.log"

    zip_path, images_dir = find_zip(a.inputs)
    if zip_path is None:
        zip_path = repack(images_dir, out / "imagesoasis.zip")
        print("repacked the mounted dataset to %s" % zip_path, flush=True)
    size = Path(zip_path).stat().st_size
    if size != ZIP_BYTES:
        raise SystemExit("export is %d bytes, expected %d" % (size, ZIP_BYTES))
    h = sha256(zip_path)
    if h != ZIP_SHA256:
        raise SystemExit("export hashes to %s, not the documented %s" % (h, ZIP_SHA256))
    print("archive verified: %s" % h, flush=True)

    # the repository's own code, from the attached code dataset
    src = None
    for cand in Path(a.inputs).rglob("16_cnn_reconstruction_sweep"):
        if (cand / "code/run1_fit.py").exists():
            src = cand
            break
    if src is None:
        raise SystemExit("no experiments/16_cnn_reconstruction_sweep/code under %s" % a.inputs)
    shutil.copytree(src / "code", work / "code", dirs_exist_ok=True)

    env = dict(os.environ, OASIS_ZIP=str(zip_path))
    if not (work / "manifest/images.csv").exists():
        run(["code/manifest_from_zip.py"], work, env, log)
    if not (work / "manifest/sample.csv").exists():
        run(["code/run1_folds.py"], work, env, log)
    if not (work / "work/idx.npz").exists():
        run(["code/run1_prep.py", "900"], work, env, log)

    import numpy as np
    d = np.load(work / "work/idx.npz", allow_pickle=True)
    subj, y = d["subj"], d["y"]
    got = {c: int((y == i).sum()) for i, c in enumerate(CLASSES)}
    if got != SLICE_SUPPORT:
        raise SystemExit("slice support %s is not %s" % (got, SLICE_SUPPORT))
    subs = {c: len(set(subj[y == i].tolist())) for i, c in enumerate(CLASSES)}
    if subs != SUPPORT:
        raise SystemExit("subject support %s is not %s" % (subs, SUPPORT))
    for arm, col in (("random", "fold_random"), ("grouped", "fold_grouped")):
        fold = d[col]
        for f in range(N_FOLDS):
            ev, tr = fold == f, fold != f
            key = subj if arm == "grouped" else d["path"]
            overlap = len(set(key[ev].tolist()) & set(key[tr].tolist()))
            if overlap:
                raise SystemExit("%s fold %d shares %d rows between train and eval" % (arm, f, overlap))
    print("splits asserted", flush=True)

    cfg = {"run": "cnn_fresh_20261215-gpu", "zip": {"sha256": h, "bytes": size},
           "code": {n: sha256(work / "code" / n) for n in
                    ("manifest_from_zip.py", "run1_folds.py", "run1_prep.py", "run1_fit.py")},
           "prep": {rel: sha256(work / rel) for rel in
                    ("work/idx.npz", "manifest/sample.csv", "manifest/images.csv")},
           "arms": list(ARMS), "n_folds": N_FOLDS,
           "expected": {"slices": 22672, "subjects": 347, "support": SUPPORT},
           "device": {"platform": platform.platform(), "python": platform.python_version(),
                      "nproc": os.cpu_count()},
           "started": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    try:
        import torch
        cfg["device"].update({"torch": torch.__version__, "cuda": torch.version.cuda,
                              "device_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu",
                              "cuda_available": bool(torch.cuda.is_available())})
    except Exception as exc:  # noqa: BLE001
        cfg["device"]["torch"] = "absent: %s" % exc
    (work / "run_config.json").write_text(json.dumps(cfg, indent=1) + "\n")

    for arm in [x for x in a.arms.split(",") if x]:
        for f in [int(x) for x in a.folds.split(",") if x]:
            probs = work / ("work/run1/state/probs_%s_%d.npz" % (arm, f))
            if probs.exists():
                print("skip %s fold %d: already fitted" % (arm, f), flush=True)
                continue
            run(["code/run1_fit.py", "--fold", str(f), "--arm", arm, "--budget", "3600"], work, env, log)
            print("fitted %s fold %d" % (arm, f), flush=True)

    lines = []
    for p in sorted(work.rglob("*")):
        if p.is_file() and p.name != "predictions.sha256":
            lines.append("%s  %s" % (sha256(p), p.relative_to(work)))
    (work / "predictions.sha256").write_text("\n".join(lines) + "\n")

    bundle = out / "cnn_fresh_gpu_run.zip"
    shutil.make_archive(str(bundle.with_suffix("")), "zip", root_dir=str(work))
    print("bundled %s (%d bytes)" % (bundle, bundle.stat().st_size), flush=True)
    print(json.dumps({"run_config": cfg, "bundle": str(bundle),
                      "bundle_sha256": sha256(bundle)}, indent=1))


if __name__ == "__main__":
    main()
