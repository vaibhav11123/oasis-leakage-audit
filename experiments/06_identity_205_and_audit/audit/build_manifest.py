"""Writes manifest.json: release inputs with hashes, hyperparameters, seeds, and
the per-subject RAW files the measurements read."""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
REL = _root("oasis_release")
# --- end shim ---

import hashlib, json, glob, os

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

m = {
  'release': 'OASIS-1 cross-sectional (Marcus et al. 2007), download.nrg.wustl.edu',
  'inputs': {
    'volumes': ['https://download.nrg.wustl.edu/data/oasis_cross-sectional_disc%d.tar.gz' % i for i in range(1, 13)],
    'demographics': 'https://sites.wustl.edu/oasisbrains/files/2024/04/oasis_cross-sectional-5708aa0a98d82080.xlsx',
    'reliability': 'https://sites.wustl.edu/oasisbrains/files/2024/04/oasis_cross-sectional-reliability-063c8642b909ee76.xlsx',
    'facts_pdf': 'https://sites.wustl.edu/oasisbrains/files/2024/03/oasis_cross-sectional_facts-bcc7a002dfb104f4.pdf',
  },
  'sha256': {p: sha256(p) for p in (REL+'/oasis_cs.xlsx', REL+'/oasis_cs_reliability.xlsx', REL+'/oasis_facts.pdf')},
  'seeds': 'none used: SVD, percentiles, block means and 1-NN are deterministic',
  'folds': 'none: single fixed gallery (mpr-1) / probe (mpr-2) split',
  'hyperparameters': {
    'normalisation_percentile': 99.5,
    'block_mean': [8, 8, 8],
    'downsampled_shape': [32, 32, 16],
    'log1p': True,
    'pca_components': 120,
    'nearest_neighbours': 1,
    'distance': 'euclidean',
  },
}
subs = {}
for f in sorted(glob.glob(REL+'/t1/*.json')):
    r = json.load(open(f))
    subs[r['id']] = {'cdr': r['cdr'], 'reps': r['reps'], 'mpr1_hdr_md5': r['hdr1']['hdr_md5'],
                     'mpr2_hdr_md5': r['hdr2']['hdr_md5']}
m['subjects'] = subs
json.dump(m, open(REL+'/code/manifest.json', 'w'), indent=1)
print('subjects in manifest', len(subs))
