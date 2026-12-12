"""Two-by-two label crossover on the repeat-acquisition panel.

Cells (A label, B label): 00 both correct, 10 A wrong, 01 B wrong, 11 both wrong,
plus an unrelated-swap conflict control at equal count. Training images and the
untouched evaluation acquisition are identical in every cell.

Reported per readout: realised flip rate away from the recorded label in each
cell, the excess over the 00 baseline, the interaction
S11 - S10 - S01 + S00 with a paired bootstrap over matched pairs, and the A/B
asymmetry S10 - S01 with the same interval.
"""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
WL = _root("crossover")
KG = _root("kaggle")
# --- end shim ---

import os, sys, json, time, argparse
import numpy as np
sys.path.insert(0, _HERE)
import analyze as A


def cells(vols, rep, res, panel, readout):
    ok, subj_cls = panel['ok'], panel['subj_cls']
    pairs = panel['pairs']
    targ, y = [], []
    for vm_s, nd_s in pairs:
        targ.append((vm_s, 1)); targ.append((nd_s, 0))
    ys = np.array([t[1] for t in targ])

    items, labels = [], []
    for s, yy in targ:
        items.append((s, ok[s]['A'])); labels.append(yy)
        items.append((s, ok[s]['B'])); labels.append(yy)
    Xtr, ytr = A.rows_for(vols, rep, res, items, labels)
    Xev, _ = A.rows_for(vols, rep, res, [(s, ok[s]['E']) for s, _ in targ], [0] * len(targ))

    # unrelated-swap control: same rows plus 46 unrelated subjects, swapped
    un_items, un_lab = [], []
    for u_s, uy in panel['unrelated']:
        un_items.append((u_s, ok[u_s]['A'])); un_lab.append(uy)
        un_items.append((u_s, ok[u_s]['B'])); un_lab.append(uy)
    Xtr2 = np.vstack([Xtr, A.rows_for(vols, rep, res, un_items, un_lab)[0]])
    ytr2_c = np.concatenate([ytr, np.asarray(un_lab)])
    ytr2_u = np.concatenate([ytr, 1 - np.asarray(un_lab)])

    flipA = np.tile([True, False], len(targ))     # even rows are acquisition A
    flipB = ~flipA

    arms = {
        '00': (Xtr, ytr, Xev),
        '10': (Xtr, np.where(flipA, 1 - ytr, ytr), Xev),
        '01': (Xtr, np.where(flipB, 1 - ytr, ytr), Xev),
        '11': (Xtr, 1 - ytr, Xev),
        'ctrl': (Xtr2, ytr2_u, Xev),
    }
    ref = {'00': (Xtr, ytr, Xev), 'ctrl': (Xtr2, ytr2_c, Xev)}
    S = {}
    for k, (Xt, yt, Xe) in arms.items():
        S[k] = A.score_multi(readout, Xt, yt, Xe)
    S['ctrl_ref'] = A.score_multi(readout, *ref['ctrl'])

    wrong = 1 - ys
    direction = np.where(ys == 0, 1.0, -1.0)
    out = {}
    for k in ('00', '10', '01', '11'):
        f = ((S[k] >= 0.5).astype(int) != ys).astype(float)
        out[k] = dict(flip=float(f.mean()),
                      move=float(((S[k] - S['00']) * direction).mean()))
        out[k + '_f'] = f
        out[k + '_s'] = S[k]
    # control: flip away from recorded label, movement between ctrl and its own reference
    f_ctrl = ((S['ctrl'] >= 0.5).astype(int) != ys).astype(float)
    out['ctrl'] = dict(flip=float(f_ctrl.mean()),
                       move=float(((S['ctrl'] - S['ctrl_ref']) * direction).mean()))
    out['ctrl_f'] = f_ctrl
    return out, ys, targ


def pair_stats(v):
    return v.reshape(-1, 2).mean(1)


def boot(per_pair, n=2000, seed=0):
    return A.boot_ci(per_pair, n, seed)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--res', type=int, default=12)
    ap.add_argument('--reps', default='full,interior,aligned')
    ap.add_argument('--readouts', default='nn1,nn5,centroid,logistic,mlp')
    ap.add_argument('--out', default=WL+'/crossover.jsonl')
    a = ap.parse_args()

    vols, cls = A.load_vols(WL+'/vol')
    panel = A.build_panel(vols, cls)
    vals_vm = [A.proxy(vols, s, panel['ok'][s]['A']) for s in panel['vm']]
    vals_nd = [A.proxy(vols, s, panel['ok'][s]['A']) for s in panel['nd']]
    panel['pairs'] = [(panel['vm'][i], panel['nd'][j]) for i, j in A.match(vals_vm, vals_nd)]
    used = {nd_s for _, nd_s in panel['pairs']}
    panel['unrelated'] = ([(s, 1) for s in panel['dem'][:23]] +
                          [(s, 0) for s in panel['nd'] if s not in used][:23])

    for rep in a.reps.split(','):
        for ro in a.readouts.split(','):
            t0 = time.time()
            o, ys, targ = cells(vols, rep, a.res, panel, ro)
            f00 = o['00_f']
            ex = {k: o[k]['flip'] - o['00']['flip'] for k in ('10', '01', '11')}
            inter = o['11_f'] - o['10_f'] - o['01_f'] + o['00_f']
            asym = o['10_f'] - o['01_f']
            row = dict(rep=rep, res=a.res, readout=ro,
                       S00=o['00']['flip'], S10=o['10']['flip'], S01=o['01']['flip'],
                       S11=o['11']['flip'], Sctrl=o['ctrl']['flip'],
                       ex10=ex['10'], ex01=ex['01'], ex11=ex['11'],
                       interaction=float(inter.mean()),
                       interaction_ci=boot(pair_stats(inter)),
                       asymmetry=float(asym.mean()),
                       asymmetry_ci=boot(pair_stats(asym)),
                       ctrl_excess=o['ctrl']['flip'] - o['00']['flip'],
                       move00=o['00']['move'], move10=o['10']['move'],
                       move01=o['01']['move'], move11=o['11']['move'],
                       move_ctrl=o['ctrl']['move'], secs=round(time.time() - t0, 1))
            with open(a.out, 'a') as fh:
                fh.write(json.dumps(row) + '\n')
            print('%-9s %-9s S00 %.3f | ex10 %+.3f ex01 %+.3f ex11 %+.3f | '
                  'inter %+.3f [%+.3f,%+.3f] | asym %+.3f [%+.3f,%+.3f] | ctrl %+.3f (%.1fs)' % (
                      rep, ro, row['S00'], row['ex10'], row['ex01'], row['ex11'],
                      row['interaction'], row['interaction_ci'][0], row['interaction_ci'][1],
                      row['asymmetry'], row['asymmetry_ci'][0], row['asymmetry_ci'][1],
                      row['ctrl_excess'], row['secs']), flush=True)


if __name__ == '__main__':
    main()
