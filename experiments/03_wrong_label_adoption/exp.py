
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
OAS = _root("wrong_label")
EXP = OAS + "/export"
# --- end shim ---

import numpy as np, pandas as pd, json, os, itertools
from scipy.optimize import minimize
from scipy.stats import norm
rng=np.random.default_rng(0)
S=pd.read_parquet(OAS+'/sessions.parquet')
FEAT=OAS+'/feat/'
def bn(p): return os.path.basename(p).replace('.nii.gz','')
def vols(r):
    import json as j
    pl=j.loads(r) if isinstance(r,str) else list(r)
    return sorted(pl,key=lambda p:int(p.split('mpr-')[-1].split('_')[0]))
def vec(b): return np.load(FEAT+b+'.npy').astype(np.float32).ravel()

doc=S[(S.cdr.isin([0.0,0.5]))&(S.n_raw_mprage_scans>=3)].copy()
doc['vlist']=doc.raw_mprage_paths.apply(vols)
doc['train_v']=doc.vlist.apply(lambda v:[bn(x) for x in v[:2]])
doc['eval_v']=doc.vlist.apply(lambda v:bn(v[-1]))
doc['y']=(doc.cdr==0.5).astype(int)
print('cohort',len(doc),'cdr0',(doc.y==0).sum(),'cdr0.5',(doc.y==1).sum())

# ---- pairing: same sex, nearest age, one-to-one, disjoint
imp=doc[doc.y==1].sort_values('age'); ctl=doc[doc.y==0]
used=set(); pairs=[]
for _,r in imp.iterrows():
    cand=ctl[(ctl.sex==r.sex)&(~ctl.subject_id.isin(used))]
    if len(cand)==0: cand=ctl[~ctl.subject_id.isin(used)]
    j=(cand.age-r.age).abs().idxmin()
    used.add(cand.loc[j,'subject_id']); pairs.append((r.subject_id,cand.loc[j,'subject_id']))
pset=[x for p in pairs for x in p]
assert len(pset)==len(set(pset)), 'pairs not disjoint'
print('pairs',len(pairs),'disjoint OK; subjects in pairs',len(pset))
unpaired=ctl[~ctl.subject_id.isin(used)]
print('unpaired controls (donor + arm4 pool)',len(unpaired))
pd.DataFrame(pairs,columns=['cdr05_subject','cdr0_subject']).to_csv(OAS+'/out/pairs.csv',index=False)

# ---- features
idx=doc.set_index('subject_id')
V={}; 
for _,r in doc.iterrows():
    for b in r.train_v+[r.eval_v]: V[b]=vec(b)
Xtr_all=np.stack([V[b] for _,r in doc.iterrows() for b in r.train_v])
print('feature matrix',Xtr_all.shape)

# ---- donor assignment (unpaired controls, same sex nearest age, reuse allowed)
donor={}
for sid in pset:
    r=idx.loc[sid]
    cand=unpaired[unpaired.sex==r.sex]
    if len(cand)==0: cand=unpaired
    donor[sid]=cand.loc[(cand.age-r.age).abs().idxmin(),'subject_id']
print('donor assignments',len(donor),'distinct donors',len(set(donor.values())))

def build(arm):
    rows=[]
    for _,r in doc.iterrows():
        sid=r.subject_id; y=r.y; vs=r.train_v
        if arm=='correct': lab=[y,y]
        elif arm=='swapped':
            lab=[1-y]*2 if sid in pset else [y,y]
        elif arm=='donor':
            if sid in pset:
                d=idx.loc[donor[sid]]; vs=d.train_v; lab=[y,y]
            else: lab=[y,y]
        elif arm=='arm3m':
            lab=[1-y]*2 if sid in SET3M else [y,y]
        elif arm=='unrelated':
            lab=[1-y]*2 if (sid in USET) else [y,y]
        for b,l in zip(vs,lab): rows.append((sid,b,l))
    return rows
SET3M=set(); USET=set(unpaired.subject_id)
def make_3m(seed):
    r=np.random.default_rng(seed); return set(r.choice(pset,65,replace=False))

def fit_readouts(X,y,seed=0):
    out={}
    mu=X.mean(0); sd=X.std(0)+1e-6; Z=(X-mu)/sd
    # 1-NN / 5-NN in standardized space (cosine)
    Zn=Z/ (np.linalg.norm(Z,axis=1,keepdims=True)+1e-9)
    out['_knn']=(Zn,y)
    # PCA
    U,s,Vt=np.linalg.svd(Z-Z.mean(0),full_matrices=False)
    k=min(64,len(s)); P=Vt[:k].T; sc=s[:k]/np.sqrt(len(Z))
    Xp=((Z-Z.mean(0))@P)/sc
    out['_pca']=(P,sc,Z.mean(0))
    # centroid
    c0=Xp[y==0].mean(0); c1=Xp[y==1].mean(0)
    out['centroid']=(c0,c1)
    # logistic
    def nll(w):
        z=Xp@w[1:]+w[0]; p=1/(1+np.exp(-np.clip(z,-30,30)))
        return -np.mean(y*np.log(p+1e-9)+(1-y)*np.log(1-p+1e-9))+1e-3*np.sum(w[1:]**2)
    w=minimize(nll,np.zeros(Xp.shape[1]+1),method='L-BFGS-B').x
    out['logistic']=w
    # MLP
    W1=np.random.default_rng(seed).normal(0,1/np.sqrt(Xp.shape[1]),(Xp.shape[1],64))
    b1=np.zeros(64); W2=np.random.default_rng(seed+1).normal(0,1/np.sqrt(64),(64,1)); b2=np.zeros(1)
    params=[W1,b1,W2,b2]; m=[np.zeros_like(p) for p in params]; v=[np.zeros_like(p) for p in params]
    lr=1e-2
    for t in range(1,401):
        h=np.tanh(Xp@W1+b1); z=h@W2+b2; p=1/(1+np.exp(-np.clip(z,-30,30))).ravel()
        dz=(p-y)[:,None]/len(y); dW2=h.T@dz+1e-3*W2; db2=dz.sum(0)
        dh=dz@W2.T*(1-h**2); dW1=Xp.T@dh+1e-3*W1; db1=dh.sum(0)
        g=[dW1,db1,dW2,db2]
        for i in range(4):
            m[i]=0.9*m[i]+0.1*g[i]; v[i]=0.999*v[i]+0.001*g[i]**2
            params[i]-=lr*(m[i]/(1-0.9**t))/(np.sqrt(v[i]/(1-0.999**t))+1e-8)
        W1,b1,W2,b2=params
    out['mlp']=(W1,b1,W2,b2)
    return out

