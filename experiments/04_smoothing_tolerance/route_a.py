"""Route A: 81-pair panel, positive class CDR 0.5 or worse.

Same measurement as the 58-pair run (A = mpr-1, B = mpr-2, held-out last repeat,
movement toward the wrong label, arm 11 against arm 00), on a different clinical
contrast. Paired bootstrap over the 81 pairs with transfer and the
panel-restricted AUROC recomputed inside the same resample.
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
from boot import auc

RES = 12
POS = (A.VM, A.MI, A.MO)


def main():
    vols, cls = A.load_vols(WL+'/vol')
    subj_cls = {}
    mprs = {}
    for (rep, key) in vols:
        if rep != 'full':
            continue
        s, sess, mpr = key.split('|')
        subj_cls[s] = cls[key]
        mprs.setdefault(s, {}).setdefault(sess, set()).add(mpr)
    ok = {}
    for s, d in mprs.items():
        m = sorted(d.get('MR1', set()))
        if len(m) >= 3 and 'mpr-1' in m and 'mpr-2' in m:
            ok[s] = dict(A='mpr-1', B='mpr-2', E=m[-1])
    pos = sorted(s for s in ok if subj_cls[s] in POS)
    neg = sorted(s for s in ok if subj_cls[s] == A.ND)
    print('positives %d  negatives %d' % (len(pos), len(neg)), flush=True)

    vals_pos = [A.proxy(vols, s, ok[s]['A']) for s in pos]
    vals_neg = [A.proxy(vols, s, ok[s]['A']) for s in neg]
    pairs = [(pos[i], neg[j]) for i, j in A.match(vals_pos, vals_neg)]
    print('pairs %d' % len(pairs), flush=True)

    targ, ys = [], []
    for p_s, n_s in pairs:
        targ.append(p_s); ys.append(1)
        targ.append(n_s); ys.append(0)
    ys = np.array(ys)
    items, labels = [], []
    for s, yy in zip(targ, ys):
        items.append((s, ok[s]['A'])); labels.append(yy)
        items.append((s, ok[s]['B'])); labels.append(yy)
    ev_items = [(s, ok[s]['E']) for s in targ]

    subs = sorted(ok)
    cvi, cvy, cvg = [], [], []
    for s in subs:
        for mpr in ('mpr-1', 'mpr-2'):
            cvi.append((s, mpr)); cvy.append(1 if subj_cls[s] in POS else 0); cvg.append(s)
    cvg = np.asarray(cvg); cvy = np.asarray(cvy)
    pset = set(targ)

    per = {}
    for rep in ('interior', 'full'):
        for bl in (0.0, 4.0, 6.0):
            A.BLUR = bl
            Xtr, ytr = A.rows_for(vols, rep, RES, items, labels)
            Xev, _ = A.rows_for(vols, rep, RES, ev_items, [0] * len(targ))
            sC = A.score_multi('logistic', Xtr, ytr, Xev)
            sW = A.score_multi('logistic', Xtr, 1 - ytr, Xev)
            direction = np.where(ys == 0, 1.0, -1.0)
            mv = (sW - sC) * direction
            per_pair = mv.reshape(-1, 2).mean(1)
            Xc, yc = A.rows_for(vols, rep, RES, cvi, cvy)
            prob = np.zeros(len(yc))
            for tr, te in GroupKFold(n_splits=5).split(Xc, yc, cvg):
                mu, sd = A.std_fit(Xc[tr])
                m = LogisticRegression(C=1.0, max_iter=3000).fit((Xc[tr] - mu) / sd, yc[tr])
                prob[te] = m.predict_proba((Xc[te] - mu) / sd)[:, 1]
            mask = np.array([g in pset for g in cvg])
            per[(rep, bl)] = dict(per_pair=per_pair, py=yc[mask], ps=prob[mask],
                                  psub=np.array(cvg)[mask],
                                  transfer=float(per_pair.mean()),
                                  auc_panel=float(auc(yc[mask], prob[mask])),
                                  auc_all=float(auc(yc, prob)))
            print('%-9s sigma %.0f  transfer %+.3f  AUC panel %.4f  AUC cohort %.4f' % (
                rep, bl, per[(rep, bl)]['transfer'], per[(rep, bl)]['auc_panel'],
                per[(rep, bl)]['auc_all']), flush=True)

    npair = len(pairs)
    rng = np.random.default_rng(1)
    draws = rng.integers(0, npair, size=(2000, npair))
    pair_of = {}
    for k, (p_s, n_s) in enumerate(pairs):
        pair_of[p_s] = k; pair_of[n_s] = k
    out = {}
    for rep in ('interior', 'full'):
        rows_pair = np.array([pair_of[s] for s in per[(rep, 0.0)]['psub']])
        for target in (6.0, 4.0):
            dt, da = [], []
            for b in range(2000):
                idx = draws[b]
                dt.append(per[(rep, target)]['per_pair'][idx].mean() -
                          per[(rep, 0.0)]['per_pair'][idx].mean())
                keep = np.isin(rows_pair, idx)
                da.append(auc(per[(rep, target)]['py'][keep], per[(rep, target)]['ps'][keep]) -
                          auc(per[(rep, 0.0)]['py'][keep], per[(rep, 0.0)]['ps'][keep]))
            dt = np.array(dt); da = np.array(da)
            row = dict(n_pairs=npair, rep=rep, sigma=target,
                       transfer_0=per[(rep, 0.0)]['transfer'],
                       transfer_s=per[(rep, target)]['transfer'],
                       d_transfer=per[(rep, target)]['transfer'] - per[(rep, 0.0)]['transfer'],
                       d_transfer_ci=[float(np.percentile(dt, 2.5)), float(np.percentile(dt, 97.5))],
                       auc_panel_0=per[(rep, 0.0)]['auc_panel'],
                       auc_panel_s=per[(rep, target)]['auc_panel'],
                       d_auc=per[(rep, target)]['auc_panel'] - per[(rep, 0.0)]['auc_panel'],
                       d_auc_ci=[float(np.percentile(da, 2.5)), float(np.percentile(da, 97.5))],
                       auc_cohort_0=per[(rep, 0.0)]['auc_all'],
                       auc_cohort_s=per[(rep, target)]['auc_all'])
            out['%s_%g' % (rep, target)] = row
            print('%-9s sigma %g: dT %+.3f [%+.3f,%+.3f] | dAUCpanel %+.4f [%+.4f,%+.4f] | '
                  'T %.3f->%.3f  AUCpanel %.3f->%.3f  AUCcohort %.3f->%.3f' % (
                      rep, target, row['d_transfer'], row['d_transfer_ci'][0], row['d_transfer_ci'][1],
                      row['d_auc'], row['d_auc_ci'][0], row['d_auc_ci'][1],
                      row['transfer_0'], row['transfer_s'], row['auc_panel_0'], row['auc_panel_s'],
                      row['auc_cohort_0'], row['auc_cohort_s']), flush=True)
    with open(WL+'/route_a.json', 'w') as f:
        json.dump(out, f, indent=1)


if __name__ == '__main__':
    main()
