"""Find degenerate (constant) feature rows in either pipeline."""
import os, csv
import numpy as np

VOL = '/downloads/run/volraw'
z = np.load('/downloads/features_12cubed_routeA-ff45bfab.npz')
subj = list(z['subj'])
man = {r['subject']: r for r in csv.DictReader(open('/downloads/routeA/export/manifest_routeA_162.csv'))}
acqs = ('mpr-1', 'mpr-2', None, 'mpr-3')

for rep, key in (('interior', 'X_interior'), ('full', 'X_full')):
    E = np.asarray(z[key], np.float32)
    badE = [(subj[i], k) for i in range(len(subj)) for k in range(4) if E[i, k].std() < 1e-9]
    print(rep, 'export constant rows:', badE[:8], 'count', len(badE))
    badR = []
    for s in subj:
        r = man[s]
        for m in ('mpr-1', 'mpr-2', r['acq_heldout'], 'mpr-3'):
            p = os.path.join(VOL, '%s_%s.npz' % (s, m))
            if not os.path.exists(p):
                continue
            v = np.asarray(np.load(p)['%s|export61' % rep], np.float32)
            if v.std() < 1e-9:
                badR.append((s, m))
    print(rep, 'RAW constant rows:', badR[:8], 'count', len(badR))
