
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
D = _root("dallas")
# --- end shim ---

import numpy as np, glob, os, time, json, hashlib
from scipy import ndimage as ndi
from scipy.optimize import minimize

os.makedirs(D+'/feat_t2',exist_ok=True)
blk=sorted(glob.glob(D+'/blk_t2/*.npy'))
def norm_vol(v):
    nz=v>0
    if nz.sum()==0: return v
    return v/max(v[nz].mean(),1e-6)
def apply(v,p,shape):
    A=np.array(p[:9],np.float32).reshape(3,3); t=np.array(p[9:12],np.float32)
    c=np.array(shape,np.float32)/2.
    return ndi.affine_transform(v,A,offset=c+t-A@c,output_shape=shape,order=1,mode='constant',cval=0.)
def ncc(x,y):
    x=x-x.mean(); y=y-y.mean()
    return -(x*y).sum()/(np.sqrt((x*x).sum()*(y*y).sum())+1e-9)
# template from wave1 blocks
w1=[f for f in blk if 'ses-wave1' in f]
T=None
if not os.path.exists(D+'/work/template_t2.npy'):
    vols=[norm_vol(np.load(f)) for f in w1]
    T=np.mean(vols,axis=0); np.save(D+'/work/template_t2.npy',T)
else: T=np.load(D+'/work/template_t2.npy')
T=T/np.maximum(T[T>0].mean(),1e-6)
Tc=T[::2,::2,::2]
t0=time.time(); done=0
qcf=open(D+'/work/reg_qc_t2.jsonl','a')
for f in blk:
    b=os.path.basename(f)
    out=D+'/feat_t2/'+b
    if os.path.exists(out): continue
    if time.time()-t0>95: break
    v=norm_vol(np.load(f))
    small=v[::2,::2,::2]
    fobj=lambda p: ncc(apply(small,p,small.shape),Tc)
    p0=[1,0,0,0,1,0,0,0,1,0,0,0]
    r=minimize(fobj,p0,method='Powell',options={'maxiter':60,'xtol':2e-3,'ftol':1e-5})
    vr=apply(v,r.x,v.shape)
    np.save(out,vr.astype(np.float32)); done+=1
    qcf.write(json.dumps({'file':b,'ncc0':float(-fobj(p0)),'ncc1':float(-r.fun),'p':[float(x) for x in r.x]})+'\n')
qcf.close()
tot=len(glob.glob(D+'/feat_t2/*.npy'))
print('refined',done,'total',tot,'of',len(blk),'%.1fs'%(time.time()-t0))
