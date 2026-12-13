import numpy as np, pandas as pd, json, os, sys, hashlib, csv
from scipy.optimize import minimize
OAS=os.environ.get('OASIS_AUDIT_DATA_ROOT','/tmp/hf'); F=OAS+'/feat/'
OUT=sys.argv[1] if len(sys.argv)>1 else OAS+'/gate_out'
os.makedirs(OUT,exist_ok=True)
S=pd.read_parquet(OAS+'/sessions.parquet')
def bn(p): return os.path.basename(p).replace('.nii.gz','')
def vols(r):
    pl=json.loads(r) if isinstance(r,str) else list(r)
    return sorted(pl,key=lambda p:int(p.split('mpr-')[-1].split('_')[0]))
doc=S[(S.cdr.isin([0.0,0.5]))&(S.n_raw_mprage_scans>=3)].copy()
doc['v']=doc.raw_mprage_paths.apply(lambda r:[bn(x) for x in vols(r)])
doc['y']=(doc.cdr==0.5).astype(int); idx=doc.set_index('subject_id')
imp=doc[doc.y==1].sort_values('age'); ctl=doc[doc.y==0]; used=set(); pairs=[]
for _,r in imp.iterrows():
    c=ctl[(ctl.sex==r.sex)&(~ctl.subject_id.isin(used))]
    if not len(c): c=ctl[~ctl.subject_id.isin(used)]
    j=(c.age-r.age).abs().idxmin(); used.add(c.loc[j,'subject_id']); pairs.append((r.subject_id,c.loc[j,'subject_id']))
pset=[x for p in pairs for x in p]; assert len(pset)==len(set(pset))
unp=ctl[~ctl.subject_id.isin(used)]; USET=set(unp.subject_id)
partner={a:b for a,b in pairs}; partner.update({b:a for a,b in pairs})
donor={}
for s in pset:
    r=idx.loc[s]; c=unp[unp.sex==r.sex] if len(unp[unp.sex==r.sex]) else unp
    donor[s]=c.loc[(c.age-r.age).abs().idxmin(),'subject_id']
V={b:np.load(F+b+'.npy').astype(np.float32).ravel() for _,r in doc.iterrows() for b in r.v if os.path.exists(F+b+'.npy')}
SET3M=set(np.random.default_rng(7).choice(pset,65,replace=False))
WIDTHS=[4,8,16,64]; TEMPS=[0.5,1.0,2.0,4.0]
def fitpred(X,y,seed=0):
    mu=X.mean(0); sd=X.std(0)+1e-6; Z=(X-mu)/sd
    Zn=Z/(np.linalg.norm(Z,axis=1,keepdims=True)+1e-9)
    U,s,Vt=np.linalg.svd(Z-Z.mean(0),full_matrices=False); k=min(64,len(s))
    P=Vt[:k].T; sc=s[:k]/np.sqrt(len(Z)); zm=Z.mean(0); Xp=((Z-zm)@P)/sc
    c0=Xp[y==0].mean(0); c1=Xp[y==1].mean(0)
    def nll(w):
        p=1/(1+np.exp(-np.clip(Xp@w[1:]+w[0],-30,30)))
        return -np.mean(y*np.log(p+1e-9)+(1-y)*np.log(1-p+1e-9))+1e-3*np.sum(w[1:]**2)
    wl=minimize(nll,np.zeros(Xp.shape[1]+1),method='L-BFGS-B').x
    nets={}
    for H in WIDTHS:
        r=np.random.default_rng(seed); W1=r.normal(0,1/np.sqrt(Xp.shape[1]),(Xp.shape[1],H)); b1=np.zeros(H)
        W2=r.normal(0,1/np.sqrt(H),(H,1)); b2=np.zeros(1)
        Pa=[W1,b1,W2,b2]; m=[np.zeros_like(q) for q in Pa]; v=[np.zeros_like(q) for q in Pa]
        for t in range(1,401):
            h=np.tanh(Xp@W1+b1); p=1/(1+np.exp(-np.clip(h@W2+b2,-30,30))).ravel()
            dz=(p-y)[:,None]/len(y); g2=h.T@dz+1e-3*W2; gb2=dz.sum(0); dh=dz@W2.T*(1-h**2)
            g1=Xp.T@dh+1e-3*W1; gb1=dh.sum(0)
            for i,g in enumerate([g1,gb1,g2,gb2]):
                m[i]=0.9*m[i]+0.1*g; v[i]=0.999*v[i]+0.001*g**2
                Pa[i]-=1e-2*(m[i]/(1-0.9**t))/(np.sqrt(v[i]/(1-0.999**t))+1e-8)
            W1,b1,W2,b2=Pa
        nets[H]=(W1,b1,W2,b2)
    def pred(Xe):
        Ze=(Xe-mu)/sd; Xpe=((Ze-zm)@P)/sc; out={}
        Zne=Ze/(np.linalg.norm(Ze,axis=1,keepdims=True)+1e-9); sim=Zne@Zn.T
        order=np.argsort(-sim,axis=1)
        for kk in (1,2,3,5):
            top=order[:,:kk]
            if kk==2:
                lab=y[top]; s0=sim[np.arange(len(sim))[:,None],top]
                p=lab.mean(1); tie=np.abs(lab[:,0]-lab[:,1])<1e-12
                p[tie]=lab[tie,0]   # tie -> nearer neighbour
            else:
                p=y[top].mean(1)
            out[f'{kk}nn']=p
        top3=order[:,:3]; w=1.0/(1.0-sim[np.arange(len(sim))[:,None],top3]+0.01)
        out['w3nn']=(w*y[top3]).sum(1)/w.sum(1)
        d0=((Xpe-c0)**2).sum(1); d1=((Xpe-c1)**2).sum(1)
        out['centroid']=1/(1+np.exp(-2*(d0-d1)/(np.median(np.abs(d0-d1))+1e-9)))
        z=Xpe@wl[1:]+wl[0]
        out['logistic']=1/(1+np.exp(-np.clip(z,-30,30)))
        for T in TEMPS: out[f'logitT{T}']=1/(1+np.exp(-np.clip(z/T,-30,30)))
        for H,(W1,b1,W2,b2) in nets.items():
            out[f'mlp{H}']=(1/(1+np.exp(-np.clip(np.tanh(Xpe@W1+b1)@W2+b2,-30,30)))).ravel()
        return out
    return pred
