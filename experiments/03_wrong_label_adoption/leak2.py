
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
OAS = _root("wrong_label")
EXP = OAS + "/export"
# --- end shim ---

import numpy as np, pandas as pd, json, os
S=pd.read_parquet(OAS+'/sessions.parquet')
def bn(p): return os.path.basename(p).replace('.nii.gz','')
def vols(r):
    pl=json.loads(r) if isinstance(r,str) else list(r); return sorted(pl,key=lambda p:int(p.split('mpr-')[-1].split('_')[0]))
doc=S[(S.cdr.isin([0.0,0.5]))&(S.n_raw_mprage_scans>=3)]
X=[];y=[];sid=[]
for _,r in doc.iterrows():
    for p in r.vlist if 'vlist' in r else [bn(x) for x in vols(r.raw_mprage_paths)]:
        b=bn(p) if p.endswith('.nii.gz') else p
        f=np.load(OAS+'/feat/'+b+'.npy').astype(np.float32)[::2]
        for i in range(f.shape[0]): X.append(f[i].ravel()); y.append(int(r.cdr==0.5)); sid.append(r.subject_id)
X=np.stack(X); y=np.array(y); sid=np.array(sid); print('slices',X.shape,'subjects',len(set(sid)))
def fit(Xtr,ytr,Xte,seed=0,ep=150):
    r=np.random.default_rng(seed); mu=Xtr.mean(0); sd=Xtr.std(0)+1e-6; A=(Xtr-mu)/sd; B=(Xte-mu)/sd
    W1=r.normal(0,1/np.sqrt(A.shape[1]),(A.shape[1],32)); b1=np.zeros(32); W2=r.normal(0,1/np.sqrt(32),(32,1)); b2=np.zeros(1)
    P=[W1,b1,W2,b2]; m=[np.zeros_like(q) for q in P]; v=[np.zeros_like(q) for q in P]
    for t in range(1,ep+1):
        h=np.tanh(A@W1+b1); p=1/(1+np.exp(-np.clip(h@W2+b2,-30,30))).ravel()
        dz=(p-ytr)[:,None]/len(ytr); g2=h.T@dz+1e-3*W2; gb2=dz.sum(0); dh=dz@W2.T*(1-h**2)
        g1=A.T@dh+1e-3*W1; gb1=dh.sum(0)
        for i,g in enumerate([g1,gb1,g2,gb2]):
            m[i]=0.9*m[i]+0.1*g; v[i]=0.999*v[i]+0.001*g**2; P[i]-=1e-2*(m[i]/(1-0.9**t))/(np.sqrt(v[i]/(1-0.999**t))+1e-8)
        W1,b1,W2,b2=P
    return (1/(1+np.exp(-np.clip(np.tanh(B@W1+b1)@W2+b2,-30,30)))).ravel()
def met(yt,pr):
    prd=(pr>0.5).astype(int); rec=[(prd[yt==c]==c).mean() for c in (0,1)]
    return dict(acc=float((prd==yt).mean()),ba=float(np.mean(rec)),rec0=float(rec[0]),rec1=float(rec[1]))
res={}
subs=np.array(sorted(set(sid))); ysub=np.array([y[sid==s][0] for s in subs])
for name in ['naive','grouped']:
    acc=[]
    for rep in range(2):
        if name=='naive': te=np.random.default_rng(3+rep).random(len(y))<0.2
        else:
            r2=np.random.default_rng(100+rep); t=set()
            for c in (0,1):
                ss=subs[ysub==c]; t|=set(r2.choice(ss,int(round(0.2*len(ss))),replace=False))
            te=np.array([s in t for s in sid])
        leak=len(set(sid[te])&set(sid[~te]))/len(set(sid[te]))
        m=met(y[te],fit(X[~te],y[~te].astype(float),X[te],seed=rep)); m['frac_test_subjects_in_training']=float(leak); acc.append(m)
    res[name]={k:float(np.mean([a[k] for a in acc])) for k in acc[0]}
for k,v in res.items(): print(k,{a:round(b,3) for a,b in v.items()})
json.dump(res,open(OAS+'/out/results_leak.json','w'),indent=1)
