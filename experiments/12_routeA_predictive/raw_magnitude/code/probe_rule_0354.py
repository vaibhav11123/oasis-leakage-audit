"""What exactly does the export do to intensity? Fit JPEG = a * raw + b per acquisition
on OAS1_0354, whose mpr-1 and mpr-2 span about 6 percent of the 12-bit range in the
release while mpr-3 spans the usual full range.

If the rule is per-acquisition max-to-255, then a * raw_max = 255 for every acquisition.
If it is a percentile window, then a * p_q = 255 for the percentile q it uses."""
import glob, os, re
import numpy as np
import nibabel as nib
from PIL import Image

SUB = 'OAS1_0354'
RAWROOT = '/downloads/keep0354'
JP = '/downloads/jpeg0354'

hdr = {}
for f in glob.glob(os.path.join(RAWROOT, SUB + '_MR1', 'RAW', '*.hdr')):
    m = re.search(r'_(mpr-\d)_anon\.hdr$', f)
    if m:
        hdr[m.group(1)] = f
jp = {}
for f in glob.glob(os.path.join(JP, '**', SUB + '_*.jpg'), recursive=True):
    m = re.match(r'%s_MR1_(mpr-\d)_(\d+)\.jpg$' % SUB, os.path.basename(f))
    jp.setdefault(m.group(1), {})[int(m.group(2))] = f

print('%-7s %8s %8s %8s %9s %9s %9s %7s' %
      ('mpr', 'rawmax', 'p99.9', 'p99', 'slope a', 'a*rawmax', 'a*p99.9', 'R2'))
for mpr in sorted(jp):
    if mpr not in hdr:
        print(mpr, 'no raw header'); continue
    v = nib.load(hdr[mpr]).get_fdata(dtype=np.float32)[:, :, :, 0]
    d = jp[mpr]
    J, R = [], []
    for i in sorted(d):
        if i >= v.shape[1]:
            continue
        J.append(np.asarray(Image.open(d[i]).convert('L').resize((256, 128), Image.BILINEAR),
                            np.float32).ravel())
        R.append(np.ascontiguousarray(v[:, i, :].T).ravel())
    J = np.concatenate(J).astype(np.float64); R = np.concatenate(R).astype(np.float64)
    A = np.c_[R, np.ones_like(R)]
    coef, *_ = np.linalg.lstsq(A, J, rcond=None)
    pred = A @ coef
    r2 = 1 - ((J - pred) ** 2).sum() / ((J - J.mean()) ** 2).sum()
    rmax = float(R.max()); p999 = float(np.percentile(R, 99.9)); p99 = float(np.percentile(R, 99))
    print('%-7s %8.0f %8.0f %8.0f %9.5f %9.1f %9.1f %7.4f' %
          (mpr, rmax, p999, p99, coef[0], coef[0] * rmax, coef[0] * p999, r2))
    print('        intercept %.2f, share of voxels at JPEG 255: %.4f, JPEG max %d'
          % (coef[1], float(np.mean(J >= 255)), int(J.max())))
