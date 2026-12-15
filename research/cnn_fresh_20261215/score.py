#!/usr/bin/env python3
"""SCORE: regenerate the four-cell table from saved out-of-fold predictions, without fitting.

    python3 research/cnn_fresh_20261215/score.py --work DIR --out results/table.json
    python3 research/cnn_fresh_20261215/score.py --self-test

No torch, no images, no checkpoints: this reads only `probs_{arm}_{fold}.npz` and the prepared
`idx.npz`, so running it in a clean directory proves the table regenerates from the predictions
rather than from the fitting process that produced them.

It refuses a run rather than scoring it quietly. A missing fold, a slice scored twice or not at
all, a prediction file that does not match what the run recorded, a prepared array that changed,
or an archive hash that is not the documented export each stop the run with a message naming the
file and the fold. `--self-test` builds those three cases and asserts each is rejected.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402

DRAWS = 2000
SEED = 20261215


# ---------------------------------------------------------------- load and validate

def load(work, require_complete=True):
    work = Path(work)
    cfg = C.read_config(work)
    arms = cfg.get("arms") or list(C.ARMS)
    n_folds = int(cfg.get("n_folds") or C.N_FOLDS)

    C.require(cfg["zip"]["sha256"] == C.ZIP_SHA256,
              "this run was prepared from archive %s, not the documented export" % cfg["zip"]["sha256"])
    idx_path = work / "work/idx.npz"
    C.require(idx_path.exists(), "no prepared array at %s" % idx_path)
    want = (cfg.get("prep") or {}).get("work/idx.npz")
    C.require(want is not None and C.sha256(idx_path) == want,
              "the prepared array changed since this run was prepared: %s" % idx_path)

    d = np.load(idx_path, allow_pickle=True)
    n = len(d["y"])
    want_slices = int((cfg.get("expected") or {}).get("slices", C.SLICES))
    C.require(n == want_slices, "the prepared sample is %d slices, not %d" % (n, want_slices))

    recorded = C.read_predictions_manifest(work)
    run = {"config": cfg, "arms": arms, "n_folds": n_folds, "idx": d,
           "work": work, "predictions": {}}
    for arm in arms:
        parts = {}
        for f in range(n_folds):
            p = C.probs_path(work, arm, f)
            if not p.exists() and not require_complete:
                continue
            C.require(p.exists(), "missing fold: %s fold %d has no saved predictions at %s"
                      % (arm, f, p))
            rel = str(p.relative_to(work))
            C.require(rel in recorded,
                      "manifest mismatch: %s is not listed in predictions.sha256" % rel)
            C.require(recorded[rel] == C.sha256(p),
                      "manifest mismatch: %s does not hash to what predictions.sha256 records" % rel)
            z = np.load(p)
            C.require("idx" in z and "probs" in z, "%s does not carry idx and probs" % rel)
            parts[f] = (z["idx"].astype(np.int64), z["probs"].astype(np.float64))
        C.require(parts, "%s has no saved predictions at all" % arm)
        all_idx = np.concatenate([parts[f][0] for f in sorted(parts)])
        C.require(len(np.unique(all_idx)) == len(all_idx),
                  "%s scores %d slices but only %d distinct ones: a slice has two out-of-fold "
                  "predictions" % (arm, len(all_idx), len(np.unique(all_idx))))
        if require_complete:
            C.require(len(all_idx) == n,
                      "%s covers %d of the %d prepared slices" % (arm, len(all_idx), n))
        # each fold's predictions must be exactly the slices that fold holds out
        fold = d["fold_%s" % arm]
        for f in sorted(parts):
            C.require(set(parts[f][0].tolist()) == set(np.where(fold == f)[0].tolist()),
                      "%s fold %d does not score exactly that fold's held-out slices" % (arm, f))
        run["predictions"][arm] = parts
    return run


# ---------------------------------------------------------------- the table

def macro_recall(pred, y):
    rec = []
    for c in range(len(C.CLASSES)):
        m = y == c
        rec.append(float((pred[m] == c).mean()) if m.any() else 0.0)
    return float(np.mean(rec)), rec


def patient_table(idx, prob, subj, y):
    order = sorted(set(subj.tolist()))
    pred = np.zeros(len(order), dtype=int)
    labels = np.zeros(len(order), dtype=int)
    for i, s in enumerate(order):
        m = subj == s
        pred[i] = int(prob[m].mean(0).argmax())
        labels[i] = int(y[m][0])
    bal, rec = macro_recall(pred, labels)
    return {"subjects": len(order), "accuracy": float((pred == labels).mean()),
            "balanced_accuracy": bal,
            "recall": {c: rec[i] for i, c in enumerate(C.CLASSES)},
            "support": {c: int((labels == i).sum()) for i, c in enumerate(C.CLASSES)},
            "confusion": [[int(((labels == i) & (pred == j)).sum()) for j in range(len(C.CLASSES))]
                          for i in range(len(C.CLASSES))]}, pred, labels


def slice_table(prob, y):
    pred = prob.argmax(1)
    bal, rec = macro_recall(pred, y)
    return {"slices": int(len(y)), "accuracy": float((pred == y).mean()),
            "balanced_accuracy": bal, "recall": {c: rec[i] for i, c in enumerate(C.CLASSES)}}


def table(run):
    d = run["idx"]
    subj, y = d["subj"], d["y"].astype(int)
    order = sorted(set(subj.tolist()))
    labels = np.array([int(y[subj == s][0]) for s in order])
    out = {"run": run["config"].get("run"), "cohort": {"slices": int(len(y)),
           "subjects": len(order),
           "slice_support": {c: int((y == i).sum()) for i, c in enumerate(C.CLASSES)},
           "support": {c: int((labels == i).sum()) for i, c in enumerate(C.CLASSES)}},
           "inputs": {"zip_sha256": run["config"]["zip"]["sha256"],
                      "config_sha256": C.sha256(C.config_path(run["work"])),
                      "predictions_sha256": C.sha256(run["work"] / "predictions.sha256")},
           "arms": {}, "asserts": {}}
    patients = {}
    for arm in run["arms"]:
        n = len(y)
        prob = np.zeros((n, len(C.CLASSES)))
        for f, (i, p) in run["predictions"][arm].items():
            prob[i] = p
        C.require(np.all(prob.sum(1) > 0), "%s leaves a slice without a prediction" % arm)
        pt, pred, labels = patient_table(np.arange(n), prob, subj, y)
        out["arms"][arm] = {"slice_level": slice_table(prob, y), "patient_level": pt,
                            "folds": {str(f): int(len(run["predictions"][arm][f][0]))
                                      for f in run["predictions"][arm]}}
        patients[arm] = (pred, labels)
    a, b = run["arms"][0], run["arms"][1]
    pa, la = patients[a]
    pb, lb = patients[b]
    C.require(np.array_equal(la, lb), "the two arms do not score the same patients in the same order")
    rng = np.random.default_rng(SEED)
    diffs_acc, diffs_bal = [], []
    for _ in range(DRAWS):
        take = rng.integers(0, len(la), len(la))
        ya = la[take]
        diffs_acc.append(float((pa[take] == ya).mean() - (pb[take] == ya).mean()))
        diffs_bal.append(macro_recall(pa[take], ya)[0] - macro_recall(pb[take], ya)[0])
    gap = {}
    for name, base, diffs in (("accuracy", "accuracy", diffs_acc),
                              ("balanced_accuracy", "balanced_accuracy", diffs_bal)):
        gap[name] = {"mean": out["arms"][a]["patient_level"][base] - out["arms"][b]["patient_level"][base],
                     "ci": [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))]}
    # per-arm patient intervals, the exact paired McNemar, and the two inflations in points
    rng2 = np.random.default_rng(SEED)
    for arm, (pred, labels_) in patients.items():
        accs, bals = [], []
        for _ in range(DRAWS):
            take = rng2.integers(0, len(labels_), len(labels_))
            yt = labels_[take]
            accs.append(float((pred[take] == yt).mean()))
            bals.append(macro_recall(pred[take], yt)[0])
        out["arms"][arm]["patient_level"]["accuracy_ci"] = [float(np.percentile(accs, 2.5)),
                                                           float(np.percentile(accs, 97.5))]
        out["arms"][arm]["patient_level"]["balanced_accuracy_ci"] = [float(np.percentile(bals, 2.5)),
                                                                    float(np.percentile(bals, 97.5))]
    from math import comb
    a_only = int(((pa == la) & (pb != lb)).sum())
    b_only = int(((pb == lb) & (pa != la)).sum())
    n = a_only + b_only
    p_exact = min(1.0, 2 * sum(comb(n, k) for k in range(0, min(a_only, b_only) + 1)) / 2 ** n)
    out["mcnemar"] = {"slice_random_only_right": a_only, "patient_grouped_only_right": b_only,
                      "paired_patients": int(len(la)), "p_exact_two_sided": p_exact}
    out["inflation"] = {"accuracy_points": round(100 * gap["accuracy"]["mean"], 2),
                        "balanced_points": round(100 * gap["balanced_accuracy"]["mean"], 2),
                        # the same difference taken between the cells as they are reported, four
                        # decimals each: the paper's points are these, not the unrounded gap
                        "accuracy_points_from_reported_cells":
                            round(100 * (round(out["arms"][a]["patient_level"]["accuracy"], 4)
                                         - round(out["arms"][b]["patient_level"]["accuracy"], 4)), 2),
                        "balanced_points_from_reported_cells":
                            round(100 * (round(out["arms"][a]["patient_level"]["balanced_accuracy"], 4)
                                         - round(out["arms"][b]["patient_level"]["balanced_accuracy"], 4)), 2)}
    out["gap"] = {"slice_random_minus_patient_grouped": gap, "paired_patients": int(len(la)),
                  "draws": DRAWS, "seed": SEED,
                  "note": "patients resampled, both arms in the same draw; conditional on the fitted runs"}
    out["asserts"] = {
        "every_slice_scored_once_per_arm": True,
        "same_patients_in_both_arms": True,
        "patient_support_is_266_58_21_2": out["cohort"]["support"] == C.SUPPORT,
        "balanced_accuracy_is_the_mean_of_four_recalls": all(
            abs(out["arms"][arm]["patient_level"]["balanced_accuracy"]
                - float(np.mean(list(out["arms"][arm]["patient_level"]["recall"].values())))) < 1e-12
            for arm in run["arms"]),
    }
    return out


def fold_metrics(run):
    """Each fitted fold's own metrics, from its own saved predictions.

    This is what a smoke test reads: it needs one fold per arm, not a complete run, and it never
    writes a four-cell table. Patients are scored within the fold, so a fold that holds two of a
    class reports that class's recall on those two.
    """
    d = run["idx"]
    subj, y = d["subj"], d["y"].astype(int)
    out = {}
    for arm in run["arms"]:
        out[arm] = {}
        for f, (i, p) in sorted(run["predictions"][arm].items()):
            pt, _pred, _lab = patient_table(i, p, subj[i], y[i])
            out[arm][str(f)] = {"slices": int(len(i)), "patients": pt["subjects"],
                                "accuracy": pt["accuracy"], "balanced_accuracy": pt["balanced_accuracy"],
                                "recall": pt["recall"], "support": pt["support"],
                                "slice_accuracy": slice_table(p, y[i])["accuracy"]}
    return out


# ---------------------------------------------------------------- the rejection cases

def _fixture(root, n_folds=2, arms=("random", "grouped")):
    """A tiny, internally consistent run: 8 slices, 4 patients, 2 folds."""
    work = Path(root) / "run"
    state = C.state_dir(work)
    state.mkdir(parents=True, exist_ok=True)
    (work / "work").mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(7)
    n = 8
    subj = np.array(["p1", "p1", "p2", "p2", "p3", "p3", "p4", "p4"], dtype=object)
    y = np.array([0, 0, 0, 0, 1, 1, 1, 1], dtype=np.int64)
    folds = np.array([0, 1, 0, 1, 0, 1, 0, 1], dtype=np.int64)
    np.savez(work / "work/idx.npz", subj=subj, y=y, sl=np.arange(n), path=np.arange(n),
             fold_random=folds, fold_grouped=folds)
    probs = rng.dirichlet(np.ones(4), size=n)
    for arm in arms:
        for f in range(n_folds):
            i = np.where(folds == f)[0]
            np.savez(state / ("probs_%s_%d.npz" % (arm, f)), idx=i, probs=probs[i])
            (state / ("meta_%s_%d.json" % (arm, f))).write_text(json.dumps({"arm": arm, "fold": f}))
    cfg = {"run": "fixture", "zip": {"sha256": C.ZIP_SHA256, "bytes": C.ZIP_BYTES},
           "prep": {"work/idx.npz": C.sha256(work / "work/idx.npz")},
           "arms": list(arms), "n_folds": n_folds, "params": C.PARAMS,
           "expected": {"slices": n, "subjects": 4,
                        "support": {"non_demented": 4, "very_mild": 4, "mild": 0, "moderate": 0}}}
    C.config_path(work).write_text(json.dumps(cfg))
    C.write_predictions_manifest(work, arms=list(arms), n_folds=n_folds)
    return work


def self_test():
    problems = []
    checks = 0

    def expect(name, mutate, needle):
        nonlocal checks
        checks += 1
        with tempfile.TemporaryDirectory() as tmp:
            work = _fixture(tmp)
            mutate(work)
            try:
                load(work)
            except C.ScoreError as exc:
                if needle not in str(exc):
                    problems.append("%s: rejected for the wrong reason (%s)" % (name, exc))
            else:
                problems.append("%s: the scorer accepted it" % name)

    def drop_fold(work):
        p = C.probs_path(work, "grouped", 1)
        p.unlink()
        C.write_predictions_manifest(work, arms=("random", "grouped"), n_folds=2)

    def duplicate_rows(work):
        p = C.probs_path(work, "random", 0)
        z = np.load(p)
        i = z["idx"].copy()
        i[1] = i[0]
        np.savez(p, idx=i, probs=z["probs"])
        C.write_predictions_manifest(work, arms=("random", "grouped"), n_folds=2)

    def edit_after_manifest(work):
        p = C.probs_path(work, "random", 1)
        z = np.load(p)
        np.savez(p, idx=z["idx"], probs=z["probs"] * 0.5)

    def shrink_array(work):
        d = np.load(work / "work/idx.npz", allow_pickle=True)
        np.savez(work / "work/idx.npz", **{k: d[k][:4] for k in d.files})

    expect("a missing fold", drop_fold, "missing fold")
    expect("a slice scored twice", duplicate_rows, "two out-of-fold predictions")
    expect("a file changed after the manifest", edit_after_manifest, "manifest mismatch")
    expect("a prepared array that changed", shrink_array, "prepared array changed")

    # and a clean run must be accepted
    checks += 1
    with tempfile.TemporaryDirectory() as tmp:
        work = _fixture(tmp)
        try:
            run = load(work)
            t = table(run)
            if t["cohort"]["slices"] != 8:
                problems.append("a clean fixture scored %d slices" % t["cohort"]["slices"])
        except C.ScoreError as exc:
            problems.append("a clean fixture was rejected: %s" % exc)

    print("score self-test: %d checks, %d problem(s)" % (checks, len(problems)))
    for p in problems:
        print("  PROBLEM " + p)
    return 1 if problems else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work")
    ap.add_argument("--out", default=str(HERE / "results" / "table.json"))
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--fold-metrics", action="store_true",
                    help="score the folds that exist, one per arm, and write no four-cell table")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    C.require(bool(a.work), "pass --work DIR, or --self-test")
    if a.fold_metrics:
        run = load(a.work, require_complete=False)
        fm = fold_metrics(run)
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({"partial": True, "folds": fm,
                                   "predictions_sha256": C.sha256(Path(a.work) / "predictions.sha256")},
                                  indent=1) + "\n")
        print(json.dumps(fm, indent=1))
        print("wrote %s (fold metrics only, not a four-cell table)" % out)
        return 0
    run = load(a.work)
    t = table(run)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(t, indent=1) + "\n")
    print(json.dumps({"arms": {arm: {k: t["arms"][arm]["patient_level"][k]
                                    for k in ("accuracy", "balanced_accuracy")}
                               for arm in t["arms"]}, "gap": t["gap"],
                      "asserts": t["asserts"]}, indent=1))
    print("wrote %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
