"""RECONSTRUCTION of identity_cross_session_2026-12-12 (claim rows I01-I05).

The original run's code was never delivered and the tree does not describe its design.
This is a fixed reading, declared before the run, not the original code:

  panel      20 reliability subjects of the OASIS-1 release (is_test_retest_rescan),
             ages 19-34, CDR blank, four raw acquisitions in each of MR1 and MR2
  features   the validated 32x32x16 chain (feat_nifti.py), shown to reproduce the
             disc-derived array exactly
  space      per-row mean normalisation + log1p; z-score and PCA(min(120, rows-1),
             random_state=0) fitted on the gallery rows only (80 gallery rows, so 79)
  gallery    all four MR1 acquisitions of each of the 20 people
  probe      the MR2 mpr-1 acquisition
  trial      two alternatives per person: their own identity against one competitor's,
             competitors from a disjoint pairing of the 20 drawn by the trial's seed.
             20 trials per seed, chance 0.500.
  readouts   1-NN, nearest centroid, multinomial logistic (C=1, max_iter 2000),
             MLP (256 hidden, alpha 1e-3, max_iter 800), the 06 hyperparameters
  seeds      0-24, 25 seeds; competitors and the MLP initialisation both follow the seed
  controls   withheld  = each person's gallery rows replaced by a matched stranger's four
                         acquisitions from the 205 panel, same sex nearest age, label kept
             deranged  = the 20 people's gallery labels permuted among themselves, no
                         fixed point, images unchanged
"""
import numpy as np, json, os, sys, csv, glob
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from scipy.stats import beta

ROOT = os.environ.get('OASIS_AUDIT_DATA_ROOT') or os.path.expanduser('~/oasis-audit-data')
_args = [x for x in sys.argv[1:] if not x.startswith('--')]
REL = _args[0] if _args else os.path.join(ROOT, 'runs', 'exp06_identity')
FEATDIR = os.path.join(REL, 'feat_rel')
PANEL = os.path.join(ROOT, 'runs', 'official_mlp_20261212')
SESSIONS = os.path.join(ROOT, 'runs', 'table2_oasis', 'sessions.parquet')
OUT = os.path.join(REL, 'out')
if '--print-paths' in sys.argv:
    for _l, _p in (('root', ROOT), ('reliability', REL), ('features', FEATDIR),
                   ('panel', PANEL), ('sessions', SESSIONS), ('output', OUT)):
        print('%-12s %s' % (_l, _p))
    raise SystemExit(0)
os.makedirs(OUT, exist_ok=True)

# ---- load reliability features ----
F = {}
for p in sorted(glob.glob(os.path.join(FEATDIR, '*.npy'))):
    F[os.path.basename(p)[:-4]] = np.load(p).astype(np.float32)
subs = sorted({k.split('_MR')[0] for k in F})
print('subjects', len(subs), 'volumes', len(F), flush=True)
def acqs(sid, visit):
    ks = sorted([k for k in F if k.startswith(sid + '_' + visit + '_')],
                key=lambda s: int(s.split('mpr-')[1].split('_')[0]))
    return [F[k] for k in ks]
G = {s: np.stack(acqs(s, 'MR1')) for s in subs}       # gallery: four MR1 acquisitions
P = {s: acqs(s, 'MR2')[0] for s in subs}              # probe: MR2 mpr-1

# ---- matched strangers from the 205 panel, for the withheld control ----
coh = json.load(open(os.path.join(PANEL, 'data/cohort.json')))['cohort']
mm = np.memmap(os.path.join(PANEL, 'data/feat.dat'), dtype=np.uint8, mode='r',
               shape=(len(coh), 4, 32 * 32 * 16))
import pandas as pd
man = pd.read_parquet(SESSIONS)
rel_meta = man[man.is_test_retest_rescan == True].set_index('subject_id')
panel_ids = [c['id'] for c in coh]
panel_meta = man.set_index('session_id')
def stranger(sid):
    age = rel_meta.loc[sid, 'age']; sex = rel_meta.loc[sid, 'sex']
    best = None
    for i, pid in enumerate(panel_ids):
        if panel_meta.loc[pid, 'sex'] != sex:
            continue
        d = abs(panel_meta.loc[pid, 'age'] - age)
        if best is None or d < best[0]:
            best = (d, i)
    i = best[1]
    rows = [mm[i, j].astype(np.float32) for j in range(4) if mm[i, j].sum() > 0]
    return np.stack(rows), panel_ids[i]

def prep(X):
    X = X.astype(np.float32).copy()
    X /= np.maximum(X.mean(1), 1e-6)[:, None]
    np.log1p(X, out=X)
    return X

