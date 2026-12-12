"""Identity protocol on ON-Harmony: gallery from one scanner, query from another,
candidates held fixed. Frozen feature pipeline and readouts from the OASIS work."""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
ONH = _root("onharmony")
# --- end shim ---

import os, glob, json, itertools, collections, sys
import numpy as np
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier

REG = _os.path.join(ONH, "reg3")
rng_global = np.random.RandomState(20261212)

def parse(k):
    base = k.split('~')[0]
    sub = base.split('__')[0].replace('sub-', '')
    ses = base.split('__')[1].replace('ses-', '')
    code = ses.rstrip('0123456789')
    acq = int(ses[len(code):])
    return sub, code, acq

keys = sorted(os.path.basename(f)[:-4] for f in glob.glob(REG + '/*.npz'))
# sensitivity: drop volumes whose rigid registration failed a fixed, label-free rule
import math
par = {json.loads(l)['key']: json.loads(l) for l in open(_os.path.join(ONH, "reg3/params.jsonl"))}
bad = set()
for k in keys:
    p = par[k]
    if p['ncc'] < 0.25 or max(abs(x) for x in p['params'][3:6]) > math.radians(30):
        bad.add(k)
print('EXCLUDED', len(bad), 'volumes by ncc<0.25 or |rot|>30deg')
for k in sorted(bad):
    p = par[k]
    print('   ', k.split('~')[0], 'ncc=%.3f' % p['ncc'], 'rot=%.1f' % math.degrees(max(abs(x) for x in p['params'][3:6])))
keys = [k for k in keys if k not in bad]
rows = []; index = {}
for i, k in enumerate(keys):
    sub, code, acq = parse(k)
    rows.append((sub, code, acq))
    index[(sub, code, acq)] = i
F = np.stack([np.load(os.path.join(REG, k + '.npz'))['vol'].ravel() for k in keys]).astype(np.float32)
people = sorted(set(r[0] for r in rows))
codes = sorted(set(r[1] for r in rows))
have = collections.defaultdict(list)
for (sub, code, acq) in rows:
    have[(sub, code)].append(acq)
for kk in have: have[kk] = sorted(have[kk])
sub_scanners = {p: sorted(c for c in codes if (p, c) in have) for p in people}
n_acq = {(p, c): len(have[(p, c)]) for (p, c) in have}
people_with = {c: [p for p in people if (p, c) in have] for c in codes}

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

def knn_rank(Zg, Zq, glab, qlab):
    d = ((Zq[:, None, :] - Zg[None, :, :]) ** 2).sum(-1)
    order = np.argsort(d, 1)
    pred = [glab[j] for j in order[:, 0]]
    ranks = [int(np.where(np.array(glab)[order[i]] == qlab[i])[0][0]) + 1 for i in range(len(qlab))]
    pred5 = []
    for i in range(len(qlab)):
        votes = collections.Counter(glab[j] for j in order[i, :5])
        pred5.append(votes.most_common(1)[0][0])
    # centroid (identical to 1-NN when one gallery image per class)
    cent = np.stack([Zg[[j for j, l in enumerate(glab) if l == c]].mean(0) for c in sorted(set(glab))])
    cl = sorted(set(glab))
    predc = [cl[j] for j in np.argmin(((Zq[:, None, :] - cent[None]) ** 2).sum(-1), 1)]
    return dict(knn1=pred, knn5=pred5, centroid=predc, rank=ranks)

def cp(k, n, alpha=0.05):
    from scipy.stats import beta
    lo = 0.0 if k == 0 else beta.ppf(alpha / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - alpha / 2, k + 1, n - k)
    return float(lo), float(hi)

