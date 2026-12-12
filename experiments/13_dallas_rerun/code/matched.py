"""Matched-size comparison: the frozen T1 features restricted to the same 86 people as arm 1.
Derived from frozen Z; no frozen number is changed or restated."""
import numpy as np, json, csv, os
from common import load, cp, D
Z,meta,idx=load(); coh3=meta['cohort3']
man={(r['participant_id'],r['wave']) for r in csv.DictReader(open(D+'/work/manifest_t2.csv'))}
p86=[p for p in coh3 if (p,'wave1') in man and (p,'wave3') in man]
print('matched people',len(p86))
def rank1(G,Q):
    Gn=G/np.linalg.norm(G,axis=1,keepdims=True); Qn=Q/np.linalg.norm(Q,axis=1,keepdims=True)
    S=Qn@Gn.T; return np.array([int(np.where(np.argsort(-S[i])==i)[0][0])+1 for i in range(len(G))])
out={}
for tag,wq in (('t1_w1w3',['wave3']),('t1_w1w2',['wave2'])):
    G=np.stack([Z[idx[(p,'wave1')]] for p in p86]); Q=np.stack([Z[idx[(p,wq[0])]] for p in p86])
    r=rank1(G,Q); k=int((r==1).sum()); lo,hi=cp(k,len(p86))
    out[tag]={'n':len(p86),'rank1':k,'rate':k/len(p86),'cp':[lo,hi],'median_rank':int(np.median(r)),'top10':int((r<=10).sum())}
    print('%s restricted to the same %d: %d = %.4f [%.3f,%.3f] medrank %d'%(tag,len(p86),k,k/len(p86),lo,hi,out[tag]['median_rank']))
json.dump(out,open(D+'/work/matched86.json','w'),indent=1)
