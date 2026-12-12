"""Build the PCA(120) feature space, fitted on wave-1 rows only. OASIS chain, held fixed."""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
D = _root("dallas")
# --- end shim ---

import numpy as np, json, csv, os, time, sys
from sklearn.decomposition import PCA

def load_manifest():
    rows=list(csv.DictReader(open(D+'/work/manifest.csv')))
    for r in rows:
        r['feat_nonzero_frac']=float(r['feat_nonzero_frac']); r['reg_ncc1']=float(r['reg_ncc1'])
    return rows
def key(r): return r['participant_id']+'_'+r['wave']
def main():
    man=load_manifest()
    # ---- QC gate, as declared in SPEC.md ----
    excl=[]
    for r in man:
        why=None
        if not (0.30<=r['feat_nonzero_frac']<=0.80): why='nonzero_frac %.3f'%r['feat_nonzero_frac']
        elif r['reg_ncc1']<0.70: why='ncc %.3f'%r['reg_ncc1']
        if why: excl.append((key(r),why))
    bad={k for k,_ in excl}
    people={}
    for r in man:
        people.setdefault(r['participant_id'],{})[r['wave']]=r
    coh=sorted(p for p,d in people.items() if 'wave1' in d and 'wave2' in d
               and key(d['wave1']) not in bad and key(d['wave2']) not in bad)
    coh3=sorted(p for p in coh if 'wave3' in people[p] and key(people[p]['wave3']) not in bad)
    print('QC exclusions',len(excl),excl[:5])
    print('cohort wave1+wave2:',len(coh),'with wave3:',len(coh3))
    rows=[]
    for p in coh: rows.append(people[p]['wave1']); rows.append(people[p]['wave2'])
    for p in coh3: rows.append(people[p]['wave3'])
    labels=[(r['participant_id'],r['wave']) for r in rows]
    t0=time.time()
    X=np.empty((len(rows),44*52*44),np.float32)
    for i,r in enumerate(rows):
        base=r['key'].replace('ds004856/','').replace('/','_').replace('.nii.gz','')
        X[i]=np.load(D+'/feat/'+base+'.npy').ravel()
    print('stack %.1fs'%(time.time()-t0),X.shape,flush=True)
    nz=(X>0).sum(1); m=X.sum(1)/np.maximum(nz,1); X/=np.maximum(m,1e-6)[:,None]
    np.log1p(X,out=X)
    w1=np.array([i for i,(p,w) in enumerate(labels) if w=='wave1'])
    mu=X[w1].mean(0); sd=X[w1].std(0)+1e-6
    X-=mu; X/=sd; del mu,sd
    print('standardised',round(time.time()-t0,1),flush=True)
    pca=PCA(n_components=120,random_state=0,svd_solver='randomized').fit(X[w1])
    Z=pca.transform(X).astype(np.float32); del X
    Z=(Z-Z.mean(0))/(Z.std(0)+1e-9)
    print('pca evr %.4f'%pca.explained_variance_ratio_.sum(),'%.1fs'%(time.time()-t0),flush=True)
    np.save(D+'/work/Z.npy',Z)
    json.dump({'labels':labels,'cohort':coh,'cohort3':coh3,'qc_excluded':excl,
               'pca_evr':float(pca.explained_variance_ratio_.sum()),
               'n_rows':len(rows),'dim':int(Z.shape[1]),
               'fit_rows':int(len(w1))},open(D+'/work/prep_meta.json','w'),indent=1)
    print('saved')
main()
