
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
OAS = _root("wrong_label")
EXP = OAS + "/export"
# --- end shim ---

import numpy as np, pandas as pd, json, os, sys
MODE=sys.argv[1]
FDIR={'baseline':OAS+'/feat/','sparse':OAS+'/feat/','bbox':OAS+'/fv_bbox/','masked':OAS+'/fv_masked/'}[MODE]
src=open(_os.path.join(_HERE, 'exp2.py')).read().split("A1,_=run(")[0]
src=src.replace("V={b:np.load(F+b+'.npy').astype(np.float32).ravel() for _,r in doc.iterrows() for b in r.v}",
"V={b:(np.load(FDIR+b+'.npy').astype(np.float32)[::2] if MODE=='sparse' else np.load(FDIR+b+'.npy').astype(np.float32)).ravel() for _,r in doc.iterrows() for b in r.v}")
exec(src)
SET3M=set(np.random.default_rng(7).choice(pset,65,replace=False))
A,_=run('two','last',seeds=(0,))
ys=np.array([idx.loc[s].y for s in pset]); sign=np.where(ys==0,1.0,-1.0); sub3=np.array([s in SET3M for s in pset])
partner={a:b for a,b in pairs}; partner.update({b:a for a,b in pairs}); s2i={s:i for i,s in enumerate(pset)}; pl=list(pairs)
res={}
for k in A['correct']:
    p={a:A[a][k] for a in ['correct','swapped','arm3m','unrelated','donor']}
    d3=sign*(p['arm3m']-p['correct']); d42=sign*(p['unrelated']-p['correct']); delta=d3[sub3]-d42[sub3]
    r=np.random.default_rng(11); bs=[]
    for _ in range(1000):
        pi=r.integers(0,len(pl),len(pl)); ii=[]
        for j in pi: ii+=[s2i[pl[j][0]],s2i[pl[j][1]]]
        ii=np.array(ii); kk=ii[sub3[ii]]
        if len(kk)==0: continue
        bs.append(d3[kk].mean()-d42[ii].mean())
    res[k]=dict(move=float(d3[sub3].mean()),ctrl=float(d42.mean()),diff=float(delta.mean()),
                ci=[float(np.percentile(bs,2.5)),float(np.percentile(bs,97.5))],
                adopt_t=float(np.mean((p['arm3m'][sub3]>0.5)!=(ys[sub3]>0.5))),
                adopt_u=float(np.mean((p['arm3m'][~sub3]>0.5)!=(ys[~sub3]>0.5))),
                adopt_c=float(np.mean((p['unrelated']>0.5)!=(ys>0.5))),
                acc_donor=float(np.mean((p['donor']>0.5)==(ys>0.5))),
                acc_correct=float(np.mean((p['correct']>0.5)==(ys>0.5))))
print('MODE',MODE)
for k,v in res.items(): print(' ',k,{a:(round(b,3) if isinstance(b,float) else [round(x,3) for x in b]) for a,b in v.items()})
json.dump(res,open(f'{OAS}/out/results_variant_{MODE}.json','w'),indent=1)
