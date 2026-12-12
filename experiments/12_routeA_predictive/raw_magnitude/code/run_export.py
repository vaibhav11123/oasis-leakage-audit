import os
"""Test 1 on the export's own features: reproduce the published r, then ask whether
the association survives constructions that do not reuse the held-out scan."""
import json
import numpy as np
import probe_core as P

NPZ = os.environ.get('EXPORT_NPZ', '/downloads/features_12cubed_routeA-ff45bfab.npz')
z = np.load(NPZ)
y = z['label'].astype(int)
spare = z['spare_ok'].astype(bool)
print('n %d, spare_ok %d' % (len(y), int(spare.sum())), flush=True)
out = {}
for rep, key in (('interior', 'X_interior'), ('full', 'X_full')):
    X = np.asarray(z[key], np.float32)
    rec, per = P.probe(X[:, 0], X[:, 1], X[:, 2], y, XC=X[:, 3], spare=spare)
    rec['input'] = 'kaggle jpeg export, 12^3 features supplied by the producer'
    out[rep] = rec
    print(json.dumps(rec, indent=1), flush=True)
json.dump(out, open(os.environ.get('EXPORT_PROBE', '/downloads/run/export_probe.json'), 'w'), indent=1, sort_keys=True)
