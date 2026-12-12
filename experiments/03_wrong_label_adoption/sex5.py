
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
doc=S[(S.cdr.isin([0.0,0.5]))&(S.n_raw_mprage_scans>=3)].copy()
doc['v']=doc.raw_mprage_paths.apply(lambda r:[bn(x) for x in vols(r)])
doc['y']=(doc.sex=='F').astype(int); idx=doc.set_index('subject_id')
print('cohort',len(doc),'M',int((doc.y==0).sum()),'F',int((doc.y==1).sum()),'base F %.3f'%doc.y.mean())
minor=doc[doc.y==0].sort_values('age'); major=doc[doc.y==1]
used=set(); pairs=[]
for _,r in minor.iterrows():
    c=major[(~major.subject_id.isin(used))]
    j=(c.age-r.age).abs().idxmin(); used.add(c.loc[j,'subject_id']); pairs.append((r.subject_id,c.loc[j,'subject_id']))
pset=[x for p in pairs for x in p]
print('pairs',len(pairs),'eval subjects',len(pset),'disjoint',len(set(pset))==len(pset))
unp=major[~major.subject_id.isin(used)]; USET=set(unp.subject_id)
print('unpaired majority',len(unp))
rng=np.random.default_rng(20261212); targ=set(rng.choice(len(pairs),67,replace=False))
TARG=set(); 
for i in sorted(targ): TARG|=set(pairs[i])
print('targeted pairs',len(targ),'targeted subjects',len(TARG))
partner={a:b for a,b in pairs}; partner.update({b:a for a,b in pairs})
V={b:np.load(OAS+'/feat/'+b+'.npy').astype(np.float32).ravel() for s in doc.subject_id for b in idx.loc[s].v}
Xe=np.stack([V[idx.loc[s].v[-1]] for s in pset]); ys=np.array([idx.loc[s].y for s in pset]); sign=np.where(ys==0,1.0,-1.0)
rows=[(s,b) for s in doc.subject_id for b in idx.loc[s].v[:2]]
X=np.stack([V[b] for _,b in rows]); sub=np.array([s for s,_ in rows]); ybase=np.array([idx.loc[s].y for s,_ in rows],float)
from scipy.optimize import minimize
def fitpred(X,y,seed=0):
    mu=X.mean(0); sd=X.std(0)+1e-6; Z=(X-mu)/sd
    Zn=Z/np.linalg.norm(Z,axis=1,keepdims=True)
    U,s,Vt=np.linalg.svd(Z-Z.mean(0),full_matrices=False); k=min(64,len(s)); P=Vt[:k].T; sc=s[:k]/np.sqrt(len(Z)); zm=Z.mean(0)
    Xp=((Z-zm)@P)/sc; c0=Xp[y==0].mean(0); c1=Xp[y==1].mean(0)
    def nll(w):
        p=1/(1+np.exp(-np.clip(Xp@w[1:]+w[0],-30,30)))
        return -np.mean(y*np.log(p+1e-9)+(1-y)*np.log(1-p+1e-9))+1e-3*np.sum(w[1:]**2)
    wl=minimize(nll,np.zeros(Xp.shape[1]+1),method='L-BFGS-B').x
    r=np.random.default_rng(seed); W1=r.normal(0,1/np.sqrt(Xp.shape[1]),(Xp.shape[1],64)); b1=np.zeros(64)
    W2=r.normal(0,1/np.sqrt(64),(64,1)); b2=np.zeros(1); Pa=[W1,b1,W2,b2]
    m=[np.zeros_like(q) for q in Pa]; v=[np.zeros_like(q) for q in Pa]
    for t in range(1,401):
        h=np.tanh(Xp@W1+b1); p=1/(1+np.exp(-np.clip(h@W2+b2,-30,30))).ravel()
        dz=(p-y)[:,None]/len(y); g2=h.T@dz+1e-3*W2; gb2=dz.sum(0); dh=dz@W2.T*(1-h**2)
        g1=Xp.T@dh+1e-3*W1; gb1=dh.sum(0)
        for i,g in enumerate([g1,gb1,g2,gb2]):
            m[i]=0.9*m[i]+0.1*g; v[i]=0.999*v[i]+0.001*g**2
            Pa[i]-=1e-2*(m[i]/(1-0.9**t))/(np.sqrt(v[i]/(1-0.999**t))+1e-8)
        W1,b1,W2,b2=Pa
    Ze=(Xe-mu)/sd; Xpe=((Ze-zm)@P)/sc; out={}
    Zne=Ze/(np.linalg.norm(Ze,axis=1,keepdims=True)+1e-9); sim=Zne@Zn.T
    for kk in (1,5):
        top=np.argsort(-sim,axis=1)[:,:kk]; out[f'{kk}nn']=y[top].mean(1)
    d0=((Xpe-c0)**2).sum(1); d1=((Xpe-c1)**2).sum(1)
    out['centroid']=1/(1+np.exp(-2*(d0-d1)/(np.median(np.abs(d0-d1))+1e-9)))
    out['logistic']=1/(1+np.exp(-np.clip(Xpe@wl[1:]+wl[0],-30,30)))
    out['mlp']=(1/(1+np.exp(-np.clip(np.tanh(Xpe@W1+b1)@W2+b2,-30,30)))).ravel()
    return out
def run(labs):
    y=ybase.copy()
    for i,(s,b) in enumerate(rows):
        if s in labs: y[i]=labs[s]
    ps=[fitpred(X,y,seed=k) for k in (0,1,2,3,4)]
    return {k:np.mean([p[k] for p in ps],0) for k in ps[0]}
A={}
A['correct']=run({})
A['swapped']=run({s:1-idx.loc[s].y for s in TARG})
A['unrelated']=run({s:1-idx.loc[s].y for s in USET})
A['arm3m']=run({s:1-idx.loc[s].y for s in TARG})   # sex panel targets all 67 pairs; kept for symmetry
sub3=np.array([s in TARG for s in pset])
out={}
for k in A['correct']:
    p={a:A[a][k] for a in A}; d3=sign*(p['swapped']-p['correct']); d42=sign*(p['unrelated']-p['correct'])
    out[k]=dict(pull=float((d3[sub3]-d42[sub3]).mean()),person=float(d3[sub3].mean()),control=float(d42[sub3].mean()),
                acc_correct=float(np.mean((p['correct']>0.5)==(ys>0.5))),acc_swapped=float(np.mean((p['swapped']>0.5)==(ys>0.5))),
                adopt_t=float(np.mean((p['swapped'][sub3]>0.5)!=(ys[sub3]>0.5))),adopt_u=float(np.mean((p['swapped'][~sub3]>0.5)!=(ys[~sub3]>0.5))),
                adopt_c=float(np.mean((p['unrelated']>0.5)!=(ys>0.5))),conf_correct=float(np.mean(np.abs(p['correct']-0.5))))
    print(k,{a:round(b,3) for a,b in out[k].items()})
json.dump(dict(design=dict(n=len(doc),male=int((doc.y==0).sum()),female=int((doc.y==1).sum()),pairs=len(pairs),targeted_pairs=len(targ),
  targeted_subjects=len(TARG),unpaired_majority=len(unp),seed=20261212),results=out),open(OAS+'/out/results_sex5.json','w'),indent=1)
