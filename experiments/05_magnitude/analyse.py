
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
OAS = _root("wrong_label")
EXP = OAS + "/export"
# --- end shim ---

import numpy as np, pandas as pd, json
M=pd.read_csv(OAS+'/out/measures_per_subject.csv')
M['err']=(M.flipped!=M.cos_std).astype(int)
subs=list(dict.fromkeys(M.subject)); rng=np.random.default_rng(42)
perm=rng.permutation(len(subs)); h1=set(np.array(subs)[perm[:70]]); h2=set(np.array(subs)[perm[70:]])
def thresh_rule(dev, col, direction):
    best=(0,None)
    cand=np.unique(np.quantile(dev[col],np.linspace(0.05,0.95,19)))
    for t in cand:
        pred=(dev[col]<t) if direction<0 else (dev[col]>t)
        a=(pred.values==dev.err.values).mean()
        if a>best[0]: best=(a,t)
    return best[1]
def evaluate(hold, col, t, direction):
    pred=(hold[col]<t) if direction<0 else (hold[col]>t)
    acc=float((pred.values==hold.err.values).mean())
    r=np.random.default_rng(7); e=hold.err.values
    null=[float((pred.values==r.permutation(e)).mean()) for _ in range(2000)]
    base=float(max(e.mean(),1-e.mean()))
    return dict(threshold=float(t),acc=acc,base_rate=float(e.mean()),majority=base,p=float(np.mean(np.array(null)>=acc)),
                sens=float(((pred==1)&(hold.err==1)).sum()/max(1,(hold.err==1).sum())),
                spec=float(((pred==0)&(hold.err==0)).sum()/max(1,(hold.err==0).sum())))
out={}
for col,direction in [('gap_std',-1),('margin',-1)]:
    for name,dev,hold in [('foldA',M[M.subject.isin(h1)],M[M.subject.isin(h2)]),('foldB',M[M.subject.isin(h2)],M[M.subject.isin(h1)])]:
        t=thresh_rule(dev,col,direction); res=evaluate(hold,col,t,direction); res['derivation_acc']=float(thresh_rule(dev,col,direction) is not None)
        out[f'{col}_{name}']=res
        print(f'{col:8s} {name}: threshold {t:.4f} -> held-out acc {res["acc"]:.3f} (majority {res["majority"]:.3f}, error base rate {res["base_rate"]:.3f}) sens {res["sens"]:.3f} spec {res["spec"]:.3f} perm p={res["p"]:.4f}')
json.dump(out,open(OAS+'/out/results_near_tie.json','w'),indent=1)
# vote changes per evaluation unit, 5-NN
N=pd.read_csv(EXP+'/3_neighbour_list.csv')
g=N.groupby('evaluation_subject')
rows=[]
for s,d in g:
    ch_full=(d.label_before!=d.label_after_full_swap).sum()
    ch_3m=(d.label_before!=d.label_after_arm3m).sum()
    same=d.same_person.sum()
    rows.append(dict(subject=s,same_person_in_top5=same,changed_full=int(ch_full),changed_arm3m=int(ch_3m)))
V=pd.DataFrame(rows); V.to_csv(OAS+'/out/vote_changes.csv',index=False)
print('\nvotes changed per held-out scan, full swap:'); print(V.changed_full.value_counts().sort_index().to_string())
print('votes changed per held-out scan, arm3m (targeted only):')
print(V[V.changed_arm3m>0].changed_arm3m.value_counts().sort_index().to_string())
print('mean changed votes full swap %.3f -> movement %.4f'%(V.changed_full.mean(),V.changed_full.mean()/5))
targ=V[V.changed_arm3m>0]; print('mean changed votes on targeted %d units %.3f -> movement %.4f'%(len(targ),targ.changed_arm3m.mean(),targ.changed_arm3m.mean()/5))
