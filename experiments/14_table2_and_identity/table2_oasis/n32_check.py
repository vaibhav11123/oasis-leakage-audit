"""N32: the untouched movement under the two runs exp2.py itself defines.

Runs exp2.py unmodified (exec of its source) and reports, for both the main run
(train mpr-1 and mpr-2, evaluate the last repeat) and its positive control
(train mpr-1, evaluate mpr-2), the quantity this repository's definitions.md names
for the untouched subjects:

    mean over the 75 untouched evaluation subjects of  sign_i * ( p_i(unrelated-swap) - p_i(correct) )

with sign_i = +1 for a recorded CDR 0 and -1 for CDR 0.5, and p_i = P(impaired) for the
subject's held-out evaluation scan. The 65-swap arm leaves an untouched subject's own
labels unchanged, so it cannot produce movement in them; the unrelated-swap arm flips
65 controls outside the evaluation set, so it can, through the fitted model only.
"""
import numpy as np, json, os
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
# --- end shim ---
TABLE2 = _root('table2')
os.environ.setdefault('OASIS_AUDIT_DATA_ROOT', TABLE2)
SRC = _os.path.join(_HERE, '../../03_wrong_label_adoption/exp2.py')
g = {'__name__': '__main__', '__file__': SRC}
exec(compile(open(SRC).read(), SRC, 'exec'), g)
idx, pset, SET3M = g['idx'], g['pset'], g['SET3M']
ys = np.array([idx.loc[s].y for s in pset], float)
sign = np.where(ys == 0, 1.0, -1.0)
sub3 = np.array([s in SET3M for s in pset])
out = {}
for label, A in (('main_train_mpr1_mpr2_eval_last', g['A1']),
                 ('positive_control_train_mpr1_eval_mpr2', g['A0'])):
    out[label] = {}
    for k in A['correct']:
        m = sign * (A['unrelated'][k] - A['correct'][k])
        out[label][k] = dict(untouched_movement=float(m[~sub3].mean()),
                             targeted_movement=float(m[sub3].mean()))
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(TABLE2, 'wrong_label/out/n32_two_runs.json'), 'w'), indent=1)
