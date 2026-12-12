"""Declared sweep of the four undocumented design choices behind I01-I05.

Grid, fixed before the first fit:

  probe     the MR2 acquisition used as the query:
            mpr-1, mpr-2, mpr-3, mpr-4, or the mean of all four
  gallery   one scan per person (MR1 mpr-1) or all four MR1 acquisitions
  mask      none: the whole volume, background left as it is
            brain: voxels at or below 25 percent of the volume's 99.5th percentile of
            positive voxels are zeroed before the 8x8x8 block mean
  readout   how the learned readouts are fitted for people held out of training:
            gallery20   a 20-class fit on the 20 people's own gallery rows (the first
                        reconstruction)
            pairs       a binary same-person / different-person classifier fitted on
                        pairs drawn from the 205-panel subjects, who are disjoint from
                        the 20, then applied to each two-alternative trial

Everything else is held at the first reconstruction: two-alternative forced choice,
competitor from a disjoint pairing drawn by the seed, 06 readout hyperparameters,
PCA components capped at min(120, gallery rows - 1).

Seeds 0-4 per cell (declared: five seeds for the sweep, not 25). Every cell is reported.
A cell that reaches the published pattern (1-NN 1.000, MLP 1.000, centroid 0.700,
logistic 0.758) is the recovered design, not confirmation of the published run.
"""
import numpy as np, json, os, sys, glob, csv, itertools
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
# --- end shim ---

REL = sys.argv[1] if len(sys.argv) > 1 else _root('identity')
PANEL = _root('official_mlp')
OUT = os.path.join(REL, 'out')
SEEDS = range(5)
PUB = {'1nn': 1.000, 'mlp': 1.000, 'centroid': 0.700, 'logistic': 0.758}

F = {}
for p in sorted(glob.glob(os.path.join(REL, 'feat_rel', '*.npy'))):
    F[os.path.basename(p)[:-4]] = np.load(p).astype(np.float32)
subs = sorted({k.split('_MR')[0] for k in F})
def acqs(sid, visit):
    ks = sorted([k for k in F if k.startswith(sid + '_' + visit + '_')],
                key=lambda s: int(s.split('mpr-')[1].split('_')[0]))
    return [F[k] for k in ks]

# ---- panel features, for the pairs readout ----
coh = json.load(open(os.path.join(PANEL, 'data/cohort.json')))['cohort']
mm = np.memmap(os.path.join(PANEL, 'data/feat.dat'), dtype=np.uint8, mode='r',
               shape=(len(coh), 4, 32 * 32 * 16))
panel_X, panel_y = [], []
for i, c in enumerate(coh):
    y = 1 if c['cdr'] == 0.5 else 0
    for j in range(4):
        if mm[i, j].sum() > 0:
            panel_X.append(mm[i, j].astype(np.float32)); panel_y.append(y)
panel_X = np.stack(panel_X); panel_y = np.array(panel_y)
panel_sub = np.array([i for i, c in enumerate(coh) for j in range(4) if mm[i, j].sum() > 0])

def prep(X):
    X = np.asarray(X, np.float32).copy()
    X /= np.maximum(X.mean(1), 1e-6)[:, None]
    np.log1p(X, out=X); return X

def mask_volume(v, mask):
    """v: (D,) uint8 32x32x16 -> optionally zeroed below 25 percent of its own high percentile"""
    if mask == 'none':
        return v
    q = np.percentile(v[v > 0], 99.5) if (v > 0).any() else 255.0
    out = v.copy(); out[out <= 0.25 * q] = 0
    return out

def space(gall):
    Gp = prep(gall)
    mu = Gp.mean(0); sd = Gp.std(0) + 1e-6
    Z = (Gp - mu) / sd
    k = min(120, Z.shape[0] - 1)
    pca = PCA(n_components=k, random_state=0).fit(Z)
    A = pca.transform(Z).astype(np.float32)
    am, asd = A.mean(0), A.std(0) + 1e-9
    return (mu, sd, pca, am, asd)

def apply_space(sp, X):
    mu, sd, pca, am, asd = sp
    return ((pca.transform((prep(X) - mu) / sd)).astype(np.float32) - am) / asd

def trials(seed):
    rng = np.random.default_rng(seed)
    order = list(subs); rng.shuffle(order)
    cand = {}
    for k in range(0, len(order), 2):
        a, b = order[k], order[k + 1]
        cand[a] = (a, b); cand[b] = (b, a)
    return [cand[s] for s in subs]

# pairs readout: a same/different classifier on panel subjects
def pair_space(mask):
    Xp = np.stack([mask_volume(x, mask) for x in panel_X])
    return Xp

def pair_features(sp, A, B):
    """concatenate the two projections and their difference"""
    a = apply_space(sp, A); b = apply_space(sp, B)
    return np.concatenate([a, b, a - b], axis=1)

rows = []
grid = list(itertools.product(['mpr-1', 'mpr-2', 'mpr-3', 'mpr-4', 'mean4'],
                              ['one', 'four'], ['none', 'brain'], ['gallery20', 'pairs']))
