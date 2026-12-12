"""Rigid (6-param) registration of every defaced T1w to a study-specific mean
template in a fixed 6mm/4mm mm frame. Unsupervised; deterministic.
Template coordinate g corresponds to world point (g + cref). Rotation is about
the template head centroid. Translation is initialised from head-mask centroids."""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
ONH = _root("onharmony")
# --- end shim ---

import os, glob, json
import numpy as np, nibabel as nib
from scipy import ndimage as ndi
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation

OUT = _os.path.join(ONH, "reg3")
SAMP, OUTS = 6.0, 4.0
GN, GO = (32, 32, 28), (48, 48, 42)

def grid_mm(n, s):
    g = [np.arange(k) * s - (k - 1) * s / 2.0 for k in n]
    X, Y, Z = np.meshgrid(g[0], g[1], g[2], indexing='ij')
    return np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
G_S, G_O = grid_mm(GN, SAMP), grid_mm(GO, OUTS)

def load(key):
    z = np.load((_root('onharmony')+'/feat/' + key + '.npz'))
    m = json.loads(str(z['meta']))
    img = nib.load((_root('onharmony')+'/img/' + m['path']))
    return img, m

def pull(img, data, pts, grid):
    ijk = nib.affines.apply_affine(np.linalg.inv(img.affine), pts)
    return ndi.map_coordinates(data, ijk.T.reshape(3, *grid), order=1, mode='constant', cval=0.0)

def ncc(a, b, m):
    x, y = a[m], b[m]
    x, y = x - x.mean(), y - y.mean()
    d = np.sqrt((x * x).sum() * (y * y).sum())
    return 0.0 if d == 0 else float((x * y).sum() / d)

keys = sorted(os.path.basename(f)[:-4] for f in glob.glob(_os.path.join(ONH, "feat/*.npz")))
cent = {k: np.array(load(k)[1]['center'], float) for k in keys}
refs = [k for k in keys if 'ses-OXF1PRI001' in k]
CREF = np.mean([cent[k] for k in refs], 0)

tpl_path = os.path.join(OUT, 'template.npy')
if not os.path.exists(tpl_path):
    acc = np.zeros(G_S.shape[0]); n = 0
    for k in refs:
        img, _ = load(k)
        d = np.asanyarray(img.dataobj).astype(np.float32)
        v = pull(img, d, G_S + cent[k], GN).ravel()
        acc += v / max(np.percentile(v, 99.5), 1e-6); n += 1
    tpl = acc / n; tpl /= max(np.percentile(tpl, 99.5), 1e-6)
    np.save(tpl_path, tpl.ravel())
    print('template from', n, 'reference volumes', flush=True)
template = np.load(tpl_path).ravel()
WM = template > max(0.15, np.percentile(template[template > 0], 55))

def register(img, data, sm, init):
    def obj(p):
        R = Rotation.from_euler('xyz', p[3:6]).as_matrix()
        v = pull(img, data, G_S @ R.T + p[0:3], GN).ravel()
        return -ncc(v, template, sm)
    res = minimize(obj, init, method='Powell', options=dict(xtol=0.02, ftol=1e-3, maxiter=1500))
    return res.x, -res.fun

_T0 = __import__('time').time()
params_path = os.path.join(OUT, 'params.jsonl')
for k in keys:
    if os.path.exists(os.path.join(OUT, k + '.npz')):
        continue
    img, meta = load(k)
    data = np.asanyarray(img.dataobj).astype(np.float32)
    c = cent[k]
    v0 = pull(img, data, G_S + c, GN).ravel()
    sm = WM & (v0 > 0.02 * max(np.percentile(v0, 99.5), 1e-6))
    if sm.sum() < 200:
        sm = WM
    init = np.array([*(c - CREF), 0, 0, 0], float)
    p, score = register(img, data, sm, init)
    R = Rotation.from_euler('xyz', p[3:6]).as_matrix()
    vol = pull(img, data, G_O @ R.T + p[0:3], GO)
    p995 = float(np.percentile(vol, 99.5))
    vol = np.clip(vol / max(p995, 1e-6), 0, 1.2).astype(np.float32)
    _tmp = os.path.join(OUT, k + '.part.npz')
    np.savez_compressed(_tmp, vol=vol,
                        meta=json.dumps(dict(key=k, params=[float(x) for x in p], ncc=score, p995=p995)))
    os.replace(_tmp, os.path.join(OUT, k + '.npz'))
    _elapsed = __import__('time').time() - _T0
    if _elapsed > float(os.environ.get('REG3_BUDGET', '1e9')):
        print('budget stop after', _elapsed, 's;', len(glob.glob(OUT + '/*.npz')), 'done', flush=True)
        break
    with open(params_path, 'a') as fh:
        fh.write(json.dumps(dict(key=k, params=[float(x) for x in p], ncc=score, p995=p995,
                                 cref=[float(x) for x in CREF])) + '\n')
print('registered', len(glob.glob(OUT + '/*.npz')), 'of', len(keys))

