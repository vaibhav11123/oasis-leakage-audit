#!/usr/bin/env python3
"""The border-donor probe, refitted end to end and frozen: protocol, fit, four arms, scores.

Nothing here is borrowed from the 13 December delivery, which shipped 28 aggregate rows and no code.
Every choice this run makes that the delivery does not pin is written down in outputs/protocol.json
before the scores are read, and the differences are listed in docs.

    python3 research/border_refit_20261215/protocol.py fit     # fit, score, bundle
    python3 research/border_refit_20261215/protocol.py arms    # arms only, from a saved bundle

Bundle: <store>/bundle/*.joblib plus <store>/manifest.json, hashed with SHA-256. Participant-linked
predictions stay in <store>, never in the repository.
"""
from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import os
import re
import zipfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PANEL = os.path.join(os.path.dirname(HERE), "exposure_curve_20261215", "outputs", "panel.json")
STORE = os.path.expanduser("~/oasis-audit-data/border_refit_20261215")
RUN_ID = "border_refit_20261215"
RING_WIDTH = 2          # 12.5 percent of the 16-pixel frame, fixed before any score
C = 1.0
MAX_ITER = 1000
POSITIONS = list(range(100, 161, 5))
PAT = re.compile(r"^Data/([^/]+)/OAS1_(\d+)_MR(\d+)_mpr-(\d+)_(\d+)\.jpg$", re.I)


