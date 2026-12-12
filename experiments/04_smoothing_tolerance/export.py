"""Build the export another agent needs to reproduce the Route A panel and the
magnitude probe: the id manifest and the per-subject scores."""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
WL = _root("crossover")
KG = _root("kaggle")
# --- end shim ---

import sys, json, os
import numpy as np
sys.path.insert(0, _HERE)
import analyze as A

RES = 12
POS = (A.VM, A.MI, A.MO)
OUT = WL+'/export'


def main():
    os.makedirs(OUT, exist_ok=True)
    vols, cls = A.load_vols(WL+'/vol')
    subj_cls, mprs = {}, {}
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
            ok[s] = dict(A='mpr-1', B='mpr-2', E=m[-1], n=len(m), nsess=len(d))
    pos = sorted(s for s in ok if subj_cls[s] in POS)
    neg = sorted(s for s in ok if subj_cls[s] == A.ND)
    vp = [A.proxy(vols, s, ok[s]['A']) for s in pos]
    vn = [A.proxy(vols, s, ok[s]['A']) for s in neg]
    pairs = [(pos[i], neg[j]) for i, j in A.match(vp, vn)]
    vmap = {s: v for s, v in zip(pos, vp)}
    vmap.update({s: v for s, v in zip(neg, vn)})

    targ, ys, pairid = [], [], []
    for k, (p_s, n_s) in enumerate(pairs):
        targ.append(p_s); ys.append(1); pairid.append(k)
        targ.append(n_s); ys.append(0); pairid.append(k)
    ys = np.array(ys)

    items, labels = [], []
    for s, yy in zip(targ, ys):
        items.append((s, ok[s]['A'])); labels.append(yy)
        items.append((s, ok[s]['B'])); labels.append(yy)
    Xtr, ytr = A.rows_for(vols, 'interior', RES, items, labels)
    XA, _ = A.rows_for(vols, 'interior', RES, [(s, ok[s]['A']) for s in targ], [0] * len(targ))
    XB, _ = A.rows_for(vols, 'interior', RES, [(s, ok[s]['B']) for s in targ], [0] * len(targ))
    XE, _ = A.rows_for(vols, 'interior', RES, [(s, ok[s]['E']) for s in targ], [0] * len(targ))
    mu, sd = A.std_fit(Xtr)
    ZA, ZB, ZE = (XA - mu) / sd, (XB - mu) / sd, (XE - mu) / sd
    dA = np.sqrt(((ZE - ZA) ** 2).sum(1)); dB = np.sqrt(((ZE - ZB) ** 2).sum(1))
    s_i = dA - dB

    flipA = np.tile([True, False], len(targ)); flipB = ~flipA
    S = {}
    S['00'] = A.score_multi('logistic', Xtr, ytr, XE)
    S['10'] = A.score_multi('logistic', Xtr, np.where(flipA, 1 - ytr, ytr), XE)
    S['01'] = A.score_multi('logistic', Xtr, np.where(flipB, 1 - ytr, ytr), XE)
    S['11'] = A.score_multi('logistic', Xtr, 1 - ytr, XE)
    direction = np.where(ys == 0, 1.0, -1.0)

    with open(os.path.join(OUT, 'manifest_routeA_162.csv'), 'w') as f:
        f.write('subject,class,label,y,pair_id,role,acq_A,acq_B,acq_heldout,n_mpr_MR1,n_sessions,interior_volume_proxy\n')
        for s, y, k in zip(targ, ys, pairid):
            f.write('%s,%s,%d,%d,%d,%s,%s,%s,%s,%d,%d,%.1f\n' % (
                s, subj_cls[s], y, y, k, 'pos' if y else 'neg',
                ok[s]['A'], ok[s]['B'], ok[s]['E'], ok[s]['n'], ok[s]['nsess'], vmap[s]))
    with open(os.path.join(OUT, 'per_subject_routeA.csv'), 'w') as f:
        f.write('subject,label,pair_id,d_A,d_B,s_i,s00,s10,s01,s11,move10,move01,move11,'
                'flip00,flip10,flip01,flip11,pred00,pred10,pred01,pred11\n')
        for i, (s, y, k) in enumerate(zip(targ, ys, pairid)):
            p = {a: (1 if S[a][i] >= 0.5 else 0) for a in S}
            f.write('%s,%d,%d,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%+.6f,%+.6f,%+.6f,%d,%d,%d,%d,%d,%d,%d,%d\n' % (
                s, y, k, dA[i], dB[i], s_i[i], S['00'][i], S['10'][i], S['01'][i], S['11'][i],
                (S['10'][i] - S['00'][i]) * direction[i], (S['01'][i] - S['00'][i]) * direction[i],
                (S['11'][i] - S['00'][i]) * direction[i],
                int(p['00'] != y), int(p['10'] != y), int(p['01'] != y), int(p['11'] != y),
                p['00'], p['10'], p['01'], p['11']))
    print('wrote', OUT, 'people', len(targ), 'pairs', len(pairs))
    print('mean movement 10/01/11: %.4f %.4f %.4f' % (
        np.mean((S['10'] - S['00']) * direction), np.mean((S['01'] - S['00']) * direction),
        np.mean((S['11'] - S['00']) * direction)))
    print('r(m_i arm10, s_i) = %.4f' % np.corrcoef((S['10'] - S['00']) * direction, s_i)[0, 1])


if __name__ == '__main__':
    main()
