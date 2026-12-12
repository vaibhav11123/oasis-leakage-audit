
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
S=pd.read_parquet(OAS+'/sessions.parquet'); F=OAS+'/feat/'
def bn(p): return os.path.basename(p).replace('.nii.gz','')
def vols(r):
    pl=json.loads(r) if isinstance(r,str) else list(r); return sorted(pl,key=lambda p:int(p.split('mpr-')[-1].split('_')[0]))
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
V={b:np.load(F+b+'.npy').astype(np.float32).ravel() for _,r in doc.iterrows() for b in r.v}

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
    r=np.random.default_rng(seed); W1=r.normal(0,1/np.sqrt(Xp.shape[1]),(Xp.shape[1],64)); b1=np.zeros(64)
    W2=r.normal(0,1/np.sqrt(64),(64,1)); b2=np.zeros(1)
    Pa=[W1,b1,W2,b2]; m=[np.zeros_like(q) for q in Pa]; v=[np.zeros_like(q) for q in Pa]
    for t in range(1,401):
        h=np.tanh(Xp@W1+b1); p=1/(1+np.exp(-np.clip(h@W2+b2,-30,30))).ravel()
        dz=(p-y)[:,None]/len(y); g2=h.T@dz+1e-3*W2; gb2=dz.sum(0); dh=dz@W2.T*(1-h**2)
        g1=Xp.T@dh+1e-3*W1; gb1=dh.sum(0)
        for i,g in enumerate([g1,gb1,g2,gb2]):
            m[i]=0.9*m[i]+0.1*g; v[i]=0.999*v[i]+0.001*g**2
            Pa[i]-=1e-2*(m[i]/(1-0.9**t))/(np.sqrt(v[i]/(1-0.999**t))+1e-8)
        W1,b1,W2,b2=Pa
    def pred(Xe):
        Ze=(Xe-mu)/sd; Xpe=((Ze-zm)@P)/sc; out={}
        Zne=Ze/(np.linalg.norm(Ze,axis=1,keepdims=True)+1e-9); sim=Zne@Zn.T
        for kk in (1,5):
            top=np.argsort(-sim,axis=1)[:,:kk]; out[f'{kk}nn']=y[top].mean(1)
        d0=((Xpe-c0)**2).sum(1); d1=((Xpe-c1)**2).sum(1)
        out['centroid']=1/(1+np.exp(-2*(d0-d1)/(np.median(np.abs(d0-d1))+1e-9)))
        out['logistic']=1/(1+np.exp(-np.clip(Xpe@wl[1:]+wl[0],-30,30)))
        out['mlp']=(1/(1+np.exp(-np.clip(np.tanh(Xpe@W1+b1)@W2+b2,-30,30)))).ravel()
        return out
    return pred

def run(train_mode,eval_pos,seeds=(0,1,2)):
    tr={}; ev={}
    for _,r in doc.iterrows():
        vs=r.v; tr[r.subject_id]=vs[:2] if train_mode=='two' else vs[:1]
        ev[r.subject_id]=vs[-1] if eval_pos=='last' else vs[1]
    rows=[]; 
    for s in doc.subject_id:
        for b in tr[s]: rows.append((s,b))
    X=np.stack([V[b] for _,b in rows]); 
    subj=np.array([s for s,_ in rows]); B=[b for _,b in rows]
    ybase=np.array([idx.loc[s].y for s in subj],float)
    Xe=np.stack([V[ev[s]] for s in pset])
    def arm(lab_override,swap_vol=None):
        y=ybase.copy()
        for i,(s,b) in enumerate(rows):
            if s in lab_override and b in lab_override[s]: y[i]=lab_override[s][b]
        ps=[fitpred(X,y,seed=sd)(Xe) for sd in seeds]
        return {k:np.mean([p[k] for p in ps],0) for k in ps[0]}
    # donor arm needs replaced volumes: rebuild X
    def donor_arm():
        rows2=[]
        for s in doc.subject_id:
            if s in pset:
                d=donor[s]
                for b in (tr[d]): rows2.append((s,b))
            else:
                for b in tr[s]: rows2.append((s,b))
        X2=np.stack([V[b] for _,b in rows2]); y2=np.array([idx.loc[s].y for s,_ in rows2],float)
        ps=[fitpred(X2,y2,seed=sd)(Xe) for sd in seeds]
        return {k:np.mean([p[k] for p in ps],0) for k in ps[0]}
    A={}
    A['correct']=arm({})
    A['swapped']=arm({s:{b:1-idx.loc[s].y for b in tr[s]} for s in pset})
    A['arm3m']=arm({s:{b:1-idx.loc[s].y for b in tr[s]} for s in SET3M})
    A['unrelated']=arm({s:{b:1-idx.loc[s].y for b in tr[s]} for s in USET})
    A['donor']=donor_arm()
    return A,dict(SET3M=SET3M,rows=rows)

