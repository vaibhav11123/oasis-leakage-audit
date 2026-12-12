"""Extract three fixed-size volume representations per MRI acquisition.

Representations (all 24^3 = RES^3 by default):
  R1 full     : whole frame as recorded, no masking, absolute intensity /255
  R2 interior : head-surface shell removed (distance-transform erosion), background
                frame removed, acquisition-level crop, absolute intensity /255
  R3 aligned  : same interior mask, per-slice intensity z-score, per-slice
                centre-of-mass centring with a head-size-relative window
"""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
WL = _root("crossover")
KG = _root("kaggle")
# --- end shim ---

import os, re, sys, glob
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = KG + "/Data"
RES = 24
PAT = re.compile(r'^(OAS1_\d+)_(MR\d)_(mpr-\d)_(\d+)\.jpg$')


def manifest():
    rows = []
    for cls in sorted(os.listdir(ROOT)):
        d = os.path.join(ROOT, cls)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            m = PAT.match(f)
            if m:
                rows.append(dict(cls=cls, subj=m.group(1), sess=m.group(2),
                                 mpr=m.group(3), sl=int(m.group(4)),
                                 path=os.path.join(d, f)))
    return rows


def acquisitions(rows):
    acq = {}
    for r in rows:
        k = (r['subj'], r['sess'], r['mpr'])
        acq.setdefault(k, {'cls': r['cls'], 'slices': {}})
        acq[k]['slices'][r['sl']] = r['path']
    return acq


def load_slice(path):
    im = Image.open(path)
    im.draft('L', (im.size[0] // 2, im.size[1] // 2))
    return np.asarray(im.convert('L'), dtype=np.float32)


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


def resize(arr, res):
    a8 = np.clip(arr, 0, 255).astype(np.uint8)
    return np.asarray(Image.fromarray(a8).resize((res, res), Image.BILINEAR), dtype=np.float32)


def zresample(vol, res):
    """vol: (nz, y, x) -> (res, y, x) linear along axis 0."""
    nz = vol.shape[0]
    pos = np.linspace(0, nz - 1, res)
    i0 = np.floor(pos).astype(int)
    i1 = np.minimum(i0 + 1, nz - 1)
    w = (pos - i0).astype(np.float32)[:, None, None]
    return vol[i0] * (1 - w) + vol[i1] * w


def acq_volumes(paths, res=RES):
    imgs = [load_slice(p) for p in paths]
    h, w = imgs[0].shape
    masks = [head_interior(a) for a in imgs]

    # acquisition-level interior bounding box (union over slices)
    ys0, ys1, xs0, xs1 = h, 0, w, 0
    for (head, inter) in masks:
        if inter is None or inter.sum() < 50:
            continue
        ys, xs = np.where(inter)
        ys0 = min(ys0, int(ys.min())); ys1 = max(ys1, int(ys.max()) + 1)
        xs0 = min(xs0, int(xs.min())); xs1 = max(xs1, int(xs.max()) + 1)
    if ys1 <= ys0 or xs1 <= xs0:
        ys0, ys1, xs0, xs1 = 0, h, 0, w

    v_full, v_int, v_align = [], [], []
    for a, (head, inter) in zip(imgs, masks):
        v_full.append(resize(a, res))
        if inter is None or inter.sum() < 50:
            v_int.append(np.zeros((res, res), np.float32))
            v_align.append(np.zeros((res, res), np.float32))
            continue
        # R2: acquisition-level crop, interior only
        c = np.zeros_like(a); c[inter] = a[inter]
        crop = c[ys0:ys1, xs0:xs1]
        v_int.append(resize(crop, res))
        # R3: per-slice z-score + centre-of-mass centring in a head-relative window
        ys, xs = np.where(inter)
        cy, cx = ys.mean(), xs.mean()
        r = float(np.sqrt(inter.sum() / np.pi))
        side = int(min(max(round(2.6 * r), 8), h, w))
        y0 = int(np.clip(round(cy - side / 2), 0, h - side))
        x0 = int(np.clip(round(cx - side / 2), 0, w - side))
        co = c[y0:y0 + side, x0:x0 + side]
        cm = inter[y0:y0 + side, x0:x0 + side]
        vals = co[cm]
        z = (co - float(vals.mean())) / (float(vals.std()) + 1e-6)
        z[~cm] = 0.0
        v_align.append(resize(np.clip(z * 40 + 128, 0, 255), res))

    out = {}
    out['full'] = zresample(np.stack(v_full) / 255.0, res)
    out['interior'] = zresample(np.stack(v_int) / 255.0, res)
    out['aligned'] = zresample(np.stack(v_align) / 255.0, res)
    return out


def main():
    shard = int(sys.argv[1]); nshard = int(sys.argv[2])
    outdir = sys.argv[3] if len(sys.argv) > 3 else WL+'/vol'
    os.makedirs(outdir, exist_ok=True)
    acq = acquisitions(manifest())
    keys = sorted(acq.keys())
    mine = [k for i, k in enumerate(keys) if i % nshard == shard]
    store = {}
    import time
    t0 = time.time()
    for j, k in enumerate(mine):
        sl = acq[k]['slices']
        paths = [sl[s] for s in sorted(sl)]
        if len(paths) < 10:
            continue
        try:
            vols = acq_volumes(paths)
        except Exception as e:
            print('FAIL', k, e, flush=True)
            continue
        key = '%s|%s|%s' % k
        for rep in vols:
            store['%s|%s' % (rep, key)] = vols[rep].astype(np.float16)
        store['cls|%s' % key] = np.array([acq[k]['cls']])
        if j % 25 == 0:
            print('shard %d: %d/%d  %.1fs' % (shard, j, len(mine), time.time() - t0), flush=True)
    np.savez_compressed(os.path.join(outdir, 'shard%02d.npz' % shard), **store)
    print('shard %d done %d acqs %.1fs' % (shard, len(mine), time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