def arm(pairs, people_arm, tag, fit_mode='gallery'):
    """pairs: list of (gallery_code, query_code). One first-acquisition image each."""
    per_person = collections.defaultdict(list)
    per_pair = {}
    pred_rows = []
    ranks = collections.defaultdict(list)
    for (A, B) in pairs:
        P = [p for p in people_arm if (p, A, 1) in index and (p, B, 1) in index]
        gi = [index[(p, A, 1)] for p in P]; qi = [index[(p, B, 1)] for p in P]
        if fit_mode == 'gallery':
            Z = pca_feats(F[np.array(gi + qi)], np.arange(len(gi)))
        else:
            if 'Zall' not in globals():
                globals()['Zall'] = pca_feats(F, np.arange(F.shape[0]))
            Z = globals()['Zall'][np.array(gi + qi)]
        Zg, Zq = Z[:len(gi)], Z[len(gi):]
        r = knn_rank(Zg, Zq, P, P)
        for j, p in enumerate(P):
            per_person[p].append(dict(knn1=r['knn1'][j] == p, knn5=r['knn5'][j] == p,
                                      centroid=r['centroid'][j] == p, rank=r['rank'][j]))
            ranks[p].append(r['rank'][j])
            pred_rows.append(dict(arm=tag, gallery=A, query=B, person=p, n_gallery=len(P),
                                  pred_knn1=r['knn1'][j], correct_knn1=int(r['knn1'][j] == p),
                                  pred_knn5=r['knn5'][j], correct_knn5=int(r['knn5'][j] == p),
                                  pred_centroid=r['centroid'][j], rank_true=r['rank'][j]))
        per_pair[f'{A}->{B}'] = dict(n=len(P), knn1=float(np.mean([x == p for x, p in zip(r['knn1'], P)])),
                                knn5=float(np.mean([x == p for x, p in zip(r['knn5'], P)])),
                                centroid=float(np.mean([x == p for x, p in zip(r['centroid'], P)])),
                                mean_rank=float(np.mean(r['rank'])), npc=int(min(120, len(gi) - 1)))
    rate = {p: float(np.mean([q['knn1'] for q in v])) for p, v in per_person.items()}
    rate5 = {p: float(np.mean([q['knn5'] for q in v])) for p, v in per_person.items()}
    ratec = {p: float(np.mean([q['centroid'] for q in v])) for p, v in per_person.items()}
    n = len(rate); kfull = int(sum(1 for p in rate if rate[p] == 1.0))
    return dict(tag=tag, n_people=n, pairs=len(pairs), mean_rate=float(np.mean(list(rate.values()))),
                rate=rate, rate5=rate5, ratec=ratec, per_pair=per_pair,
                k_all_correct=kfull, cp_all_correct=cp(kfull, n), pred_rows=pred_rows,
                mean_rank=float(np.mean([np.mean(v) for v in ranks.values()])),
                chance=float(np.mean([1.0 / per_pair[pr]['n'] for pr in per_pair])))

def boot_mean(vals, B=10000, seed=7):
    r = np.random.RandomState(seed); v = np.array(vals, float)
    bs = [r.choice(v, len(v), replace=True).mean() for _ in range(B)]
    return float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))

def boot_paired(a, b, B=10000, seed=7):
    r = np.random.RandomState(seed); d = np.array(a, float) - np.array(b, float)
    bs = [r.choice(d, len(d), replace=True).mean() for _ in range(B)]
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))

S4 = ['NOT1ACH', 'NOT2ING', 'OXF1PRI', 'OXF2PRI']
PA = ['NOT1ACH', 'NOT2ING', 'NOT3GEM', 'OXF1PRI', 'OXF2PRI', 'OXF3TRI']
PB = ['NOT1ACH', 'NOT2ING', 'NOT4GEP', 'OXF1PRI', 'OXF2PRI', 'OXF4GEP']
P4 = sorted(set(people_with['NOT1ACH']) & set(people_with['NOT2ING']) & set(people_with['OXF1PRI']) & set(people_with['OXF2PRI']))
PAp = sorted(set(people_with['NOT3GEM']))
PBp = sorted(set(people_with['OXF4GEP']))

def ordered(S):
    return [(a, b) for a in S for b in S if a != b]

out = {}
out['dataset'] = dict(n_people=len(people), n_sessions=len(keys), codes=codes,
                      matrix={p: {c: n_acq.get((p, c), 0) for c in codes} for p in people},
                      people_per_scanner={c: len(people_with[c]) for c in codes})

# ---- cross-scanner arms
out['X4'] = arm(ordered(S4), P4, 'cross-scanner, 4 shared scanners, n=20')
out['XA'] = arm(ordered(PA), PAp, 'cross-scanner, phase A, 6 scanners, n=10')
out['XB'] = arm(ordered(PB), PBp, 'cross-scanner, phase B, 6 scanners, n=10')
out['X4_allfit'] = arm(ordered(S4), P4, 'sensitivity: PCA fit on all 165 images', fit_mode='all')

