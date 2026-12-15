#!/usr/bin/env python3
"""Matched-budget window removal on the full 61-position axis, with selection on training data.

    python3 research/window_removal_20261215/run.py --stage prep|forward|attribute|windows|all --work DIR

Stages, each resumable and each caching into the private data root:

  prep       decode all 86,437 slices to 64x64 uint8 and index them by patient, class, stored
             position and patient-grouped fold
  forward    one forward pass per slice under the frozen fold model that holds its patient out
  attribute  gradient-times-input and occlusion, per stored position, on training-side slices only
  windows    select the top 17-position window per method per fold, score the removals, and write
             the aggregates

No refit happens anywhere: the five checkpoints are the retained reconstruction's.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import sys
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "research" / "n69_resample_20261215"))
from paired import macro_recall, paired_macro_recall, paired_mean  # noqa: E402

CLASSES = ("non_demented", "very_mild", "mild", "moderate")
FOLDER = {"Non Demented": "non_demented", "Very mild Dementia": "very_mild",
          "Mild Dementia": "mild", "Moderate Dementia": "moderate"}
POSITIONS = list(range(100, 161))
WIDTH = 17
RANDOM_WINDOWS = 200
SEED = 20261215
DRAWS = 2000
STATE = REPO / "research/cnn_arm_rerun_20261214/results/state"
MANIFEST = REPO / "experiments/16_cnn_reconstruction_sweep/manifest/images.csv"
FOLDS = REPO / "experiments/16_cnn_reconstruction_sweep/manifest/splits/folds_patient_grouped.csv"


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def net():
    import torch
    class Net(torch.nn.Module):
        def __init__(s):
            super().__init__()
            s.b1 = torch.nn.Sequential(torch.nn.Conv2d(1, 16, 3, padding=1), torch.nn.BatchNorm2d(16),
                                       torch.nn.ReLU(), torch.nn.MaxPool2d(2))
            s.b2 = torch.nn.Sequential(torch.nn.Conv2d(16, 32, 3, padding=1), torch.nn.BatchNorm2d(32),
                                       torch.nn.ReLU(), torch.nn.MaxPool2d(2))
            s.b3 = torch.nn.Sequential(torch.nn.Conv2d(32, 64, 3, padding=1), torch.nn.BatchNorm2d(64),
                                       torch.nn.ReLU(), torch.nn.MaxPool2d(2))
            s.head = torch.nn.Linear(64, 4)

        def forward(s, x):
            return s.head(s.b3(s.b2(s.b1(x))).mean(dim=(2, 3)))
    return Net()


def load_model(fold):
    import torch
    m = net()
    ck = torch.load(STATE / ("grouped_%d.pt" % fold), map_location="cpu", weights_only=False)
    m.load_state_dict(ck["model"])
    m.eval()
    return m


def stage_prep(work):
    import torch  # noqa: F401  - fail early if the environment is wrong
    from PIL import Image
    man = pd.read_csv(MANIFEST)
    folds = pd.read_csv(FOLDS)
    assert (man["path"] == folds["path"]).all()
    man["fold"] = folds["fold"].to_numpy()
    assert len(man) == 86437 and man["subject"].nunique() == 347
    man["y"] = man["class"].map({c: i for i, c in enumerate(CLASSES)})
    assert sorted(man["slice"].unique().tolist()) == POSITIONS
    X = work / "X61.npy"
    if not X.exists():
        np.lib.format.open_memmap(X, mode="w+", dtype=np.uint8, shape=(len(man), 64, 64))
    mm = np.load(X, mmap_mode="r+")
    z = zipfile.ZipFile(os.environ.get("OASIS_ZIP", "/home/sandbox/oasis/imagesoasis.zip"))
    t0 = time.time()
    for i, p in enumerate(man["path"].to_numpy()):
        mm[i] = np.asarray(Image.open(io.BytesIO(z.read(p))).convert("L").resize((64, 64), Image.BILINEAR),
                           dtype=np.uint8)
    mm.flush()
    np.savez(work / "idx61.npz", subj=man["subject"].to_numpy(), y=man["y"].to_numpy(),
             sl=man["slice"].to_numpy(), path=man["path"].to_numpy(),
             fold=man["fold"].to_numpy(), series=(man["subject"] + "_" + man["session"] + "_" + man["series"]).to_numpy())
    print("prepared %d slices in %.0fs" % (len(man), time.time() - t0))


def stage_forward(work):
    import torch
    X = np.load(work / "X61.npy", mmap_mode="r")
    d = np.load(work / "idx61.npz", allow_pickle=True)
    fold = d["fold"]
    prob = np.zeros((len(X), 4), dtype=np.float32)
    for f in range(5):
        part = work / ("probs61_%d.npy" % f)
        if part.exists():
            prob[fold == f] = np.load(part)
            print("fold %d already scored" % f, flush=True)
            continue
        m = load_model(f)
        ev = np.where(fold == f)[0]
        with torch.no_grad():
            for s in range(0, len(ev), 512):
                ii = ev[s:s + 512]
                xb = torch.from_numpy(X[ii].astype(np.float32) / 255.0).unsqueeze(1)
                prob[ii] = torch.softmax(m(xb), 1).numpy()
        np.save(part, prob[fold == f])
        print("fold %d scored %d slices" % (f, len(ev)), flush=True)
    np.save(work / "probs61.npy", prob)


def stage_attribute(work):
    import torch
    X = np.load(work / "X61.npy", mmap_mode="r")
    d = np.load(work / "idx61.npz", allow_pickle=True)
    y, sl, fold = d["y"], d["sl"], d["fold"]
    grad_pos = np.zeros((5, len(POSITIONS)))
    occ_pos = np.zeros((5, len(POSITIONS)))
    for f in range(5):
        part = work / ("attrib_%d.npz" % f)
        if part.exists():
            z = np.load(part)
            grad_pos[f], occ_pos[f] = z["grad"], z["occ"]
            print("fold %d already attributed" % f, flush=True)
            continue
        m = load_model(f)
        tr_all = np.where(fold != f)[0]      # training side only
        # a fixed sample of the fold's training slices, so the position mean is cheap and the
        # selection still never touches a held-out slice
        tr = np.random.default_rng(SEED + f).choice(tr_all, min(4000, len(tr_all)), replace=False)
        g_sum = np.zeros(len(POSITIONS))
        o_sum = np.zeros(len(POSITIONS))
        for s in range(0, len(tr), 256):
            ii = tr[s:s + 256]
            x0 = torch.from_numpy(X[ii].astype(np.float32) / 255.0).unsqueeze(1)
            yt = torch.from_numpy(y[ii])
            xg = x0.clone().requires_grad_(True)
            o = m(xg)
            o.gather(1, yt[:, None]).sum().backward()
            g = (xg.grad.detach() * x0).abs().sum(dim=(1, 2, 3)).numpy()
            with torch.no_grad():
                blank = torch.zeros_like(x0)
                drop = (torch.softmax(o.detach(), 1).gather(1, yt[:, None]).squeeze(1)
                        - torch.softmax(m(blank), 1).gather(1, yt[:, None]).squeeze(1)).numpy()
            pos = sl[ii]
            for p, gv, ov in zip(pos, g, drop):
                k = p - POSITIONS[0]
                g_sum[k] += float(gv)
                o_sum[k] += float(ov)
        counts = np.array([int((sl[tr] == p).sum()) for p in POSITIONS])
        grad_pos[f] = g_sum / np.maximum(counts, 1)
        occ_pos[f] = o_sum / np.maximum(counts, 1)
        np.savez(part, grad=grad_pos[f], occ=occ_pos[f])
        print("fold %d attributed %d training slices" % (f, len(tr)), flush=True)
    np.savez(work / "attrib.npz", grad=grad_pos, occ=occ_pos)


def top_window(scores):
    best, arg = -np.inf, None
    for i in range(0, len(scores) - WIDTH + 1):
        v = float(scores[i:i + WIDTH].mean())
        if v > best:
            best, arg = v, i
    return POSITIONS[arg:arg + WIDTH]


def patient_arm(prob, d, drop_positions, pid=None):
    """Mean softmax within patient over the kept slices, then argmax. Vectorised."""
    keep = ~np.isin(d["sl"], drop_positions)
    p = prob[keep]
    yy = d["y"][keep]
    ids = pid[keep]
    n = int(ids.max()) + 1
    tot = np.zeros((n, 4))
    cnt = np.zeros(n)
    np.add.at(tot, ids, p)
    np.add.at(cnt, ids, 1)
    q = tot / cnt[:, None]
    pred = q.argmax(1)
    labels = np.zeros(n, dtype=int)
    labels[ids] = yy
    score = q[np.arange(n), labels]
    return list(range(n)), pred, score, labels


def stage_windows_historical(work):
    prob = np.load(work / "probs61.npy")
    d = np.load(work / "idx61.npz", allow_pickle=True)
    at = np.load(work / "attrib.npz")
    uniq = sorted(set(d["subj"].tolist()))
    lut = {s: i for i, s in enumerate(uniq)}
    pid = np.array([lut[s] for s in d["subj"]], dtype=np.int64)
    base_order, base_pred, base_score, y = patient_arm(prob, d, [], pid)
    assert len(base_order) == 347
    rng = np.random.default_rng(SEED)
    rows = []
    windows = {}
    for f in range(5):
        g = top_window(at["grad"][f])
        o = top_window(at["occ"][f])
        windows["fold_%d" % f] = {"gradient": g, "occlusion": o}
        rows.append({"fold": f, "window": "gradient", "positions": g, "selection": "training-side gradient"})
        rows.append({"fold": f, "window": "occlusion", "positions": o, "selection": "training-side occlusion"})
        for k in range(RANDOM_WINDOWS):
            start = int(rng.integers(0, len(POSITIONS) - WIDTH + 1))
            rows.append({"fold": f, "window": "random_%03d" % k, "positions": POSITIONS[start:start + WIDTH],
                         "selection": "random contiguous, seed %d" % SEED})
    # the earlier test's windows, at their own smaller budget
    for name, pos in (("MIDDLE5", POSITIONS[5:10]), ("LOW5", POSITIONS[:5]), ("HIGH5", POSITIONS[-5:])):
        rows.append({"fold": None, "window": name, "positions": pos, "selection": "earlier test, 5 positions"})

    # every compared window is evaluated on the whole panel; random draws are averaged
    def evaluate(drop):
        _o, pred, score, _l = patient_arm(prob, d, drop, pid)
        return pred, score

    out = {"none": None}
    base = {"accuracy": float((base_pred == y).mean()),
            "balanced_accuracy": macro_recall(base_pred, y),
            "true_class_score": float(base_score.mean())}
    results = {"none": base, "paired": {}}
    by_window = {}
    for r in rows:
        pred, score = evaluate(r["positions"])
        by_window.setdefault(r["window"], []).append((pred, score))
    for name, lst in by_window.items():
        print("evaluating %s (%d draws)" % (name, len(lst)), flush=True)
        accs = [float((p == y).mean()) for p, _s in lst]
        bals = [macro_recall(p, y) for p, _s in lst]
        scs = [float(s.mean()) for _p, s in lst]
        results[name] = {"accuracy": float(np.mean(accs)), "balanced_accuracy": float(np.mean(bals)),
                         "true_class_score": float(np.mean(scs)), "draws": len(lst)}
        # paired change against nothing removed, using the first draw for the named windows and a
        # pooled resample over draws for the random ones
        if name.startswith("random"):
            # point estimates only: the spread across the 200 windows per fold is the comparator,
            # and a per-window bootstrap over 1,000 windows would say nothing the spread does not
            results["paired"][name] = {
                "balanced_accuracy_mean": float(np.mean([macro_recall(p, y) - macro_recall(base_pred, y)
                                                         for p, _s in lst])),
                "true_class_score_mean": float(np.mean([float(s.mean()) - float(base_score.mean())
                                                        for _p, s in lst])),
                "balanced_accuracy_span": [float(np.percentile([macro_recall(p, y) - macro_recall(base_pred, y)
                                                                for p, _s in lst], 2.5)),
                                           float(np.percentile([macro_recall(p, y) - macro_recall(base_pred, y)
                                                                for p, _s in lst], 97.5))],
                "note": "200 windows per fold, 1,000 in all; the span is the 2.5th to 97.5th percentile across windows"}
        else:
            p0, s0 = lst[0]
            results["paired"][name] = {"balanced_accuracy": paired_macro_recall(p0, base_pred, y, DRAWS, SEED),
                                       "true_class_score": paired_mean(s0, base_score, DRAWS, SEED)}
    # one entry for the random comparator as a whole, alongside the per-window ones
    rnd = [(p_, s_) for k, lst in by_window.items() if k.startswith("random") for p_, s_ in lst]
    if rnd:
        dbal = [macro_recall(p_, y) - macro_recall(base_pred, y) for p_, _s in rnd]
        dsc = [float(s_.mean()) - float(base_score.mean()) for _p, s_ in rnd]
        results["random_all"] = {"accuracy": float(np.mean([(p_ == y).mean() for p_, _s in rnd])),
                                 "balanced_accuracy": float(np.mean([macro_recall(p_, y) for p_, _s in rnd])),
                                 "true_class_score": float(np.mean([s_.mean() for _p, s_ in rnd])),
                                 "draws": len(rnd)}
        results["paired"]["random_all"] = {
            "balanced_accuracy_mean": float(np.mean(dbal)),
            "balanced_accuracy_span": [float(np.percentile(dbal, 2.5)), float(np.percentile(dbal, 97.5))],
            "true_class_score_mean": float(np.mean(dsc)),
            "true_class_score_span": [float(np.percentile(dsc, 2.5)), float(np.percentile(dsc, 97.5))],
            "note": "all random windows over all folds; the span is the 2.5th to 97.5th percentile across windows"}
    OUT = HERE / "outputs"
    OUT.mkdir(exist_ok=True)
    (OUT / "windows.json").write_text(json.dumps({"windows": windows, "results": results,
                                                  "params": {"width": WIDTH, "seed": SEED, "draws": DRAWS,
                                                             "positions": POSITIONS}}, indent=1) + "\n")
    pos = {str(p): {"gradient": [float(at["grad"][f][i]) for f in range(5)],
                    "occlusion": [float(at["occ"][f][i]) for f in range(5)]}
           for i, p in enumerate(POSITIONS)}
    (OUT / "positions.json").write_text(json.dumps(pos, indent=1) + "\n")
    pd.DataFrame([{"window": k, **v} for k, v in results.items() if k != "paired"]).to_csv(
        OUT / "removal.csv", index=False)
    print(json.dumps({k: v for k, v in results.items() if k in ("none", "gradient", "occlusion", "MIDDLE5", "LOW5", "HIGH5")},
                     indent=1))


def stage_windows(work):
    """The canonical windows stage: the corrected, fold-routed scorer in routed.py.

    The whole-panel stage it replaces is kept as `windows-historical` and writes
    `outputs/windows.json`, which stays in the tree as the record of the defect. This stage
    writes `outputs/routed.json`, validates its inputs before scoring, and is the one a normal
    run and a normal verify both use.
    """
    import importlib.util as _ilu
    spec = _ilu.spec_from_file_location("routed", Path(__file__).resolve().parent / "routed.py")
    routed = _ilu.module_from_spec(spec)
    spec.loader.exec_module(routed)
    out = OUT / "routed.json"
    meta = routed.score(work, out)
    print("routed stage: %s" % json.dumps(meta))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="all", choices=("prep", "forward", "attribute", "windows", "windows-historical", "all"))
    ap.add_argument("--work", required=True)
    a = ap.parse_args()
    work = Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    stages = ("prep", "forward", "attribute", "windows") if a.stage == "all" else (a.stage,)
    for s in stages:
        if s == "prep" and (work / "idx61.npz").exists():
            print("prep already done")
        elif s == "forward" and (work / "probs61.npy").exists():
            print("forward already done")
        elif s == "attribute" and (work / "attrib.npz").exists():
            print("attribute already done")
        else:
            {"prep": stage_prep, "forward": stage_forward, "attribute": stage_attribute,
             "windows": stage_windows, "windows-historical": stage_windows_historical,
             "windows": stage_windows}[s](work)


if __name__ == "__main__":
    main()
