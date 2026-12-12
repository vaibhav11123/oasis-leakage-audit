"""Pair-level same-person vs different-person similarity on ON-Harmony.

Feature pipeline is the frozen one from experiments/08_onharmony (extract.py ->
register3.py -> pca_feats, copied verbatim below). This script only adds a
readout: cosine similarity between feature vectors of two acquisitions, split by
whether the pair is the same person, and by whether the two acquisitions came
from the same scanner or different scanners.

Nothing here refits, retunes or selects on the recovery numbers. One run.
"""
import os, glob, json, itertools, collections
import numpy as np
from sklearn.decomposition import PCA

ONH = os.environ.get('OASIS_AUDIT_DATA_ROOT', '/downloads') + '/onharmony'
REG = os.path.join(ONH, 'reg3')
OUT = os.path.join(ONH, 'pair_sim')
os.makedirs(OUT, exist_ok=True)

# ---- frozen feature step, copied verbatim from 08_onharmony/scripts/analysis.py
def pca_feats(Fm, fitrows, nc=120):
    X = Fm.reshape(Fm.shape[0], -1).astype(np.float32)
    if X.max() > 1.5:
        X = X / np.maximum(X.mean(1), 1e-6)[:, None]
        np.log1p(X, out=X)
    X = (X - X[fitrows].mean(0)) / (X[fitrows].std(0) + 1e-6)
    k = int(min(nc, max(2, len(fitrows) - 1)))
    p = PCA(n_components=k, random_state=0).fit(X[fitrows])
    Z = p.transform(X).astype(np.float32)
    return (Z - Z.mean(0)) / (Z.std(0) + 1e-9)

def unit(Z):
    return Z / np.maximum(np.linalg.norm(Z, axis=1, keepdims=True), 1e-12)

# ---- index
keys = sorted(os.path.basename(f)[:-4] for f in glob.glob(REG + '/*.npz'))
rows, index = [], {}
for i, k in enumerate(keys):
    base = k.split('~')[0]
    sub = base.split('__')[0].replace('sub-', '')
    ses = base.split('__')[1].replace('ses-', '')
    code = ses.rstrip('0123456789'); acq = int(ses[len(code):])
    rows.append((sub, code, acq)); index[(sub, code, acq)] = i
F = np.stack([np.load(os.path.join(REG, k + '.npz'))['vol'].ravel() for k in keys]).astype(np.float32)
people = sorted({r[0] for r in rows}); codes = sorted({r[1] for r in rows})
have = collections.defaultdict(list)
for (s, c, a) in rows: have[(s, c)].append(a)
for kk in have: have[kk] = sorted(have[kk])
sub_scanners = {p: sorted(c for c in codes if (p, c) in have) for p in people}
people_with = {c: [p for p in people if (p, c) in have] for c in codes}

def sims(Zg, Zq, gal, q):
    """cosine similarity of each query to every gallery row, plus labels"""
    S = unit(Zq) @ unit(Zg).T
    return S

def auc_person(same, diff):
    same = np.atleast_1d(same); diff = np.asarray(diff)
    return float(np.mean([(same[:, None] > diff[None, :]).mean() + 0.5 * (same[:, None] == diff[None, :]).mean()]))

def boot_ci(vals, B=10000, seed=7):
    r = np.random.RandomState(seed); v = np.array(vals, float)
    bs = np.array([r.choice(v, len(v), replace=True).mean() for _ in range(B)])
    return float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))

def boot_paired(a, b, B=10000, seed=7):
    r = np.random.RandomState(seed); d = np.array(a, float) - np.array(b, float)
    bs = np.array([r.choice(d, len(d), replace=True).mean() for _ in range(B)])
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))

S4 = ['NOT1ACH', 'NOT2ING', 'OXF1PRI', 'OXF2PRI']
P4 = sorted(set(people_with['NOT1ACH']) & set(people_with['NOT2ING']) &
            set(people_with['OXF1PRI']) & set(people_with['OXF2PRI']))

