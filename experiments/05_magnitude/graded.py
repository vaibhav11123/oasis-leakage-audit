
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
OAS = _root("wrong_label")
EXP = OAS + "/export"
# --- end shim ---

import numpy as np, pandas as pd, json, os
from scipy.optimize import minimize
from scipy.stats import pearsonr
S=pd.read_parquet(OAS+'/sessions.parquet')
def bn(p): return os.path.basename(p).replace('.nii.gz','')
def vols(r):
    pl=json.loads(r) if isinstance(r,str) else list(r); return sorted(pl,key=lambda p:int(p.split('mpr-')[-1].split('_')[0]))
doc=S[(S.cdr.isin([0.0,0.5]))&(S.n_raw_mprage_scans>=3)].copy()
doc['v']=doc.raw_mprage_paths.apply(lambda r:[bn(x) for x in vols(r)]); idx=doc.set_index('subject_id')
R=pd.read_csv(OAS+'/out/rule_per_subject.csv'); subs=list(dict.fromkeys(R.subject))
V=lambda b: np.load(OAS+'/feat/'+b+'.npy').astype(np.float32).ravel()
A=np.stack([V(idx.loc[s].v[0]) for s in subs]); B=np.stack([V(idx.loc[s].v[1]) for s in subs]); E=np.stack([V(idx.loc[s].v[-1]) for s in subs])
# genuinely out-of-space: 8x8 thumbnail per slice, unstandardised, cosine
def thumb(M):
    x=M.reshape(len(M),16,32,32).reshape(len(M),16,4,8,4,8).mean((2,4))
    return x.reshape(len(M),-1)
tA,tB,tE=thumb(A),thumb(B),thumb(E)
cos=lambda x,y:(x*y).sum(1)/(np.linalg.norm(x,axis=1)*np.linalg.norm(y,axis=1)+1e-12)
hA,hB=cos(tA,tE),cos(tB,tE)
out={}
# attach per-row: wrong acquisition A or B
si={s:i for i,s in enumerate(subs)}
R['thumb_sim_wrong']=[hB[si[s]] if w=='B' else hA[si[s]] for s,w in zip(R.subject,R.wrong_acquisition)]
R['thumb_sim_other']=[hA[si[s]] if w=='B' else hB[si[s]] for s,w in zip(R.subject,R.wrong_acquisition)]
R['thumb_rule']=R.thumb_sim_wrong>R.thumb_sim_other
t=R.flipped.values
def st(p):
    tp=((t)&(p)).sum(); fn=((t)&(~p)).sum(); fp=((~t)&(p)).sum(); tn=((~t)&(~p)).sum()
    return dict(acc=float((t==p).mean()),sens=float(tp/max(1,tp+fn)),spec=float(tn/max(1,tn+fp)))
rng=np.random.default_rng(9); o={}
for c in ['thumb_rule','rule']:
    p=R[c].values.astype(bool); s=st(p); s['perm_p']=float(np.mean([ (t==rng.permutation(p)).mean()>=s['acc'] for _ in range(2000)])); o[c]=s
    print(c,s)
# graded models
gap=np.abs(R.thumb_sim_wrong-R.thumb_sim_other).values
sd=(R.thumb_sim_wrong-R.thumb_sim_other).values
def fit(x,y):
    X=np.column_stack([np.ones_like(x),x])
    f=lambda w: -np.mean(y*np.log(1e-9+1/(1+np.exp(-X@w)))+(1-y)*np.log(1e-9+1-1/(1+np.exp(-X@w))))
    w=minimize(f,np.zeros(2),method='BFGS').x
    p=1/(1+np.exp(-X@w)); return w,p
y=R.flipped.values.astype(float)
for nm,x in [('gap',gap),('signed',sd)]:
    w,p=fit(x,y); brier=float(np.mean((p-y)**2)); corr=pearsonr(x,y)
    print(f'{nm}: coef {w[1]:+.3f} intercept {w[0]:+.3f} brier {brier:.4f} pearson r={corr[0]:+.3f} p={corr[1]:.4f}')
    q=pd.qcut(x,10,duplicates='drop'); d=pd.DataFrame({'x':x,'y':y,'p':p}).groupby(q,observed=True).agg(n=('y','size'),flip=('y','mean'),pred=('p','mean'),xmid=('x','mean'))
    print(d.round(3).to_string())
    out[f'graded_{nm}']=dict(coef=float(w[1]),intercept=float(w[0]),brier=brier,pearson=[float(corr[0]),float(corr[1])],
                             bins=d.reset_index(drop=True).to_dict('records'))
json.dump(out,open(OAS+'/out/results_graded.json','w'),indent=1,default=str)