# ---- same-scanner reference and paired cross-scanner, repeat people
repeat = [(p, c) for p in people for c in sub_scanners[p] if n_acq[(p, c)] >= 6]
same, cross, per_person_tab = {}, {}, []
rep_rows = []
for (p, c) in repeat:
    gal = [q for q in people_with[c] if (q, c, 1) in index]
    gi = [index[(q, c, 1)] for q in gal]
    qidx = [index[(p, c, a)] for a in have[(p, c)] if a >= 2 and (p, c, a) in index]
    if not qidx: continue
    Z = pca_feats(F[np.array(gi + qidx)], np.arange(len(gi)))
    r = knn_rank(Z[:len(gi)], Z[len(gi):], gal, [p] * len(qidx))
    same[p] = float(np.mean([x == p for x in r['knn1']]))
    for j, a in enumerate([a for a in have[(p, c)] if a >= 2]):
        rep_rows.append(dict(arm='same-scanner', person=p, scanner=c, query_acq=a,
                             pred=r['knn1'][j], correct=int(r['knn1'][j] == p), rank_true=r['rank'][j],
                             n_gallery=len(gal)))
    # cross: every (gallery scanner, query scanner) pair among p's scanners
    hits = []
    for s2 in sub_scanners[p]:
        if (p, s2, 1) not in index: continue
        for s1 in sub_scanners[p]:
            if s1 == s2: continue
            gal2 = [q for q in people_with[s1] if (q, s1, 1) in index]
            gi2 = [index[(q, s1, 1)] for q in gal2]
            qi2 = [index[(p, s2, 1)]]
            Z2 = pca_feats(F[np.array(gi2 + qi2)], np.arange(len(gi2)))
            r2 = knn_rank(Z2[:len(gi2)], Z2[len(gi2):], gal2, [p])
            hits.append(r2['knn1'][0] == p)
            rep_rows.append(dict(arm='cross-scanner-paired', person=p, scanner=s2, gallery_scanner=s1,
                                 query_acq=1, pred=r2['knn1'][0], correct=int(r2['knn1'][0] == p),
                                 rank_true=r2['rank'][0], n_gallery=len(gal2)))
    cross[p] = float(np.mean(hits))
    per_person_tab.append(dict(person=p, scanner=c, n_same_queries=len(qidx),
                               n_cross_queries=len(hits), same_rate=same[p], cross_rate=cross[p],
                               drop=same[p] - cross[p]))
ppl = [t['person'] for t in per_person_tab]
out['repeat_people'] = per_person_tab
out['same_scanner'] = dict(mean=float(np.mean(list(same.values()))), per_person=same,
                           k_all_correct=int(sum(1 for v in same.values() if v == 1.0)), n=len(same),
                           cp=cp(int(sum(1 for v in same.values() if v == 1.0)), len(same)))
out['paired_cross'] = dict(mean=float(np.mean(list(cross.values()))), per_person=cross,
                           k_all_correct=int(sum(1 for v in cross.values() if v == 1.0)), n=len(cross),
                           cp=cp(int(sum(1 for v in cross.values() if v == 1.0)), len(cross)))
out['drop'] = dict(mean_drop=float(np.mean([same[p] - cross[p] for p in ppl])),
                   ci=boot_paired([same[p] for p in ppl], [cross[p] for p in ppl]))
out['same_ci'] = boot_mean([same[p] for p in ppl])
out['cross_ci'] = boot_mean([cross[p] for p in ppl])

# ---- shuffled-label and derangement controls on the cross-scanner arm
ctrl = {'shuffled': [], 'deranged': [], 'n': len(P4)}
for (A, B) in ordered(S4):
    gi = [index[(p, A, 1)] for p in P4]; qi = [index[(p, B, 1)] for p in P4]
    Z = pca_feats(F[np.array(gi + qi)], np.arange(len(gi))); Zg, Zq = Z[:len(gi)], Z[len(gi):]
    for s in range(25):
        r = np.random.RandomState(1000 + s)
        lab = list(r.permutation(P4))
        pred = knn_rank(Zg, Zq, P4, lab)['knn1']
        ctrl['shuffled'].append(float(np.mean([a == b for a, b in zip(pred, lab)])))
    der = list(P4[1:]) + [P4[0]]
    pred = knn_rank(Zg, Zq, P4, der)['knn1']
    ctrl['deranged'].append(float(np.mean([a == b for a, b in zip(pred, der)])))
out['control'] = dict(shuffled_mean=float(np.mean(ctrl['shuffled'])),
                      shuffled_min=float(np.min(ctrl['shuffled'])), shuffled_max=float(np.max(ctrl['shuffled'])),
                      deranged_mean=float(np.mean(ctrl['deranged'])), chance=1.0 / len(P4))

