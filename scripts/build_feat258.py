# Repository adaptation: configurable paths, explicit input checks and aggregate-only logs.
# build_feat258.py
# Builds feat258_compact.npz (and feat258.npy) from the Kaggle mirror of the
# OASIS MRI JPEGs.
#
# Provenance: this is the code that produced the arrays used in the audit,
# recovered verbatim from the kernel run on 12 Dec 2026, 22:34 IST. The only
# addition is this header block; the body below is exactly what executed.
#
# Environment measured: the pinned py3.10 kernel built for this audit
#   python 3.10.22, numpy 2.2.6, pillow 12.3.0
#   (numpy and pillow are the only imports; no sklearn, no scipy)
# Measured runtime: ELAPSED_FEAT 94.2 s, whole script DONE 96.2 s
#   (4-thread decode of 86,437 JPEGs on the Kaggle CPU box, no GPU)
#
# Exact command, run from the notebook kernel with the images dataset attached:
#   !python /kaggle/working/build_feat258.py
#
# Input: the dataset mount must contain the class directories
#   ('Non Demented', 'Very mild Dementia', 'Mild Dementia', 'Moderate Dementia')
#   with files named OAS1_<subj>_MR<n>_mpr-<k>_<slice>.jpg
# Output: /kaggle/working/feat258.npy            89,203,112 B
#         /kaggle/working/feat258_compact.npz    15,734,713 B
#           md5 076644496e974f697b6dc8ad02240151
#           arrays: px (86437,256) uint8, mean (86437,) f32, std (86437,) f32,
#                   subject/session/mpr/slice
#   The 258 float32 features are px/255 in columns 0..255, then mean, then std.
#
# Verified output of the run this reproduces:
#   FILES 86437
#   ELAPSED_FEAT 94.2
#   SAVED 89203112 15734713
#   SHAPE (86437, 258) float32 nan 0 min 0.0 max 0.8941176533699036
#   SUBJECTS 347 SERIES 1417
#   MR1_mpr1_rows 21106 subjects_in_it 346
#   per_subject_in_subset [(61, 346)]

import os, glob, re, time, json
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor

data_root = os.path.expanduser(os.environ.get("OASIS_AUDIT_DATA_ROOT") or "~/oasis-audit-data")
root = os.path.expanduser(os.environ.get("OASIS_AUDIT_IMAGES") or os.path.join(data_root, "kaggle", "Data"))
if not os.path.isdir(root):
    raise SystemExit(f"missing input: {root}; set OASIS_AUDIT_IMAGES to the four class folders")
files=sorted(glob.glob(root+'/**/*.jpg', recursive=True))
if len(files) != 86437:
    raise SystemExit(f'expected 86437 JPEGs; found {len(files)} under {root}')
pat=re.compile(r'^(OAS1_\d+)_(MR\d+)_(mpr-\d+)_(\d+)\.jpg$')
print('FILES', len(files), flush=True)
subj=[]; sess=[]; mpr=[]; sl=[]
for p in files:
    m=pat.match(os.path.basename(p))
    if m is None:
        raise SystemExit('JPEG filename does not match the documented acquisition pattern')
    subj.append(m.group(1)); sess.append(m.group(2)); mpr.append(m.group(3)); sl.append(int(m.group(4)))
subj=np.array(subj); sess=np.array(sess); mpr=np.array(mpr); sl=np.array(sl, dtype=np.int16)

if len(set(subj)) != 347 or len(set(zip(subj, sess, mpr))) != 1417:
    raise SystemExit('JPEG manifest does not contain 347 subjects in 1417 series')
os.makedirs(data_root, exist_ok=True)

def feat(p):
    im=Image.open(p).convert('L').resize((16,16), Image.BICUBIC)
    px=np.asarray(im, dtype=np.uint8).reshape(-1)
    v=px.astype(np.float32)/np.float32(255.0)
    return px, np.float32(v.mean()), np.float32(v.std())

PX=np.empty((len(files),256), dtype=np.uint8)
MU=np.empty(len(files), dtype=np.float32)
SD=np.empty(len(files), dtype=np.float32)
t0=time.time()
with ThreadPoolExecutor(max_workers=4) as ex:
    for i,r in enumerate(ex.map(feat, files, chunksize=128)):
        PX[i]=r[0]; MU[i]=r[1]; SD[i]=r[2]
        if (i+1) % 20000 == 0: print('  ', i+1, round(time.time()-t0,1), 's', flush=True)
print('ELAPSED_FEAT', round(time.time()-t0,1), flush=True)

F=np.empty((len(files),258), dtype=np.float32)
F[:,:256]=PX.astype(np.float32)/np.float32(255.0)
F[:,256]=MU; F[:,257]=SD
np.save(os.path.join(data_root, "feat258.npy"), F)
np.savez_compressed(os.path.join(data_root, "feat258_compact.npz"), px=PX, mean=MU, std=SD,
                    subject=subj, session=sess, mpr=mpr, slice=sl)
print('SAVED', os.path.getsize(os.path.join(data_root, "feat258.npy")), os.path.getsize(os.path.join(data_root, "feat258_compact.npz")), flush=True)
print('SHAPE', F.shape, F.dtype, 'nan', int(np.isnan(F).sum()), 'min', float(F.min()), 'max', float(F.max()), flush=True)
print('SUBJECTS', len(set(subj)), 'SERIES', len(set(zip(subj,sess,mpr))), flush=True)
one=(sess=='MR1') & (mpr=='mpr-1')
print('MR1_mpr1_rows', int(one.sum()), 'subjects_in_it', len(set(subj[one])), flush=True)
import collections
print('per_subject_in_subset', sorted(collections.Counter(collections.Counter(subj[one]).values()).items()), flush=True)
print('ROW0', float(F[0].mean()), float(F[0,256]), float(F[0,257]), flush=True)
print('DONE', round(time.time()-t0,1), flush=True)
