
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
OAS = _root("wrong_label")
EXP = OAS + "/export"
# --- end shim ---

import numpy as np, pandas as pd, json, os
exec(open(_os.path.join(_HERE, 'exp2.py')).read().split("A1,_=run(")[0])
tr={s:idx.loc[s].v[:2] for s in doc.subject_id}; ev={s:idx.loc[s].v[-1] for s in doc.subject_id}
rows=[(s,b) for s in doc.subject_id for b in tr[s]]
X=np.stack([V[b] for _,b in rows]); ybase=np.array([idx.loc[s].y for s,_ in rows],float)
subj=np.array([s for s,_ in rows]); acq=np.array([0 if b==tr[s][0] else 1 for s,b in rows])
Xe=np.stack([V[ev[s]] for s in pset]); ys=np.array([idx.loc[s].y for s in pset]); sign=np.where(ys==0,1.0,-1.0)
SET65=set(np.random.default_rng(7).choice(pset,65,replace=False))
UN65=list(unp.subject_id)[:65]
def arm(labs):
    y=ybase.copy()
    for i,(s,a) in enumerate(zip(subj,acq)):
        if s in labs and a in labs[s]: y[i]=labs[s][a]
    pred=fitpred(X,y,seed=0)(Xe)
    return pred
A={}
A['both_correct']=arm({})
A['both_wrong']=arm({s:{0:1-ys[i],1:1-ys[i]} for i,s in enumerate(pset)})
A['Acorr_Bwrong']=arm({s:{0:ys[i],1:1-ys[i]} for i,s in enumerate(pset)})
A['Awrong_Bcorr']=arm({s:{0:1-ys[i],1:ys[i]} for i,s in enumerate(pset)})
A['conflict_unrelated']=arm({s:{0:1-idx.loc[s].y} for s in UN65})
# similarity of each training acquisition to eval scan
mu=X.mean(0); sd=X.std(0)+1e-6; Z=(X-mu)/sd; Ze=(Xe-mu)/sd
Zn=Z/np.linalg.norm(Z,axis=1,keepdims=True); Zne=Ze/np.linalg.norm(Ze,axis=1,keepdims=True)
sim=Zne@Zn.T
sA=np.array([sim[i, [j for j,(s,a) in enumerate(zip(subj,acq)) if s==pset[i] and a==0][0]] for i in range(len(pset))])
sB=np.array([sim[i, [j for j,(s,a) in enumerate(zip(subj,acq)) if s==pset[i] and a==1][0]] for i in range(len(pset))])
closerA=sA>sB
print('subjects whose A (mpr-1) is closer to eval than B: %d/140'%closerA.sum())
res={}
for k in A['both_correct']:
    p={a:A[a][k] for a in A}
    m=lambda a: float((sign*(p[a]-p['both_correct'])).mean())
    conf=lambda a: float(np.mean(np.abs(p[a]-0.5)))
    adopt=lambda a: float(np.mean((p[a]>0.5)!=(ys>0.5)))
    # paired bootstrap over pairs for both_wrong and the two mixed arms
    out=dict(both_correct_conf=conf('both_correct'),both_wrong=m('both_wrong'),both_wrong_adopt=adopt('both_wrong'),both_wrong_conf=conf('both_wrong'),
             Acorr_Bwrong=m('Acorr_Bwrong'),Acorr_Bwrong_adopt=adopt('Acorr_Bwrong'),Acorr_Bwrong_conf=conf('Acorr_Bwrong'),
             Awrong_Bcorr=m('Awrong_Bcorr'),Awrong_Bcorr_adopt=adopt('Awrong_Bcorr'),Awrong_Bcorr_conf=conf('Awrong_Bcorr'),
             conflict=m('conflict_unrelated'),conflict_adopt=adopt('conflict_unrelated'),conflict_conf=conf('conflict_unrelated'),
             flipA_whenAcloser=float((sign*(p['Awrong_Bcorr']-p['both_correct']))[closerA].mean()),
             flipA_whenBcloser=float((sign*(p['Awrong_Bcorr']-p['both_correct']))[~closerA].mean()),
             flipB_whenAcloser=float((sign*(p['Acorr_Bwrong']-p['both_correct']))[closerA].mean()),
             flipB_whenBcloser=float((sign*(p['Acorr_Bwrong']-p['both_correct']))[~closerA].mean()),
             n_Acloser=int(closerA.sum()))
    res[k]=out
    print(k, {a:round(b,3) for a,b in out.items()})
# paired intervals over the 70 pairs
partner={a:b for a,b in pairs}; partner.update({b:a for a,b in pairs})
sub2i={s:i for i,s in enumerate(pset)}
pl=[(a,b) for a,b in pairs]
r=np.random.default_rng(11); R=2000
ci={}
for k in A['both_correct']:
    for armname in ['both_wrong','Acorr_Bwrong','Awrong_Bcorr','conflict_unrelated']:
        d=sign*(A[armname][k]-A['both_correct'][k]); bs=[]
        for _ in range(R):
            pi=r.integers(0,len(pl),len(pl)); ii=[]
            for j in pi: ii+=[sub2i[pl[j][0]],sub2i[pl[j][1]]]
            bs.append(d[np.array(ii)].mean())
        ci[f'{k}|{armname}']=[float(d.mean()),float(np.percentile(bs,2.5)),float(np.percentile(bs,97.5))]
json.dump(ci,open(OAS+'/out/results_crossover_ci.json','w'),indent=1)
for kk,v in ci.items(): print(kk, [round(x,3) for x in v])
d=pd.DataFrame({'subject_id':pset,'label':ys.astype(int),'pair_partner':[partner[s] for s in pset]})
for a in A:
    for k in A[a]: d[f'{a}__{k}']=A[a][k]
d.to_csv(OAS+'/out/scores_crossover.csv',index=False)
json.dump(res,open(OAS+'/out/results_crossover.json','w'),indent=1)