# ---- discriminative readouts, cross-scanner (leave-one-scanner-out training)
disc = {}
for tag, S, P in (('phaseA', PA, PAp), ('phaseB', PB, PBp)):
    accs = {'logreg': [], 'mlp': []}
    for B in S:
        tr = [index[(p, c, 1)] for c in S if c != B for p in P if (p, c, 1) in index]
        trlab = [p for c in S if c != B for p in P if (p, c, 1) in index]
        te = [index[(p, B, 1)] for p in P if (p, B, 1) in index]
        teP = [p for p in P if (p, B, 1) in index]
        Z = pca_feats(F[np.array(tr + te)], np.arange(len(tr)))
        Xtr, Xte = Z[:len(tr)], Z[len(tr):]
        lr = LogisticRegression(C=1.0, max_iter=5000).fit(Xtr, trlab)
        accs['logreg'].append(float(np.mean(lr.predict(Xte) == teP)))
        for s in range(5):
            m = MLPClassifier(hidden_layer_sizes=(256,), alpha=1e-3, max_iter=2000, random_state=s).fit(Xtr, trlab)
            accs['mlp'].append(float(np.mean(m.predict(Xte) == teP)))
    disc[tag] = {k: dict(mean=float(np.mean(v)), per_heldout=v) for k, v in accs.items()}
disc['chance'] = 1.0 / len(PAp)
out['discriminative'] = disc

import csv
with open(_os.path.join(ONH, "predictions_sens.csv"), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['arm','gallery','query','person','n_gallery','pred_knn1','correct_knn1','pred_knn5','correct_knn5','pred_centroid','rank_true'])
    w.writeheader()
    for a in ('X4','XA','XB','X4_allfit'):
        for row in out[a]['pred_rows']:
            w.writerow({k: row.get(k, '') for k in w.fieldnames})
with open(_os.path.join(ONH, "predictions_repeats_sens.csv"), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['arm','person','scanner','gallery_scanner','query_acq','pred','correct','rank_true','n_gallery'])
    w.writeheader()
    for row in rep_rows:
        w.writerow({k: row.get(k, '') for k in w.fieldnames})
out['control']['shuffled_all'] = ctrl['shuffled']; out['control']['deranged_all'] = ctrl['deranged']
for a in ('X4','XA','XB','X4_allfit'):
    out[a].pop('pred_rows', None)
json.dump(out, open(_os.path.join(ONH, "results_sensitivity.json"), 'w'), indent=1)

def fmt(x): return f'{x:.3f}'
print('=== dataset ===')
print('people', out['dataset']['n_people'], 'sessions', out['dataset']['n_sessions'])
print('people per scanner', out['dataset']['people_per_scanner'])
print()
for k in ('X4', 'XA', 'XB', 'X4_allfit'):
    a = out[k]
    print(f"--- {k}: {a['tag']}  pairs={a['pairs']} n={a['n_people']} chance={a['chance']:.3f}")
    print(f"  1-NN mean person rate {fmt(a['mean_rate'])}  CI{boot_mean(list(a['rate'].values()))}"
          f"  5-NN {fmt(np.mean(list(a['rate5'].values())))}  centroid {fmt(np.mean(list(a['ratec'].values())))}"
          f"  all-correct {a['k_all_correct']}/{a['n_people']} CP {tuple(round(x,3) for x in a['cp_all_correct'])}"
          f"  mean rank {a['mean_rank']:.2f}")
print()
print('--- repeat people (same scanner reference) ---')
for t in per_person_tab:
    print(f"  {t['person']} {t['scanner']:9s} same={fmt(t['same_rate'])} (n={t['n_same_queries']})"
          f" cross={fmt(t['cross_rate'])} (n={t['n_cross_queries']}) drop={t['drop']:+.3f}")
print('same-scanner mean', fmt(out['same_scanner']['mean']), 'CI', tuple(round(x,3) for x in out['same_ci']),
      'all-correct', out['same_scanner']['k_all_correct'], '/', out['same_scanner']['n'], 'CP',
      tuple(round(x,3) for x in out['same_scanner']['cp']))
print('paired cross mean', fmt(out['paired_cross']['mean']), 'CI', tuple(round(x,3) for x in out['cross_ci']),
      'all-correct', out['paired_cross']['k_all_correct'], '/', out['paired_cross']['n'], 'CP',
      tuple(round(x,3) for x in out['paired_cross']['cp']))
print('DROP mean', f"{out['drop']['mean_drop']:+.3f}", 'CI', tuple(round(x,3) for x in out['drop']['ci']))
print()
print('control shuffled', fmt(out['control']['shuffled_mean']), 'range',
      round(out['control']['shuffled_min'], 3), round(out['control']['shuffled_max'], 3),
      'deranged', fmt(out['control']['deranged_mean']), 'chance', out['control']['chance'])
print('discriminative', json.dumps({k: (v if k == 'chance' else {kk: round(vv['mean'], 3) for kk, vv in v.items()}) for k, v in disc.items()}))
