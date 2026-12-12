
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
D = _root("dallas")
# --- end shim ---

import numpy as np, json, os, csv

def load():
    Z=np.load(D+'/work/Z.npy'); m=json.load(open(D+'/work/prep_meta.json'))
    lab=m['labels']; idx={tuple(l):i for i,l in enumerate(lab)}
    return Z,m,idx
def cp(k,n,alpha=0.05):
    from scipy.stats import beta
    if n==0: return (float('nan'),float('nan'))
    lo=0.0 if k==0 else beta.ppf(alpha/2,k,n-k+1)
    hi=1.0 if k==n else beta.ppf(1-alpha/2,k+1,n-k)
    return float(lo),float(hi)
def readouts(seed=0):
    from sklearn.linear_model import LogisticRegression
    from sklearn.neural_network import MLPClassifier
    from sklearn.neighbors import KNeighborsClassifier
    def centroid(Xtr,ytr,Xte):
        cs=np.stack([Xtr[ytr==c].mean(0) for c in np.unique(ytr)])
        return np.unique(ytr)[((Xte[:,None,:]-cs[None])**2).sum(-1).argmin(1)]
    return {
      'centroid':centroid,
      'logreg':lambda a,b,c: LogisticRegression(C=1.0,max_iter=2000).fit(a,b).predict(c),
      'knn1':lambda a,b,c: KNeighborsClassifier(1).fit(a,b).predict(c),
      'knn5':lambda a,b,c: KNeighborsClassifier(5).fit(a,b).predict(c),
      'mlp':lambda a,b,c: MLPClassifier(hidden_layer_sizes=(256,),alpha=1e-3,max_iter=800,random_state=seed).fit(a,b).predict(c)}
