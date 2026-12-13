import pandas as pd, numpy as np, json, sys
d=pd.read_csv(sys.argv[1] if len(sys.argv)>1 else 'scores_per_subject.csv')
rng=np.random.default_rng(11); npair=int(d.pair_index.max())+1
def eff(mask):
    dd=d[mask]; obs=(dd.v_own-dd.v_unrelated).mean()
    bs=[]
    for _ in range(2000):
        pi=rng.integers(0,npair,npair)
        idx=[i for p in pi for i in d.index[d.pair_index==p]]
        sub=d.loc[idx]; sub=sub[mask.loc[idx]]
        if len(sub): bs.append((sub.v_own-sub.v_unrelated).mean())
    return dict(mean=float(obs),ci=[float(np.percentile(bs,2.5)),float(np.percentile(bs,97.5))],n=int(mask.sum()))
m_all=d.targeted.astype(bool); m_match=(d.direction_matched.astype(bool)); m_un=d.targeted.astype(bool)&~d.direction_matched.astype(bool)
out=dict(effect_all65=eff(m_all),effect_direction_matched=eff(m_match),effect_not_matched=eff(m_un))
print(json.dumps(out,indent=1)); json.dump(out,open('recomputed.json','w'),indent=1)
