"""1-NN identity retrieval from the per-subject 8x8x8 block-mean features.

Produces: the sentence's quantity (204 of 205 correct), the single error, the
component-count sweep, and the alternative-reading variants.

Input: a directory of per-subject .npz files written by audit1_measure.py
(keys g = mpr-1 features, p = mpr-2 features) or audit1_features_nz.py.
No randomness: SVD and argmin are deterministic, so there is no seed.
"""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
REL = _root("oasis_release")
# --- end shim ---

import numpy as np, glob, os, sys

def load(dirpath):
    files = sorted(glob.glob(os.path.join(dirpath, '*.npz')))
    ids = [os.path.basename(f)[:-4] for f in files]
    G = np.array([np.load(f)['g'] for f in files], dtype=np.float64)
    P = np.array([np.load(f)['p'] for f in files], dtype=np.float64)
    return ids, G, P

def prep(X, mode='divide', log=True):
    X = X.copy()
    X = X / X.mean(axis=1, keepdims=True) if mode == 'divide' else X - X.mean(axis=1, keepdims=True)
    if log:
        X = np.log1p(X) if X.min() >= 0 else np.log1p(X - X.min())
    return X

def run(G, P, mode='divide', log=True, std=True, npc=120, metric='euclid'):
    """Per-voxel standardisation fitted on gallery rows only, PCA(120) on gallery
    rows only, 1-NN from probe to gallery. Returns (n_correct, nn_index, var_explained)."""
    n = len(G)
    Gp = prep(G, mode, log); Pp = prep(P, mode, log)
    if std:
        mu = Gp.mean(axis=0); sd = Gp.std(axis=0); sd[sd == 0] = 1.0
        Gs = (Gp - mu) / sd; Ps = (Pp - mu) / sd
    else:
        Gs, Ps = Gp, Pp
    U, S, Vt = np.linalg.svd(Gs, full_matrices=False)
    V = Vt[:npc].T
    A = Gs @ V; B = Ps @ V
    if metric == 'euclid':
        d = ((B[:, None, :] - A[None, :, :]) ** 2).sum(-1)
    else:
        a = B / np.linalg.norm(B, axis=1, keepdims=True)
        b = A / np.linalg.norm(A, axis=1, keepdims=True)
        d = -(a @ b.T)
    nn = d.argmin(1)
    return int((nn == np.arange(n)).sum()), nn, (S[:npc] ** 2).sum() / (S ** 2).sum()

if __name__ == '__main__':
    for dirpath, label in ((REL+'/t1', 'PRIMARY reading: 99.5 pct over all voxels'),
                           (REL+'/t1nz', 'ALTERNATIVE reading: 99.5 pct over nonzero voxels')):
        if not os.path.isdir(dirpath):
            continue
        ids, G, P = load(dirpath)
        n = len(ids)
        ok, nn, evr = run(G, P)
        print(f'{label}  ({dirpath})')
        print(f'  correct {ok}/{n}  accuracy {ok/n:.4f}  variance in 120 PCs {evr:.3f}')
        for i in range(n):
            if nn[i] != i:
                print(f'  miss: probe {ids[i]} -> nearest gallery {ids[nn[i]]}')
        for kw in (dict(metric='cosine'), dict(mode='subtract', log=False), dict(std=False)):
            o, _, _ = run(G, P, **kw)
            print(f'  variant {kw}: {o}/{n} ({o/n:.4f})')
        for k in (10, 20, 40, 60, 120, 200):
            o, _, e = run(G, P, npc=k)
            print(f'  components {k}: {o}/{n} ({o/n:.4f}) var {e:.3f}')
