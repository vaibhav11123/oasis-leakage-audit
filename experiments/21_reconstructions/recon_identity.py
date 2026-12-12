"""RECONSTRUCTION, not the original script.

The original identity-experiment script was lost when its sandbox expired.
This reproduces the reported numbers from the same inputs (the 258-feature dump
and the label table). Protocol: per subject, series mpr-1 is the gallery
acquisition and series mpr-2 the query; the disease label is replaced by an
arbitrary label assigned to each subject, so a model that still predicts it is
recognising the person rather than the disease.

prints: slice-level 1-NN identity recovery on a fixed query subsample, and the
subject-level accuracy of a slice-level logistic regression on shuffled labels
over 25 seeds.
"""
import os, sys
ROOT = os.environ.get('OASIS_AUDIT_DATA_ROOT')
if not ROOT:
    sys.exit('OASIS_AUDIT_DATA_ROOT is not set; point it at the directory holding the dump, labels and clinical table')
def path(name):
    p = os.path.join(ROOT, name)
    if not os.path.exists(p):
        sys.exit(f'missing input: {p}')
    return p
DUMP = path('feat258_compact.npz')
LABELS = path('feat258_labels.npz')

import numpy as np, json, time
from scipy.optimize import minimize
z=np.load(DUMP, allow_pickle=True)
L=np.load(LABELS, allow_pickle=True)
px=z['px']; n=px.shape[0]
F=np.empty((n,258),dtype=np.float32); F[:,:256]=px.astype(np.float32)/255.0
F[:,256]=z['mean']; F[:,257]=z['std']
subj=z['subject'].astype(str); mpr=z['mpr'].astype(str); ses=z['session'].astype(str)
yi=L['labels'].astype(int)
us=np.array(sorted(set(subj.tolist())))
cls_of={s:int(yi[subj==s][0]) for s in us}
G=(mpr=='mpr-1'); Q=(mpr=='mpr-2')
print('gallery slices', int(G.sum()), 'query slices', int(Q.sum()), 'subjects', len(us))
t0=time.time()
# slice-level 1-NN identity on a fixed query subsample
rng=np.random.default_rng(20261212)
qs=rng.choice(np.where(Q)[0], 2000, replace=False)
Gf=F[G]; gsq=(Gf.astype(np.float64)**2).sum(1)
nn=np.empty(len(qs),dtype=np.int64)
for a in range(0,len(qs),200):
    qb=F[qs[a:a+200]].astype(np.float64)
    d=(qb**2).sum(1)[:,None]-2*qb@Gf.astype(np.float64).T+gsq[None,:]
    nn[a:a+200]=d.argmin(1)
same=(subj[G][nn]==subj[qs])
print('1-NN identity recovery, 2,000 query slices: %.4f' % same.mean(), '| %.1fs' % (time.time()-t0))
# shuffled-label experiment at slice level
sub_q=subj[Q]; sub_g=subj[G]
accs=[]
for seed in range(25):
    perm=rng.permutation(len(us))
    pseudo={us[i]: cls_of[us[perm[i]]] for i in range(len(us))}
    yg=np.array([pseudo[s] for s in sub_g]); yq=np.array([pseudo[s] for s in sub_q])
    X=F[G].astype(np.float64); Xt=F[Q].astype(np.float64); k=4
    Y=np.zeros((len(yg),k)); Y[np.arange(len(yg)),yg]=1.0
    def fun(w):
        W=w.reshape(258,k); Zc=X@W; Zc-=Zc.max(1,keepdims=True); P=np.exp(Zc); P/=P.sum(1,keepdims=True)
        return -np.sum(Y*np.log(P+1e-12))/len(yg)+0.5*1e-3*np.sum(W*W),(X.T@(P-Y)/len(yg)+1e-3*W).ravel()
    r=minimize(fun,np.zeros(258*k),jac=True,method='L-BFGS-B',options={'maxiter':200})
    Zq=Xt@r.x.reshape(258,k); Zq-=Zq.max(1,keepdims=True); Pq=np.exp(Zq); Pq/=Pq.sum(1,keepdims=True)
    acc=0
    for s in us:
        m=sub_q==s
        acc+=int(Pq[m].mean(0).argmax()==pseudo[s])
    accs.append(acc/len(us))
    if seed==0: print('  seed 0 logistic accuracy %.4f' % accs[-1], flush=True)
print('shuffled-label logistic, 25 seeds: mean %.4f min %.4f max %.4f' % (np.mean(accs),min(accs),max(accs)))
json.dump({'nn_identity_subsample':float(same.mean()),'logit_shuffled_mean':float(np.mean(accs))},
          open(os.path.join(ROOT,'recon_identity.json'),'w'), indent=1)
