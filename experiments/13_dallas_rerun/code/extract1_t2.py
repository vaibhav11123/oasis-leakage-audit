
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
D = _root("dallas")
# --- end shim ---

import numpy as np, nibabel as nib, glob, os, sys, time, json
from nibabel.processing import resample_from_to
from scipy import ndimage as ndi

os.makedirs(D+'/blk_t2',exist_ok=True)
GRID=(176,208,176)
def world_aff():
    a=np.diag([1.,1.,1.,1.]); a[0,3]=-88; a[1,3]=-104; a[2,3]=-88; return a
def headmask(a):
    mx=np.percentile(a[a>0],99.5)
    m=a>0.10*mx
    m=ndi.binary_closing(m,np.ones((3,3,3)),iterations=2)
    m=ndi.binary_fill_holes(m)
    lab,n=ndi.label(m); sizes=ndi.sum(m,lab,range(1,n+1)); m=lab==(1+int(np.argmax(sizes)))
    return m
def block(a,f=4):
    s=(a.shape[0]//f*f,a.shape[1]//f*f,a.shape[2]//f*f)
    return a[:s[0],:s[1],:s[2]].reshape(s[0]//f,f,s[1]//f,f,s[2]//f,f).mean(axis=(1,3,5))
files=sorted(glob.glob(D+'/nii/*T2w.nii.gz'))
t0=time.time(); done=0
for f in files:
    b=os.path.basename(f).replace('.nii.gz','')
    out=D+'/blk_t2/'+b+'.npy'
    if os.path.exists(out): continue
    if time.time()-t0>95: break
    im=nib.load(f)
    r=resample_from_to(im,nib.Nifti1Image(np.zeros(GRID,np.float32),world_aff()),order=1)
    a=np.asarray(r.dataobj,dtype=np.float32)
    m=headmask(a); a=a*m
    np.save(out,block(a).astype(np.float32)); done+=1
tot=len(glob.glob(D+'/blk_t2/*.npy'))
print('processed',done,'total',tot,'of',len(files),'%.1fs'%(time.time()-t0))
