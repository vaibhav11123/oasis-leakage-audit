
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
doc['v']=doc.raw_mprage_paths.apply(lambda r:[bn(x) for x in vols(r)]); doc['y']=(doc.cdr==0.5).astype(int); idx=doc.set_index('subject_id')
imp=doc[doc.y==1].sort_values('age'); ctl=doc[doc.y==0]; used=set(); pairs=[]
for _,r in imp.iterrows():
    c=ctl[(ctl.sex==r.sex)&(~ctl.subject_id.isin(used))]
    if not len(c): c=ctl[~ctl.subject_id.isin(used)]
    j=(c.age-r.age).abs().idxmin(); used.add(c.loc[j,'subject_id']); pairs.append((r.subject_id,c.loc[j,'subject_id']))
pset=[x for p in pairs for x in p]; partner={a:b for a,b in pairs}; partner.update({b:a for a,b in pairs})
sw=pd.read_csv(OAS+'/out/label_swaps.csv'); SET3M=set(sw[sw.arm=='arm3m'].subject_id); USET=set(sw[sw.arm=='unrelated'].subject_id)
# 1. main panel long
D=pd.read_csv(OAS+'/out/scores_per_subject.csv'); rows=[]
for r in D.itertuples():
    y=int(r.label)
    for arm in ['donor','correct','swapped','arm3m','unrelated']:
        for k in ['1nn','5nn','centroid','logistic','mlp']:
            sc=float(getattr(r,f'{arm}__{k}'))
            la=y
            if arm=='swapped': la=1-y
            if arm=='arm3m': la=1-y if r.subject_id in SET3M else y
            if arm=='unrelated': la=y
            rows.append(dict(readout=k,subject_id=r.subject_id,pair_partner=r.pair_partner,age=r.age,sex=r.sex,
                             label_recorded=y,arm=arm,label_assigned=la,score=sc,predicted_label=int(sc>0.5),
                             realised_flip=int(int(sc>0.5)!=y),targeted_65=int(r.subject_id in SET3M)))
M=pd.DataFrame(rows); M.to_csv(EXP+'/1_main_panel_per_subject.csv',index=False)
# 2. crossover long
C=pd.read_csv(OAS+'/out/scores_crossover.csv'); rows=[]
for r in C.itertuples():
    y=int(r.label)
    for arm,labA,labB in [('both_correct',y,y),('both_wrong',1-y,1-y),('Acorr_Bwrong',y,1-y),('Awrong_Bcorr',1-y,y),('conflict_unrelated',y,y)]:
        for k in ['1nn','5nn','centroid','logistic','mlp']:
            sc=float(getattr(r,f'{arm}__{k}'))
            rows.append(dict(readout=k,subject_id=r.subject_id,pair_partner=r.pair_partner,age=idx.loc[r.subject_id].age,sex=idx.loc[r.subject_id].sex,
                             label_recorded=y,arm=arm,label_assigned_A=labA,label_assigned_B=labB,
                             score=sc,predicted_label=int(sc>0.5),realised_flip=int(int(sc>0.5)!=y)))
pd.DataFrame(rows).to_csv(EXP+'/2_crossover_per_subject.csv',index=False)
# 3. neighbour list
V=lambda b: np.load(OAS+'/feat/'+b+'.npy').astype(np.float32).ravel()
tr=[(s,b) for s in doc.subject_id for b in idx.loc[s].v[:2]]
X=np.stack([V(b) for _,b in tr]); sub=np.array([s for s,_ in tr]); ytr=np.array([idx.loc[s].y for s in sub])
mu=X.mean(0); sd=X.std(0)+1e-6; Z=(X-mu)/sd; Zn=Z/np.linalg.norm(Z,axis=1,keepdims=True)
Xe=np.stack([V(idx.loc[s].v[-1]) for s in pset]); Ze=(Xe-mu)/sd; Zne=Ze/np.linalg.norm(Ze,axis=1,keepdims=True)
sim=Zne@Zn.T; rows=[]
for i,s in enumerate(pset):
    order=np.argsort(-sim[i])[:5]
    for rank,j in enumerate(order,1):
        nb=sub[j]; y=ytr[j]
        rows.append(dict(evaluation_subject=s,evaluation_image=idx.loc[s].v[-1],rank=rank,
                         neighbour_image=tr[j][1],neighbour_subject=nb,cosine=float(sim[i,j]),distance=float(1-sim[i,j]),
                         same_person=int(nb==s),label_before=int(y),
                         label_after_full_swap=int(1-y) if nb in pset else int(y),
                         label_after_arm3m=int(1-y) if nb in SET3M else int(y)))
pd.DataFrame(rows).to_csv(EXP+'/3_neighbour_list.csv',index=False)
# 4. rule
pd.read_csv(OAS+'/out/rule_per_subject.csv').to_csv(EXP+'/4_rule_per_subject.csv',index=False)
# 5. worked example: targeted subject whose MLP movement is closest to the median
d=D[D.subject_id.isin(SET3M)].copy(); d['mv']=np.where(d.label==0,1,-1)*(d['swapped__mlp']-d['correct__mlp'])
pick=d.loc[(d.mv-d.mv.median()).abs().idxmin(),'subject_id']
y=int(idx.loc[pick].y)
rows=[dict(role='training acquisition A (mpr-1)',image=idx.loc[pick].v[0],label_recorded=y,label_swapped_arm=1-y),
      dict(role='training acquisition B (mpr-2)',image=idx.loc[pick].v[1],label_recorded=y,label_swapped_arm=1-y),
      dict(role='held-out evaluation (never trained)',image=idx.loc[pick].v[-1],label_recorded=y,label_swapped_arm=y)]
for k in ['1nn','5nn','centroid','logistic','mlp']:
    rows.append(dict(role=f'score {k}: correct arm',image='',label_recorded=float(D[D.subject_id==pick][f'correct__{k}'].iloc[0]),label_swapped_arm=float(D[D.subject_id==pick][f'swapped__{k}'].iloc[0])))
pd.DataFrame(rows).to_csv(EXP+'/5_worked_example.csv',index=False)
print('worked example subject',pick,'label',y,'median mlp movement',round(float(d.mv.median()),3))
print(M.shape,pd.DataFrame(rows).shape)
for f in sorted(os.listdir(EXP+'')): print(f, os.path.getsize(EXP+'/'+f))
