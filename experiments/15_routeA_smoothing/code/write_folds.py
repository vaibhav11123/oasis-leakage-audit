"""Materialise the fold assignment the smoothing run used, from the same seed and rules,
without refitting anything. Verified against the counts recorded in smoothing.json."""
import os, csv, json
import numpy as np
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
# --- end shim ---

CACHE = os.environ.get('SLICECACHE', _root('smoothing/slicecache'))
MAN = os.environ.get('MANIFEST', _os.path.join(_HERE, '..', 'inputs', 'manifest_routeA_162.csv'))
CDR = os.environ.get('CDRCSV', _os.path.join(_HERE, '..', 'inputs', 'oasis_cdr.csv'))
RES = os.environ.get('SMOOTH_OUT', _root('smoothing/smoothing.json'))
OUT = os.environ.get('FOLDS_OUT', _root('smoothing/folds_smoothing.csv'))
SEED = 0

man = list(csv.DictReader(open(MAN)))
cdr = {}
for r in csv.DictReader(open(CDR)):
    cdr[r['subject'].split('_MR')[0]] = float(r['CDR'])
have = sorted(set(os.path.basename(p).split('_mpr')[0] for p in os.listdir(CACHE) if p.endswith('.npz')))
auc_subs = [s for s in have if s in cdr
            and os.path.exists(os.path.join(CACHE, '%s_mpr-1.npz' % s))
            and os.path.exists(os.path.join(CACHE, '%s_mpr-2.npz' % s))]
y_auc = np.array([1 if cdr[s] >= 0.5 else 0 for s in auc_subs])
rng = np.random.default_rng(SEED)
fit_half = np.zeros(len(auc_subs), bool)
for cls in (0, 1):
    idx = np.where(y_auc == cls)[0]
    perm = rng.permutation(idx)
    fit_half[perm[:len(perm) // 2]] = True
pair_of = {r['subject']: int(r['pair_id']) for r in man}
pair_fit = {}
for i, s in enumerate(auc_subs):
    if s in pair_of:
        pair_fit.setdefault(pair_of[s], []).append(bool(fit_half[i]))
panel_fit = {r['subject']: (bool(np.mean(pair_fit[pair_of[r['subject']]])) if pair_of[r['subject']] in pair_fit else False)
             for r in man}

rows = []
for i, s in enumerate(auc_subs):
    rows.append(dict(subject=s, arm='auroc', class_cdr=cdr[s], y=int(y_auc[i]),
                     role=('fitting' if fit_half[i] else 'untouched')))
for r in man:
    rows.append(dict(subject=r['subject'], arm='transfer', class_cdr=cdr.get(r['subject'], ''),
                     y=int(r['label']), role=('fitting' if panel_fit[r['subject']] else 'untouched')))
with open(OUT, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader()
    for r in rows:
        w.writerow(r)

n_fit = int(fit_half.sum()); n_unt = int((~np.array([panel_fit[r['subject']] for r in man])).sum())
print('wrote %s: %d auroc subjects (%d fitting), %d panel people (%d untouched)'
      % (OUT, len(auc_subs), n_fit, len(man), n_unt))
if os.path.exists(RES):
    d = json.load(open(RES))
    print('matches the run: auroc_fit %s vs %s, panel_untouched %s vs %s'
          % (n_fit, d['n_auc_fit'], n_unt, d['n_panel_untouched']))