SEEDS=(0,1,2)
tr={}; ev={}
for _,r in doc.iterrows():
    vs=r.v; tr[r.subject_id]=vs[:2]; ev[r.subject_id]=vs[-1]
rows=[(s,b) for s in doc.subject_id for b in tr[s]]
X=np.stack([V[b] for _,b in rows]); subj=np.array([s for s,_ in rows])
ybase=np.array([idx.loc[s].y for s in subj],float)
Xe=np.stack([V[ev[s]] for s in pset])
# --- manifest and config, written before any fit ---
import csv as _csv
man=[]
for s_ in doc.subject_id:
    y=int(idx.loc[s_].y); role=('targeted' if s_ in SET3M else ('untouched' if s_ in pset else 'unpaired_control'))
    man.append(dict(subject_id=s_,cdr=float(idx.loc[s_].cdr),sex=idx.loc[s_].sex,age=float(idx.loc[s_].age),
                    role=role,pair_partner=partner.get(s_,''),
                    train_acq='|'.join(tr[s_]),eval_acq=ev[s_],label=y,
                    donor_for=s_ if s_ in pset else '',donor_source=donor.get(s_,'')))
with open(OUT+'/manifest.csv','w',newline='') as f:
    w=_csv.DictWriter(f,fieldnames=list(man[0].keys())); w.writeheader(); w.writerows(man)
_cfg=dict(panel='cdr in {0,0.5} and n_raw_mprage_scans>=3, official OASIS-1 release',
  pairs='70 disjoint same-sex nearest-age, greedy over minority sorted by age',
  targeted='min(70 pairs, 65 unpaired controls)=65 drawn by np.random.default_rng(7).choice(pset,65,replace=False)',
  train_acq='first two raw repeats',eval_acq='last raw repeat',
  arms=['correct','swapped_140','arm65','unrelated_65','donor'],
  seeds=list(SEEDS),k=[1,2,3,5],knn_tie='k=2 tie resolved to the nearer neighbour',
  weighted3nn='w=1/(1-cosine+0.01) on the top three',
  mlp_widths=WIDTHS,mlp_steps=400,mlp_lr=1e-2,mlp_l2=1e-3,pca_components=64,
  temperature_grid=TEMPS,bootstrap_draws=2000,bootstrap_seed=11,
  identity_use='correct-arm accuracy over the 140 paired subjects at p>0.5',
  adoption='share of the 65 targeted whose 65-swap decision is the wrong label',
  pull='mean over the 65 targeted of sign*(p_arm65-p_correct) minus the same under unrelated-swap, probability points')
