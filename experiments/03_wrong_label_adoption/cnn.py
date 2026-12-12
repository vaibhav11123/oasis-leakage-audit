
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
OAS = _root("wrong_label")
EXP = OAS + "/export"
# --- end shim ---

import numpy as np, pandas as pd, json, os, sys, time, torch, torch.nn as nn
torch.set_num_threads(1)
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
pset=[x for p in pairs for x in p]; unp=ctl[~ctl.subject_id.isin(used)]; USET=set(unp.subject_id)
donor={}
for s in pset:
    r=idx.loc[s]; c=unp[unp.sex==r.sex] if len(unp[unp.sex==r.sex]) else unp
    donor[s]=c.loc[(c.age-r.age).abs().idxmin(),'subject_id']
SET3M=set(np.random.default_rng(7).choice(pset,65,replace=False))
def load(b):
    return np.load(OAS+'/feat/'+b+'.npy').astype(np.float32)
class Net(nn.Module):
    def __init__(s):
        super().__init__(); s.c1=nn.Conv2d(1,8,3,padding=1); s.c2=nn.Conv2d(8,16,3,padding=1)
        s.fc1=nn.Linear(16*8*8,32); s.fc2=nn.Linear(32,1)
    def forward(s,x):
        b=x.shape[0]; h=x.reshape(b*16,1,32,32)
        h=torch.relu(s.c1(h)); h=torch.max_pool2d(h,2); h=torch.relu(s.c2(h)); h=torch.max_pool2d(h,2)
        h=h.reshape(b,16,-1).mean(1); h=torch.relu(s.fc1(h)); return s.fc2(h).squeeze(1)
def fit(X,y,seed,epochs=60):
    torch.manual_seed(seed); m=Net(); opt=torch.optim.Adam(m.parameters(),lr=1e-3,weight_decay=1e-4)
    lossf=nn.BCEWithLogitsLoss(pos_weight=torch.tensor([float((len(y)-y.sum())/max(1,y.sum()))])); Xt=torch.tensor(X); yt=torch.tensor(y,dtype=torch.float32)
    n=len(y); r=np.random.default_rng(seed)
    for ep in range(epochs):
        perm=r.permutation(n)
        for i in range(0,n,16):
            b=perm[i:i+16]; opt.zero_grad(); l=lossf(m(Xt[b]),yt[b]); l.backward(); opt.step()
    return m
arm=sys.argv[1]; seeds=[int(x) for x in (sys.argv[2] if len(sys.argv)>2 else '0,1').split(',')]
rows=[]
for s in doc.subject_id:
    vs=idx.loc[s].v
    if arm=='donor' and s in pset: src=donor[s]; vs=idx.loc[src].v[:2]
    else: vs=vs[:2]
    lab=[idx.loc[s].y]*len(vs)
    if arm=='swapped' and s in pset: lab=[1-idx.loc[s].y]*2
    if arm=='arm3m' and s in SET3M: lab=[1-idx.loc[s].y]*2
    if arm=='unrelated' and s in USET: lab=[1-idx.loc[s].y]*2
    for b,l in zip(vs,lab): rows.append((b,l))
X=np.stack([load(b) for b,_ in rows]); y=np.array([l for _,l in rows],float)
Xe=np.stack([load(idx.loc[s].v[-1]) for s in pset])
t0=time.time(); P=[]
for sd in seeds:
    m=fit(X,y,sd)
    with torch.no_grad(): pp=torch.sigmoid(m(torch.tensor(Xe))).numpy()
    np.save(f'{OAS}/out/cnn_{arm}_s{sd}.npy',pp); P.append(pp)
P=np.mean(P,0)
np.save(f'{OAS}/out/cnn_{arm}.npy',P)
ys=np.array([idx.loc[s].y for s in pset]); print(arm,'done in %.0fs'%(time.time()-t0),'acc %.3f'%float(((P>0.5)==ys).mean()),'mean p %.3f'%P.mean(),'sd %.3f'%P.std())
