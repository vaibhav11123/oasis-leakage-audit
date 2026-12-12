"""Settle two things about the Kaggle JPEG export against the release's own voxels:
which volume plane each JPEG slice is, and what intensity map produced it."""
import numpy as np, glob, nibabel as nib
from PIL import Image

sub = 'OAS1_0031_MR1'
base = '/downloads/oasis_raw/disc1/' + sub
v = nib.load(base + '/RAW/' + sub + '_mpr-1_anon.hdr').get_fdata(dtype=np.float32)[:, :, :, 0]
fs = {}
for f in glob.glob('/downloads/jpegsample/Data/*/' + sub + '_mpr-1_*.jpg'):
    fs[int(f.split('_')[-1].split('.')[0])] = f


def jpeg(i, size=(256, 128)):
    return np.asarray(Image.open(fs[i]).convert('L').resize(size, Image.BILINEAR), dtype=np.float32)


def corr(a, b):
    a = a.ravel().astype(np.float64); b = b.ravel().astype(np.float64)
    return float(np.corrcoef(a, b)[0, 1])


print('=== index mapping: JPEG slice i vs RAW axis-1 plane j (transposed) ===')
for i in (100, 115, 130, 145, 160):
    J = jpeg(i)
    cs = [(corr(J, v[:, j, :].T), j) for j in range(v.shape[1])]
    cs.sort(reverse=True)
    print('JPEG %3d -> best plane %3d (r=%.4f), runner-up %3d (r=%.4f)' %
          (i, cs[0][1], cs[0][0], cs[1][1], cs[1][0]))

print()
print('=== intensity map: JPEG pixel vs RAW voxel on matched planes ===')
sl, ic, r2s = [], [], []
for i in range(100, 161):
    J = jpeg(i).ravel().astype(np.float64)
    R = v[:, i, :].T.ravel().astype(np.float64)
    A = np.c_[R, np.ones_like(R)]
    coef, *_ = np.linalg.lstsq(A, J, rcond=None)
    pred = A @ coef
    r2 = 1 - ((J - pred) ** 2).sum() / ((J - J.mean()) ** 2).sum()
    sl.append(coef[0]); ic.append(coef[1]); r2s.append(r2)
sl = np.array(sl); ic = np.array(ic); r2s = np.array(r2s)
print('slope    per-slice: mean %.5f sd %.5f min %.5f max %.5f' % (sl.mean(), sl.std(), sl.min(), sl.max()))
print('intercept per-slice: mean %.3f sd %.3f min %.3f max %.3f' % (ic.mean(), ic.std(), ic.min(), ic.max()))
print('R^2      per-slice: mean %.5f min %.5f' % (r2s.mean(), r2s.min()))
J = np.concatenate([jpeg(i).ravel() for i in range(100, 161)]).astype(np.float64)
R = np.concatenate([v[:, i, :].T.ravel() for i in range(100, 161)]).astype(np.float64)
A = np.c_[R, np.ones_like(R)]
coef, *_ = np.linalg.lstsq(A, J, rcond=None)
pred = A @ coef
print('pooled over 61 slices: slope %.5f intercept %.3f  R^2 %.5f' %
      (coef[0], coef[1], 1 - ((J - pred) ** 2).sum() / ((J - J.mean()) ** 2).sum()))
print('RAW voxel range on those planes: %d..%d ; JPEG range %d..%d' % (R.min(), R.max(), J.min(), J.max()))
print('clipping: share of RAW voxels above 255/%.5f = %.4f' % (coef[0], float(np.mean(R > 255 / coef[0]))))
print()
print('=== per-slice maxima (is it per-slice normalised?) ===')
mx = [float(np.asarray(Image.open(fs[i]).convert('L')).max()) for i in range(100, 161)]
print('n at 255: %d of 61, min max %d, max max %d' % (sum(1 for m in mx if m >= 255), min(mx), max(mx)))