json.dump(_cfg,open(OUT+'/config.json','w'),indent=1)
def arm(override):
    y=ybase.copy()
    for i,(s,b) in enumerate(rows):
        if s in override and b in override[s]: y[i]=override[s][b]
    ps=[fitpred(X,y,seed=sd)(Xe) for sd in SEEDS]
    return {k:np.mean([p[k] for p in ps],0) for k in ps[0]}, [{k:p[k] for k in p} for p in ps]
A={}; PER={}
A['correct'],PER['correct']=arm({})
A['swapped'],PER['swapped']=arm({s:{b:1-idx.loc[s].y for b in tr[s]} for s in pset})
A['arm3m'],PER['arm3m']=arm({s:{b:1-idx.loc[s].y for b in tr[s]} for s in SET3M})
A['unrelated'],PER['unrelated']=arm({s:{b:1-idx.loc[s].y for b in tr[s]} for s in USET})
rows2=[]
for s in doc.subject_id:
    src=donor[s] if s in pset else s
    for b in tr[src]: rows2.append((s,b))
X2=np.stack([V[b] for _,b in rows2]); y2=np.array([idx.loc[s].y for s,_ in rows2],float)
ps=[fitpred(X2,y2,seed=sd)(Xe) for sd in SEEDS]
A['donor']={k:np.mean([p[k] for p in ps],0) for k in ps[0]}
ys=np.array([idx.loc[s].y for s in pset],float); sign=np.where(ys==0,1.0,-1.0)
sub3m=np.array([s in SET3M for s in pset]); npair=len(pairs)
res={}
for k in A['correct']:
    p={a:A[a][k] for a in ['correct','swapped','arm3m','unrelated','donor']}
    d3m_all=sign*(p['arm3m']-p['correct']); d42=sign*(p['unrelated']-p['correct'])
    ident=float(((p['correct']>0.5)==ys).mean())
    adopt=float(((p['arm3m'][sub3m]>0.5)!=(ys[sub3m]>0.5)).mean())
    adopt_un=float(((p['arm3m'][~sub3m]>0.5)!=(ys[~sub3m]>0.5)).mean())
    r=np.random.default_rng(11); bs=[]
    for _ in range(2000):
        pi=r.integers(0,npair,npair); ii=[]
        for j in pi: ii+=[2*j,2*j+1]
        ii=np.array(ii); kk=ii[sub3m[ii]]
        bs.append(d3m_all[kk].mean()-d42[ii].mean())
    bs=np.array(bs)
    seeds=[float(((PER['correct'][i][k]>0.5)==ys).mean()) for i in range(len(SEEDS))]
    res[k]=dict(identity_use=ident,adoption_65=adopt,adoption_untouched=adopt_un,
                pull=float(d3m_all[sub3m].mean()-d42[sub3m].mean()),
                pull_ci=[float(np.percentile(bs,2.5)),float(np.percentile(bs,97.5))],
                acc_swapped=float(((p['swapped']>0.5)==ys).mean()),
                identity_seed_spread=[min(seeds),max(seeds)])
json.dump(res,open(OUT+'/gate_results.json','w'),indent=1)
d=pd.DataFrame({'subject_id':pset,'label':ys.astype(int)})
for a in A:
    for k in A[a]: d[f'{a}__{k}']=A[a][k]
d.to_csv(OUT+'/scores_per_subject.csv',index=False)
order=sorted(res,key=lambda k:-res[k]['identity_use'])
print(f"{'readout':12s} {'ident':>6s} {'adopt65':>7s} {'pull':>7s} {'ci':>16s} {'accswap':>7s} {'seedspread':>10s}")
for k in order:
    r=res[k]; print(f"{k:12s} {r['identity_use']:6.3f} {r['adoption_65']:7.3f} {r['pull']:7.3f} [{r['pull_ci'][0]:6.3f},{r['pull_ci'][1]:6.3f}] {r['acc_swapped']:7.3f} {r['identity_seed_spread'][0]:.3f}-{r['identity_seed_spread'][1]:.3f}")
