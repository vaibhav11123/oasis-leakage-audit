import numpy as np, pandas as pd, json, os, sys, csv
OAS=os.environ.get('OASIS_AUDIT_DATA_ROOT','/tmp/hf'); F=OAS+'/feat/'
OUT=sys.argv[1] if len(sys.argv)>1 else OAS+'/path3_out'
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
pset=[x for p in pairs for x in p]
unp=ctl[~ctl.subject_id.isin(used)]; USET=set(unp.subject_id)
SET3M=set(np.random.default_rng(7).choice(pset,65,replace=False))
V={b:np.load(F+b+'.npy').astype(np.float32).ravel() for _,r in doc.iterrows() for b in r.v if os.path.exists(F+b+'.npy')}
tr={s:idx.loc[s,'v'][:2] for s in doc.subject_id}; ev={s:idx.loc[s,'v'][-1] for s in doc.subject_id}
rows=[(s,b) for s in doc.subject_id for b in tr[s]]
X=np.stack([V[b] for _,b in rows]); subj=np.array([s for s,_ in rows])
y0=np.array([idx.loc[s].y for s in subj],float)
Xe=np.stack([V[ev[s]] for s in pset])
mu=X.mean(0); sd=X.std(0)+1e-6
Zn=((X-mu)/sd); Zn=Zn/(np.linalg.norm(Zn,axis=1,keepdims=True)+1e-9)
Zne=((Xe-mu)/sd); Zne=Zne/(np.linalg.norm(Zne,axis=1,keepdims=True)+1e-9)
sim=Zne@Zn.T
order=np.argsort(-sim,axis=1)
def labels_with(override):
    y=y0.copy()
    for i,(s,b) in enumerate(rows):
        if s in override and b in override[s]: y[i]=override[s][b]
    return y
own={s:{b:1-idx.loc[s].y for b in tr[s]} for s in SET3M}
unrel={s:{b:1-idx.loc[s].y for b in tr[s]} for s in USET}
ys=np.array([idx.loc[s].y for s in pset]); ci=(1-ys).astype(int)
res={}; per={}
for cond,ov in [('recorded',{}),('own',own),('unrelated',unrel)]:
    y=labels_with(ov); top=order[:,:5]
    v=(y[top]==ci[:,None]).mean(1)
    per[cond]=v
    res[cond]={s:float(v[i]) for i,s in enumerate(pset)}
# k=1..5 vote counts under own corruption (the 0.702 check)
y_own=labels_with(own); top=order[:,:5]
m3=np.array([s in SET3M for s in pset])
counts=[int((y_own[top[m3,k-1]]==ci[m3]).sum()) for k in range(1,6)]
cum=[int((y_own[top[m3,:k]]==ci[m3,None]).sum()) for k in range(1,6)]
tot=sum(counts); den=int(m3.sum())*5
res['vote_counts_cumulative']=cum
sw140={s:{b:1-idx.loc[s].y for b in tr[s]} for s in pset}
y140=labels_with(sw140); top=order[:,:5]
res['vote_counts_k1_to_5_140swap']=[int((y140[top[m3,k-1]]==ci[m3]).sum()) for k in range(1,6)]
res['vote_fraction_140swap']=sum(res['vote_counts_k1_to_5_140swap'])/den
w4=(y_own[order[m3,:4]]==ci[m3,None]).sum(1)
res['fournn_favour']=int((w4>=3).sum()); res['fournn_tie']=int((w4==2).sum()); res['fournn_against']=int((w4<=1).sum())
w5c=(y_own[order[m3,:5]]==ci[m3,None]).sum(1)
res['fivenn_majority']=int((w5c>=3).sum())
res['vote_counts_k1_to_5']=counts; res['vote_fraction']=tot/den
sub3m=np.array([s in SET3M for s in pset]); dirn=np.where(ys==0,1,-1)
s2i={s:i for i,s in enumerate(pset)}; pl=list(pairs)
def effect(mask,cond_a='own',cond_b='unrelated'):
    d=(per[cond_a]-per[cond_b])[mask]
    r=np.random.default_rng(11); bs=[]
    for _ in range(2000):
        pi=r.integers(0,len(pl),len(pl)); ii=np.array([s2i[pl[j][x]] for j in pi for x in (0,1)])
        kk=ii[mask[ii]]
        if len(kk)==0: continue
        bs.append((per[cond_a]-per[cond_b])[kk].mean())
    bs=np.array(bs)
    return dict(mean=float(d.mean()),ci=[float(np.percentile(bs,2.5)),float(np.percentile(bs,97.5))],n=int(mask.sum()))
matched = sub3m & (ys==0)          # own corruption is 0->1 for these; unrelated arm flips 0->1
unmatched = sub3m & (ys==1)        # own corruption 1->0; no unrelated pool in that direction
res['effect_all65']=effect(sub3m)
res['effect_direction_matched']=effect(matched)
res['effect_not_matched']=effect(unmatched)
res['n_matched']=int(matched.sum()); res['n_not_matched']=int(unmatched.sum())
res['baseline_vs_recorded']=effect(sub3m,'unrelated','recorded')
res['own_vs_recorded']=effect(sub3m,'own','recorded')
res['mean_v']={c:float(per[c][sub3m].mean()) for c in ('recorded','own','unrelated')}
res['readout']='5-NN vote fraction for the changed class, cosine on standardised features, gallery = 205 subjects x first two scans, query = frozen last repeat'
json.dump(res,open(OUT+'/results.json','w'),indent=1)
d=pd.DataFrame({'subject_id':pset,'label':ys,'changed_class':ci,'targeted':sub3m,'direction':dirn,
                'v_recorded':per['recorded'],'v_own':per['own'],'v_unrelated':per['unrelated'],
                'effect_own_minus_unrelated':per['own']-per['unrelated'],
                'direction_matched':matched,'pair_index':[ [i for i,p in enumerate(pairs) if s in p][0] for s in pset]})
d.to_csv(OUT+'/scores_per_subject.csv',index=False)
print(json.dumps({k:res[k] for k in ('vote_counts_k1_to_5','vote_fraction','mean_v','effect_all65','effect_direction_matched','effect_not_matched','n_matched','n_not_matched')},indent=1))
