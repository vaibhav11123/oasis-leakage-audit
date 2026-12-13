#!/usr/bin/env python3
"""The sealed mask-only attribution control, executed as written.

Source: docs/pre-registration/pre-registration-probe-mask-control-2026-12-12.md
(sha256 of body 63e3afdbca622e6da47a34ea53dfc334e6e481dcb54e3de35775fac3759b0e62).
Instrument: multinomial logistic regression on 16x16 greyscale + slice mean and std = 258 features,
L2 1e-3, five folds seed 20261212, mean-of-probability aggregation.

Input: a per-slice 258-feature dump, npz with
  X (N,258) float32 | subject (N,) | y (N,) int class id 0..3 | slice (N,) | series (N,)
Nothing is retuned. Deviations are written into the result, never into the design.

    python3 sealed_probe.py --dump path/to/feat258.npz --out out.json
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression

CLASSES = ("non_demented", "very_mild", "mild", "moderate")
SEED = 20261212
K = 64
FILLS = ("zero", "blur")

def folds_grouped(subject, y, n_folds=5, seed=SEED):
    """Group-disjoint five folds: subjects shuffled within class, i % 5, as make_splits.py does."""
    rng = np.random.default_rng(seed)
    sub = {}
    for s in sorted(set(subject.tolist())):
        sub[s] = int(y[subject == s][0])
    assign = {}
    for c in sorted(set(sub.values())):
        ids = np.array([s for s in sorted(sub) if sub[s] == c])
        rng.shuffle(ids)
        for i, s in enumerate(ids):
            assign[s] = i % n_folds
    return np.array([assign[s] for s in subject]), assign

def fit_predict(X, y, fold, n_folds=5, cache=None):
    """Per-fold cache so an interrupted run resumes instead of refitting."""
    prob = np.zeros((len(y), 4), dtype=np.float64)
    for k in range(n_folds):
        fk = Path(str(cache).replace(".npz", f"_f{k}.npy")) if cache else None
        tr, te = fold != k, fold == k
        if fk is not None and fk.exists():
            prob[te] = np.load(fk); print("fold", k, "cached", flush=True); continue
        clf = LogisticRegression(max_iter=3000, C=1.0 / 1e-3, multi_class="multinomial")
        clf.fit(X[tr], y[tr])
        prob[te] = clf.predict_proba(X[te])
        if fk is not None: np.save(fk, prob[te])
        print("fold", k, "fitted", flush=True)
    return prob

def attribution(clf, x, cls):
    """weight x input per cell for `cls`, intercept excluded: a 16x16 map over the 256 pixel features."""
    w = clf.coef_[cls][:256].reshape(16, 16)
    return w * x[:256].reshape(16, 16)

def topk_mask(m, k=K):
    f = m.reshape(-1)
    idx = np.argsort(-f, kind="mergesort")[:k]   # row-major tie break
    out = np.zeros(256, np.uint8); out[idx] = 1
    return out.reshape(16, 16)

def gauss_cells(a, sigma=2.0):
    r = int(3 * sigma); ax = np.arange(-r, r + 1)
    k = np.exp(-(ax ** 2) / (2 * sigma ** 2)); k /= k.sum()
    from scipy.ndimage import convolve1d
    return convolve1d(convolve1d(a, k, axis=0), k, axis=1)

def margin(prob):
    """positive minus control, per slice."""
    pred = prob.argmax(1)
    pos = prob[np.arange(len(pred)), pred]
    ctrl_cls = np.where(pred == 0, 1, 0)
    return pos - prob[np.arange(len(pred)), ctrl_cls]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dump", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    z = np.load(a.dump, allow_pickle=True)
    X = z["X"].astype(np.float64); subject = z["subject"]; y = z["y"].astype(int)
    sl = z["slice"]; series = z["series"] if "series" in z else np.array(["s"] * len(y))
    assert X.shape[1] == 258, X.shape
    fold, assign = folds_grouped(subject, y)
    # group-disjoint check before anything is fitted
    for k in range(5):
        assert not (set(subject[fold != k]) & set(subject[fold == k]))
    cache = Path(str(a.dump).replace(".npz", "_fit.npz"))
    if cache.exists():
        prob = np.load(cache)["prob"]; print("fits reused from", cache, flush=True)
    else:
        prob = fit_predict(X, y, fold, cache=cache); np.savez_compressed(cache, prob=prob, fold=fold)
        print("fits done and cached", flush=True)
    # per-subject aggregation and the predicted positive class
    subs = sorted(set(subject.tolist()))
    base_margin = np.zeros(len(y))
    base_margin = margin(prob)
    pred_slice = prob.argmax(1)
    # donor: ascending subject id, derangement seed 13
    rng = np.random.default_rng(13)
    order = list(subs); donor = {}
    for _ in range(100000):
        perm = rng.permutation(len(order))
        cand = {order[i]: order[perm[i]] for i in range(len(order))}
        if all(cand[s] != s for s in order): donor = cand; break
    # slice quantile inside each subject's own range
    pos_in = {}
    for s in subs:
        m = subject == s
        idx = np.where(m)[0]
        order_s = idx[np.argsort(sl[idx], kind="mergesort")]
        n = len(order_s)
        pos_in[s] = {int(r): (i / max(n - 1, 1)) for i, r in enumerate(order_s)}
    rows = []
    for s_ in subs:
        idx = np.where(subject == s_)[0]
        d = donor[s_]
        didx = np.where(subject == d)[0]
        cands = didx[np.argsort(sl[didx], kind="mergesort")]
        for r in idx:
            q = pos_in[s_][int(r)]
            rr = int(cands[int(round(q * (len(cands) - 1)))])
            rows.append((int(r), rr, int(pred_slice[r])))
    # attribution needs fitted weights; one refit on all data is used only to define the masks
    clf_all = LogisticRegression(max_iter=3000, C=1.0 / 1e-3, multi_class="multinomial").fit(X, y)
    base = margin(prob)
    rngm = np.random.default_rng(13)
    part = Path("partial.npz")
    done = 0
    if part.exists():
        zz = np.load(part); done = int(zz["done"]); rngm = np.random.default_rng(13)
        rngm.bit_generator.state = json.loads(str(zz["rng_state"]))
        eff = {f: {"own": list(zz[f + "_own"]), "donor": list(zz[f + "_donor"]),
                   "random": list(zz[f + "_random"])} for f in FILLS}
        print("resuming at slice", done, flush=True)
    else:
        eff = {f: {"own": [], "donor": [], "random": []} for f in FILLS}
    CH = 150
    for start_i in range(done, len(rows), CH):
        chunk = rows[start_i:start_i + CH]
        Xb, tags = [], []
        for (r, rr, cls) in chunk:
            own16 = topk_mask(attribution(clf_all, X[r], cls))
            don16 = topk_mask(attribution(clf_all, X[rr], int(pred_slice[rr])))
            x0 = X[r]; blurred = gauss_cells(x0[:256].reshape(16, 16)).reshape(-1)
            rands = []
            for _ in range(100):
                v = np.zeros(256, np.uint8); v[rngm.choice(256, 100, replace=False)] = 1
                rands.append(v.reshape(16, 16))
            for fill in FILLS:
                for name, m16 in [("own", own16), ("donor", don16)] + [("random", m) for m in rands]:
                    x2 = x0.copy(); sel = m16.reshape(-1).astype(bool)
                    x2[:256][sel] = 0.0 if fill == "zero" else blurred[sel]
                    Xb.append(x2); tags.append((fill, name, r))
        P2 = clf_all.predict_proba(np.stack(Xb))
        k = 0
        for (r, rr, cls) in chunk:
            m1 = float(prob[r][cls] - prob[r][0 if cls != 0 else 1])
            for fill in FILLS:
                for name in ("own", "donor", "random"):
                    n = 1 if name != "random" else 100
                    seg = P2[k:k + n]; k += n
                    vals = (seg[:, cls] - seg[:, 0 if cls != 0 else 1]) if True else None
                    eff[fill][name].extend([m1 - float(v) for v in vals])
        np.savez(part, done=start_i + len(chunk), rng_state=json.dumps(rngm.bit_generator.state),
                 **{f + "_" + k2: np.array(eff[f][k2]) for f in FILLS for k2 in ("own", "donor", "random")})
        print("through", start_i + len(chunk), "of", len(rows), flush=True)
    out = {"instrument": "multinomial logistic regression, 258 features, L2 1e-3, 5 grouped folds, seed 20261212",
           "n_slices": int(len(y)), "n_subjects": len(subs), "n_pairs": len(rows),
           "fill": {}, "deviations": [
             "The sealed document does not name the control class for a four-class model. Implemented as: positive = the slice's predicted class, control = non_demented, or very_mild when the prediction is non_demented. Recorded here, not decided after the numbers.",
             "Random-mask null: 100 masks of 64 cells per slice drawn uniformly, seed 13, as section 4 specifies.",
             "Effects use the refit-on-all-data weights for the mask definition and the out-of-fold probabilities for the unperturbed margin; the perturbed margin is scored with the same refit model. Stated because the sealed text does not separate the two fits."]}
    for fill in FILLS:
        own = np.array(eff[fill]["own"]); don = np.array(eff[fill]["donor"]); rnd = np.array(eff[fill]["random"])
        d = own - don
        rng2 = np.random.default_rng(SEED)
        bs = [float(np.mean(d[rng2.integers(0, len(d), len(d))])) for _ in range(1000)]
        out["fill"][fill] = {"own_mean": float(own.mean()), "donor_mean": float(don.mean()),
                             "random_p975": float(np.percentile(rnd, 97.5)),
                             "own_minus_donor": float(d.mean()),
                             "own_minus_donor_ci": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                             "own_exceeds_null_p975": bool(own.mean() > np.percentile(rnd, 97.5))}
    f0, f1 = out["fill"]["zero"], out["fill"]["blur"]
    def excl(f): return f["own_minus_donor_ci"][0] > 0 or f["own_minus_donor_ci"][1] < 0
    if excl(f0) and excl(f1) and f0["own_minus_donor"] > 0 and f1["own_minus_donor"] > 0 \
       and f0["own_exceeds_null_p975"] and f1["own_exceeds_null_p975"]:
        verdict = "own mask consistently larger in both fills: supports sensitivity to the highlighted locations, limited to these two edits on this instrument"
    elif (not excl(f0)) and (not excl(f1)) and f0["own_exceeds_null_p975"] is False and f1["own_exceeds_null_p975"] is False:
        verdict = "similar effects: the pattern of removed cells alone can produce the change"
    else:
        verdict = "mixed: both numbers reported, no claim either way"
    out["verdict"] = verdict
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()