def collect(S, P, fit_mode='gallery', perm_seeds=0):
    """for every ordered scanner pair, same-person and different-person cosine"""
    per = collections.defaultdict(lambda: dict(same=[], diff=[], contrast=[], auc=[]))
    pairtab = {}
    for (A, B) in [(a, b) for a in S for b in S if a != b]:
        Pab = [p for p in P if (p, A) in have and (p, B) in have]
        gi = [index[(p, A, 1)] for p in Pab]; qi = [index[(p, B, 1)] for p in Pab]
        Z = pca_feats(F[np.array(gi + qi)], np.arange(len(gi)) if fit_mode == 'gallery' else np.arange(len(gi + qi)))
        S_ = sims(Z[:len(gi)], Z[len(gi):], Pab, Pab)
        for j, p in enumerate(Pab):
            same = S_[j, j]
            diff = np.delete(S_[j], j)
            per[p]['same'].append(float(same)); per[p]['diff'].append(float(diff.mean()))
            per[p]['contrast'].append(float(same - diff.mean()))
            per[p]['auc'].append(auc_person(np.array([same]), diff))
        pairtab[f'{A}->{B}'] = dict(n=len(Pab),
                                    same=float(np.mean(np.diag(S_))),
                                    diff=float(np.mean(S_[~np.eye(len(Pab), dtype=bool)])),
                                    auc=float(np.mean([auc_person(np.array([S_[j, j]]), np.delete(S_[j], j)) for j in range(len(Pab))])))
    return per, pairtab

out = {}
out['dataset'] = dict(n_people=len(people), n_volumes=len(keys), codes=codes,
                      matrix={p: {c: len(have[(p, c)]) for c in codes} for p in people})

# ---------- arm 1: cross-scanner, four shared scanners, all 20 people
per4, pair4 = collect(S4, P4)
out['cross_4shared'] = dict(
    n_people=len(per4), ordered_pairs=len(pair4),
    mean_same=float(np.mean([np.mean(v['same']) for v in per4.values()])),
    mean_same_ci=boot_ci([np.mean(v['same']) for v in per4.values()]),
    mean_diff=float(np.mean([np.mean(v['diff']) for v in per4.values()])),
    mean_contrast=float(np.mean([np.mean(v['contrast']) for v in per4.values()])),
    mean_contrast_ci=boot_ci([np.mean(v['contrast']) for v in per4.values()]),
    mean_auc=float(np.mean([np.mean(v['auc']) for v in per4.values()])),
    mean_auc_ci=boot_ci([np.mean(v['auc']) for v in per4.values()]),
    per_person={p: dict(same=float(np.mean(v['same'])), diff=float(np.mean(v['diff'])),
                        contrast=float(np.mean(v['contrast'])), auc=float(np.mean(v['auc']))) for p, v in per4.items()},
    per_pair=pair4)

# ---------- arm 2: same-scanner reference and matched cross-scanner, 9 repeat people
repeat = [(p, c) for p in people for c in sub_scanners[p] if len(have[(p, c)]) >= 6]
same_tab, cross_tab = {}, {}
for (p, c) in repeat:
    gal = people_with[c]
    gi = [index[(q, c, 1)] for q in gal]
    # same-scanner queries: this person's repeat acquisitions on c
    qidx_same = [index[(p, c, a)] for a in have[(p, c)] if a >= 2]
    Zs = pca_feats(F[np.array(gi + qidx_same)], np.arange(len(gi)))
    Ss = sims(Zs[:len(gi)], Zs[len(gi):], gal, [p] * len(qidx_same))
    jp = gal.index(p)
    same_tab[p] = dict(scanner=c, n_queries=len(qidx_same),
                       same=float(np.mean(Ss[:, jp])),
                       diff=float(np.mean(np.delete(Ss, jp, axis=1))),
                       contrast=float(np.mean(Ss[:, jp]) - np.mean(np.delete(Ss, jp, axis=1))),
                       auc=float(np.mean([auc_person(np.array([Ss[j, jp]]), np.delete(Ss[j], jp)) for j in range(Ss.shape[0])])))
    # matched cross-scanner: same gallery, query = p on each other scanner (first acq)
    Sx_rows = []
    for c2 in sub_scanners[p]:
        if c2 == c: continue
        qi = index[(p, c2, 1)]
        Zx = pca_feats(F[np.array(gi + [qi])], np.arange(len(gi)))
        Sx = sims(Zx[:len(gi)], Zx[len(gi):], gal, [p])[0]
        Sx_rows.append(Sx)
    Sx = np.stack(Sx_rows)
    cross_tab[p] = dict(scanner=c, n_queries=len(Sx_rows),
                        same=float(np.mean(Sx[:, jp])),
                        diff=float(np.mean(np.delete(Sx, jp, axis=1))),
                        contrast=float(np.mean(Sx[:, jp]) - np.mean(np.delete(Sx, jp, axis=1))),
                        auc=float(np.mean([auc_person(np.array([Sx[j, jp]]), np.delete(Sx[j], jp)) for j in range(Sx.shape[0])])))
