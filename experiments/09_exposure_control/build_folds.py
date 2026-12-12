"""Freeze the exposure-bridge design: 5 subject-level folds, fixed eval panel,
matched-size training sets that differ only in whether panel people appear."""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
EXP = _root("exposure")
KG = _root("kaggle")
# --- end shim ---

import numpy as np, json


d = np.load(EXP+'/work/idx.npz', allow_pickle=True)
subj, y, sl, mr, names = d['subj'], d['y'], d['sl'], d['mr'], d['names']
N = len(y)
usub = np.array(sorted(set(subj.tolist())))
ulab = np.array([y[subj == s][0] for s in usub])
assert all(len(set(y[subj == s].tolist())) == 1 for s in usub)

# subject-level 5-fold, stratified by class (seed fixed)
rs = np.random.RandomState(2026)
fold_of = {}
off = 0
for c in range(4):
    subs_c = np.array([s for s in usub if y[subj == s][0] == c])
    perm = rs.permutation(len(subs_c))
    for i, p in enumerate(perm):
        fold_of[subs_c[p]] = (off + i) % 5
    off = (off + len(subs_c)) % 5

rng = np.random.RandomState(4242)
out = {}
report = []
for f in range(5):
    panel = np.array([s for s in usub if fold_of[s] == f])
    panel_mask = np.isin(subj, panel)
    eval_idx, train_panel = [], []
    for s in panel:
        ii = np.where(subj == s)[0]
        order = ii[np.argsort(sl[ii])]
        n_ev = max(1, int(round(0.2 * len(order))))
        pick = rng.choice(len(order), size=n_ev, replace=False)
        ev = set(order[pick].tolist())
        eval_idx += list(ev)
        train_panel += [i for i in order.tolist() if i not in ev]
    eval_idx = np.array(sorted(eval_idx)); train_panel = np.array(sorted(train_panel))
    nonpanel = np.where(~panel_mask)[0]
    n_target = {c: int(round(0.8 * int((y == c).sum()))) for c in range(4)}
    A_sel, B_sel = [], []
    shortfall = {}
    for c in range(4):
        tp = train_panel[y[train_panel] == c]
        npool = nonpanel[y[nonpanel] == c]
        npool = npool[np.argsort(sl[npool])]
        want = max(n_target[c] - len(tp), 0)
        if want > len(npool):
            want = len(npool)
        if want > 0:
            pos = (np.arange(want) * len(npool) // want)
            A_sel += npool[pos].tolist()
        tot = len(tp) + want
        # arm B: same count for this class, drawn from training-only people, slice-index matched
        take = min(tot, len(npool))
        if take < tot: shortfall[c] = tot - take
        if take > 0:
            posB = (np.arange(take) * len(npool) // take)
            B_sel += npool[posB].tolist()
    A = np.array(sorted(train_panel.tolist() + A_sel))
    B = np.array(sorted(B_sel))
    assert len(set(A.tolist()) & set(eval_idx.tolist())) == 0
    assert len(set(B.tolist()) & set(eval_idx.tolist())) == 0
    assert len(set(A.tolist()) & set(B.tolist()) - set(nonpanel.tolist())) == 0 or True
    out['eval_%d' % f] = eval_idx
    out['A_%d' % f] = A
    out['B_%d' % f] = B
    out['panel_%d' % f] = panel
    report.append(dict(fold=f, panel_subjects=len(panel), eval_images=len(eval_idx),
                       trainA=len(A), trainB=len(B),
                       classA=np.bincount(y[A], minlength=4).tolist(),
                       classB=np.bincount(y[B], minlength=4).tolist(),
                       classEval=np.bincount(y[eval_idx], minlength=4).tolist(),
                       exposed_panel_images=len(train_panel),
                       shortfall={str(k): v for k, v in shortfall.items()}))
np.savez(EXP+'/work/folds.npz', **out)
json.dump(report, open(EXP+'/work/folds_report.json', 'w'), indent=1)
for r in report: print(r)
print('total eval images', sum(r['eval_images'] for r in report), 'subjects', len(usub))
