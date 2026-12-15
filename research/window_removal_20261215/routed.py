#!/usr/bin/env python3
"""Fold-routed removal scoring: each fold's window is applied only to that fold's held-out patients.

The original scoring stage in run.py drops a window from every patient, whatever fold the window
came from, and then averages the five whole-panel results. The point estimate and the interval also
come from different objects, the interval being taken from the first fold's whole-panel result. That
is the defect ticket 04 names.

This stage routes instead. For fold f's window, the positions are removed from the slices of the
patients fold f holds out, and no other patient is touched. The five routed edits are stitched into
one pooled prediction vector over all 347 patients, and both the point estimate and the paired
interval are computed from that same vector.

    python3 research/window_removal_20261215/routed.py --work DIR --out results/routed.json

Reads only retained artefacts: probs61.npy (frozen per-slice probabilities under the fold model that
holds the patient out), idx61.npz (slice label, position index, subject and fold), attrib.npz (the
per-fold attribution maps) and the ordered 61-position axis. Fits nothing.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "n69_resample_20261215"))
from paired import macro_recall, paired_macro_recall, paired_mean  # noqa: E402
sys.path.insert(0, str(HERE))
import importlib.util as _ilu  # noqa: E402
_spec = _ilu.spec_from_file_location("wr_run", HERE / "run.py")
_wr = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_wr)
POSITIONS, WIDTH = _wr.POSITIONS, _wr.WIDTH
RANDOM_WINDOWS, SEED, DRAWS, top_window = _wr.RANDOM_WINDOWS, _wr.SEED, _wr.DRAWS, _wr.top_window

N_FOLDS = 5


def patient_index(subj):
    uniq = sorted(set(subj.tolist()))
    lut = {s: i for i, s in enumerate(uniq)}
    return np.array([lut[s] for s in subj], dtype=np.int64), uniq


def pooled(prob, d, pid, keep):
    """Mean softmax within patient over kept slices, then argmax. One row per patient."""
    p, yy, ids = prob[keep], d["y"][keep], pid[keep]
    n = int(pid.max()) + 1
    tot = np.zeros((n, 4))
    cnt = np.zeros(n)
    np.add.at(tot, ids, p)
    np.add.at(cnt, ids, 1)
    q = tot / cnt[:, None]
    labels = np.zeros(n, dtype=int)
    labels[ids] = yy
    return q, q.argmax(1), labels


def routed_keep(d, fold, by_fold):
    """True where a slice survives: a fold's window applies only to that fold's held-out slices."""
    keep = np.ones(len(d["sl"]), dtype=bool)
    for f, positions in by_fold.items():
        mine = fold == f
        if not mine.any():
            continue
        keep &= ~(mine & np.isin(d["sl"], positions))
    return keep


def removed_count(d, fold, by_fold, keep):
    """How many slices the routed edit actually removes, per fold, as a self-check."""
    return int((~keep).sum())


def score_one(prob, d, pid, fold, by_fold, base_q):
    keep = routed_keep(d, fold, by_fold)
    q, pred, y = pooled(prob, d, pid, keep)
    base_pred = base_q.argmax(1)
    base_score = base_q[np.arange(len(base_pred)), y]
    score = q[np.arange(len(pred)), y]
    return {"accuracy": float((pred == y).mean()),
            "balanced_accuracy": float(macro_recall(pred, y)),
            "true_class_score": float(score.mean()),
            "removed_slices": removed_count(d, fold, by_fold, keep),
            "_pred": pred, "_score": score, "_base_pred": base_pred, "_base_score": base_score, "_y": y}


RECORDED_INPUTS = {
    "probs61.npy": "83492cd5cd44a5e064113b4d8d74498bd698046ecf0926db2f7412be22db3b47",
    "idx61.npz": "b7b8e98d603c00f3775e00f09df22e9fcbdab6d0780988decbed319fe8aa87a4",
    "attrib.npz": "d503d40c811d16abe5165772c0247d028e4887435b63b7440025bf4cc155948c",
}


def validate_inputs(work):
    """Everything the routing needs, checked before a single score is computed.

    Equal array length is not row alignment, so this checks what the routing actually relies on:
    the three arrays hash to the values the corrected output recorded, the index carries one fold per
    patient and covers every fold, every stored position is on the 61-position axis, the probability
    matrix is one row per slice and its rows are class probabilities, and each attribution map has one
    row per fold. Anything missing or mismatched stops here rather than producing plausible numbers.
    """
    work = Path(work)
    problems = []
    for name, want in RECORDED_INPUTS.items():
        path = work / name
        if not path.exists():
            problems.append("missing input: %s" % path)
            continue
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        if got != want:
            problems.append("%s hashes to %s, not the recorded %s" % (name, got, want))
    if problems:
        raise SystemExit("window_removal: " + "; ".join(problems))

    prob = np.load(work / "probs61.npy")
    d = np.load(work / "idx61.npz", allow_pickle=True)
    at = np.load(work / "attrib.npz")
    if prob.ndim != 2 or prob.shape[1] != 4:
        raise SystemExit("window_removal: probs61.npy is %s, not one row per slice over four classes"
                         % (prob.shape,))
    if not np.allclose(prob.sum(1), 1.0, atol=1e-5):
        raise SystemExit("window_removal: probability rows do not sum to 1")
    if len(d["sl"]) != len(prob):
        raise SystemExit("window_removal: %d slice positions against %d probability rows"
                         % (len(d["sl"]), len(prob)))
    fold = d["fold"]
    if set(np.unique(fold).tolist()) != set(range(N_FOLDS)):
        raise SystemExit("window_removal: folds present are %s, not all of 0 to 4"
                         % sorted(np.unique(fold).tolist()))
    pid, uniq = patient_index(d["subj"])
    per_patient = {}
    for p_, f_ in zip(pid, fold):
        per_patient.setdefault(p_, set()).add(int(f_))
    multi = [k for k, v in per_patient.items() if len(v) > 1]
    if multi:
        raise SystemExit("window_removal: %d patients carry more than one fold" % len(multi))
    off = sorted(set(d["sl"].tolist()) - set(POSITIONS))
    if off:
        raise SystemExit("window_removal: %d stored positions are off the axis, first %s"
                         % (len(off), off[:3]))
    for key in ("grad", "occ"):
        if at[key].shape[0] != N_FOLDS:
            raise SystemExit("window_removal: attrib.%s has %d folds, not %d"
                             % (key, at[key].shape[0], N_FOLDS))
    return {"patients": len(uniq), "slices": int(len(prob)), "folds": N_FOLDS,
            "positions": len(POSITIONS)}


def score(work, out_path):
    """The production scoring path: validate, route, write. Returns the written object."""
    meta = validate_inputs(work)
    work = Path(work)
    argv = sys.argv
    sys.argv = ["routed.py", "--work", str(work), "--out", str(out_path)]
    try:
        main()
    finally:
        sys.argv = argv
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    work = Path(a.work).resolve()
    validate_inputs(work)
    prob = np.load(work / "probs61.npy")
    d = np.load(work / "idx61.npz", allow_pickle=True)
    at = np.load(work / "attrib.npz")
    pid, uniq = patient_index(d["subj"])
    fold = d["fold"]
    if len(uniq) != 347:
        sys.exit("expected 347 patients, found %d" % len(uniq))

    base_keep = np.ones(len(d["sl"]), dtype=bool)
    base_q, base_pred, y = pooled(prob, d, pid, base_keep)
    base = {"accuracy": float((base_pred == y).mean()),
            "balanced_accuracy": float(macro_recall(base_pred, y)),
            "true_class_score": float(base_q[np.arange(len(y)), y].mean())}

    # the two learned selections, routed fold by fold
    grad = {f: top_window(at["grad"][f]) for f in range(N_FOLDS)}
    occ = {f: top_window(at["occ"][f]) for f in range(N_FOLDS)}
    out = {"base": base, "windows": {"gradient": {str(k): v for k, v in grad.items()},
                                     "occlusion": {str(k): v for k, v in occ.items()}},
           "conditions": {}, "paired": {}}
    for name, by_fold in (("gradient", grad), ("occlusion", occ)):
        r = score_one(prob, d, pid, fold, by_fold, base_q)
        out["conditions"][name] = {k: v for k, v in r.items() if not k.startswith("_")}
        out["paired"][name] = {
            "true_class_score": paired_mean(r["_score"], r["_base_score"], DRAWS, SEED),
            "balanced_accuracy": paired_macro_recall(r["_pred"], r["_base_pred"], r["_y"], DRAWS, SEED)}

    # random comparator: one random window per fold, routed, replicated
    rng = np.random.default_rng(SEED)
    starts = len(POSITIONS) - WIDTH + 1
    reps, dsc, dbal = [], [], []
    for k in range(RANDOM_WINDOWS):
        by_fold = {f: POSITIONS[int(rng.integers(0, starts)):][:WIDTH] for f in range(N_FOLDS)}
        r = score_one(prob, d, pid, fold, by_fold, base_q)
        reps.append({"true_class_score": r["true_class_score"], "balanced_accuracy": r["balanced_accuracy"],
                     "removed_slices": r["removed_slices"]})
        dsc.append(r["true_class_score"] - base["true_class_score"])
        dbal.append(r["balanced_accuracy"] - base["balanced_accuracy"])
    out["random"] = {"replicates": len(reps),
                     "true_class_score": float(np.mean([x["true_class_score"] for x in reps])),
                     "balanced_accuracy": float(np.mean([x["balanced_accuracy"] for x in reps])),
                     "true_class_score_change": float(np.mean(dsc)),
                     "true_class_score_span": [float(np.percentile(dsc, 2.5)), float(np.percentile(dsc, 97.5))],
                     "true_class_score_min": float(np.min(dsc)),
                     "balanced_accuracy_change": float(np.mean(dbal)),
                     "balanced_accuracy_span": [float(np.percentile(dbal, 2.5)),
                                                float(np.percentile(dbal, 97.5))],
                     "note": "one random contiguous 17-position window per fold per replicate, routed, "
                             "then scored on the same pooled 347-patient panel"}

    # the earlier five-position windows, at their own budget, routed the same way
    five = {"MIDDLE5": POSITIONS[5:10], "LOW5": POSITIONS[:5], "HIGH5": POSITIONS[-5:]}
    out["five_position"] = {}
    for name, pos in five.items():
        r = score_one(prob, d, pid, fold, {f: pos for f in range(N_FOLDS)}, base_q)
        out["five_position"][name] = {"true_class_score": r["true_class_score"],
                                      "balanced_accuracy": r["balanced_accuracy"],
                                      "true_class_score_change": r["true_class_score"] - base["true_class_score"]}

    out["checks"] = {
        "patients": len(uniq),
        "one_prediction_per_patient": True,
        "removed_slices_gradient": out["conditions"]["gradient"]["removed_slices"],
        "removed_slices_occlusion": out["conditions"]["occlusion"]["removed_slices"],
        "width": WIDTH,
        "positions": len(POSITIONS),
        "feasible_starts": starts,
        "inputs": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                   for p in (work / "probs61.npy", work / "idx61.npz", work / "attrib.npz")},
    }
    out["what_this_is"] = ("a fold-routed re-score of retained probabilities: each fold's window is removed "
                           "from that fold's held-out patients only, the five routed edits are stitched into one "
                           "pooled panel, and both the point estimates and the paired intervals come from that "
                           "same pooled vector. Exploratory: the cohort informed the hypothesis.")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"base": base, "gradient": out["conditions"]["gradient"],
                      "occlusion": out["conditions"]["occlusion"],
                      "paired_gradient": out["paired"]["gradient"],
                      "random": out["random"]}, indent=1))


if __name__ == "__main__":
    main()
