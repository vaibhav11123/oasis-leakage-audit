"""Distributions behind the repeat-acquisition finding.

Produces: the within-subject repeat correlations (mpr-1 vs mpr-2, mpr-1 vs mpr-3),
the between-subject floor, the identical / near-identical counts, and the header
comparison. Reads the per-subject records written by audit1_measure.py.
"""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
REL = _root("oasis_release")
# --- end shim ---

import glob, json, numpy as np

rows = sorted((json.load(open(f)) for f in glob.glob(REL+'/t1/*.json')), key=lambda r: r['k'])

def st(name, x):
    x = np.array(x)
    print(f'{name}: n={len(x)} min={x.min():.4f} p5={np.percentile(x,5):.4f} median={np.median(x):.4f} '
          f'mean={x.mean():.4f} p95={np.percentile(x,95):.4f} max={x.max():.4f} sd={x.std():.4f}')

st('r(mpr-1, mpr-2) within subject', [r['r12'] for r in rows if 'r12' in r])
st('r(mpr-1, mpr-3) within subject', [r['r13'] for r in rows if 'r13' in r])
st('r(mpr-1_i, mpr-1_j) between subjects', [r['r_between'] for r in rows if 'r_between' in r])
st('max |difference| (int16 levels)', [r['maxabsdiff'] for r in rows])
st('fraction of voxels differing', [r['frac_voxels_differ'] for r in rows])
print('bitwise identical repeat pairs:', sum(r['bitwise_identical'] for r in rows), 'of', len(rows))
print('near-identical (r>=0.9999 and max|diff|<=1% of p99.5):', sum(r['near_identical'] for r in rows), 'of', len(rows))
print('repetitions available:', {k: sum(len(r['reps']) == k for r in rows) for k in (1, 2, 3, 4)})
diff = {}
for r in rows:
    for f in r['hdr1']:
        if r['hdr1'][f] != r['hdr2'][f]:
            diff[f] = diff.get(f, 0) + 1
print('header fields differing between mpr-1 and mpr-2 within subject:', diff)
print('volumes with identical mpr-1/mpr-2 headers:',
      sum(r['hdr1']['hdr_md5'] == r['hdr2']['hdr_md5'] for r in rows), 'of', len(rows))
h = rows[0]['hdr1']
print('geometry (all subjects):', rows[0]['shape1'], 'pixdim', h['pixdim'], 'orient', h['orient'],
      'endian', h['endian'], 'glmax', h['glmax'])