def score(model,X):
    Z=(X-model['_pca'][2])/1.0  # placeholder unused
def predict(model,X):
    mu=model['_mu']; sd=model['_sd']; Z=(X-mu)/sd
    P,sc,zm=model['_pca']; Xp=((Z-zm)@P)/sc
    res={}
    Zn=Z/(np.linalg.norm(Z,axis=1,keepdims=True)+1e-9)
    Zn_tr, y_tr = model['_knn']
    sim=Zn@Zn_tr.T
    for k in (1,5):
        top=np.argsort(-sim,axis=1)[:,:k]
        res[f'{k}nn']=y_tr[top].mean(1)
    c0,c1=model['centroid']
    d0=((Xp-c0)**2).sum(1); d1=((Xp-c1)**2).sum(1)
    res['centroid']=1/(1+np.exp(-(d0-d1)/ (np.median(np.abs(d0-d1))+1e-9) *2))
    w=model['logistic']; res['logistic']=1/(1+np.exp(-np.clip(Xp@w[1:]+w[0],-30,30)))
    W1,b1,W2,b2=model['mlp']; res['mlp']=(1/(1+np.exp(-np.clip(np.tanh(Xp@W1+b1)@W2+b2,-30,30)))).ravel()
    return res

def run_arm(rows,seeds=(0,)):
    subj=np.array([r[0] for r in rows]); B=np.array([r[1] for r in rows]); y=np.array([r[2] for r in rows],float)
    X=np.stack([V[b] for b in B])
    models=[]
    for sd in seeds:
        m=fit_readouts(X,y,seed=sd); m['_mu']=X.mean(0); m['_sd']=X.std(0)+1e-6
        # refit internals with mu/sd consistent
        Z=(X-m['_mu'])/m['_sd']
        m['_knn']=(Z/(np.linalg.norm(Z,axis=1,keepdims=True)+1e-9), y)
        U,s,Vt=np.linalg.svd(Z-Z.mean(0),full_matrices=False); k=min(64,len(s))
        m['_pca']=(Vt[:k].T, s[:k]/np.sqrt(len(Z)), Z.mean(0))
        models.append(m)
    Xe=np.stack([V[idx.loc[s].eval_v] for s in pset])
    preds={}
    for m in models:
        pr=predict(m,Xe)
        for k,v in pr.items(): preds.setdefault(k,[]).append(v)
    return {k:np.mean(v,0) for k,v in preds.items()}

arms={}
SET3M=make_3m(7)
for a in ['donor','correct','swapped','arm3m','unrelated']:
    arms[a]=run_arm(build(a))
    print('arm done',a)

ys=np.array([idx.loc[s].y for s in pset],float)
partner={a:b for a,b in pairs}; partner.update({b:a for a,b in pairs})
sign=np.where(ys==0,1.0,-1.0)  # movement toward wrong label sign
res={}
for k in arms['correct']:
    p={a:arms[a][k] for a in arms}
    d23=sign*(p['swapped']-p['correct'])
    d12=(np.where(ys==1,1.0,-1.0))*(p['correct']-p['donor'])
    d42=sign*(p['unrelated']-p['correct'])
    sub3m=np.array([s in SET3M for s in pset])
    d3m=sign[sub3m]*(p['arm3m'][sub3m]-p['correct'][sub3m])
    def boot(x,n=2000):
        r=np.random.default_rng(1); bs=[r.choice(x,len(x)).mean() for _ in range(n)]
        return float(np.percentile(bs,2.5)),float(np.percentile(bs,97.5))
    res[k]=dict(m23=float(d23.mean()),m23_ci=boot(d23),m12=float(d12.mean()),m12_ci=boot(d12),
                m42=float(d42.mean()),m42_ci=boot(d42),m3m=float(d3m.mean()),m3m_ci=boot(d3m),
                acc2=float(((p['correct']>0.5)==ys).mean()),acc3=float(((p['swapped']>0.5)==ys).mean()),
                acc1=float(((p['donor']>0.5)==ys).mean()),acc4=float(((p['unrelated']>0.5)==ys).mean()),
                moved_to_wrong=float(((p['swapped']>0.5)!=(ys>0.5)).mean()))
    print(k, {kk:(round(vv,3) if isinstance(vv,float) else [round(x,3) for x in vv]) for kk,vv in res[k].items()})
json.dump(res,open(OAS+'/out/results_arms.json','w'),indent=1)
df=pd.DataFrame({'subject':pset,'y':ys,'partner':[partner[s] for s in pset]})
for a in arms:
    for k in arms[a]: df[f'{a}_{k}']=arms[a][k]
df.to_csv(OAS+'/out/scores_per_subject.csv',index=False)
print('wrote per-subject scores', df.shape)
