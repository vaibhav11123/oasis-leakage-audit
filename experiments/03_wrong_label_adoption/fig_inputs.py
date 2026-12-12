"""Writes results_paired.json and results_paired_targ.json, the two files fig.py reads.
Reconstructed from the ad-hoc computation run at 05:22 IST; reproduces the same values from
scores_per_subject.csv. No fitting, no new numbers: pure re-aggregation of saved predictions."""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
OAS = _root("wrong_label")
EXP = OAS + "/export"
# --- end shim ---

import numpy as np, pandas as pd, json
OUT=OAS+'/out/'
d=pd.read_csv(OUT+'scores_per_subject.csv'); sw=pd.read_csv(OUT+'label_swaps.csv')
SET3M=set(sw[sw.arm=='arm3m'].subject_id)
y=d.label.values; wrong=1-y; sub2i={s:i for i,s in enumerate(d.subject_id)}
targ=np.array([s in SET3M for s in d.subject_id])
pl=[(d.subject_id[i],d.pair_partner[i]) for i in range(len(d)) if y[i]==1]
r=np.random.default_rng(11); R=2000
def boot(delta, mask=None):
    bs=[]
    for _ in range(R):
        pi=r.integers(0,len(pl),len(pl)); ii=[]
        for j in pi: ii+=[sub2i[pl[j][0]],sub2i[pl[j][1]]]
        ii=np.array(ii)
        if mask is not None:
            kk=ii[mask[ii]]
            if len(kk)==0: continue
            bs.append(delta[kk].mean())
        else:
            bs.append(delta[ii].mean())
    return [float(np.percentile(bs,2.5)),float(np.percentile(bs,97.5))]
paired={}; targout={}
for k in ['1nn','5nn','centroid','logistic','mlp']:
    c=d[f'correct__{k}'].values; a=d[f'arm3m__{k}'].values; u=d[f'unrelated__{k}'].values; s3=d[f'swapped__{k}'].values
    sign=np.where(y==0,1.0,-1.0)
    d3=sign*(a-c); d42=sign*(u-c)
    paired[k]=dict(m_targ=float(d3[targ].mean()),m_unt=float(d3[~targ].mean()),m_ctl=float(d42.mean()),
                   diff=float((d3-d42).mean()),ci=boot(d3-d42),
                   adopt_targ=float(np.mean((a[targ]>0.5)==(wrong[targ]>0.5))),
                   adopt_unt=float(np.mean((a[~targ]>0.5)==(wrong[~targ]>0.5))),
                   adopt_ctl=float(np.mean((u>0.5)==(wrong>0.5))),
                   adopt_full=float(np.mean((s3>0.5)==(wrong>0.5))),
                   acc_correct=float(np.mean((c>0.5)==(y>0.5))),acc_full=float(np.mean((s3>0.5)==(y>0.5))))
    delta_t=d3[targ]-d42[targ]
    targout[k]=dict(person=float(d3[targ].mean()),control=float(d42[targ].mean()),
                    diff=float(delta_t.mean()),ci=boot(d3-d42,mask=targ))
json.dump(paired,open(OUT+'results_paired.json','w'),indent=1)
json.dump(targout,open(OUT+'results_paired_targ.json','w'),indent=1)
print('written')
for k in targout: print(k, round(targout[k]['diff'],4), [round(x,3) for x in targout[k]['ci']])
