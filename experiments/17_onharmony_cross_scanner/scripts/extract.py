"""ON-Harmony T1 extraction: defaced whole-head volume -> fixed 4mm grid in a
moment-normalised frame (translation + rotation from head-mask principal axes;
no scaling, so head size is preserved). Deterministic, no labels used."""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
ONH = _root("onharmony")
# --- end shim ---

import os, sys, glob, json
import numpy as np, nibabel as nib
from scipy import ndimage as ndi

OUT = _os.path.join(ONH, "feat")
GRID = (48, 48, 42)   # x,y,z samples
SPACING = 4.0         # mm
COARSE = 3            # mm stride used for the mask/pose estimate

def pose_from_mask(mask, affine_coarse):
    """centroid + principal-axis rotation (mm), sign fixed by 3rd moment."""
    idx = np.argwhere(mask)
    w = mask[idx[:, 0], idx[:, 1], idx[:, 2]].astype(np.float64)
    xyz = nib.affines.apply_affine(affine_coarse, idx)          # mm
    c = (xyz * w[:, None]).sum(0) / w.sum()
    d = xyz - c
    cov = (d * w[:, None]).T @ d / w.sum()
    ev, evec = np.linalg.eigh(cov)
    order = np.argsort(ev)[::-1]                                 # largest first
    R = evec[:, order]
    # deterministic sign: positive skew along each axis
    for k in range(3):
        proj = d @ R[:, k]
        if (proj ** 3).mean() < 0: R[:, k] *= -1
    # keep right-handed
    if np.linalg.det(R) < 0: R[:, 2] *= -1
    return c, R

def extract(path):
    img = nib.load(path)
    data = np.asanyarray(img.dataobj).astype(np.float32)
    aff = img.affine
    coarse = data[::COARSE, ::COARSE, ::COARSE]
    affc = aff @ np.diag([COARSE, COARSE, COARSE, 1.0])
    p995 = float(np.percentile(coarse, 99.5))
    if not np.isfinite(p995) or p995 <= 0:
        raise RuntimeError('bad intensity ' + path)
    m = coarse > 0.20 * p995
    lab, n = ndi.label(m)
    if n > 1:
        sizes = ndi.sum(m, lab, range(1, n + 1))
        m = lab == (1 + int(np.argmax(sizes)))
    m = ndi.binary_fill_holes(ndi.binary_closing(m, np.ones((3, 3, 3))))
    if m.sum() < 500:
        raise RuntimeError('mask too small ' + path)
    c, R = pose_from_mask(m, affc)
    # target sample points in the normalised frame, mm
    g = [np.arange(n) * SPACING - (n - 1) * SPACING / 2.0 for n in GRID]
    X, Y, Z = np.meshgrid(g[0], g[1], g[2], indexing='ij')
    pts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1) @ R.T + c   # mm, world
    ijk = nib.affines.apply_affine(np.linalg.inv(aff), pts)          # native voxel
    vol = ndi.map_coordinates(data, ijk.T.reshape(3, *GRID), order=1, mode='constant', cval=0.0)
    vol = np.clip(vol / p995, 0, 1.2).astype(np.float32)
    meta = dict(path=os.path.basename(path), shape=list(data.shape),
                p995=p995, center=[float(v) for v in c], grid=list(GRID), spacing=SPACING,
                headmask_voxels=int(m.sum()), detR=float(np.linalg.det(R)),
                vol_mean=float(vol.mean()), vol_nonzero=float((vol > 0.05).mean()))
    return vol, meta

files = sorted(glob.glob(_os.path.join(ONH, "img/*T1w.nii.gz")))
n_done = 0
for f in files:
    key = os.path.basename(f).replace('__anat__', '~').replace('_T1w.nii.gz', '')
    out = os.path.join(OUT, key + '.npz')
    if os.path.exists(out):
        continue
    try:
        vol, meta = extract(f)
    except Exception as e:
        print('FAIL', key, repr(e), flush=True)
        continue
    np.savez_compressed(out, vol=vol, meta=json.dumps(meta))
    n_done += 1
    if n_done % 10 == 0:
        print('done', n_done, key, flush=True)
print('total npz', len(glob.glob(OUT + '/*.npz')))

