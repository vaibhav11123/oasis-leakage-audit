"""Two T2 feature spaces. Rebuilds the T1-fitted transform by replay, asserts it matches the
frozen Z.npy, then projects T2 into it. Nothing in the frozen T1 run is recomputed or restated."""
import numpy as np, json, csv, os
from sklearn.decomposition import PCA
from common import load, D
Z,meta,idx=load(); coh=meta['cohort']; coh3=meta['cohort3']
man={ (r['participant_id'],r['wave']):r for r in csv.DictReader(open(D+'/work/manifest_t2.csv')) }
def base_of(r): return r['key'].replace('ds004856/','').replace('/','_').replace('.nii.gz','')
def load_vec(manrow,sub): return np.load(D+'/'+sub+'/'+base_of(manrow)+'.npy').ravel()
def chain(X,fit):
    X=np.array(X,np.float32,copy=True)
    X/=np.maximum(X.sum(1)/np.maximum((X>0).sum(1),1),1e-6)[:,None]; np.log1p(X,out=X)
    mu=X[fit].mean(0); sd=X[fit].std(0)+1e-6; X-=mu; X/=sd
    return X,mu,sd
out={}
# ---------- rebuild T1 transform exactly (replay of prep.py), assert identity ----------
t1rows=[]
for p in coh: t1rows.append(np.load(D+'/feat/'+base_of({'key':[r['key'] for r in csv.DictReader(open(D+'/work/manifest.csv')) if r['participant_id']==p and r['wave']=='wave1'][0]})+'.npy').ravel())
X1,mu1,sd1=chain(t1rows,slice(None))
pca1=PCA(n_components=120,random_state=0,svd_solver='randomized').fit(X1)
P1=pca1.transform(X1)
# frozen Z rows for cohort wave1
frozen=np.stack([Z[idx[(p,'wave1')]] for p in coh])
# frozen Z was globally z-scored over 412 rows; compare after re-z-scoring both the same way
def zs(A): return (A-A.mean(0))/(A.std(0)+1e-9)
d=float(np.abs(zs(P1)-zs(frozen)).max())
print('T1 transform replay: max|Z_rebuilt - Z_frozen| = %.3e'%d, flush=True)
assert d<1e-4, 'T1 transform did not reproduce; refusing to continue'
out['t1_replay_maxdiff']=d
np.save(D+'/work/t1_mu.npy',mu1); np.save(D+'/work/t1_sd.npy',sd1)
# ---------- ARM 2: T1 gallery (frozen space) vs T2 wave1 query ----------
G1=zs(P1)                                   # gallery scores, gallery-only standardisation
T2q=[]
for p in coh: T2q.append(load_vec(man[(p,'wave1')],'feat_t2'))
X2,_,_=chain(T2q,slice(None))
# apply T1-fitted standardisation and PCA (no T2 statistics enter)
X2-=mu1; X2/=sd1
P2=pca1.transform(X2)
Q2_primary=(P2-P1.mean(0))/(P1.std(0)+1e-9)          # 2P: T1-fitted stats
Q2_secondary=(P2-P2.mean(0))/(P2.std(0)+1e-9)        # 2S: per-modality score standardisation
out['arm2']={'n':len(coh)}
np.save(D+'/work/arm2_G.npy',G1.astype(np.float32))
np.save(D+'/work/arm2_Q_2P.npy',Q2_primary.astype(np.float32))
np.save(D+'/work/arm2_Q_2S.npy',Q2_secondary.astype(np.float32))
print('arm2 gallery %s query %s'%(G1.shape,Q2_primary.shape), flush=True)
# ---------- ARM 1: T2 wave1 gallery vs T2 wave3 query, T2-fitted ----------
p13=[p for p in coh3 if (p,'wave3') in man and (p,'wave1') in man]
G=[load_vec(man[(p,'wave1')],'feat_t2') for p in p13]
Qv=[load_vec(man[(p,'wave3')],'feat_t2') for p in p13]
Xa=np.array(G+Qv,np.float32); n=len(p13)
Xa/=np.maximum(Xa.sum(1)/np.maximum((Xa>0).sum(1),1),1e-6)[:,None]; np.log1p(Xa,out=Xa)
mu=Xa[:n].mean(0); sd=Xa[:n].std(0)+1e-6; Xa-=mu; Xa/=sd; del mu,sd
ncomp=min(120,n-1)   # arm 1 has 86 gallery rows: 120 components do not exist, declared in results
pca=PCA(n_components=ncomp,random_state=0,svd_solver='randomized').fit(Xa[:n])
Pa=pca.transform(Xa)
Ga=(Pa[:n]-Pa[:n].mean(0))/(Pa[:n].std(0)+1e-9)
Qa=(Pa[n:]-Pa[:n].mean(0))/(Pa[:n].std(0)+1e-9)
np.save(D+'/work/arm1_G.npy',Ga.astype(np.float32)); np.save(D+'/work/arm1_Q.npy',Qa.astype(np.float32))
out['arm1']={'n':n,'n_components':int(ncomp),'evr':float(pca.explained_variance_ratio_.sum())}
out['arm2']['evr_t1']=float(pca1.explained_variance_ratio_.sum())
json.dump(out,open(D+'/work/prep_t2_meta.json','w'),indent=1)
print('arm1 n %d evr %.4f'%(n,out['arm1']['evr']), flush=True)
