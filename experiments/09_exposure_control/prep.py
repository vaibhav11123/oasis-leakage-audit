
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
EXP = _root("exposure")
KG = _root("kaggle")
# --- end shim ---

import zipfile, re, json, collections, numpy as np
from PIL import Image
import io, time

Z=KG+'/imagesoasis.zip'
pat = re.compile(r'(OAS1_\d+)_(MR\d+)_mpr-(\d+)_(\d+)\.jpg$')
z = zipfile.ZipFile(Z)
recs=[]
for n in z.namelist():
    if not n.lower().endswith('.jpg'): continue
    cls = n.split('/')[1]
    m = pat.search(n.split('/')[-1])
    recs.append((n, cls, m.group(1), m.group(2), int(m.group(4))))
print('images', len(recs))
classes = sorted({r[1] for r in recs})
c2i = {c:i for i,c in enumerate(classes)}
print('classes', c2i)

# every 4th slice per (subject, session), sorted by slice index
bysess = collections.defaultdict(list)
for i,(n,cls,subj,mr,sl) in enumerate(recs):
    bysess[(subj,mr)].append((sl,i))
keep=[]
for k,v in bysess.items():
    v.sort()
    for pos in range(0, len(v), 4):
        keep.append(v[pos][1])
keep = np.array(sorted(keep))
print('sampled images', len(keep), 'from', len(bysess), 'sessions')

subj = np.array([recs[i][2] for i in keep])
y = np.array([c2i[recs[i][1]] for i in keep], dtype=np.int64)
sl = np.array([recs[i][4] for i in keep], dtype=np.int64)
mr = np.array([recs[i][3] for i in keep])
names = [recs[i][0] for i in keep]
N=len(keep)
X = np.zeros((N,64,64), dtype=np.uint8)
t0=time.time()
for j,i in enumerate(keep):
    data = z.read(recs[i][0])
    im = Image.open(io.BytesIO(data)).convert('L').resize((64,64), Image.BILINEAR)
    X[j] = np.asarray(im, dtype=np.uint8)
    if j%5000==0: print(' decoded', j, round(time.time()-t0,1),'s', flush=True)
print('decode done', round(time.time()-t0,1),'s')
np.save(EXP+'/work/X.npy', X)
np.savez(EXP+'/work/idx.npz', subj=subj, y=y, sl=sl, mr=mr, names=np.array(names))
print('X', X.shape, 'mean', float(X.mean()), 'std', float(X.std()))
print('subjects', len(set(subj.tolist())))
print('per-class images', dict(zip(classes, np.bincount(y, minlength=4).tolist())))
print('per-class subjects', {classes[k]: len(set(subj[y==k].tolist())) for k in range(4)})
