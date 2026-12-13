#!/usr/bin/env python3
"""ROW 10: the two attribution controls on the saved assets.

A) mask-only probe: can a grouped probe predict the class from the binary saliency mask alone,
   against a position- and area-matched control mask?
B) frozen-CNN matched edits: how does the frozen CNN respond to matched edits of its own mask,
   a donor's mask, a position-matched control mask, and a shifted (mis-aligned) sham?
"""
import argparse, json
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
from sklearn.linear_model import LogisticRegression

RUN = Path(__file__).resolve().parents[1]
ART = RUN / "artifacts"
CLASSES = ("non_demented", "very_mild", "mild", "moderate")
K = 64          # cells in a mask: a quarter of the 16x16 native grid
SEED = 13

class Net(nn.Module):
    def __init__(s):
        super().__init__()
        s.b1 = nn.Sequential(nn.Conv2d(1, 16, 3, padding=1), nn.BatchNorm2d(16), nn.ReLU(), nn.MaxPool2d(2))
        s.b2 = nn.Sequential(nn.Conv2d(16, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2))
        s.b3 = nn.Sequential(nn.Conv2d(32, 64, 3, padding=1), nn.BatchNorm2d(64), nn.ReLU(), nn.MaxPool2d(2))
        s.head = nn.Linear(64, 4)
    def forward(s, x):
        h = s.b3(s.b2(s.b1(x)))
        return s.head(h.mean(dim=(2, 3)))

def load_arm(arm):
    out = {}
    for f in range(5):
        z = np.load(ART / f"{arm}_{f}" / "slices.npz", allow_pickle=True)
        a = np.load(ART / f"{arm}_{f}" / "attr_native.npz")
        out[f] = dict(idx=z["idx"], probs=z["probs"], pred=z["pred"], y=z["keys_y"],
                      subj=z["keys_subject"], path=z["keys_path"], sl=z["keys_slice"],
                      hires=a["hires"], gradcam=a["gradcam"])
    return out

def topk_mask(m, k=K):
    flat = m.reshape(-1)
    idx = np.argsort(-flat, kind="mergesort")[:k]
    out = np.zeros(flat.size, dtype=np.uint8); out[idx] = 1
    return out.reshape(m.shape)

