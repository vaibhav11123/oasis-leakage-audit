#!/usr/bin/env python3
"""FIT: train both arms of the from-scratch CNN and save one out-of-fold prediction per slice.

    OASIS_ZIP=/path/to/imagesoasis.zip python3 research/cnn_fresh_20261215/fit.py --work DIR

The recipe is the repository's documented one, frozen in `common.PARAMS` before any fold ran, and
nothing here tunes it. The pipeline is the repository's own code, copied into the run directory
unmodified: `manifest_from_zip.py`, `run1_folds.py`, `run1_prep.py`, then `run1_fit.py` once per
arm and fold.

A fold that is already finished is skipped only when its saved predictions still hash to what
`predictions.sha256` records. A run directory prepared from a different archive, or one whose
prepared arrays changed under it, is refused rather than resumed.

Resumable and idempotent: re-running it finishes whatever is missing and touches nothing else.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402

REPO = HERE.parents[1]
SRC = REPO / "experiments/16_cnn_reconstruction_sweep"


def run(cmd, cwd, env, log):
    line = "+ " + " ".join(map(str, cmd))
    print(line, flush=True)
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")
    subprocess.run([sys.executable] + [str(c) for c in cmd], cwd=str(cwd), env=env, check=True,
                   stdout=open(log, "a"), stderr=subprocess.STDOUT)


def verify_zip(zip_path):
    p = Path(zip_path)
    C.require(p.exists(), "the Kaggle export is not at %s" % p)
    size = p.stat().st_size
    C.require(size == C.ZIP_BYTES, "the export is %d bytes, the documented one is %d" % (size, C.ZIP_BYTES))
    h = C.sha256(p)
    C.require(h == C.ZIP_SHA256, "the export hashes to %s, not the documented %s" % (h, C.ZIP_SHA256))
    return h


def prepare(work, zip_path, budget, log, env):
    if not (work / "code/run1_fit.py").exists():
        shutil.copytree(SRC / "code", work / "code", dirs_exist_ok=True)
    if not (work / "manifest/images.csv").exists():
        run(["code/manifest_from_zip.py"], work, env, log)
    if not (work / "manifest/sample.csv").exists():
        run(["code/run1_folds.py"], work, env, log)
    idx = work / "work/idx.npz"
    while not idx.exists():
        run(["code/run1_prep.py", str(budget)], work, env, log)
        prog = work / "work/prep_progress.json"
        if prog.exists() and not idx.exists():
            done = json.loads(prog.read_text())
            print("prep %s/%s, re-invoking" % (done.get("done"), done.get("n")), flush=True)
    return idx


def write_config(work, zip_hash):
    cfg = {
        "run": "cnn_fresh_20261215",
        "zip": {"sha256": zip_hash, "bytes": C.ZIP_BYTES},
        "code": {name: C.sha256(work / "code" / name) for name in C.CODE_FILES},
        "prep": {rel: C.sha256(work / rel) for rel in C.PREP_FILES},
        "params": C.PARAMS,
        "arms": list(C.ARMS),
        "n_folds": C.N_FOLDS,
        "expected": {"slices": C.SLICES, "subjects": C.SUBJECTS, "support": C.SUPPORT},
        "environment": C.python_version(),
        "nproc": os.cpu_count(),
        "prepared_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    try:
        import torch
        cfg["environment"]["torch"] = torch.__version__
        cfg["environment"]["cuda"] = bool(torch.cuda.is_available())
    except Exception:  # noqa: BLE001 - reported, not fatal
        cfg["environment"]["torch"] = "absent"
    (work / "run_config.json").write_text(json.dumps(cfg, indent=1) + "\n")
    return cfg


def split_assertions(work):
    """No train/evaluation overlap under either policy, and the declared cohort."""
    d = np.load(work / "work/idx.npz", allow_pickle=True)
    subj, y, sl, path = d["subj"], d["y"], d["sl"], d["path"]
    C.require(len(y) == C.SLICES, "the sample is %d slices, not %d" % (len(y), C.SLICES))
    C.require(len(set(subj.tolist())) == C.SUBJECTS, "the sample is not %d subjects" % C.SUBJECTS)
    support = {c: int((y == i).sum()) for i, c in enumerate(C.CLASSES)}
    C.require(support == C.SLICE_SUPPORT, "slice support is %s, not %s" % (support, C.SLICE_SUPPORT))
    subs = {c: len(set(subj[y == i].tolist())) for i, c in enumerate(C.CLASSES)}
    C.require(subs == C.SUPPORT, "subject support is %s, not %s" % (subs, C.SUPPORT))
    out = {}
    for arm, col in (("random", "fold_random"), ("grouped", "fold_grouped")):
        fold = d[col]
        rows = []
        for f in range(C.N_FOLDS):
            ev = fold == f
            tr = ~ev
            if arm == "grouped":
                overlap = len(set(subj[ev].tolist()) & set(subj[tr].tolist()))
                unit = "subjects"
            else:
                overlap = len(set(path[ev].tolist()) & set(path[tr].tolist()))
                unit = "images"
            C.require(overlap == 0, "%s fold %d shares %d %s between train and evaluation"
                      % (arm, f, overlap, unit))
            rows.append({"fold": f, "train": int(tr.sum()), "eval": int(ev.sum()),
                         "eval_subjects": len(set(subj[ev].tolist())),
                         "eval_support": {c: int((y[ev] == i).sum()) for i, c in enumerate(C.CLASSES)},
                         "train_eval_overlap_" + unit: overlap})
        out[arm] = rows
    (work / "split_report.json").write_text(json.dumps(out, indent=1) + "\n")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True, help="a dedicated run directory")
    ap.add_argument("--zip", default=os.environ.get("OASIS_ZIP", "/home/sandbox/oasis/imagesoasis.zip"))
    ap.add_argument("--arms", default="random,grouped")
    ap.add_argument("--folds", default="0,1,2,3,4")
    ap.add_argument("--budget", type=float, default=900.0, help="wall-clock seconds per fit call")
    ap.add_argument("--prep-only", action="store_true")
    a = ap.parse_args()
    if not Path(a.zip).exists() and Path("/home/sandbox/oasis/imagesoasis.zip").exists():
        a.zip = "/home/sandbox/oasis/imagesoasis.zip"

    work = Path(a.work).resolve()
    work.mkdir(parents=True, exist_ok=True)
    log = work / "fit.log"
    env = dict(os.environ, OASIS_ZIP=str(Path(a.zip).resolve()))

    zip_hash = verify_zip(a.zip)
    print("archive verified: %s" % zip_hash, flush=True)
    prepare(work, a.zip, a.budget, log, env)
    if (work / "run_config.json").exists():
        old = C.read_config(work)
        C.require(old["zip"]["sha256"] == zip_hash,
                  "this directory was prepared from a different archive (%s)" % old["zip"]["sha256"])
        for rel, want in old["prep"].items():
            C.require(C.sha256(work / rel) == want,
                      "%s changed since this run was prepared; use a fresh directory" % rel)
    cfg = write_config(work, zip_hash)
    report = split_assertions(work)
    print("splits asserted: no train/evaluation overlap in either arm", flush=True)
    if a.prep_only:
        print("prepared %s" % work)
        return 0

    arms = [x.strip() for x in a.arms.split(",") if x.strip()]
    folds = [int(x) for x in a.folds.split(",") if x.strip()]
    for arm in arms:
        C.require(arm in C.ARMS, "unknown arm %s" % arm)
        for f in folds:
            probs = C.probs_path(work, arm, f)
            if probs.exists():
                recorded = C.read_predictions_manifest(work).get(str(probs.relative_to(work)))
                C.require(recorded == C.sha256(probs),
                          "%s exists but is not the file this run recorded; use a fresh directory" % probs)
                print("skip %s fold %d: already fitted and unchanged" % (arm, f), flush=True)
                continue
            started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
            tries = 0
            while not probs.exists():
                tries += 1
                C.require(tries <= 40, "%s fold %d did not finish in %d calls" % (arm, f, tries))
                run(["code/run1_fit.py", "--fold", str(f), "--arm", arm, "--budget", str(a.budget)],
                    work, env, log)
            C.write_predictions_manifest(work)
            C.log_fit(work, {"arm": arm, "fold": f, "started": started,
                             "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                             "calls": tries,
                             "probs_sha256": C.sha256(probs),
                             "meta": json.loads(C.meta_path(work, arm, f).read_text()),
                             "config_sha256": C.sha256(C.config_path(work))})
            print("fitted %s fold %d" % (arm, f), flush=True)
    C.write_predictions_manifest(work)
    done = {arm: [f for f in range(C.N_FOLDS) if C.probs_path(work, arm, f).exists()] for arm in C.ARMS}
    print(json.dumps({"work": str(work), "folds_present": done,
                      "split_report": report}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
