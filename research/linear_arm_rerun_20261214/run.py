#!/usr/bin/env python3
"""Re-run the linear 16x16 arm and retain everything a reviewer needs.

    python3 research/linear_arm_rerun_20261214/run.py --zip /path/to/imagesoasis.zip --work DIR --stage all

Stages, so a slow box can run them under a wall-clock cap:
  prep    the full 86,437-slice manifest, the five folds at seed 20261212, and the 16x16 grayscale
          feature matrix, decoded from the zip by this script
  fit     multinomial logistic regression, one fit per arm and fold, probabilities kept
  retain  the per-fit probabilities, the cells, the per-slice and per-subject predictions, the log,
          the exact command and a manifest of all of it, copied into results/

The manifest and the folds come from the repository's own scripts, unmodified:
experiments/16_cnn_reconstruction_sweep/code/manifest_from_zip.py and run1_folds.py.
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
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SRC = REPO / "experiments/16_cnn_reconstruction_sweep"
OUT = HERE / "results"
CLASSES = ("non_demented", "very_mild", "mild", "moderate")
SIDE = 16

ap = argparse.ArgumentParser()
ap.add_argument("--work", required=True)
ap.add_argument("--zip", default=os.environ.get("OASIS_ZIP"))
ap.add_argument("--stage", default="all", choices=("all", "prep", "fit", "retain"))
ap.add_argument("--budget", default="600")
a = ap.parse_args()
if not a.zip or not Path(a.zip).exists():
    sys.exit("pass --zip or set OASIS_ZIP")
work = Path(a.work).resolve()
work.mkdir(parents=True, exist_ok=True)
OUT.mkdir(exist_ok=True)
log = open(OUT / "run.log", "a", buffering=1)
log.write("\n== invocation %s stage=%s\n" % (time.strftime("%Y-%m-%dT%H:%M:%S%z"), a.stage))
env = dict(os.environ, OASIS_ZIP=str(Path(a.zip).resolve()))


def run(cmd, cwd=work):
    line = "+ " + " ".join(map(str, cmd))
    print(line, flush=True)
    log.write(line + "\n")
    subprocess.run([sys.executable] + [str(c) for c in cmd], cwd=work, env=env, check=True,
                   stdout=log, stderr=subprocess.STDOUT)


def prep():
    if not (work / "code/manifest_from_zip.py").exists():
        shutil.copytree(SRC, work, dirs_exist_ok=True)
    run(["code/manifest_from_zip.py"])
    run(["code/run1_folds.py"])
    import pandas as pd
    from PIL import Image
    import io
    man = pd.read_csv(work / "manifest/images.csv")
    n = len(man)
    X = work / ("X%d.npy" % SIDE)
    prog = work / "prep_progress.json"
    done = json.loads(prog.read_text())["done"] if prog.exists() else 0
    if not X.exists():
        np.lib.format.open_memmap(X, mode="w+", dtype=np.uint8, shape=(n, SIDE * SIDE))
        done = 0
    mm = np.load(X, mmap_mode="r+")
    z = zipfile.ZipFile(Path(a.zip).resolve())
    t0 = time.time()
    for i in range(done, n):
        with z.open(man["path"][i]) as fh:
            im = Image.open(io.BytesIO(fh.read())).convert("L").resize((SIDE, SIDE), Image.BILINEAR)
        mm[i] = np.asarray(im, dtype=np.uint8).reshape(-1)
        if i % 2000 == 0:
            prog.write_text(json.dumps({"done": i + 1}))
            log.write("decode %d/%d %.0fs\n" % (i + 1, n, time.time() - t0))
    prog.write_text(json.dumps({"done": n}))
    log.write("decode complete: %d images in %.0fs\n" % (n, time.time() - t0))
    print("prep done: %d rows of %dx%d" % (n, SIDE, SIDE))


def fit():
    import pandas as pd
    from sklearn.linear_model import LogisticRegression
    man = pd.read_csv(work / "manifest/images.csv")
    X = np.load(work / ("X%d.npy" % SIDE), mmap_mode="r")
    y = np.array([CLASSES.index(c) for c in man["class"]])
    state = work / "state"
    state.mkdir(exist_ok=True)
    for arm, fname in (("slice_random", "folds_slice_random.csv"),
                       ("patient_grouped", "folds_patient_grouped.csv")):
        folds = pd.read_csv(work / "manifest/splits" / fname)["fold"].to_numpy()
        for f in range(5):
            dst = state / ("probs_%s_%d.npz" % (arm, f))
            if dst.exists():
                continue
            tr = np.where(folds != f)[0]
            ev = np.where(folds == f)[0]
            clf = LogisticRegression(max_iter=200, multi_class="multinomial", n_jobs=1)
            clf.fit(np.asarray(X[tr], dtype=np.float32) / 255.0, y[tr])
            pr = clf.predict_proba(np.asarray(X[ev], dtype=np.float32) / 255.0)
            np.savez_compressed(dst, idx=ev, probs=pr.astype(np.float32))
            json.dump({"arm": arm, "fold": f, "train": int(len(tr)), "eval": int(len(ev)),
                       "solver": "lbfgs", "C": 1.0, "max_iter": 200, "features": "16x16 grayscale /255"},
                      open(state / ("meta_%s_%d.json" % (arm, f)), "w"), indent=1)
            log.write("DONE %s fold %d: %d eval slices\n" % (arm, f, len(ev)))
            print("fit %s fold %d done" % (arm, f))
    missing = [n for n in ("probs_%s_%d.npz" % (arm, f) for arm in ("slice_random", "patient_grouped")
                           for f in range(5)) if not (state / n).exists()]
    if missing:
        print("not all fits done; %d missing" % len(missing))
        return False
    collect(work, OUT)
    return True


def collect(work, OUT):
    import pandas as pd
    man = pd.read_csv(work / "manifest/images.csv")
    state = work / "state"
    X = np.load(work / ("X%d.npy" % SIDE), mmap_mode="r")
    y = np.array([CLASSES.index(c) for c in man["class"]])
    rows = []
    for arm in ("slice_random", "patient_grouped"):
        idx, pr = [], []
        for f in range(5):
            z = np.load(state / ("probs_%s_%d.npz" % (arm, f)))
            idx.append(z["idx"]); pr.append(z["probs"])
        idx = np.concatenate(idx); pr = np.concatenate(pr)
        order = np.argsort(idx)
        idx, pr = idx[order], pr[order]
        subj = man["subject"].to_numpy()[idx]
        rows.append(pd.DataFrame({"split": arm, "subject": subj,
                                  "y_true": np.array(CLASSES)[y[idx]],
                                  "y_pred": np.array(CLASSES)[pr.argmax(1)],
                                  **{"p_" + c: pr[:, k] for k, c in enumerate(CLASSES)}}))
    sl = pd.concat(rows, ignore_index=True)
    sl.to_csv(OUT / "slice_predictions.csv.gz", index=False, compression="gzip", float_format="%.6f")
    sub = (sl.groupby(["split", "subject"])
             .agg({**{"p_" + c: "mean" for c in CLASSES}, "y_true": "first", "y_pred": "size"})
             .rename(columns={"y_pred": "n_slices"}).reset_index())
    sub["y_pred"] = np.array(CLASSES)[sub[["p_" + c for c in CLASSES]].to_numpy().argmax(1)]
    sub.to_csv(OUT / "subject_predictions.csv", index=False, float_format="%.6f")
    cells = {}
    for split in ("slice_random", "patient_grouped"):
        d = sub[sub["split"] == split]
        acc = float((d["y_true"] == d["y_pred"]).mean())
        rec = {c: float((d[d["y_true"] == c]["y_pred"] == c).mean()) for c in CLASSES}
        cells[split] = {"n_subjects": int(len(d)), "accuracy": round(acc, 4),
                        "balanced_accuracy": round(float(np.mean(list(rec.values()))), 4),
                        **{"recall_" + c: round(v, 4) for c, v in rec.items()}}
    a_ = sub[sub["split"] == "slice_random"].sort_values("subject").reset_index(drop=True)
    b_ = sub[sub["split"] == "patient_grouped"].sort_values("subject").reset_index(drop=True)
    ca = (a_["y_true"] == a_["y_pred"]).to_numpy(); cb = (b_["y_true"] == b_["y_pred"]).to_numpy()
    from math import comb
    only_a = int((ca & ~cb).sum()); only_b = int((~ca & cb).sum()); n = only_a + only_b
    p = min(1.0, 2.0 * sum(comb(n, k) for k in range(0, min(only_a, only_b) + 1)) / 2.0 ** n) if n else 1.0
    res = {"run": "linear_arm_rerun_20261214", "cells": cells,
           "mcnemar": {"slice_random_only_right": only_a, "patient_grouped_only_right": only_b,
                       "p_exact": p, "paired_subjects": int(len(ca))},
           "inflation": {"accuracy": round(cells["slice_random"]["accuracy"] - cells["patient_grouped"]["accuracy"], 4),
                         "balanced_accuracy": round(cells["slice_random"]["balanced_accuracy"] - cells["patient_grouped"]["balanced_accuracy"], 4)},
           "inputs": {p_.name: hashlib.sha256(p_.read_bytes()).hexdigest()
                      for p_ in sorted(state.glob("probs_*.npz"))}}
    (OUT / "cells.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["cells"], indent=1))


def retain():
    state = work / "state"
    for sub_, pattern in (("probs", "probs_*.npz"), ("meta", "meta_*.json")):
        d = OUT / sub_
        d.mkdir(exist_ok=True)
        for p in sorted(state.glob(pattern)):
            shutil.copy2(p, d / p.name)
    versions = {"python": platform.python_version(), "platform": platform.platform()}
    for mod in ("numpy", "pandas", "sklearn"):
        try:
            versions[mod] = __import__(mod).__version__
        except Exception:  # noqa: BLE001
            versions[mod] = "absent"
    (OUT / "command.txt").write_text(json.dumps(
        {"argv": sys.argv, "zip": str(Path(a.zip).resolve()), "work": str(work),
         "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "nproc": os.cpu_count(),
         "versions": versions}, indent=1) + "\n")
    lines = ["%s  %s" % (hashlib.sha256(p.read_bytes()).hexdigest(), p.relative_to(OUT))
             for p in sorted(OUT.rglob("*")) if p.is_file() and p.name != "manifest.sha256"]
    (OUT / "manifest.sha256").write_text("\n".join(lines) + "\n")
    print("retained %d files" % len(lines))


if a.stage in ("all", "prep"):
    prep()
if a.stage in ("all", "fit"):
    if not fit():
        sys.exit(0)
if a.stage in ("all", "retain"):
    retain()
print("stage %s done" % a.stage)