def partA():
    arms = load_arm("grouped")
    masks, ys, subs, ctrl = [], [], [], []
    dens = np.zeros((16, 16), dtype=np.float64); nm = 0
    for f in range(5):
        d = arms[f]
        for i in range(len(d["y"])):
            m = topk_mask(d["hires"][i])
            masks.append(m.reshape(-1)); ys.append(int(d["y"][i])); subs.append(d["subj"][i])
            dens += m; nm += 1
    dens /= max(nm, 1)
    p = dens.reshape(-1) / dens.sum()
    rng = np.random.default_rng(SEED)
    for _ in range(len(masks)):
        idx = rng.choice(256, size=K, replace=False, p=p)
        v = np.zeros(256, dtype=np.uint8); v[idx] = 1; ctrl.append(v)
    X = np.stack(masks).astype(np.float32); C = np.stack(ctrl).astype(np.float32)
    y = np.array(ys); subs = np.array(subs)
    # grouped folds: the run's own patient-grouped assignment, rebuilt from the manifest
    import pandas as pd
    folds = pd.read_csv("/downloads/work/repo/experiments/16_cnn_reconstruction_sweep/splits/folds_patient_grouped.csv")
    fmap = dict(zip(folds["subject"], folds["fold"]))
    fold = np.array([fmap[s] for s in subs])
    res = {}
    for name, M in (("own_saliency_mask", X), ("position_area_matched_control", C)):
        acc, auc = [], []
        for k in range(5):
            tr, te = fold != k, fold == k
            clf = LogisticRegression(max_iter=2000, multi_class="multinomial", C=1.0)
            clf.fit(M[tr], y[tr])
            pr = clf.predict_proba(M[te])
            acc.append(float((pr.argmax(1) == y[te]).mean()))
            # macro OVR AUC
            aucs = []
            for c in range(4):
                pos = y[te] == c
                if pos.sum() == 0 or (~pos).sum() == 0: continue
                s = pr[:, c]
                r = np.argsort(np.argsort(s)) + 1
                aucs.append((r[pos].sum() - pos.sum() * (pos.sum() + 1) / 2) / (pos.sum() * (~pos).sum()))
            auc.append(float(np.mean(aucs)))
        res[name] = {"accuracy_mean": round(float(np.mean(acc)), 4), "accuracy_per_fold": [round(a, 4) for a in acc],
                     "macro_auc_mean": round(float(np.mean(auc)), 4), "macro_auc_per_fold": [round(a, 4) for a in auc]}
    base = float(np.bincount(y).max() / len(y))
    res["majority_class_rate"] = round(base, 4)
    res["n_slices"] = int(len(y)); res["n_subjects"] = int(len(set(subs)))
    res["note"] = ("Probe = multinomial logistic regression on the 256 binary mask cells, "
                   "patient-grouped 5-fold CV using the run's own grouped folds. Control masks carry the same "
                   "area (64 of 256 cells) drawn from the empirical position density of the real masks, so the "
                   "position and area margins match in expectation and only the arrangement differs.")
    (ART / "control_A_mask_probe.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))

def mask_to_pixels(m16):
    return np.kron(m16, np.ones((4, 4), dtype=np.uint8))

def gauss_blur(x, sigma=2.0):
    r = int(3 * sigma); ax = np.arange(-r, r + 1)
    k = np.exp(-(ax ** 2) / (2 * sigma ** 2)); k /= k.sum()
    from scipy.ndimage import convolve1d
    return convolve1d(convolve1d(x, k, axis=0), k, axis=1)

def partB(n_per_subject=1):
    X = np.load(RUN / "work" / "X.npy", mmap_mode="r")
    idx = np.load(RUN / "work" / "idx.npz", allow_pickle=True)
    arms = load_arm("grouped")
    # subject -> (fold, eval row) for the grouped arm; take one deterministic slice per subject
    pick = {}
    for f in range(5):
        d = arms[f]
        for i, s in enumerate(d["subj"]):
            if s not in pick:
                pick[s] = (f, i)
    subjects = sorted(pick)
    # donor derangement, seed 13, ascending subject id
    rng = np.random.default_rng(SEED)
    order = list(subjects); donor = {}
    for _ in range(10000):
        perm = rng.permutation(len(order))
        cand = {order[i]: order[perm[i]] for i in range(len(order))}
        if all(cand[s] != s for s in order): donor = cand; break
    nets = {}
    def net_for(f):
        if f not in nets:
            n = Net(); ck = torch.load(ART / f"grouped_{f}" / "checkpoint.pt", weights_only=False)
            n.load_state_dict(ck["model"]); n.eval(); nets[f] = n
        return nets[f]
    dens = np.zeros((16, 16)); 
    for f in range(5):
        for i in range(len(arms[f]["y"])):
            dens += topk_mask(arms[f]["hires"][i])
    dens /= dens.sum()
    pc = dens.reshape(-1) / dens.reshape(-1).sum()

    def score(net, x64):
        t = torch.from_numpy(x64.astype(np.float32) / 255.0)[None, None]
        with torch.no_grad():
            p = torch.softmax(net(t), dim=1)[0].numpy()
        return float(p[1:].sum() - p[0])

    rows = []
    for s in subjects:
        f, i = pick[s]
        d = arms[f]
        row = int(d["idx"][i])
        x = X[row].astype(np.uint8).copy()
        own16 = topk_mask(d["hires"][i])
        ds = donor[s]; df, di = pick[ds]
        don16 = topk_mask(arms[df]["hires"][di])
        cidx = np.random.default_rng(SEED + 1).choice(256, size=K, replace=False, p=pc)
        ctl16 = np.zeros(256, np.uint8); ctl16[cidx] = 1; ctl16 = ctl16.reshape(16, 16)
        sh16 = np.roll(own16, 8, axis=(0, 1))
        net = net_for(f)
        base = score(net, x)
        rec = {"subject": s, "fold": f, "row": row, "base": base}
        for name, m16 in (("own", own16), ("donor", don16), ("position_control", ctl16), ("shifted_sham", sh16)):
            mp = mask_to_pixels(m16).astype(bool)
            xz = x.copy(); xz[mp] = 0
            rec["zero_" + name] = base - score(net, xz)
            xb = x.copy(); xb[mp] = np.clip(gauss_blur(x.astype(np.float32))[mp], 0, 255).astype(np.uint8)
            rec["blur_" + name] = base - score(net, xb)
        rec["null_sham"] = base - score(net, x)     # identical input through the same path
        rows.append(rec)
    out = {"n_subjects": len(rows), "note": ("Frozen CNN = the saved checkpoint for the fold that held the slice "
           "out. Effect = unperturbed score minus perturbed score, score = P(impaired) - P(non_demented). "
           "Mask = top quartile (64 of 256) of the slice's own HiResCAM on the native 16x16 grid, applied at 4x4-pixel "
           "blocks. Donor mask = same-size mask from a derangement of ascending subject ids (seed 13) at the matched "
           "slice quantile. Position control = 64 cells drawn from the empirical position density. Shifted sham = the "
           "own mask rolled by 8 cells in both axes. Null sham = the same input through the same code path.")}
    for fill in ("zero", "blur"):
        for k in ("own", "donor", "position_control", "shifted_sham"):
            v = np.array([r[f"{fill}_{k}"] for r in rows])
            rng2 = np.random.default_rng(20261212)
            bs = [float(np.mean(v[rng2.integers(0, len(v), len(v))])) for _ in range(1000)]
            out[f"{fill}_{k}"] = {"mean": round(float(v.mean()), 6),
                                  "ci": [round(float(np.percentile(bs, 2.5)), 6), round(float(np.percentile(bs, 97.5)), 6)]}
        d = np.array([r[f"{fill}_own"] - r[f"{fill}_donor"] for r in rows])
        rng2 = np.random.default_rng(20261212)
        bs = [float(np.mean(d[rng2.integers(0, len(d), len(d))])) for _ in range(1000)]
        out[f"{fill}_own_minus_donor"] = {"mean": round(float(d.mean()), 6),
                                          "ci": [round(float(np.percentile(bs, 2.5)), 6), round(float(np.percentile(bs, 97.5)), 6)],
                                          "excludes_zero": bool(np.percentile(bs, 2.5) > 0 or np.percentile(bs, 97.5) < 0)}
    nulls = np.array([r["null_sham"] for r in rows])
    out["null_sham"] = {"max_abs": float(np.abs(nulls).max()), "mean": float(nulls.mean())}
    (ART / "control_B_frozen_edits.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--part", required=True, choices=["A", "B"])
    a = ap.parse_args()
    (partA if a.part == "A" else partB)()
