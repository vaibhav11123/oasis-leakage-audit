"""Where the two export bands sit in native slice units, per subject.

Position axis: the 61 export positions 100..160, one per slice. Bands: export 100-107
(the weakest eight) and export 115-152 (the richest).

The export-to-native tie is NOT in our hands; the write-up measures it at 24 of 24
subject-slice pairs and reports a 30 to 35 index spread across subjects, which means it
is a per-subject offset, not one global shift. This script therefore applies a declared,
per-subject offset and reports the sensitivity to it:

    offset_s = j_centre_s - 130      (the export window centred on the subject's brain)
    j(e)     = e + offset_s

so the export's own centre, 130, lands on the brain's superior-inferior centre. Every
band edge is also reported under offset_s +/- 17 and +/- 35 slices, i.e. half and all of
the measured spread, so the reader can see which statements survive a wrong offset.

Brain extent: largest connected component of the head above 20 percent of the volume
maximum, holes filled, thresholded at 5 percent of the per-axis maximum profile.

Ventricle proxy: per axial slice, the share of brain voxels in the central 40 percent of
the in-plane extent whose intensity is below 55 percent of that slice's upper-half median
(the white-matter level). The lateral ventricles are the central dark structure this
picks up; it is a proxy, not a segmentation, and it is reported as such.
"""
import numpy as np, nibabel as nib, glob, os, csv, json
from scipy import ndimage

ROOT = os.environ.get('OASIS_AUDIT_DATA_ROOT') or os.path.expanduser('~/oasis-audit-data')
VOL = os.path.join(ROOT, 'wrong_label', 'vol')
OUT = os.path.join(ROOT, 'results', 'bands_native_summary.json')
BANDS = {'weak_100_107': (100, 107), 'rich_115_152': (115, 152)}
files = sorted(glob.glob(os.path.join(VOL, '*_MR1_mpr-1_anon.nii.gz')))[:40]
if len(files) != 40:
    raise SystemExit('Need 40 native MR1 mpr-1 volumes under ' + VOL)
rows = []
for p in files:
    d = np.asanyarray(nib.load(p).dataobj).astype(np.float32)
    m = d > 0.2 * d.max()
    lab, n = ndimage.label(m)
    if n:
        sz = ndimage.sum(m, lab, range(1, n + 1)); m = lab == (1 + int(np.argmax(sz)))
    m = ndimage.binary_fill_holes(m)
    prof = m.sum(axis=(0, 2)); nz = np.where(prof > 0.05 * prof.max())[0]
    j_lo, j_hi = int(nz.min()), int(nz.max())
    j_c = 0.5 * (j_lo + j_hi)
    offset = j_c - 130.0
    dark = np.full(256, np.nan)
    for j in range(256):
        sl = m[:, j, :]
        if sl.sum() < 500:
            continue
        ii = np.where(sl.any(1))[0]; kk = np.where(sl.any(0))[0]
        ci = ii[int(0.3 * len(ii)):int(0.7 * len(ii))]
        ck = kk[int(0.3 * len(kk)):int(0.7 * len(kk))]
        box = m[np.ix_(ci, [j], ck)][:, 0, :]
        vals = d[np.ix_(ci, [j], ck)][:, 0, :][box]
        if vals.size < 100:
            continue
        ref = np.median(vals[vals > np.median(vals)])
        dark[j] = float((vals < 0.55 * ref).mean())
    peak = int(np.nanargmax(np.where(np.isnan(dark), -1, dark)))
    r = dict(subject=os.path.basename(p).split('_MR')[0], j_lo=j_lo, j_hi=j_hi,
             j_span=j_hi - j_lo + 1, j_centre=round(j_c, 1), offset=round(offset, 1),
             ventricle_peak_j=peak, peak_dark=round(float(dark[peak]), 4))
    for nm, (e0, e1) in BANDS.items():
        j0, j1 = e0 + offset, e1 + offset
        r[nm + '_j0'] = round(j0, 1); r[nm + '_j1'] = round(j1, 1)
        r[nm + '_frac0'] = round((j0 - j_lo) / (j_hi - j_lo), 3)
        r[nm + '_frac1'] = round((j1 - j_lo) / (j_hi - j_lo), 3)
        r[nm + '_inside'] = bool(j0 >= j_lo and j1 <= j_hi)
        r[nm + '_contains_ventricle'] = bool(j0 <= peak <= j1)
        for tag, sh in (('m17', -17), ('p17', 17), ('m35', -35), ('p35', 35)):
            r[nm + '_' + tag + '_j0'] = round(j0 + sh, 1)
            r[nm + '_' + tag + '_j1'] = round(j1 + sh, 1)
    rows.append(r)
num = {k: np.array([r[k] for r in rows]) for k in rows[0]
       if k != 'subject' and not isinstance(rows[0][k], bool)}
boo = {k: np.array([r[k] for r in rows]) for k in rows[0] if isinstance(rows[0][k], bool)}
summ = {'n_subjects': len(rows),
        'numeric': {k: dict(median=float(np.median(v)), p10=float(np.percentile(v, 10)),
                            p90=float(np.percentile(v, 90)), min=float(v.min()), max=float(v.max()))
                    for k, v in num.items()},
        'boolean': {k: dict(share=float(v.mean()), count=int(v.sum())) for k, v in boo.items()}}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w') as fh:
    json.dump(summ, fh, indent=1)
print(json.dumps({k: (round(v['median'], 1) if 'median' in v else v) for k, v in summ['numeric'].items()}, indent=1))
print(json.dumps(summ['boolean'], indent=1))
