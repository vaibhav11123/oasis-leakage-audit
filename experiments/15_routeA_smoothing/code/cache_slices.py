"""Cache the native-resolution slices and their interior masks for every acquisition
the smoothing test needs, so that a sigma sweep costs one Gaussian per slice rather than
a full re-extraction.

Per (subject, mpr): slices uint8 (61, 128, 256) at the release's own scale (12-bit / 16),
the interior mask packed to bits, and the acquisition-level crop box. Mask and crop are
computed once, on the unsmoothed image, and reused for every sigma: the pre-registration
fixes them so that sigma changes the intensity field and nothing else.
"""
import os, sys, csv, glob, time
import numpy as np
import nibabel as nib
from scipy import ndimage as ndi
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
# --- end shim ---

RAW = os.environ.get('RAWTAR', _root('smoothing/raw'))
SCRATCH = os.environ.get('SCRATCH', _root('smoothing/scratch'))
CACHE = os.environ.get('SLICECACHE', _root('smoothing/slicecache'))
CDR = os.environ.get('CDRCSV', _os.path.join(_HERE, '..', 'inputs', 'oasis_cdr.csv'))
MAN = os.environ.get('MANIFEST', _os.path.join(_HERE, '..', 'inputs', 'manifest_routeA_162.csv'))
os.makedirs(CACHE, exist_ok=True)
os.makedirs(SCRATCH, exist_ok=True)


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


def build(hdr):
    v = nib.load(hdr).get_fdata(dtype=np.float32)[:, :, :, 0] / 16.0
    imgs = [np.ascontiguousarray(v[:, y, :].T) for y in range(100, 161)]
    masks = [head_interior(a)[1] for a in imgs]
    h, w = imgs[0].shape
    ys0, ys1, xs0, xs1 = h, 0, w, 0
    for inter in masks:
        if inter is None or inter.sum() < 50:
            continue
        ys, xs = np.where(inter)
        ys0 = min(ys0, int(ys.min())); ys1 = max(ys1, int(ys.max()) + 1)
        xs0 = min(xs0, int(xs.min())); xs1 = max(xs1, int(xs.max()) + 1)
    if ys1 <= ys0 or xs1 <= xs0:
        ys0, ys1, xs0, xs1 = 0, h, 0, w
    M = np.zeros((len(imgs), h, w), bool)
    for k, inter in enumerate(masks):
        if inter is not None:
            M[k] = inter
    S = np.clip(np.stack(imgs), 0, 255).astype(np.uint8)
    return S, np.packbits(M.reshape(len(imgs), -1), axis=1), (ys0, ys1, xs0, xs1)


def main():
    cdr = {}
    for r in csv.DictReader(open(CDR)):
        sid = r['subject'].split('_MR')[0]
        cdr[sid] = float(r['CDR'])
    panel = {r['subject']: r for r in csv.DictReader(open(MAN))}
    log = open(os.environ.get('CACHELOG', _root('smoothing/slicecache/cache.log')), 'a')

    def say(m):
        print(m, flush=True); log.write(m + '\n'); log.flush()

    for i in range(1, 13):
        tar = os.path.join(RAW, 'oasis_cross-sectional_disc%d.tar.gz' % i)
        if not os.path.exists(tar):
            say('disc %d: no tarball' % i); continue
        s1, s2 = -1, -2
        while s1 != s2 or s1 < 1_000_000_000:
            s1 = os.path.getsize(tar); time.sleep(5); s2 = os.path.getsize(tar)
        d = os.path.join(SCRATCH, 'disc%d' % i)
        stamp = os.path.join(d, '.extracted_ok')
        if not os.path.exists(stamp):
            import shutil, subprocess
            shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
            subprocess.run(['tar', 'xzf', tar, '-C', d], check=True)
            open(stamp, 'w').write('ok\n')
        dirs = []
        for root, subdirs, files in os.walk(d):
            keep = []
            for x in subdirs:
                if x.startswith('OAS1_') and '_MR' in x:
                    dirs.append(os.path.join(root, x))
                else:
                    keep.append(x)
            subdirs[:] = keep
        want = 0
        for sd in dirs:
            sid = os.path.basename(sd).split('_MR')[0]
            rawdir = os.path.join(sd, 'RAW')
            mprs = sorted(set(os.path.basename(f).replace('%s_MR1_' % sid, '').replace('_anon.hdr', '')
                              for f in glob.glob(os.path.join(rawdir, '%s_MR1_mpr-*.hdr' % sid))))
            if sid in panel:
                need = ['mpr-1', 'mpr-2', panel[sid]['acq_heldout']]
            elif sid in cdr and len(mprs) >= 3 and 'mpr-1' in mprs and 'mpr-2' in mprs:
                need = ['mpr-1', 'mpr-2']
            else:
                continue
            for m in need:
                out = os.path.join(CACHE, '%s_%s.npz' % (sid, m))
                if os.path.exists(out):
                    continue
                hdr = os.path.join(rawdir, '%s_MR1_%s_anon.hdr' % (sid, m))
                if not os.path.exists(hdr):
                    say('MISSING %s %s' % (sid, m)); continue
                S, M, box = build(hdr)
                np.savez_compressed(out, S=S, M=M, box=np.array(box, np.int32), shape=np.array(S.shape, np.int32))
                want += 1
        say('disc %d: %d subject dirs, wrote %d, cache now %d'
            % (i, len(dirs), want, len(glob.glob(CACHE + '/*.npz'))))
        import shutil
        shutil.rmtree(d, ignore_errors=True)
        os.remove(tar)
        say('disc %d: dropped scratch and tarball' % i)
    say('CACHE_DONE')


if __name__ == '__main__':
    main()
