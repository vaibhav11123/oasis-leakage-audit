"""Early check: how close are the RAW-rebuilt 12^3 features to the export's, per person?"""
import os, csv
import numpy as np

VOL = '/downloads/run/volraw'
NPZ = '/downloads/features_12cubed_routeA-ff45bfab.npz'
man = list(csv.DictReader(open('/downloads/routeA/export/manifest_routeA_162.csv')))
z = np.load(NPZ)
subj = list(z['subj'])
pos = {s: i for i, s in enumerate(subj)}


def load(sub, mpr, rep):
    p = os.path.join(VOL, '%s_%s.npz' % (sub, mpr))
    if not os.path.exists(p):
        return None
    v = np.asarray(np.load(p)['%s|export61' % rep], np.float32)
    return v.reshape(12, 2, 12, 2, 12, 2).mean(axis=(1, 3, 5)).ravel()


for rep, key in (('interior', 'X_interior'), ('full', 'X_full')):
    E = np.asarray(z[key], np.float32)
    cs = {'A': [], 'B': [], 'E': []}
    n = 0
    for r in man:
        X = [load(r['subject'], m, rep) for m in ('mpr-1', 'mpr-2', r['acq_heldout'])]
        if any(x is None for x in X):
            continue
        n += 1
        i = pos[r['subject']]
        for k, acq in enumerate(('A', 'B', 'E')):
            cs[acq].append(float(np.corrcoef(X[k], E[i, k])[0, 1]))
    print('%-9s n=%d  corr(RAW, export) per person: A %.4f (min %.3f)  B %.4f  E %.4f'
          % (rep, n, np.mean(cs['A']), np.min(cs['A']), np.mean(cs['B']), np.mean(cs['E'])))
