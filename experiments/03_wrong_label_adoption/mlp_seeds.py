
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
OAS = _root("wrong_label")
EXP = OAS + "/export"
# --- end shim ---

import numpy as np, pandas as pd, json, os
src=open(_os.path.join(_HERE, 'exp2.py')).read().split("A1,_=run(")[0]
exec(src)
SET3M=set(np.random.default_rng(7).choice(pset,65,replace=False))
ys=np.array([idx.loc[s].y for s in pset]); sign=np.where(ys==0,1.0,-1.0); sub3=np.array([s in SET3M for s in pset])
Xe=np.stack([V[idx.loc[s].v[-1]] for s in pset])
def mlp_fit(X,y,seed,epochs=400):
    mu=X.mean(0); sd=X.std(0)+1e-6; Z=(X-mu)/sd
    U,s,Vt=np.linalg.svd(Z-Z.mean(0),full_matrices=False); k=min(64,len(s)); P=Vt[:k].T; sc=s[:k]/np.sqrt(len(Z)); zm=Z.mean(0)
    Xp=((Z-zm)@P)/sc; Xpe=((Xe-mu)/sd-zm)@P/sc
    r=np.random.default_rng(seed); W1=r.normal(0,1/np.sqrt(Xp.shape[1]),(Xp.shape[1],64)); b1=np.zeros(64)
    W2=r.normal(0,1/np.sqrt(64),(64,1)); b2=np.zeros(1)
    Pa=[W1,b1,W2,b2]; m=[np.zeros_like(q) for q in Pa]; v=[np.zeros_like(q) for q in Pa]
    for t in range(1,epochs+1):
        h=np.tanh(Xp@W1+b1); p=1/(1+np.exp(-np.clip(h@W2+b2,-30,30))).ravel()
        dz=(p-y)[:,None]/len(y); g2=h.T@dz+1e-3*W2; gb2=dz.sum(0); dh=dz@W2.T*(1-h**2)
        g1=Xp.T@dh+1e-3*W1; gb1=dh.sum(0)
        for i,g in enumerate([g1,gb1,g2,gb2]):
            m[i]=0.9*m[i]+0.1*g; v[i]=0.999*v[i]+0.001*g**2
            Pa[i]-=1e-2*(m[i]/(1-0.9**t))/(np.sqrt(v[i]/(1-0.999**t))+1e-8)
        W1,b1,W2,b2=Pa
    return (1/(1+np.exp(-np.clip(np.tanh(Xpe@W1+b1)@W2+b2,-30,30)))).ravel()
def arm_xy(arm):
    rows=[]
    for s in doc.subject_id:
        y=idx.loc[s].y; vs=idx.loc[s].v[:2]; lab=[y,y]
        if arm=='arm3m' and s in SET3M: lab=[1-y]*2
        if arm=='unrelated' and s in USET: lab=[1-y]*2
        for b,l in zip(vs,lab): rows.append((b,l))
    return np.stack([V[b] for b,_ in rows]), np.array([l for _,l in rows],float)
P={}
for arm in ['correct','arm3m','unrelated']:
    X,y=arm_xy(arm); P[arm]=[]
    for sd_ in range(5):
        P[arm].append(mlp_fit(X,y,sd_))
        print(arm,'seed',sd_,'acc %.3f'%float(np.mean((P[arm][-1]>0.5)==(ys>0.5))),flush=True)
    np.save(f'{OAS}/out/mlp_{arm}_5seeds.npy',np.stack(P[arm]))
rows=[]
for i in range(5):
    c,a,u=P['correct'][i],P['arm3m'][i],P['unrelated'][i]
    d3=sign*(a-c); d42=sign*(u-c)
    rows.append(dict(seed=i,acc_correct=float(np.mean((c>0.5)==(ys>0.5))),transfer=float((d3[sub3]-d42[sub3]).mean()),
                     adopt_t=float(np.mean((a[sub3]>0.5)!=(ys[sub3]>0.5))),adopt_u=float(np.mean((a[~sub3]>0.5)!=(ys[~sub3]>0.5)))))
D=pd.DataFrame(rows); print(D.round(3).to_string(index=False))
print('mean',D.drop(columns='seed').mean().round(4).to_dict())
print('sd  ',D.drop(columns='seed').std().round(4).to_dict())
print('range acc %.3f-%.3f transfer %.3f-%.3f'%(D.acc_correct.min(),D.acc_correct.max(),D.transfer.min(),D.transfer.max()))
D.to_csv(OAS+'/out/mlp_5seeds.csv',index=False)
json.dump(dict(per_seed=rows,mean=D.drop(columns='seed').mean().to_dict(),sd=D.drop(columns='seed').std().to_dict()),open(OAS+'/out/results_mlp_5seeds.json','w'),indent=1)
