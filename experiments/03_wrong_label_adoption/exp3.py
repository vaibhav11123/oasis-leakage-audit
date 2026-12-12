
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
OAS = _root("wrong_label")
EXP = OAS + "/export"
# --- end shim ---

import numpy as np, pandas as pd, json, os
exec(open(_os.path.join(_HERE, 'exp2.py')).read().split("A1,_=run(")[0])
# 5 alternative pairings + 5 arm3m assignments, 1 seed each (deterministic readouts unaffected)
def reparse(seed):
    r=np.random.default_rng(seed); used=set(); pr=[]
    order=imp.sample(frac=1,random_state=seed).itertuples()
    for row in order:
        c=ctl[(ctl.sex==row.sex)&(~ctl.subject_id.isin(used))]
        if not len(c): c=ctl[~ctl.subject_id.isin(used)]
        j=(c.age-row.age).abs().idxmin(); used.add(c.loc[j,'subject_id']); pr.append((row.subject_id,c.loc[j,'subject_id']))
    return pr
res={}
for k in range(5):
    P=reparse(100+k); ps=[x for p in P for x in p]
    globals()['pairs']=P; globals()['pset']=ps
    globals()['partner']={a:b for a,b in P}; partner.update({b:a for a,b in P})
    unp2=ctl[~ctl.subject_id.isin(ps)]; globals()['USET']=set(unp2.subject_id)
    dn={}
    for s_ in ps:
        r_=idx.loc[s_]; c=unp2[unp2.sex==r_.sex] if len(unp2[unp2.sex==r_.sex]) else unp2
        dn[s_]=c.loc[(c.age-r_.age).abs().idxmin(),'subject_id']
    globals()['donor']=dn
    globals()['SET3M']=set(np.random.default_rng(200+k).choice(ps,65,replace=False))
    A,_=run('two','last',seeds=(0,))
    st=stats(A,f'rep{k} pairing seed {100+k}, arm3m seed {200+k}')
    res[k]=st
json.dump(res,open(OAS+'/out/results_sensitivity.json','w'),indent=1)
