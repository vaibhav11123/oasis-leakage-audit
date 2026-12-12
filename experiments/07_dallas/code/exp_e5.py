import numpy as np, json, csv, os
from scipy.stats import spearmanr
from common import load, cp, D
Z,meta,idx=load(); coh=meta['cohort']; coh3=meta['cohort3']
import csv as _c
P={r['participant_id']:r for r in _c.DictReader(open(D+'/participants.tsv'),delimiter='\t')}
def num(x):
    try: return float(x)
    except: return None
out={}
for tag,people,wq in [('w1w2',coh,'wave2'),('w1w3',coh3,'wave3')]:
    G=np.stack([Z[idx[(p,'wave1')]] for p in people]); Q=np.stack([Z[idx[(p,wq)]] for p in people])
    Gn=G/np.linalg.norm(G,axis=1,keepdims=True); Qn=Q/np.linalg.norm(Q,axis=1,keepdims=True)
    S=Qn@Gn.T
    own=np.diag(S); off=(S.sum(1)-own)/(len(people)-1)
    rank=np.array([int(np.where(np.argsort(-S[i])==i)[0][0])+1 for i in range(len(people))])
    ages=np.array([num(P[p]['AgeMRI_W1']) for p in people])
    gaps=np.array([num(P[p]['MRIW1toW2' if tag=='w1w2' else 'MRIW1toW3']) for p in people])
    bands={}
    for lo,hi in [(60,69),(70,79),(80,99)]:
        m=(ages>=lo)&(ages<=hi); k=int((rank[m]==1).sum()); n=int(m.sum())
        bands['%d-%d'%(lo,hi)]={'n':n,'rank1':k,'rate':k/n if n else None,'cp':cp(k,n) if n else None}
    rho,pv=spearmanr(gaps,rank)
    out[tag]={'same_person_cosine_mean':float(own.mean()),'different_person_cosine_mean':float(off.mean()),
              'same_minus_diff':float((own-off).mean()),
              'rank1_by_age':bands,'gap_vs_rank_spearman':[float(rho),float(pv)],
              'median_rank':int(np.median(rank)),
              'rank1_of_first_10':int((rank<=10).sum()),'n':len(people)}
    print(tag,'same cos %.4f diff cos %.4f'%(own.mean(),off.mean()),bands,'rho %.3f p %.3f'%(rho,pv),flush=True)
json.dump(out,open(D+'/work/e5_summary.json','w'),indent=1)
