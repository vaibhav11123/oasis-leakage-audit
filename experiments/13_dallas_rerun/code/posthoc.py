"""Post-hoc controls. Do not touch the frozen primary; they bound its interpretation."""
import numpy as np, json, csv, os
from sklearn.decomposition import PCA
from common import load, cp, D
Z,meta,idx=load(); coh=meta['cohort']
G=np.stack([Z[idx[(p,'wave1')]] for p in coh]); Q=np.stack([Z[idx[(p,'wave2')]] for p in coh])
def rank1(G,Q):
    Gn=G/np.linalg.norm(G,axis=1,keepdims=True); Qn=Q/np.linalg.norm(Q,axis=1,keepdims=True)
    S=Qn@Gn.T; return np.array([int(np.where(np.argsort(-S[i])==i)[0][0])+1 for i in range(len(G))]),S
out={}
# --- A. intensity-histogram-only control: no spatial information at all
H=[]
for p in coh:
    for w in ('wave1','wave2'):
        base=[r for r in csv.DictReader(open(D+'/work/manifest.csv')) if r['participant_id']==p and r['wave']==w][0]['key']
        v=np.load(D+'/feat/'+base.replace('ds004856/','').replace('/','_').replace('.nii.gz','')+'.npy').ravel()
        h,_=np.histogram(v,bins=64,range=(0,2.5)); h=h/max(h.sum(),1)
        H.append(np.concatenate([h,[float((v>0).mean())]]))
H=np.array(H,np.float32); Hg=H[0::2]; Hq=H[1::2]
r,_=rank1(Hg,Hq); k=int((r==1).sum()); lo,hi=cp(k,len(coh))
out['histogram_only']={'rank1':k,'n':len(coh),'rate':k/len(coh),'cp':[lo,hi]}
print('histogram-only rank1 %d/%d = %.4f [%.3f,%.3f]  chance %.4f'%(k,len(coh),k/len(coh),lo,hi,1/len(coh)),flush=True)
# --- B. PC-count sensitivity (post hoc; the frozen number is 120)
raw=[]
for p in coh:
    for w in ('wave1','wave2'):
        base=[r for r in csv.DictReader(open(D+'/work/manifest.csv')) if r['participant_id']==p and r['wave']==w][0]['key']
        raw.append(np.load(D+'/feat/'+base.replace('ds004856/','').replace('/','_').replace('.nii.gz','')+'.npy').ravel())
X=np.stack(raw); nz=(X>0).sum(1); X/=np.maximum(X.sum(1)/np.maximum(nz,1),1e-6)[:,None]; np.log1p(X,out=X)
mu=X[0::2].mean(0); sd=X[0::2].std(0)+1e-6; X-=mu; X/=sd; del mu,sd
out['pca_sensitivity']={}
for k in (30,60,120,160):
    p_=PCA(n_components=k,random_state=0,svd_solver='randomized').fit(X[0::2])
    Zk=p_.transform(X); Zk=(Zk-Zk.mean(0))/(Zk.std(0)+1e-9)
    r,_=rank1(Zk[0::2],Zk[1::2]); kk=int((r==1).sum())
    out['pca_sensitivity'][str(k)]={'rank1':kk,'rate':kk/len(coh),'evr':float(p_.explained_variance_ratio_.sum())}
    print('PCA %3d rank1 %d/%d = %.4f evr %.3f'%(k,kk,len(coh),kk/len(coh),p_.explained_variance_ratio_.sum()),flush=True)
json.dump(out,open(D+'/work/posthoc.json','w'),indent=1)
