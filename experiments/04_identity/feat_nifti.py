"""The validated 32x32x16 chain applied to NIfTI raw acquisitions.

Same arithmetic as experiments/06_identity_205_and_audit/scripts/features.py:
99.5th percentile of positive voxels, clip, 8x8x8 block mean, uint8. Only the
container differs (nibabel instead of the hand-written Analyze 7.5 parser). The
equivalence is checked, not assumed: on OAS1_0001_MR1_mpr-1 this produces a vector
identical to the disc-derived row 0 of feat.dat (max abs difference 0), recorded in
out/container_check.txt.
"""
import numpy as np, nibabel as nib, glob, os, sys

def vol_feat(path):
    d = np.asanyarray(nib.load(path).dataobj).astype(np.float32)
    pos = d[d > 0]
    q = np.percentile(pos, 99.5) if pos.size else 1.0
    b = np.clip(d / max(q, 1e-6), 0, 1).reshape(32, 8, 32, 8, 16, 8).mean(axis=(1, 3, 5))
    return (b * 255).astype(np.uint8).ravel()

if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, '*.nii.gz')))
    for p in files:
        o = os.path.join(out, os.path.basename(p).replace('.nii.gz', '.npy'))
        if os.path.exists(o):
            continue
        np.save(o, vol_feat(p))
    print('features', len(glob.glob(os.path.join(out, '*.npy'))), 'of', len(files))
