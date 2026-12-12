
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
OAS = _root("wrong_label")
EXP = OAS + "/export"
# --- end shim ---

import numpy as np, pandas as pd, json, os
d=pd.read_csv(OAS+'/out/scores_crossover.csv'); S=pd.read_parquet(OAS+'/sessions.parquet')
def bn(p): return os.path.basename(p).replace('.nii.gz','')
def vols(r):
    pl=json.loads(r) if isinstance(r,str) else list(r); return sorted(pl,key=lambda p:int(p.split('mpr-')[-1].split('_')[0]))
doc=S[(S.cdr.isin([0.0,0.5]))&(S.n_raw_mprage_scans>=3)].copy()
doc['v']=doc.raw_mprage_paths.apply(lambda r:[bn(x) for x in vols(r)]); idx=doc.set_index('subject_id')
V=lambda b: np.load(OAS+'/feat/'+b+'.npy').astype(np.float32).ravel()
subs=list(d.subject_id)
trA=np.stack([V(idx.loc[s].v[0]) for s in subs]); trB=np.stack([V(idx.loc[s].v[1]) for s in subs]); ev=np.stack([V(idx.loc[s].v[-1]) for s in subs])
X=np.vstack([trA,trB,ev]); mu=X.mean(0); sd=X.std(0)+1e-6; Z=(X-mu)/sd; Z/=np.linalg.norm(Z,axis=1,keepdims=True)
n=len(subs); sA=(Z[:n]*Z[2*n:]).sum(1); sB=(Z[n:2*n]*Z[2*n:]).sum(1)
rows=[]
for i,s in enumerate(subs):
    y=d.label[i]; wrong=1-y
    for arm,wrongacq,simwrong,simother in [('Acorr_Bwrong','B',sB[i],sA[i]),('Awrong_Bcorr','A',sA[i],sB[i])]:
        pred=d[f'{arm}__mlp'][i]; fl=(pred>0.5)==(wrong>0.5)
        rows.append(dict(subject=s,label=y,arm=arm,wrong_acquisition=wrongacq,sim_wrong=simwrong,sim_other=simother,
                         mlp_score=pred,flipped=bool(fl),rule=bool(simwrong>simother),
                         nn_score=d[f'{arm}__1nn'][i],nn_flipped=bool(((d[f'{arm}__1nn'][i]>0.5)==(wrong>0.5)))))
R=pd.DataFrame(rows); R.to_csv(OAS+'/out/rule_per_subject.csv',index=False)
def mets(r,model='mlp'):
    t=r[model+'_flipped' if model!='mlp' else 'flipped'].values; p=r.rule.values
    acc=(t==p).mean(); tp=((t)&(p)).sum(); fn=((t)&(~p)).sum(); fp=((~t)&(p)).sum(); tn=((~t)&(~p)).sum()
    sens=tp/max(1,tp+fn); spec=tn/max(1,tn+fp)
    return dict(n=len(r),acc=float(acc),sens=float(sens),spec=float(spec),tp=int(tp),fn=int(fn),fp=int(fp),tn=int(tn),base=float(t.mean()))
out={'mlp':mets(R,'mlp'),'1nn':mets(R,'nn')}
rng=np.random.default_rng(5); null=[]
t=R.flipped.values; p=R.rule.values
for _ in range(2000): null.append((t==rng.permutation(p)).mean())
out['perm_p']=float((np.array(null)>=out['mlp']['acc']).mean())
for k in ['mlp','1nn']: print(k,out[k])
print('permutation p (2000 draws):',out['perm_p'])
# direction of errors
e=R[R.flipped!=R.rule]
print('errors: predicted flip but none %d, predicted none but flipped %d'%(int(((~e.flipped)&e.rule).sum()),int((e.flipped&(~e.rule)).sum())))
print('flip rate overall %.3f; rule-positive rate %.3f'%(R.flipped.mean(),R.rule.mean()))
json.dump(out,open(OAS+'/out/results_rule.json','w'),indent=1)
