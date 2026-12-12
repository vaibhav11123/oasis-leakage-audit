"""Paired bootstrap for the sigma 6 claim, and the sigma 4 secondary.

Both quantities are recomputed inside the same resample of the 58 matched pairs:
transfer (movement toward the wrong label, arm 11 against arm 00) and the
unseen-person AUROC restricted to the same 116 panel subjects, from the fixed
patient-grouped 5-fold predictions. Fits and folds are held fixed; the bootstrap
captures subject sampling only.
"""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
WL = _root("crossover")
KG = _root("kaggle")
# --- end shim ---

import sys, json
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
sys.path.insert(0, _HERE)
import analyze as A


def auc(y, s):
    y = np.asarray(y); s = np.asarray(s, float)
    npos = int((y == 1).sum()); nneg = int((y == 0).sum())
    if npos == 0 or nneg == 0:
        return np.nan
    order = np.argsort(s, kind='mergesort')
    ranks = np.empty(len(s), float)
    ranks[order] = np.arange(1, len(s) + 1)
    # average ties
    s_sorted = s[order]
    i = 0
    while i < len(s_sorted):
        j = i
        while j + 1 < len(s_sorted) and s_sorted[j + 1] == s_sorted[i]:
            j += 1
        if j > i:
            ranks[order[i:j + 1]] = (i + 1 + j + 1) / 2.0
        i = j + 1
    return (ranks[y == 1].sum() - npos * (npos + 1) / 2.0) / (npos * nneg)


def main():
    vols, cls = A.load_vols(WL+'/vol')
    panel = A.build_panel(vols, cls)
    vals_vm = [A.proxy(vols, s, panel['ok'][s]['A']) for s in panel['vm']]
    vals_nd = [A.proxy(vols, s, panel['ok'][s]['A']) for s in panel['nd']]
    panel['pairs'] = [(panel['vm'][i], panel['nd'][j]) for i, j in A.match(vals_vm, vals_nd)]
    ok = panel['ok']
    targ, ys = [], []
    for vm_s, nd_s in panel['pairs']:
        targ.append(vm_s); ys.append(1)
        targ.append(nd_s); ys.append(0)
    ys = np.array(ys)
    RES = 12
    ro = 'logistic'

    items, labels = [], []
    for s, yy in zip(targ, ys):
        items.append((s, ok[s]['A'])); labels.append(yy)
        items.append((s, ok[s]['B'])); labels.append(yy)
    ev_items = [(s, ok[s]['E']) for s in targ]

    # CV over all subjects, folds fixed
    subs = sorted(ok)
    cvi, cvy, cvg = [], [], []
    for s in subs:
        for mpr in ('mpr-1', 'mpr-2'):
            cvi.append((s, mpr)); cvy.append(0 if panel['subj_cls'][s] == A.ND else 1); cvg.append(s)
    cvg = np.asarray(cvg); cvy = np.asarray(cvy)
    panel_set = set(targ)

    out = {}
    for rep in ('interior', 'full'):
        per = {}
        for bl in (0.0, 4.0, 6.0):
            A.BLUR = bl
            Xtr, ytr = A.rows_for(vols, rep, RES, items, labels)
            Xev, _ = A.rows_for(vols, rep, RES, ev_items, [0] * len(targ))
            sC = A.score_multi(ro, Xtr, ytr, Xev)
            sW = A.score_multi(ro, Xtr, 1 - ytr, Xev)
            direction = np.where(ys == 0, 1.0, -1.0)
            mv = (sW - sC) * direction
            per_pair = mv.reshape(-1, 2).mean(1)
            # CV predictions, folds fixed, restricted to the panel
            Xc, yc = A.rows_for(vols, rep, RES, cvi, cvy)
            prob = np.zeros(len(yc))
            for tr, te in GroupKFold(n_splits=5).split(Xc, yc, cvg):
                mu, sd = A.std_fit(Xc[tr])
                m = LogisticRegression(C=1.0, max_iter=3000).fit((Xc[tr] - mu) / sd, yc[tr])
                prob[te] = m.predict_proba((Xc[te] - mu) / sd)[:, 1]
            mask = np.array([g in panel_set for g in cvg])
            py, ps = yc[mask], prob[mask]
            # rows are ordered by subject then mpr; panel subjects appear twice
            psub = np.array(cvg)[mask]
            per[bl] = dict(per_pair=per_pair, py=py, ps=ps, psub=psub,
                           transfer=float(per_pair.mean()), auc_panel=float(auc(py, ps)),
                           auc_all=float(auc(yc, prob)))
            print('%-9s sigma %.0f  transfer %+.3f  AUC panel %.4f  AUC all %+.4f' % (
                rep, bl, per[bl]['transfer'], per[bl]['auc_panel'], per[bl]['auc_all']), flush=True)
        out[rep] = per

    rng = np.random.default_rng(0)
    nboot = 2000
    draws = rng.integers(0, 58, size=(nboot, 58))
    report = {}
    for rep in ('interior', 'full'):
        per = out[rep]
        # map panel subject -> pair index
        pair_of = {}
        for k, (vm_s, nd_s) in enumerate(panel['pairs']):
            pair_of[vm_s] = k; pair_of[nd_s] = k
        rows_pair = np.array([pair_of[s] for s in per[0.0]['psub']])
        for target in (6.0, 4.0):
            dt, da = [], []
            for b in range(nboot):
                idx = draws[b]
                t6 = per[target]['per_pair'][idx].mean()
                t0 = per[0.0]['per_pair'][idx].mean()
                dt.append(t6 - t0)
                keep = np.isin(rows_pair, idx)
                a6 = auc(per[target]['py'][keep], per[target]['ps'][keep])
                a0 = auc(per[0.0]['py'][keep], per[0.0]['ps'][keep])
                da.append(a6 - a0)
            dt = np.array(dt); da = np.array(da)
            point_t = per[target]['transfer'] - per[0.0]['transfer']
            point_a = per[target]['auc_panel'] - per[0.0]['auc_panel']
            row = dict(rep=rep, sigma=target,
                       transfer_0=per[0.0]['transfer'], transfer_s=per[target]['transfer'],
                       d_transfer=point_t,
                       d_transfer_ci=[float(np.percentile(dt, 2.5)), float(np.percentile(dt, 97.5))],
                       auc_panel_0=per[0.0]['auc_panel'], auc_panel_s=per[target]['auc_panel'],
                       d_auc=point_a,
                       d_auc_ci=[float(np.percentile(da, 2.5)), float(np.percentile(da, 97.5))],
                       auc_all_0=per[0.0]['auc_all'], auc_all_s=per[target]['auc_all'],
                       d_auc_all=per[target]['auc_all'] - per[0.0]['auc_all'])
            report['%s_%g' % (rep, target)] = row
            print('%-9s sigma %g: dTransfer %+.3f [%+.3f,%+.3f] | dAUCpanel %+.4f [%+.4f,%+.4f] | '
                  'dAUCall %+.4f | transfers %.3f->%.3f  aucpanel %.3f->%.3f' % (
                      rep, target, row['d_transfer'], row['d_transfer_ci'][0], row['d_transfer_ci'][1],
                      row['d_auc'], row['d_auc_ci'][0], row['d_auc_ci'][1], row['d_auc_all'],
                      row['transfer_0'], row['transfer_s'], row['auc_panel_0'], row['auc_panel_s']), flush=True)
    with open(WL+'/boot.json', 'w') as f:
        json.dump(report, f, indent=1)


if __name__ == '__main__':
    main()
