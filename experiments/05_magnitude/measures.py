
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
doc['v']=doc.raw_mprage_paths.apply(lambda r:[bn(x) for x in vols(r)]); idx=doc.set_index('subject_id')
R=pd.read_csv(OAS+'/out/rule_per_subject.csv'); subs=list(dict.fromkeys(R.subject))
V=lambda b: np.load(OAS+'/feat/'+b+'.npy').astype(np.float32).ravel()
A=np.stack([V(idx.loc[s].v[0]) for s in subs]); B=np.stack([V(idx.loc[s].v[1]) for s in subs]); E=np.stack([V(idx.loc[s].v[-1]) for s in subs])
Xtr=np.stack([V(b) for s in doc.subject_id for b in idx.loc[s].v[:2]])
mu=Xtr.mean(0); sd=Xtr.std(0)+1e-6
As,Bs,Es=(A-mu)/sd,(B-mu)/sd,(E-mu)/sd
cos=lambda x,y:(x*y).sum(1)/(np.linalg.norm(x,axis=1)*np.linalg.norm(y,axis=1)+1e-12)
cA,cB=cos(As,Es),cos(Bs,Es); eA=np.linalg.norm(As-Es,axis=1); eB=np.linalg.norm(Bs-Es,axis=1)
rA,rB=cos(A,E),cos(B,E)
U,s,Vt=np.linalg.svd(As-As.mean(0),full_matrices=False); P=Vt[:64].T; zm=As.mean(0)
pA,pB,pE=(As-zm)@P,(Bs-zm)@P,(Es-zm)@P; qA,qB=cos(pA,pE),cos(pB,pE)
prof=lambda M: np.log1p(M.reshape(len(M),16,-1).mean(2))
zc=lambda M:(M-M.mean(1,keepdims=True))/(M.std(1,keepdims=True)+1e-9)
fA,fB,fE=prof(A),prof(B),prof(E); gA=(zc(fA)*zc(fE)).mean(1); gB=(zc(fB)*zc(fE)).mean(1)
def closer(wrong,va,vb,higher_better=True):
    return (vb>va) if wrong=='B' else (va>vb)
rows=[]
for i,s in enumerate(subs):
    for arm,wrong in [('Acorr_Bwrong','B'),('Awrong_Bcorr','A')]:
        rows.append(dict(subject=s,arm=arm,wrong=wrong,
            cos_std=closer(wrong,cA[i],cB[i]), euclid=(eB[i]<eA[i]) if wrong=='B' else (eA[i]<eB[i]),
            cos_raw=closer(wrong,rA[i],rB[i]), cos_pca=closer(wrong,qA[i],qB[i]), profile=closer(wrong,gA[i],gB[i]),
            gap_std=abs(cA[i]-cB[i]), gap_euc=abs(eA[i]-eB[i])))
Mp=pd.DataFrame(rows)
Mp=Mp.rename(columns={'wrong':'wrong_acquisition'})
R=R.merge(Mp,on=['subject','arm','wrong_acquisition'],how='left')
R['margin']=(R.mlp_score-0.5).abs(); R['age']=[idx.loc[s].age for s in R.subject]
votes=R[['euclid','cos_raw','cos_pca','profile']].sum(1)
R['combined']=np.where(votes>=2,True,np.where(votes<=1,False,R['cos_std']))
R.to_csv(OAS+'/out/measures_per_subject.csv',index=False)
t=R.flipped.values
def stats(p):
    tp=((t)&(p)).sum(); fn=((t)&(~p)).sum(); fp=((~t)&(p)).sum(); tn=((~t)&(~p)).sum()
    return dict(acc=float((t==p).mean()),sens=float(tp/max(1,tp+fn)),spec=float(tn/max(1,tn+fp)),tp=int(tp),fn=int(fn),fp=int(fp),tn=int(tn))
rng=np.random.default_rng(5); out={}
for col in ['cos_std','euclid','cos_raw','cos_pca','profile','combined']:
    p=R[col].values.astype(bool); st=stats(p)
    null=[(t==rng.permutation(p)).mean() for _ in range(2000)]
    st['perm_p']=float((np.array(null)>=st['acc']).mean())
    st['errors']=set(np.array([f'{a}|{b}' for a,b in zip(R.subject,R.arm)])[t!=p])
    out[col]=st
    print(f"{col:9s} acc {st['acc']:.3f} sens {st['sens']:.3f} spec {st['spec']:.3f} tp{st['tp']} fn{st['fn']} fp{st['fp']} tn{st['tn']} p={st['perm_p']:.4f}")
base=out['cos_std']['errors']
print('\nerrors (of 280) and overlap with base cosine:')
for c in out:
    e=out[c]['errors']; print(f'  {c:9s} {len(e):3d}  shared {len(e&base):3d}  unique {len(e-base):3d}')
print('union of errors across all six:',len(set().union(*[out[c]['errors'] for c in out])))
json.dump({k:{a:(v if a!='errors' else len(v)) for a,v in out[k].items()} for k in out},open(OAS+'/out/results_measures.json','w'),indent=1)
from scipy.stats import pearsonr
err=(R.flipped.values!=R.cos_std.values).astype(float)
for c in ['gap_std','age','margin']:
    rr,pp=pearsonr(err,R[c].values); print(f'residual vs {c}: r={rr:+.3f} p={pp:.4f}')
# paired difference between the two mixed arms
D=pd.read_csv(OAS+'/out/scores_crossover.csv'); ys=D.label.values; sign=np.where(ys==0,1.0,-1.0)
partner=dict(zip(D.subject_id,D.pair_partner)); sub2i={s:i for i,s in enumerate(D.subject_id)}
pl=[(s,partner[s]) for s in D.subject_id if ys[sub2i[s]]==1]
for k in ['1nn','mlp','logistic','centroid','5nn']:
    d=sign*(D[f'Acorr_Bwrong__{k}'].values-D[f'Awrong_Bcorr__{k}'].values)
    r2=np.random.default_rng(11); bs=[]
    for _ in range(2000):
        pi=r2.integers(0,len(pl),len(pl)); ii=[]
        for j in pi: ii+=[sub2i[pl[j][0]],sub2i[pl[j][1]]]
        bs.append(d[np.array(ii)].mean())
    print(f'paired diff {k}: {d.mean():+.4f} [{np.percentile(bs,2.5):+.4f}, {np.percentile(bs,97.5):+.4f}]  n_nonzero={int((d!=0).sum())}')
