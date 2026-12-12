"""Rebuild the Route A features from OASIS-1 native RAW input.

Geometry, settled against the export's own JPEGs (probe_intensity.py): slice i of an
acquisition is the release volume's plane at index i along axis 1 (A-P), transposed to
(128, 256). The export carries slices 100..160, i.e. 61 planes.

Intensity is the open question, so both answers are built:
  native : the release's own voxel values, 12-bit scaled by 1/16 to the 0..255 the
           absolute thresholds in extract.py assume
  pvmax  : each volume normalised by its own maximum to 0..255, which is what the
           export evidently does: volumes whose release range is 6 percent of full
           still arrive with normal-looking exported intensities
Both then go through extract.py's steps unchanged: per-slice head mask, interior mask
by distance-transform erosion, acquisition-level crop, /255, bilinear resize to 24x24,
61 planes interpolated linearly to 24.
"""
import os, sys, csv, glob
import numpy as np
import nibabel as nib
from PIL import Image
from scipy import ndimage as ndi

RES = 24
ROOT = os.environ.get('OASIS_AUDIT_DATA_ROOT') or os.path.expanduser('~/oasis-audit-data')
RAWROOT = os.environ.get('RAWROOT', os.path.join(ROOT, 'oasis_raw'))
MAN = os.environ.get('MANIFEST', os.path.join(ROOT, 'routeA', 'export', 'manifest_routeA_162.csv'))
WINDOW = (100, 161)


def resize(arr, res=RES):
    a8 = np.clip(arr, 0, 255).astype(np.uint8)
    return np.asarray(Image.fromarray(a8).resize((res, res), Image.BILINEAR), dtype=np.float32)


def zresample(vol, res=RES):
    nz = vol.shape[0]
    if nz == res:
        return vol
    pos = np.linspace(0, nz - 1, res)
    i0 = np.floor(pos).astype(int)
    i1 = np.minimum(i0 + 1, nz - 1)
    w = (pos - i0).astype(np.float32)[:, None, None]
    return vol[i0] * (1 - w) + vol[i1] * w


def head_interior(a):
    m = a > max(25.0, 0.10 * float(a.max()))
    lab, n = ndi.label(m)
    if n == 0:
        return None, None
    sizes = ndi.sum(m, lab, range(1, n + 1))
    head = ndi.binary_fill_holes(lab == (1 + int(np.argmax(sizes))))
    head = ndi.binary_closing(head, np.ones((3, 3)))
    d = ndi.distance_transform_edt(head)
    inter = d >= max(3.0, 0.35 * float(d.max()))
    lab2, n2 = ndi.label(inter)
    if n2 == 0:
        return head, None
    if n2 > 1:
        s2 = ndi.sum(inter, lab2, range(1, n2 + 1))
        inter = lab2 == (1 + int(np.argmax(s2)))
    inter = ndi.binary_fill_holes(ndi.binary_closing(inter, np.ones((3, 3))))
    return head, inter


def find_raw(sub, mpr):
    g = glob.glob(os.path.join(RAWROOT, 'disc*', '%s_MR1' % sub, 'RAW', '%s_MR1_%s_anon.hdr' % (sub, mpr)))
    return g[0] if g else None


def volume_pair(hdrpath):
    """Return (native 0..255 float, pvmax 0..255 float, rawmax)."""
    v = nib.load(hdrpath).get_fdata(dtype=np.float32)[:, :, :, 0]
    rawmax = float(v.max())
    native = v / 16.0
    pvmax = v * (255.0 / rawmax) if rawmax > 0 else v
    return native, pvmax, rawmax


def build(imgs):
    masks = [head_interior(a) for a in imgs]
    h, w = imgs[0].shape
    ys0, ys1, xs0, xs1 = h, 0, w, 0
    for (head, inter) in masks:
        if inter is None or inter.sum() < 50:
            continue
        ys, xs = np.where(inter)
        ys0 = min(ys0, int(ys.min())); ys1 = max(ys1, int(ys.max()) + 1)
        xs0 = min(xs0, int(xs.min())); xs1 = max(xs1, int(xs.max()) + 1)
    if ys1 <= ys0 or xs1 <= xs0:
        ys0, ys1, xs0, xs1 = 0, h, 0, w
    full, interior = [], []
    for a, (head, inter) in zip(imgs, masks):
        full.append(resize(a))
        if inter is None or inter.sum() < 50:
            interior.append(np.zeros((RES, RES), np.float32))
            continue
        c = np.zeros_like(a); c[inter] = a[inter]
        interior.append(resize(c[ys0:ys1, xs0:xs1]))
    return (zresample(np.stack(full) / 255.0).astype(np.float16),
            zresample(np.stack(interior) / 255.0).astype(np.float16),
            int(np.sum(np.stack(interior).std(axis=(1, 2)) < 1e-9)))


def slices_from_volume(hdrpath):
    native, pvmax, rawmax = volume_pair(hdrpath)
    out = {'rawmax': np.array([rawmax], np.float32)}
    for tag, vol in (('native', native), ('pvmax', pvmax)):
        imgs = [np.ascontiguousarray(vol[:, y, :].T) for y in range(WINDOW[0], min(WINDOW[1], vol.shape[1]))]
        full, interior, bad = build(imgs)
        out['full|' + tag] = full
        out['interior|' + tag] = interior
        out['interior_empty|' + tag] = np.array([bad])
    return out


def main():
    man = list(csv.DictReader(open(MAN)))
    outdir = os.environ.get('VOLRAW', os.path.join(ROOT, 'run', 'volraw'))
    os.makedirs(outdir, exist_ok=True)
    todo = []
    for r in man:
        mprs = ['mpr-1', 'mpr-2', r['acq_heldout']]
        if int(r['n_mpr_MR1']) >= 4:
            mprs.append('mpr-3')
        for m in mprs:
            todo.append((r['subject'], m))
    todo = sorted(set(todo))
    lo = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    hi = int(sys.argv[2]) if len(sys.argv) > 2 else len(todo)
    for s, m in todo[lo:hi]:
        out = os.path.join(outdir, '%s_%s.npz' % (s, m))
        if os.path.exists(out):
            continue
        hdr = find_raw(s, m)
        if hdr is None:
            print('MISSING', s, m, flush=True); continue
        np.savez_compressed(out, **slices_from_volume(hdr))
    print('done %d..%d' % (lo, hi), flush=True)


if __name__ == '__main__':
    main()
