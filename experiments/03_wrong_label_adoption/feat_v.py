
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
OAS = _root("wrong_label")
EXP = OAS + "/export"
# --- end shim ---

import numpy as np, nibabel as nib, glob, os, sys
from scipy.ndimage import zoom
S=16; OUT=32; WIN=160
def vol_feat(path, mode):
    d=np.asanyarray(nib.load(path).dataobj).astype(np.float32)
    z=d.mean(axis=(0,1)); thr=0.25*z.max(); idx=np.where(z>thr)[0]
    if len(idx)<40: idx=np.arange(d.shape[2])
    z0,z1=idx.min(),idx.max(); pos=np.linspace(0.12,0.88,S)
    sl=np.clip(np.round(z0+pos*(z1-z0)).astype(int),0,d.shape[2]-1)
    out=np.zeros((S,OUT,OUT),np.float32)
    for i,k in enumerate(sl):
        s=d[:,:,k]; p99=np.percentile(s,99.5); m=s>0.25*p99
        if m.sum()<500: m=np.ones_like(s,bool)
        ys,xs=np.nonzero(m)
        if mode=='bbox':
            y0,y1b,x0,x1b=ys.min(),ys.max()+1,xs.min(),xs.max()+1
            c=s[y0:y1b,x0:x1b]; mm=m[y0:y1b,x0:x1b]
            f=zoom(c,(OUT/c.shape[0],OUT/c.shape[1]),order=1)
            mu=c[mm].mean() if mm.sum()>50 else max(c.mean(),1e-3)
        else:
            cy,cx=ys.mean(),xs.mean()
            y0=max(0,min(int(round(cy-WIN/2)),s.shape[0]-WIN)); x0=max(0,min(int(round(cx-WIN/2)),s.shape[1]-WIN))
            c=s[y0:y0+WIN,x0:x0+WIN]; mm=m[y0:y0+WIN,x0:x0+WIN]
            f=zoom(c,(OUT/WIN,OUT/WIN),order=1)
            if mode=='masked':
                fm=zoom(mm.astype(np.float32),(OUT/WIN,OUT/WIN),order=0)>0.5
                f=np.where(fm,f,0.0)
            mu=c[mm].mean() if mm.sum()>50 else max(c.mean(),1e-3)
        out[i]=np.log1p(f/max(mu,1e-3))
    return out.astype(np.float16)
mode=sys.argv[1]; n=int(sys.argv[2])
files=sorted(glob.glob(OAS+'/vol/*.nii.gz')); os.makedirs(f'{OAS}/fv_{mode}',exist_ok=True); done=0
for p in files:
    o=f'{OAS}/fv_{mode}/'+os.path.basename(p).replace('.nii.gz','.npy')
    if os.path.exists(o): continue
    np.save(o,vol_feat(p,mode)); done+=1
    if done>=n: break
print(mode,'processed',done,'remaining',len([f for f in files if not os.path.exists(f'{OAS}/fv_{mode}/'+os.path.basename(f).replace('.nii.gz','.npy'))]))
