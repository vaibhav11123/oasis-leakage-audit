"""Two-fold held-out evaluation of the graded flip model. Reconstructed from the inline computation
run at 05:43 IST; reproduces AUC 0.815 / 0.792 for the signed difference and 0.470 / 0.453 for the gap."""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
OAS = _root("wrong_label")
EXP = OAS + "/export"
# --- end shim ---

import numpy as np, pandas as pd
from scipy.optimize import minimize
G=pd.read_csv(OAS+'/out/measures_per_subject.csv')
G['signed']=G.sim_wrong-G.sim_other; G['gap']=G.signed.abs()
subs=list(dict.fromkeys(G.subject)); rng=np.random.default_rng(42); p=rng.permutation(len(subs))
h1=set(np.array(subs)[p[:70]]); h2=set(np.array(subs)[p[70:]])
def fit(x,y):
    X=np.column_stack([np.ones_like(x),x])
    f=lambda w: -np.mean(y*np.log(1e-9+1/(1+np.exp(-X@w)))+(1-y)*np.log(1e-9+1-1/(1+np.exp(-X@w))))
    return minimize(f,np.zeros(2),method='BFGS').x
def auc(y,s):
    pos=s[y==1]; neg=s[y==0]
    return float(np.mean([(a>b)+0.5*(a==b) for a in pos for b in neg]))
for col in ['signed','gap']:
    out=[]
    for dev,hold in [(G[G.subject.isin(h1)],G[G.subject.isin(h2)]),(G[G.subject.isin(h2)],G[G.subject.isin(h1)])]:
        w=fit(dev[col].values,dev.flipped.values.astype(float))
        ph=1/(1+np.exp(-(w[0]+w[1]*hold[col].values)))
        out.append((float(np.mean((ph-hold.flipped.values)**2)),auc(hold.flipped.values.astype(int),ph),float(w[1])))
    print('%-7s held-out brier %.4f / %.4f   AUC %.3f / %.3f   coef %+.1f / %+.1f'%(col,out[0][0],out[1][0],out[0][1],out[1][1],out[0][2],out[1][2]))
print('flip base rate %.3f, folds by subject (70 subjects each, 140 rows each)'%G.flipped.mean())
