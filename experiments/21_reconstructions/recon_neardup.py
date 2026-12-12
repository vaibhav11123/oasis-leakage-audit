"""RECONSTRUCTION, not the original script.

The original near-duplication script was lost when its sandbox expired. This
reproduces the reported structure from the same inputs: for a fixed slice index,
how closely do two series of the same subject agree, and how many distinct slice
positions the export actually contains.

prints: per-subject Pearson r between series mpr-1 and mpr-2 at matched slice
indices, for the first ten subjects by id, and the redundancy count.
"""
import os, sys
ROOT = os.environ.get('OASIS_AUDIT_DATA_ROOT')
if not ROOT:
    sys.exit('OASIS_AUDIT_DATA_ROOT is not set; point it at the directory holding the dump, labels and clinical table')
def path(name):
    p = os.path.join(ROOT, name)
    if not os.path.exists(p):
        sys.exit(f'missing input: {p}')
    return p
DUMP = path('feat258_compact.npz')
LABELS = path('feat258_labels.npz')

import numpy as np, collections
z=np.load(DUMP, allow_pickle=True)
px=z['px']; sub=z['subject'].astype(str); mpr=z['mpr'].astype(str); sl=z['slice']
us=np.array(sorted(set(sub.tolist())))
def series(s, mm):
    m=(sub==s)&(mpr==mm)
    return sl[m], px[m].astype(np.float32)
rs=[]
for s in us[:10]:
    i1,a=series(s,'mpr-1'); i2,b=series(s,'mpr-2')
    common=np.intersect1d(i1,i2)
    if len(common)==0: continue
    x=a[np.isin(i1,common)].ravel(); y=b[np.isin(i2,common)].ravel()
    r=np.corrcoef(x,y)[0,1]
    rs.append((s,r,len(common)))
for s,r,k in rs: print(f'  {s} r={r:.3f} over {k} matched slice indices')
print('range %.3f to %.3f over %d subjects' % (min(r for _,r,_ in rs), max(r for _,r,_ in rs), len(rs)))
nser=collections.Counter()
for s in us: nser[len(set(mpr[sub==s].tolist()))]+=1
print('series per subject:', dict(sorted(nser.items())))
print('total slices', len(px), '| distinct (subject,slice) positions', len(set(zip(sub.tolist(), sl.tolist()))))