def space(gall):
    """z-score and PCA fitted on gallery rows only"""
    Gp = prep(gall)
    mu = Gp.mean(0); sd = Gp.std(0) + 1e-6
    Z = (Gp - mu) / sd
    k = min(120, Z.shape[0] - 1)   # the panel caps the components: 80 gallery rows, so 79
    pca = PCA(n_components=k, random_state=0).fit(Z)
    A = pca.transform(Z).astype(np.float32)
    am, asd = A.mean(0), A.std(0) + 1e-9
    return (mu, sd, pca, am, asd)

def apply_space(sp, X):
    mu, sd, pca, am, asd = sp
    return ((pca.transform((prep(X) - mu) / sd)).astype(np.float32) - am) / asd

def readouts(Z_g, gall_y, probe_rows, sp, cand, seed):
    """cand[i] = (own_label, competitor_label) for probe i; returns dict of picks"""
    Z = apply_space(sp, probe_rows)
    fits = {'logistic': LogisticRegression(C=1.0, max_iter=2000).fit(Z_g, gall_y),
            'mlp': MLPClassifier(hidden_layer_sizes=(256,), alpha=1e-3, max_iter=800,
                                 random_state=seed).fit(Z_g, gall_y)}
    out = {}
    for name in ('1nn', 'centroid', 'logistic', 'mlp'):
        pick = []
        for i in range(len(Z)):
            own, comp = cand[i]
            m = np.isin(gall_y, [own, comp])
            Gc = Z_g[m]; yc = gall_y[m]
            if name == '1nn':
                d = ((Gc - Z[i]) ** 2).sum(1)
                pick.append(yc[d.argmin()])
            elif name == 'centroid':
                c_own = Gc[yc == own].mean(0); c_comp = Gc[yc == comp].mean(0)
                pick.append(own if ((Z[i] - c_own) ** 2).sum() < ((Z[i] - c_comp) ** 2).sum() else comp)
            else:
                clf = fits[name]
                pr = clf.predict_proba(Z[i:i + 1])[0]; cls = list(clf.classes_)
                pick.append(own if pr[cls.index(own)] > pr[cls.index(comp)] else comp)
        out[name] = np.array(pick)
    return out

def trials(seed):
    rng = np.random.default_rng(seed)
    order = list(subs); rng.shuffle(order)
    cand = {}
    for k in range(0, len(order), 2):
        a, b = order[k], order[k + 1]
        cand[a] = (a, b); cand[b] = (b, a)
    return [cand[s] for s in subs]

rows = []
for arm in ('observed', 'withheld', 'deranged'):
    for seed in range(25):
        rng = np.random.default_rng(seed)
        if arm == 'observed':
            gall = np.concatenate([G[s] for s in subs]); gall_y = np.array(
                [s for s in subs for _ in range(len(G[s]))])
        elif arm == 'withheld':
            Gs, sy = [], []
            for s in subs:
                X, pid = stranger(s)
                Gs.append(X); sy += [s] * len(X)
            gall = np.concatenate(Gs); gall_y = np.array(sy)
        else:
            perm = rng.permutation(len(subs))
            while np.any(perm == np.arange(len(subs))):
                perm = rng.permutation(len(subs))
            gall = np.concatenate([G[s] for s in subs])
            gall_y = np.array([subs[perm[i]] for i, s in enumerate(subs) for _ in range(len(G[s]))])
        sp = space(gall)
        Z_g = apply_space(sp, gall)
        probe_rows = np.stack([P[s] for s in subs])
        cand = trials(seed)
        picks = readouts(Z_g, gall_y, probe_rows, sp, cand, seed)
        for name, pk in picks.items():
            correct = np.array([pk[i] == cand[i][0] for i in range(len(subs))])
            rows.append(dict(arm=arm, seed=seed, readout=name, hits=int(correct.sum()),
                             trials=len(subs), accuracy=float(correct.mean())))
        print(arm, seed, {k: int(v) for k, v in
              ((n, sum(pk[i] == cand[i][0] for i in range(len(subs)))) for n, pk in picks.items())}, flush=True)

with open(os.path.join(OUT, 'identity_2afc_rows.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

import collections
summ = {}
for arm in ('observed', 'withheld', 'deranged'):
    summ[arm] = {}
    for name in ('1nn', 'centroid', 'logistic', 'mlp'):
        a = np.array([r['accuracy'] for r in rows if r['arm'] == arm and r['readout'] == name])
        summ[arm][name] = dict(mean=float(a.mean()), min=float(a.min()), max=float(a.max()),
                               sd=float(a.std(ddof=1)), seeds=len(a))
k = int(round(summ['observed']['1nn']['mean'] * 20))
summ['cp_one_sided_95_lower_20of20'] = float(beta.ppf(0.05, 20, 1))
json.dump(summ, open(os.path.join(OUT, 'identity_2afc_summary.json'), 'w'), indent=1)
print(json.dumps(summ, indent=1))
