"""Donor arm, leave-one-person-out form.

The evaluated person's own two training acquisitions are removed and nothing is
added, so the person contributes nothing to the fit. Everything else is the same
panel, features and readout. Reports the flip rate away from the recorded label
and the mean confidence |p-0.5| for the 116 targeted subjects, next to the same
two numbers when the person is in training.
"""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
WL = _root("crossover")
KG = _root("kaggle")
# --- end shim ---

import sys, json, numpy as np
sys.path.insert(0, _HERE)
import analyze as A

vols, cls = A.load_vols(WL+'/vol')
panel = A.build_panel(vols, cls)
vals_vm = [A.proxy(vols, s, panel['ok'][s]['A']) for s in panel['vm']]
vals_nd = [A.proxy(vols, s, panel['ok'][s]['A']) for s in panel['nd']]
panel['pairs'] = [(panel['vm'][i], panel['nd'][j]) for i, j in A.match(vals_vm, vals_nd)]

ok = panel['ok']
targ, y = [], []
for vm_s, nd_s in panel['pairs']:
    targ.append(vm_s); y.append(1)
    targ.append(nd_s); y.append(0)
y = np.array(y)

items, labels = [], []
for s, yy in zip(targ, y):
    items.append((s, ok[s]['A'])); labels.append(yy)
    items.append((s, ok[s]['B'])); labels.append(yy)

RES = 12
out = []
for rep in ('full', 'interior'):
    X, yy = A.rows_for(vols, rep, RES, items, labels)
    Xev, _ = A.rows_for(vols, rep, RES, [(s, ok[s]['E']) for s in targ], [0] * len(targ))
    for ro in ('nn1', 'nn5', 'centroid', 'logistic'):
        flip, conf = [], []
        for i in range(len(targ)):
            keep = np.ones(len(yy), bool); keep[2 * i:2 * i + 2] = False
            s = float(A.score_multi(ro, X[keep], yy[keep], Xev[i:i + 1])[0])
            flip.append(int((s >= 0.5) != y[i])); conf.append(abs(s - 0.5))
        row = dict(rep=rep, res=RES, readout=ro, arm='donor_loo',
                   flip=float(np.mean(flip)), conf=float(np.mean(conf)))
        with open(WL+'/donor.jsonl', 'a') as fh:
            fh.write(json.dumps(row) + '\n')
        print('%-9s %-9s donor-LOO flip %.3f conf %.3f' % (rep, ro, row['flip'], row['conf']), flush=True)
