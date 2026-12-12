import numpy as np, glob, nibabel as nib
from PIL import Image

sub = 'OAS1_0031_MR1'
base = '/downloads/oasis_raw/disc1/' + sub
vols = {
    'RAW': nib.load(base + '/RAW/' + sub + '_mpr-1_anon.hdr').get_fdata(dtype=np.float32)[:, :, :, 0] / 16.0,
    'SUBJ': nib.load(base + '/PROCESSED/MPRAGE/SUBJ_111/' + sub + '_mpr_n4_anon_sbj_111.hdr').get_fdata(dtype=np.float32)[:, :, :, 0] / 16.0,
    'T88': nib.load(base + '/PROCESSED/MPRAGE/T88_111/' + sub + '_mpr_n4_anon_111_t88_masked_gfc.hdr').get_fdata(dtype=np.float32)[:, :, :, 0] / 16.0,
}
fs = {}
for f in glob.glob('/downloads/jpegsample/Data/*/' + sub + '_mpr-1_*.jpg'):
    fs[int(f.split('_')[-1].split('.')[0])] = f
print('vols', {k: v.shape for k, v in vols.items()}, 'jpeg idx', min(fs), max(fs), len(fs))


def corr(a, b):
    a = a.ravel().astype(np.float64); b = b.ravel().astype(np.float64)
    if a.std() < 1e-6 or b.std() < 1e-6:
        return -2.0
    return float(np.corrcoef(a, b)[0, 1])


def plane(v, axis, i):
    if axis == 0:
        return v[i]
    if axis == 1:
        return v[:, i]
    return v[:, :, i]


out = []
for name, v in vols.items():
    for axis in (0, 1, 2):
        n = v.shape[axis]
        for i in (100, 130, 160):
            if i >= n:
                continue
            p = plane(v, axis, i)
            for tr, q0 in (('T', p.T), ('T180', p.T[::-1, ::-1]), ('P', p), ('P180', p[::-1, ::-1])):
                h, w = q0.shape
                J = np.asarray(Image.open(fs[i]).convert('L').resize((w, h), Image.BILINEAR), dtype=np.float32)
                out.append((corr(J, q0), name, axis, i, tr, q0.shape))
out.sort(reverse=True)
for o in out[:10]:
    print(round(o[0], 3), o[1], 'axis', o[2], 'idx', o[3], o[4], o[5])
