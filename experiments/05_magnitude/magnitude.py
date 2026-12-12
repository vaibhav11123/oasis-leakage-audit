"""Magnitude probe: does a person's predicted flip magnitude track how much more
similar the wrong-labelled acquisition was to the held-out scan?

Per person: s_i = d(E,A) - d(E,B) in standardised feature space (positive means A
is the farther, so B is the more similar training acquisition), and m_i = movement
toward the wrong label when only acquisition A carries the wrong label (arm 10
against arm 00). If the model weights evidence by similarity, flipping the more
similar acquisition should move the score more, so m_i should fall as s_i rises.

Unit is the person, so this needs no cross-class partner. Bootstrap over people.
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
sys.path.insert(0, _HERE)
import analyze as A

RES = 12
POS = (A.VM, A.MI, A.MO)


def main():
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
            ok[s] = dict(A='mpr-1', B='mpr-2', E=m[-1])
    pos = sorted(s for s in ok if subj_cls[s] in POS)
    neg = sorted(s for s in ok if subj_cls[s] == A.ND)
    vp = [A.proxy(vols, s, ok[s]['A']) for s in pos]
    vn = [A.proxy(vols, s, ok[s]['A']) for s in neg]
    pairs = [(pos[i], neg[j]) for i, j in A.match(vp, vn)]
    targ, ys = [], []
    for p_s, n_s in pairs:
        targ.append(p_s); ys.append(1); targ.append(n_s); ys.append(0)
    ys = np.array(ys)
    print('people %d' % len(targ), flush=True)

    out = {}
    for rep in ('interior', 'full'):
        A.BLUR = 0.0
        items, labels = [], []
        for s, yy in zip(targ, ys):
            items.append((s, ok[s]['A'])); labels.append(yy)
            items.append((s, ok[s]['B'])); labels.append(yy)
        Xtr, ytr = A.rows_for(vols, rep, RES, items, labels)
        XA, _ = A.rows_for(vols, rep, RES, [(s, ok[s]['A']) for s in targ], [0] * len(targ))
        XB, _ = A.rows_for(vols, rep, RES, [(s, ok[s]['B']) for s in targ], [0] * len(targ))
        XE, _ = A.rows_for(vols, rep, RES, [(s, ok[s]['E']) for s in targ], [0] * len(targ))
        mu, sd = A.std_fit(Xtr)
        ZA, ZB, ZE = (XA - mu) / sd, (XB - mu) / sd, (XE - mu) / sd
        dA = np.sqrt(((ZE - ZA) ** 2).sum(1))
        dB = np.sqrt(((ZE - ZB) ** 2).sum(1))
        s_i = dA - dB                       # positive: A farther, B more similar
        s00 = A.score_multi('logistic', Xtr, ytr, XE)
        s10 = A.score_multi('logistic', Xtr, np.where(np.tile([True, False], len(targ)), 1 - ytr, ytr), XE)
        direction = np.where(ys == 0, 1.0, -1.0)
        m_i = (s10 - s00) * direction       # movement toward the wrong label, A flipped
        r = float(np.corrcoef(m_i, s_i)[0, 1])
        slope = float(np.polyfit(s_i, m_i, 1)[0])
        # bootstrap over people
        rng = np.random.default_rng(0)
        rs, sl = [], []
        for b in range(2000):
            idx = rng.integers(0, len(m_i), len(m_i))
            if np.std(s_i[idx]) < 1e-12:
                continue
            rs.append(np.corrcoef(m_i[idx], s_i[idx])[0, 1])
            sl.append(np.polyfit(s_i[idx], m_i[idx], 1)[0])
        rs = np.array(rs); sl = np.array(sl)
        out[rep] = dict(n=len(m_i), r=r, r_ci=[float(np.percentile(rs, 2.5)), float(np.percentile(rs, 97.5))],
                        slope=slope, slope_ci=[float(np.percentile(sl, 2.5)), float(np.percentile(sl, 97.5))],
                        frac_A_nearer=float(np.mean(s_i > 0)),
                        mean_m=float(m_i.mean()), mean_s=float(s_i.mean()))
        print('%-9s n=%d  r %+.3f [%+.3f,%+.3f]  slope %+.4f [%+.4f,%+.4f]  frac B-more-similar %.3f  mean m %+.3f' % (
            rep, len(m_i), r, out[rep]['r_ci'][0], out[rep]['r_ci'][1], slope,
            out[rep]['slope_ci'][0], out[rep]['slope_ci'][1], out[rep]['frac_A_nearer'], m_i.mean()), flush=True)
    with open(WL+'/magnitude.json', 'w') as f:
        json.dump(out, f, indent=1)


if __name__ == '__main__':
    main()