print('cells', len(grid), flush=True)
for probe, gal, mask, fit in grid:
    G = {s: [mask_volume(x, mask) for x in (acqs(s, 'MR1')[:1] if gal == 'one' else acqs(s, 'MR1'))]
         for s in subs}
    if probe == 'mean4':
        P = {s: np.mean([mask_volume(x, mask) for x in acqs(s, 'MR2')], 0) for s in subs}
    else:
        idx = int(probe.split('-')[1]) - 1
        P = {s: mask_volume(acqs(s, 'MR2')[idx], mask) for s in subs}
    acc = {k: [] for k in PUB}
    for seed in SEEDS:
        gall = np.concatenate([G[s] for s in subs])
        gall_y = np.array([s for s in subs for _ in range(len(G[s]))])
        sp = space(gall); Zg = apply_space(sp, gall)
        probe_rows = np.stack([P[s] for s in subs]); Zp = apply_space(sp, probe_rows)
        cand = trials(seed)
        if fit == 'gallery20':
            fits = {'logistic': LogisticRegression(C=1.0, max_iter=2000).fit(Zg, gall_y),
                    'mlp': MLPClassifier((256,), alpha=1e-3, max_iter=800, random_state=seed).fit(Zg, gall_y)}
            picks = {k: [] for k in PUB}
            for i in range(len(subs)):
                own, comp = cand[i]; m = np.isin(gall_y, [own, comp]); Gc = Zg[m]; yc = gall_y[m]
                picks['1nn'].append(yc[((Gc - Zp[i]) ** 2).sum(1).argmin()])
                c_own = Gc[yc == own].mean(0); c_comp = Gc[yc == comp].mean(0)
                picks['centroid'].append(own if ((Zp[i] - c_own) ** 2).sum() < ((Zp[i] - c_comp) ** 2).sum() else comp)
                for nm in ('logistic', 'mlp'):
                    pr = fits[nm].predict_proba(Zp[i:i + 1])[0]; cls = list(fits[nm].classes_)
                    picks[nm].append(own if pr[cls.index(own)] > pr[cls.index(comp)] else comp)
        else:
            # same/different classifier on panel subjects, disjoint from the 20
            rng = np.random.default_rng(100 + seed)
            rowsA, rowsB, ylab = [], [], []
            by_sub = {}
            for x, y, s in zip(panel_X, panel_y, panel_sub):
                by_sub.setdefault(s, []).append(mask_volume(x, mask))
            keys = sorted(by_sub)
            for _ in range(600):
                s1, s2 = rng.choice(len(keys), 2, replace=False)
                a1 = by_sub[keys[s1]][rng.integers(len(by_sub[keys[s1]]))]
                b1 = by_sub[keys[s2]][rng.integers(len(by_sub[keys[s2]]))]
                rowsA.append(a1); rowsB.append(b1); ylab.append(0)
                v = by_sub[keys[s1]]
                if len(v) > 1:
                    i1, i2 = rng.choice(len(v), 2, replace=False)
                    rowsA.append(v[i1]); rowsB.append(v[i2]); ylab.append(1)
            A_ = np.stack(rowsA).astype(np.float32); B_ = np.stack(rowsB).astype(np.float32)
            del rowsA, rowsB
            sp_p = space(np.concatenate([A_, B_], 0))
            Xp = pair_features(sp_p, A_, B_); yp = np.array(ylab)
            del A_, B_
            clf = {'logistic': LogisticRegression(C=1.0, max_iter=2000).fit(Xp, yp),
                   'mlp': MLPClassifier((64,), alpha=1e-3, max_iter=400, random_state=seed).fit(Xp, yp)}
            picks = {k: [] for k in PUB}
            for i in range(len(subs)):
                own, comp = cand[i]
                g_own = G[own][0] if gal == 'one' else G[own][0]
                g_comp = G[comp][0]
                a = np.stack([P[subs[i]], P[subs[i]]]); b = np.stack([g_own, g_comp])
                Xq = pair_features(sp_p, a, b)
                # 1-NN and centroid still run in the identity space fitted on the gallery
                m = np.isin(gall_y, [own, comp]); Gc = Zg[m]; yc = gall_y[m]
                picks['1nn'].append(yc[((Gc - Zp[i]) ** 2).sum(1).argmin()])
                c_own = Gc[yc == own].mean(0); c_comp = Gc[yc == comp].mean(0)
                picks['centroid'].append(own if ((Zp[i] - c_own) ** 2).sum() < ((Zp[i] - c_comp) ** 2).sum() else comp)
                for nm in ('logistic', 'mlp'):
                    pr = clf[nm].predict_proba(Xq)[:, list(clf[nm].classes_).index(1)]
                    picks[nm].append(own if pr[0] > pr[1] else comp)
        for k in PUB:
            acc[k].append(float(np.mean([picks[k][i] == cand[i][0] for i in range(len(subs))])))
    row = dict(probe=probe, gallery=gal, mask=mask, readout_fit=fit)
    for k in PUB:
        row[k] = float(np.mean(acc[k])); row[k + '_min'] = float(np.min(acc[k])); row[k + '_max'] = float(np.max(acc[k]))
    row['reaches_published_pattern'] = bool(row['1nn'] == 1.0 and row['mlp'] == 1.0)
    rows.append(row)
    print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items()}), flush=True)

with open(os.path.join(OUT, 'identity_sweep.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print('cells written', len(rows))
