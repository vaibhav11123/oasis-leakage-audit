import numpy as np, json, csv, time, os, sys
from common import load, cp, readouts, D
Z,meta,idx=load(); coh=meta['cohort']; coh3=meta['cohort3']
def arm(people,wq,wg='wave1',tag=''):
    G=np.stack([Z[idx[(p,wg)]] for p in people]); Q=np.stack([Z[idx[(p,wq)]] for p in people])
    t0=time.time()
    # E1 cosine rank-1
    Gn=G/np.linalg.norm(G,axis=1,keepdims=True); Qn=Q/np.linalg.norm(Q,axis=1,keepdims=True)
    S=Qn@Gn.T
    own=np.arange(len(people))
    order=np.argsort(-S,axis=1)
    rank=np.array([int(np.where(order[i]==i)[0][0])+1 for i in range(len(people))])
    r1=int((rank==1).sum()); lo,hi=cp(r1,len(people))
    marg=[float(S[i,i]-np.max(np.delete(S[i],i))) for i in range(len(people))]
    print('%s N=%d rank1 %d (%.4f) CP[%.3f,%.3f] median rank %d  %.1fs'%(tag,len(people),r1,r1/len(people),lo,hi,int(np.median(rank)),time.time()-t0),flush=True)
    # E2 identity readouts
    out={}
    preds={}
    y=np.arange(len(people))
    for name,f in readouts(0).items():
        t1=time.time(); p=f(G,y,Q); acc=float((p==y).mean()); l,h=cp(int((p==y).sum()),len(people))
        out[name]={'acc':acc,'k':int((p==y).sum()),'n':len(people),'cp':[l,h]}
        preds[name]=p
        print('%s   %-9s acc %.4f [%.3f,%.3f]  %.1fs'%(tag,name,acc,l,h,time.time()-t1),flush=True)
    return dict(people=people,G=G,Q=Q,rank=rank,marg=marg,readouts=out,preds=preds,y=y)
res={}
for tag,people,wq in [('w1w2',coh,'wave2'),('w1w3',coh3,'wave3')]:
    r=arm(people,wq,tag=tag); res[tag]=r
    with open(D+'/work/rank1_%s.csv'%tag,'w',newline='') as f:
        w=csv.writer(f); w.writerow(['participant_id','wave1_age','rank','correct','cosine_own','cosine_margin'])
        for i,p in enumerate(people):
            w.writerow([p,'',int(r['rank'][i]),int(r['rank'][i]==1),float(r['G'][i]@r['Q'][i]/(np.linalg.norm(r['G'][i])*np.linalg.norm(r['Q'][i]))),r['marg'][i]])
    with open(D+'/work/readouts_%s.json'%tag,'w') as f:
        json.dump({k:v for k,v in r['readouts'].items()},f,indent=1)
    np.save(D+'/work/preds_%s.npy'%tag,np.stack([r['preds'][k] for k in ['centroid','logreg','knn1','knn5','mlp']]))
json.dump({t:{'n':len(res[t]['people']),'rank1':int((res[t]['rank']==1).sum()),
              'readouts':res[t]['readouts'],
              'rank_dist':{int(k):int((res[t]['rank']==k).sum()) for k in range(1,11)}} for t in res},
          open(D+'/work/e1e2_summary.json','w'),indent=1)
print('done')
