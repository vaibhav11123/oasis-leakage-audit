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
import numpy as np, json, os, sys
ROOT = os.environ.get('OASIS_AUDIT_DATA_ROOT') or os.path.expanduser('~/oasis-audit-data')
os.environ['OASIS_AUDIT_DATA_ROOT'] = ROOT   # exp2.py reads its own inputs through this
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'exp2.py')
OUT_PATH = os.path.join(ROOT, 'wrong_label', 'out', 'n32_two_runs.json')
if '--print-paths' in sys.argv:
    for _l, _p in (('root', ROOT), ('exp2.py', SRC), ('output', OUT_PATH)):
        print('%-10s %s' % (_l, _p))
    raise SystemExit(0)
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
os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
json.dump(out, open(OUT_PATH, 'w'), indent=1)
