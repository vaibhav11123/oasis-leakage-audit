"""Shared pieces of the FIT and SCORE commands: hashing, the frozen configuration, the layout.

The run directory holds everything a fold produced, so SCORE can regenerate the table without
torch and without the images:

    <work>/run_config.json        what this run is, and the hashes it was started from
    <work>/code/                  the repository's own pipeline, copied in, unmodified
    <work>/manifest/              images.csv, folds, and the 22,672-row sample
    <work>/work/X.npy, idx.npz    the prepared arrays
    <work>/work/run1/state/       probs_{arm}_{fold}.npz, meta_{arm}_{fold}.json, {arm}_{fold}.pt
    <work>/predictions.sha256     written after every fold, covering every file SCORE reads
    <work>/fit_log.jsonl          one line per completed fit
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

ZIP_SHA256 = "441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0"
ZIP_BYTES = 1322017985
CLASSES = ("non_demented", "very_mild", "mild", "moderate")
ARMS = ("random", "grouped")
N_FOLDS = 5
SLICES = 22672
SUBJECTS = 347
SUPPORT = {"non_demented": 266, "very_mild": 58, "mild": 21, "moderate": 2}
SLICE_SUPPORT = {"non_demented": 17632, "very_mild": 3600, "mild": 1312, "moderate": 128}
PARAMS = {
    "input": "64x64 grayscale uint8, /255 float32",
    "architecture": "Conv(1-16,3x3,pad1)+BN+ReLU+MaxPool2, Conv(16-32), Conv(32-64), global average pool, Linear(64-4)",
    "optimiser": "Adam 1e-3, batch 64, unweighted cross-entropy, no pretraining",
    "epochs": 3,
    "torch_seed": 1234,
    "batch_order_seed": "1000+fold",
    "aggregation": "mean softmax within patient, then argmax",
    "folds": "experiments/01_four_cells/make_splits.py, 5 folds, seed 20261212, on the full 86,437-row manifest",
    "sample": "every fourth slice of each 61-slice series: 22,672 slices, 347 subjects, 1,417 series",
    "tuning": "none: the recipe is the repository's documented one and was fixed before any fold ran",
}
CODE_FILES = ("manifest_from_zip.py", "run1_folds.py", "run1_prep.py", "run1_fit.py")
PREP_FILES = ("manifest/images.csv", "manifest/sample.csv", "manifest/splits/folds_patient_grouped.csv",
              "manifest/splits/folds_slice_random.csv", "work/X.npy", "work/idx.npz")


class ScoreError(RuntimeError):
    """A run that cannot be scored: the message names what is wrong and where."""


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def state_dir(work):
    return Path(work) / "work" / "run1" / "state"


def probs_path(work, arm, fold):
    return state_dir(work) / ("probs_%s_%d.npz" % (arm, fold))


def meta_path(work, arm, fold):
    return state_dir(work) / ("meta_%s_%d.json" % (arm, fold))


def config_path(work):
    return Path(work) / "run_config.json"


def read_config(work):
    p = config_path(work)
    if not p.exists():
        raise ScoreError("no run_config.json in %s: this directory is not a run" % work)
    return json.loads(p.read_text())


def write_predictions_manifest(work, arms=ARMS, n_folds=N_FOLDS):
    """Hash every file SCORE will read, so a hand-edited or half-written run cannot be scored."""
    work = Path(work)
    lines = []
    for arm in arms:
        for f in range(n_folds):
            for p in (probs_path(work, arm, f), meta_path(work, arm, f)):
                if p.exists():
                    lines.append("%s  %s" % (sha256(p), p.relative_to(work)))
    (work / "predictions.sha256").write_text("\n".join(sorted(lines)) + "\n")
    return work / "predictions.sha256"


def read_predictions_manifest(work):
    p = Path(work) / "predictions.sha256"
    if not p.exists():
        raise ScoreError("no predictions.sha256 in %s: nothing records what the saved predictions are" % work)
    out = {}
    for line in p.read_text().splitlines():
        if line.strip():
            h, _, rel = line.partition("  ")
            out[rel.strip()] = h
    return out


def log_fit(work, entry):
    with open(Path(work) / "fit_log.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")


def python_version():
    import platform
    return {"python": platform.python_version(), "platform": platform.platform()}


def require(cond, msg):
    if not cond:
        raise ScoreError(msg)
