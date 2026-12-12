"""Identity protocol on the documented panel.

Gallery = mpr-1 raw individual acquisition, one per person.
Probes  = mpr-2 (primary), mpr-3, mpr-4, each a different raw acquisition of the same person.
The lab-processed average volume (mpr_n4 / masked_gfc) is never read by this script.
Readouts: 1-NN, 5-NN, distance-weighted 5-NN, nearest centroid, multinomial logistic, MLP.
Statistic: one result per person; Clopper-Pearson 95% interval over people.
"""
import numpy as np, json, csv, argparse, os
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.neighbors import KNeighborsClassifier
from scipy.stats import beta
ap=argparse.ArgumentParser()
for f in ('--feat','--cohort','--out'): ap.add_argument(f,required=True)
a=ap.parse_args(); os.makedirs(a.out,exist_ok=True)
co=json.load(open(a.cohort)); coh=co['cohort']
ids=np.array([c['subj'] for c in coh]); cdr=np.array([c['cdr'] for c in coh])
n=len(coh)
mm=np.memmap(a.feat,dtype=np.uint8,mode='r',shape=(n,4,32*32*16))
def prep(F):
    F=F.astype(np.float32); F/=np.maximum(F.mean(1),1e-6)[:,None]; np.log1p(F,out=F); return F
# fitted statistics come from the gallery rows only: no probe pixel enters mean, sd or components
X=prep(mm[:,0]); mu=X.mean(0); sd=X.std(0)+1e-6; X=(X-mu)/sd
pca=PCA(n_components=120,random_state=0).fit(X)
Zg=pca.transform(X).astype(np.float32)
Zm=Zg.mean(0); Zs=Zg.std(0)+1e-9; Zg=(Zg-Zm)/Zs
def probe(i):
    F=(prep(mm[:,i])-mu)/sd
    return (pca.transform(F).astype(np.float32)-Zm)/Zs
def centroid(Xtr,ytr,Xte):
    u=np.unique(ytr); cs=np.stack([Xtr[ytr==c].mean(0) for c in u])
    return u[((Xte[:,None,:]-cs[None])**2).sum(-1).argmin(1)]
def cp(k,nn,al=0.05):
    lo=0.0 if k==0 else float(beta.ppf(al/2,k,nn-k+1))
    hi=1.0 if k==nn else float(beta.ppf(1-al/2,k+1,nn-k))
    return lo,hi
R={'1-NN':lambda x,y,z: KNeighborsClassifier(1).fit(x,y).predict(z),
   '5-NN':lambda x,y,z: KNeighborsClassifier(5).fit(x,y).predict(z),
   '5-NN dw':lambda x,y,z: KNeighborsClassifier(5,weights='distance').fit(x,y).predict(z),
   'centroid':centroid,
   'logistic':lambda x,y,z: LogisticRegression(C=1.0,max_iter=2000).fit(x,y).predict(z),
   'MLP':lambda x,y,z: MLPClassifier(hidden_layer_sizes=(256,),alpha=1e-3,max_iter=800,random_state=1000).fit(x,y).predict(z)}
rows=[]; ranks=[]; misses=[]; pp=[]
for i,label in ((1,'mpr-2'),(2,'mpr-3'),(3,'mpr-4')):
    Z=probe(i); ok=(mm[:,i].sum(1)>0)
    d=((Z[:,None,:]-Zg[None])**2).sum(-1); rk=(d<np.diag(d)[:,None]).sum(1)+1
    nearest=ids[d.argmin(1)]
    for j in range(n):
        ranks.append([label,ids[j],int(rk[j])])
        if ok[j] and nearest[j]!=ids[j]:
            misses.append([label,ids[j],float(cdr[j]),coh[j]['age'],nearest[j],int(rk[j])])
    if label=='mpr-2':
        for j in range(n):
            pp.append([ids[j],float(cdr[j]),coh[j]['age'],len(coh[j]['acq']),label,nearest[j],int(nearest[j]==ids[j]),int(rk[j])])
    for gname,gmask in (('pooled',np.ones(n,bool)),('CDR 0',cdr==0),('CDR 0.5',cdr==0.5)):
        gi=np.where(gmask&ok)[0]; gtr=gi if gname!='pooled' else np.where(ok)[0]
        for name,f in R.items():
            hit=(f(Zg[gtr],ids[gtr],Z[gi])==ids[gi]); k=int(hit.sum()); nn=len(gi); lo,hi=cp(k,nn)
            rows.append([label,gname,name,k,nn,round(k/nn,4),round(lo,4),round(hi,4),
                         round(1.0/(n if gname=='pooled' else (135 if gname=='CDR 0' else 70)),4)])
            print('%-5s %-7s %-9s %3d/%-3d %.3f CP(%.3f,%.3f)'%(label,gname,name,k,nn,k/nn,lo,hi),flush=True)
with open(os.path.join(a.out,'results.csv'),'w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['probe','gallery','readout','people_correct','people','accuracy','cp_lo','cp_hi','chance']); w.writerows(rows)
with open(os.path.join(a.out,'per_person.csv'),'w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['subject','cdr','age','n_acquisitions','probe','nearest_gallery_identity','correct','rank_of_true_identity']); w.writerows(pp)
with open(os.path.join(a.out,'ranks.csv'),'w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['probe','subject','rank_of_true_identity']); w.writerows(ranks)
with open(os.path.join(a.out,'misses.csv'),'w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['probe','subject','cdr','age','nearest_gallery_identity','rank_of_true_identity']); w.writerows(misses)
# deranged control: probe features permuted across people, five seeds, recorded individually
Z=probe(1); ctl=[]
for s in range(5):
    rng=np.random.RandomState(2000+s); dd=rng.permutation(n)
    while np.any(dd==np.arange(n)): dd=rng.permutation(n)
    for name in ('1-NN','centroid','logistic'):
        k=int((R[name](Zg,ids,Z[dd])==ids).sum()); ctl.append([2000+s,name,k,n,round(k/n,4)])
        print('CONTROL seed%d %-9s %d/%d'%(2000+s,name,k,n),flush=True)
with open(os.path.join(a.out,'controls_deranged.csv'),'w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['seed','readout','hits','people','accuracy']); w.writerows(ctl)
print('rows results',len(rows),'controls',len(ctl))