SET3M=set(np.random.default_rng(7).choice(pset,65,replace=False))
def stats(A,label):
    ys=np.array([idx.loc[s].y for s in pset],float); sign=np.where(ys==0,1.0,-1.0)
    sub3m=np.array([s in SET3M for s in pset])
    out={}
    for k in A['correct']:
        p={a:A[a][k] for a in ['correct','swapped','arm3m','unrelated','donor']}
        d23=sign*(p['swapped']-p['correct']); d3m_all=sign*(p['arm3m']-p['correct']); d3m=d3m_all[sub3m]; d42=sign*(p['unrelated']-p['correct'])
        d12=(np.where(ys==1,1.0,-1.0))*(p['correct']-p['donor'])
        npair=len(pairs); r=np.random.default_rng(11); bs=[]
        for _ in range(2000):
            pi=r.integers(0,npair,npair); ii=[]
            for j in pi: ii+= [2*j,2*j+1]
            ii=np.array(ii); kk=ii[sub3m[ii]]
            bs.append((d3m_all[kk].mean()-d42[ii].mean(), d3m_all[kk].mean(), d42[ii].mean(), d23[ii].mean()))
        bs=np.array(bs)
        out[k]=dict(d3m=float(d3m.mean()),d3m_ci=[float(np.percentile(bs[:,1],2.5)),float(np.percentile(bs[:,1],97.5))],
                    d42=float(d42.mean()),d42_ci=[float(np.percentile(bs[:,2],2.5)),float(np.percentile(bs[:,2],97.5))],
                    diff=float(d3m.mean()-d42.mean()),diff_ci=[float(np.percentile(bs[:,0],2.5)),float(np.percentile(bs[:,0],97.5))],
                    d23=float(d23.mean()),d12=float(d12.mean()),
                    acc_correct=float(((p['correct']>0.5)==ys).mean()),acc_swapped=float(((p['swapped']>0.5)==ys).mean()),
                    frac_flipped=float(((p['swapped']>0.5)!=(ys>0.5)).mean()))
    print('==',label)
    for k,v in out.items(): print(' ',k,{a:(round(b,3) if isinstance(b,float) else [round(x,3) for x in b]) for a,b in v.items()})
    return out
A1,_=run('two','last'); r1=stats(A1,'MAIN: train mpr1+mpr2, eval last')
A0,_=run('one','second'); r0=stats(A0,'POSITIVE CONTROL: train mpr1, eval mpr2')

def artifacts(A):
    import csv
    tr={}; ev={}
    for _,r in doc.iterrows():
        vs=r.v; tr[r.subject_id]=vs[:2]; ev[r.subject_id]=vs[-1]
    SET3M_=SET3M
    with open(OAS+'/out/split_manifest.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow(['arm','subject_id','acquisition','role','label_used','image_from_subject','evaluated'])
        for arm in ['donor','correct','swapped','arm3m','unrelated']:
            for s_ in doc.subject_id:
                y0=idx.loc[s_].y
                if arm=='donor' and s_ in pset:
                    src=donor[s_]; vs=tr[src]; lab=[y0]*len(vs)
                else:
                    src=s_; vs=tr[s_]
                    if arm=='correct': lab=[y0]*len(vs)
                    elif arm=='swapped': lab=[1-y0]*len(vs) if s_ in pset else [y0]*len(vs)
                    elif arm=='arm3m': lab=[1-y0]*len(vs) if s_ in SET3M_ else [y0]*len(vs)
                    elif arm=='unrelated': lab=[1-y0]*len(vs) if s_ in USET else [y0]*len(vs)
                    elif arm=='donor': lab=[y0]*len(vs)
                for b,l in zip(vs,lab):
                    w.writerow([arm,s_,b,'train',l,src,0])
                w.writerow([arm,s_,ev[s_],'eval',y0,s_,int(s_ in pset)])
    with open(OAS+'/out/label_swaps.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow(['arm','subject_id','original_label','new_label','swap_partner','age','sex'])
        for s_ in pset:
            w.writerow(['swapped',s_,idx.loc[s_].y,1-idx.loc[s_].y,partner[s_],idx.loc[s_].age,idx.loc[s_].sex])
        for s_ in sorted(SET3M_):
            w.writerow(['arm3m',s_,idx.loc[s_].y,1-idx.loc[s_].y,partner[s_],idx.loc[s_].age,idx.loc[s_].sex])
        for s_ in sorted(USET):
            w.writerow(['unrelated',s_,idx.loc[s_].y,1-idx.loc[s_].y,'',idx.loc[s_].age,idx.loc[s_].sex])
        for s_ in pset:
            w.writerow(['donor',s_,idx.loc[s_].y,idx.loc[s_].y,'',idx.loc[s_].age,idx.loc[s_].sex])
    ys_=np.array([idx.loc[s_].y for s_ in pset],float)
    d=pd.DataFrame({'subject_id':pset,'label':ys_.astype(int),'pair_partner':[partner[s_] for s_ in pset],
                    'age':[idx.loc[s_].age for s_ in pset],'sex':[idx.loc[s_].sex for s_ in pset]})
    for arm in A:
        for k in A[arm]: d[f'{arm}__{k}']=A[arm][k]
    d.to_csv(OAS+'/out/scores_per_subject.csv',index=False)
    print('artifacts written')
artifacts(A1)

json.dump({'main':r1,'positive_control':r0},open(OAS+'/out/results_final.json','w'),indent=1)