ppl = [p for p, c in repeat]
out['repeat_matched'] = dict(
    n_people=len(ppl),
    same_scanner=dict(mean_same=float(np.mean([same_tab[p]['same'] for p in ppl])),
                      mean_same_ci=boot_ci([same_tab[p]['same'] for p in ppl]),
                      mean_diff=float(np.mean([same_tab[p]['diff'] for p in ppl])),
                      mean_contrast=float(np.mean([same_tab[p]['contrast'] for p in ppl])),
                      mean_contrast_ci=boot_ci([same_tab[p]['contrast'] for p in ppl]),
                      mean_auc=float(np.mean([same_tab[p]['auc'] for p in ppl])),
                      mean_auc_ci=boot_ci([same_tab[p]['auc'] for p in ppl])),
    cross_scanner=dict(mean_same=float(np.mean([cross_tab[p]['same'] for p in ppl])),
                       mean_same_ci=boot_ci([cross_tab[p]['same'] for p in ppl]),
                       mean_diff=float(np.mean([cross_tab[p]['diff'] for p in ppl])),
                       mean_contrast=float(np.mean([cross_tab[p]['contrast'] for p in ppl])),
                       mean_contrast_ci=boot_ci([cross_tab[p]['contrast'] for p in ppl]),
                       mean_auc=float(np.mean([cross_tab[p]['auc'] for p in ppl])),
                       mean_auc_ci=boot_ci([cross_tab[p]['auc'] for p in ppl])),
    drop=dict(
        same_sim=boot_paired([same_tab[p]['same'] for p in ppl], [cross_tab[p]['same'] for p in ppl]),
        contrast=boot_paired([same_tab[p]['contrast'] for p in ppl], [cross_tab[p]['contrast'] for p in ppl]),
        auc=boot_paired([same_tab[p]['auc'] for p in ppl], [cross_tab[p]['auc'] for p in ppl])),
    per_person={p: dict(same_scanner=same_tab[p], cross_scanner=cross_tab[p]) for p in ppl})

# ---------- arm 3: permutation control on the cross-scanner arm (labels shuffled)
rng = np.random.RandomState(20261212)
null = []
for (A, B) in [(a, b) for a in S4 for b in S4 if a != b]:
    gi = [index[(p, A, 1)] for p in P4]; qi = [index[(p, B, 1)] for p in P4]
    Z = pca_feats(F[np.array(gi + qi)], np.arange(len(gi)))
    S_ = sims(Z[:len(gi)], Z[len(gi):], P4, P4)
    for s in range(25):
        perm = np.random.RandomState(1000 + s).permutation(len(P4))
        for j in range(len(P4)):
            same = S_[j, perm[j]]          # person j's query against somebody else's gallery slot
            diff = np.delete(S_[j], perm[j])
            null.append(auc_person(np.array([same]), diff))
out['permutation'] = dict(n_draws=len(null), mean_auc=float(np.mean(null)),
                          p2_5=float(np.percentile(null, 2.5)), p97_5=float(np.percentile(null, 97.5)),
                          mean_same=float('nan'))

# ---------- sensitivity: PCA fit on all 165 volumes instead of the gallery
perA, pairA = collect(S4, P4, fit_mode='all')
out['cross_4shared_pca_all'] = dict(
    mean_same=float(np.mean([np.mean(v['same']) for v in perA.values()])),
    mean_diff=float(np.mean([np.mean(v['diff']) for v in perA.values()])),
    mean_contrast=float(np.mean([np.mean(v['contrast']) for v in perA.values()])),
    mean_contrast_ci=boot_ci([np.mean(v['contrast']) for v in perA.values()]),
    mean_auc=float(np.mean([np.mean(v['auc']) for v in perA.values()])),
    mean_auc_ci=boot_ci([np.mean(v['auc']) for v in perA.values()]))

json.dump(out, open(os.path.join(OUT, 'pair_sim.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k in ('cross_4shared', 'repeat_matched', 'permutation', 'cross_4shared_pca_all')},
                 indent=1)[:4000])