def arms_module():
    spec = importlib.util.spec_from_file_location(
        "arms", os.path.join(os.path.dirname(HERE), "border_auroc_20261213", "arms.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def decode(panel, zip_path):
    """Every patient's evaluation acquisition, 61 slices of 16x16 grayscale, in [0, 1]."""
    want = {(p["patient"], p["eval_acq"]) for p in panel["patients"]}
    out = {}
    with zipfile.ZipFile(zip_path) as z:
        for name in z.namelist():
            m = PAT.match(name)
            if not m:
                continue
            cls, sub, mr, acq, pos = m.groups()
            key = (sub, int(acq))
            if key not in want:
                continue
            img = Image.open(io.BytesIO(z.read(name))).convert("L").resize((16, 16), Image.BOX)
            arr = np.asarray(img, dtype=np.float32).reshape(-1) / 255.0
            out.setdefault(key, np.zeros((61, 256), dtype=np.float32))[int(pos) - 100] = arr
    missing = want - set(out)
    if missing:
        raise SystemExit("decoded %d of %d acquisitions; missing %s" % (len(out), len(want), sorted(missing)[:5]))
    return out


def fit_fold(feats, train, weight):
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    X, y = [], []
    for p in train:
        arr = feats[(p["patient"], p["eval_acq"])]
        X.append(arr)
        y.append(np.full(61, int(p["class_index"] >= 1)))
    X = np.concatenate(X); y = np.concatenate(y)
    pipe = Pipeline([("scaler", StandardScaler()),
                     ("logreg", LogisticRegression(C=C, max_iter=MAX_ITER, solver="lbfgs",
                                                   class_weight=weight))])
    pipe.fit(X, y)
    return pipe, int(len(y))


def build_arm(feats, ev, tr, arm, rng):
    """Query slices for one arm, every edit through arms.apply_edit."""
    A = arms_module()
    by_class = {}
    for q in tr:
        by_class.setdefault(q["class_index"], []).append(q)
    out = {}
    for p in ev:
        arr = feats[(p["patient"], p["eval_acq"])]
        rows = []
        for pos in POSITIONS:
            img = arr[pos - 100].reshape(16, 16)
            if arm == "original":
                rows.append(img)
                continue
            if arm == "self_paste":
                donor = img
            else:
                same = arm == "same_class_donor"
                pool = [q for ci, qs in by_class.items() if (ci == p["class_index"]) == same for q in qs]
                if not pool:
                    pool = [q for qs in by_class.values() for q in qs]
                q = pool[int(rng.integers(0, len(pool)))]
                donor = feats[(q["patient"], q["eval_acq"])][pos - 100].reshape(16, 16)
            edited, _ = A.apply_edit(img, donor, RING_WIDTH)
            rows.append(edited)
        out[p["patient"]] = np.stack(rows).reshape(len(POSITIONS), -1)
    return out


def auroc(scores, labels):
    scores = np.asarray(scores, dtype=float); labels = np.asarray(labels, dtype=int)
    pos, neg = scores[labels == 1], scores[labels == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    order = np.argsort(np.concatenate([pos, neg]), kind="mergesort")
    ranks = np.empty(len(order), dtype=float)
    ranks[order] = np.arange(1, len(order) + 1)
    # average ranks for ties
    allv = np.concatenate([pos, neg])
    for v in np.unique(allv):
        idx = np.where(allv == v)[0]
        if len(idx) > 1:
            ranks[idx] = ranks[idx].mean()
    r_pos = ranks[:len(pos)].sum()
    return float((r_pos - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def seed_for(*parts):
    """A stable seed: builtin hash() is salted per process, so a replay would draw different donors."""
    return int.from_bytes(hashlib.sha256("|".join(str(x) for x in parts).encode()).digest()[:4], "big")


def _load_joblib(path):
    import joblib
    return joblib.load(path)


def cmd_fit(zip_path, store, out):
    import joblib
    import sklearn
    panel = json.load(open(PANEL, encoding="utf-8"))
    feats = decode(panel, zip_path)
    os.makedirs(os.path.join(store, "bundle"), exist_ok=True)
    os.makedirs(out, exist_ok=True)
    patients = panel["patients"]
    folds = sorted({p["fold"] for p in patients})
    protocol = {
        "run_id": RUN_ID, "panel": PANEL, "panel_patients": len(patients),
        "panel_seed": 20260615, "fold_scheme": "the five patient-disjoint folds of exposure_curve_20261215",
        "positive_class": "CDR 0.5 or worse, i.e. class_index >= 1",
        "features": "16x16 grayscale / 255, standardized inside each training fold",
        "model": "LogisticRegression C=1.0, lbfgs, max_iter 1000, unweighted and class_weight=balanced",
        "ring_width_px": RING_WIDTH,
        "evaluation_positions": POSITIONS,
        "readout": "patient-level mean positive-class probability, AUROC against CDR 0.5 or worse",
        "arms": ["original", "self_paste", "same_class_donor", "opposite_class_donor"],
        "donor_rule": "a training-fold patient of the same class (or of a different class for the opposite arm), same stored position, drawn uniformly with a seeded rng",
        "input": {"zip": zip_path, "sha256": sha256_file(zip_path)},
        "versions": {"python": __import__("sys").version.split()[0], "numpy": np.__version__,
                     "scikit-learn": sklearn.__version__},
        "code_sha256": {f: sha256_file(os.path.join(HERE, f)) for f in ("protocol.py",)},
        "arms_module_sha256": sha256_file(os.path.join(os.path.dirname(HERE), "border_auroc_20261213", "arms.py")),
    }
    json.dump(protocol, open(os.path.join(out, "protocol.json"), "w", encoding="utf-8"), indent=1)

    scores = {}          # weight -> fold -> arm -> {patient: prob}
    bundle = {}
    for weight, wname in ((None, "unweighted"), ("balanced", "classweighted")):
        scores[wname] = {}
        for fold in folds:
            ev = [p for p in patients if p["fold"] == fold]
            tr = [p for p in patients if p["fold"] != fold]
            pipe, n_train = fit_fold(feats, tr, weight)
            path = os.path.join(store, "bundle", "fold%d_%s.joblib" % (fold, wname))
            joblib.dump({"pipeline": pipe, "fold": fold, "weighting": wname,
                         "class_order": pipe.named_steps["logreg"].classes_.tolist(),
                         "train_patients": [p["patient"] for p in tr],
                         "eval_patients": [p["patient"] for p in ev],
                         "ring_width_px": RING_WIDTH, "run_id": RUN_ID}, path)
            bundle[os.path.relpath(path, store)] = sha256_file(path)
            scores[wname][fold] = {}
            for arm in ("original", "self_paste", "same_class_donor", "opposite_class_donor"):
                rng = np.random.default_rng(seed_for(RUN_ID, fold, arm, wname))
                queries = build_arm(feats, ev, tr, arm, rng)
                ids = sorted(queries)
                X = np.concatenate([queries[k] for k in ids])
                prob = pipe.predict_proba(X)[:, list(pipe.named_steps["logreg"].classes_).index(1)]
                prob = prob.reshape(len(ids), len(POSITIONS)).mean(1)
                scores[wname][fold][arm] = {k: float(v) for k, v in zip(ids, prob)}
            print("fold %d %s: %d training slices, arms scored" % (fold, wname, n_train), flush=True)

    truth = {p["patient"]: int(p["class_index"] >= 1) for p in patients}
    pooled = {}
    for wname, by_fold in scores.items():
        pooled[wname] = {}
        for arm in ("original", "self_paste", "same_class_donor", "opposite_class_donor"):
            ids = sorted(k for f in by_fold for k in by_fold[f][arm])
            pooled[wname][arm] = auroc([by_fold[f][arm][k] for f in by_fold for k in by_fold[f][arm]],
                                       [truth[k] for f in by_fold for k in by_fold[f][arm]])
    rng = np.random.default_rng(20261215)
    contrasts = {}
    for wname, by_fold in scores.items():
        ids = sorted(k for f in by_fold for k in by_fold[f]["original"])
        base = np.array([next(by_fold[f]["original"][k] for f in by_fold if k in by_fold[f]["original"]) for k in ids])
        y = np.array([truth[k] for k in ids])
        contrasts[wname] = {}
        for arm in ("self_paste", "same_class_donor", "opposite_class_donor"):
            a = np.array([next(by_fold[f][arm][k] for f in by_fold if k in by_fold[f][arm]) for k in ids])
            draws = []
            for _ in range(2000):
                idx = rng.integers(0, len(ids), len(ids))
                draws.append(auroc(a[idx], y[idx]) - auroc(base[idx], y[idx]))
            contrasts[wname][arm] = {"d_auroc": pooled[wname][arm] - pooled[wname]["original"],
                                     "interval": [float(np.percentile(draws, 2.5)),
                                                  float(np.percentile(draws, 97.5))]}
    result = {"run_id": RUN_ID, "auroc": pooled, "contrasts_vs_original": contrasts,
              "patients": len(patients), "folds": len(folds)}
    json.dump(result, open(os.path.join(out, "scores.json"), "w", encoding="utf-8"), indent=1)
    os.makedirs(store, exist_ok=True)
    json.dump({"per_patient": scores}, open(os.path.join(store, "per_patient.json"), "w", encoding="utf-8"))
    manifest = {"run_id": RUN_ID, "input": protocol["input"], "protocol_sha256":
                sha256_file(os.path.join(out, "protocol.json")),
                "code_sha256": protocol["code_sha256"],
                "arms_module_sha256": protocol["arms_module_sha256"],
                "versions": protocol["versions"], "files": bundle}
    json.dump(manifest, open(os.path.join(store, "manifest.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps(result, indent=1))
    print("bundle manifest: %s" % os.path.join(store, "manifest.json"))
    print("manifest sha256: %s" % sha256_file(os.path.join(store, "manifest.json")))
    return 0


def cmd_arms(bundle_dir, out):
    """Recover from a bundle alone: verify every hash, load the frozen pipelines, redo the arms."""
    import joblib
    manifest = json.load(open(os.path.join(bundle_dir, "manifest.json"), encoding="utf-8"))
    bad = [k for k, v in manifest["files"].items()
           if sha256_file(os.path.join(bundle_dir, k)) != v]
    if bad:
        raise SystemExit("hash mismatch: %s" % bad)
    panel = json.load(open(PANEL, encoding="utf-8"))
    feats = decode(panel, manifest["input"]["zip"])
    store_pred = json.load(open(os.path.join(bundle_dir, "per_patient.json"), encoding="utf-8"))["per_patient"]
    truth = {p["patient"]: int(p["class_index"] >= 1) for p in panel["patients"]}
    diffs, recomputed = 0, {}
    for wname in ("unweighted", "classweighted"):
        recomputed[wname] = {}
        for fold in sorted({p["fold"] for p in panel["patients"]}):
            blob = joblib.load(os.path.join(bundle_dir, manifest["files"] and
                                            [k for k in manifest["files"] if k.endswith(
                                                "fold%d_%s.joblib" % (fold, wname))][0]))
            pipe = blob["pipeline"]
            if blob["class_order"] != pipe.named_steps["logreg"].classes_.tolist():
                raise SystemExit("class order does not match the saved one")
            ev = [p for p in panel["patients"] if p["fold"] == fold]
            tr = [p for p in panel["patients"] if p["fold"] != fold]
            recomputed[wname][fold] = {}
            for arm in ("original", "self_paste", "same_class_donor", "opposite_class_donor"):
                rng = np.random.default_rng(seed_for(RUN_ID, fold, arm, wname))
                queries = build_arm(feats, ev, tr, arm, rng)
                ids = sorted(queries)
                X = np.concatenate([queries[k] for k in ids])
                prob = pipe.predict_proba(X)[:, list(pipe.named_steps["logreg"].classes_).index(1)]
                prob = prob.reshape(len(ids), len(POSITIONS)).mean(1)
                for k, v in zip(ids, prob):
                    old = store_pred[wname][str(fold)][arm][k]
                    if abs(old - float(v)) > 1e-12:
                        diffs += 1
                    recomputed[wname][fold].setdefault(arm, {})[k] = float(v)
    pooled = {w: {arm: auroc([recomputed[w][f][arm][k] for f in recomputed[w] for k in recomputed[w][f][arm]],
                             [truth[k] for f in recomputed[w] for k in recomputed[w][f][arm]])
                  for arm in ("original", "self_paste", "same_class_donor", "opposite_class_donor")}
              for w in recomputed}
    rng2 = np.random.default_rng(20261215)
    contrasts = {}
    for wname, by_fold in recomputed.items():
        ids = sorted(k for f in by_fold for k in by_fold[f]["original"])
        base = np.array([next(by_fold[f]["original"][k] for f in by_fold if k in by_fold[f]["original"]) for k in ids])
        y = np.array([truth[k] for k in ids])
        contrasts[wname] = {}
        for arm in ("self_paste", "same_class_donor", "opposite_class_donor"):
            a = np.array([next(by_fold[f][arm][k] for f in by_fold if k in by_fold[f][arm]) for k in ids])
            draws = []
            for _ in range(2000):
                idx = rng2.integers(0, len(ids), len(ids))
                draws.append(auroc(a[idx], y[idx]) - auroc(base[idx], y[idx]))
            contrasts[wname][arm] = {"d_auroc": pooled[wname][arm] - pooled[wname]["original"],
                                     "interval": [float(np.percentile(draws, 2.5)),
                                                  float(np.percentile(draws, 97.5))]}
    receipt = {"run_id": RUN_ID, "bundle_dir": bundle_dir, "hashes_verified":
               len(manifest["files"]), "per_patient_differences": diffs, "auroc": pooled,
               "contrasts_vs_original": contrasts}
    os.makedirs(out, exist_ok=True)
    json.dump(receipt, open(os.path.join(out, "replay_receipt.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps(receipt, indent=1))
    return 0 if diffs == 0 else 1


if __name__ == "__main__":
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else "fit"
    if cmd == "fit":
        sys.exit(cmd_fit("/home/sandbox/oasis/imagesoasis.zip", STORE, os.path.join(HERE, "outputs")))
    elif cmd == "arms":
        sys.exit(cmd_arms(sys.argv[2] if len(sys.argv) > 2 else STORE,
                          sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "outputs")))
    raise SystemExit("unknown command %s" % cmd)
