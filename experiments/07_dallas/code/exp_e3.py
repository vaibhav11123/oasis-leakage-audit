import numpy as np, json, csv, time, os, sys
from sklearn.metrics import balanced_accuracy_score
from common import load, cp, readouts, D
Z,meta,idx=load()
def control(people,wq,tag,nseed=25):
    G=np.stack([Z[idx[(p,'wave1')]] for p in people]); Q=np.stack([Z[idx[(p,wq)]] for p in people])
    N=len(people); y=np.arange(N)
    accs={m:{a:[] for a in 'ABD'} for m in readouts(0)}
    baccs={m:{a:[] for a in 'ABD'} for m in readouts(0)}
    perperson={m:{a:np.zeros(N) for a in 'ABD'} for m in readouts(0)}
    outrows=[]
    t0=time.time()
    for s in range(nseed):
        seed=1000+s; rng=np.random.RandomState(seed)
        yl=rng.permutation(np.array([0]*(N//2)+[1]*(N-N//2)))
        fold=rng.permutation(N)%5
        rd=readouts(s)
        for name,f in rd.items():
            # arm A: train all wave1, eval all wave2
            pa=f(G,yl,Q); ca=(pa==yl); accs[name]['A'].append(ca.mean()); baccs[name]['A'].append(balanced_accuracy_score(yl,pa))
            perperson[name]['A']+=ca
            # arms B and D: person-level 5-fold
            cb=np.zeros(N,bool); cd=np.zeros(N,bool)
            for k in range(5):
                te=np.where(fold==k)[0]; tr=np.where(fold!=k)[0]
                pb=f(G[tr],yl[tr],Q[te]); cb[te]=(pb==yl[te])
                # deranged: eval people's training labels swapped among themselves
                d=rng.permutation(len(te))
                while len(te)>1 and np.any(d==np.arange(len(te))): d=rng.permutation(len(te))
                yd=yl.copy(); yd[te]=yl[te][d]
                pd=f(G,yd,Q[te]); cd[te]=(pd==yl[te])
            accs[name]['B'].append(cb.mean()); baccs[name]['B'].append(balanced_accuracy_score(yl,np.where(cb,yl,1-yl)))
            accs[name]['D'].append(cd.mean()); baccs[name]['D'].append(balanced_accuracy_score(yl,np.where(cd,yl,1-yl)))
            perperson[name]['B']+=cb; perperson[name]['D']+=cd
        for name in rd:
            for a in 'ABD':
                outrows.append([tag,seed,name,a,float(accs[name][a][-1]),float(baccs[name][a][-1])])
        if s%5==0: print(tag,'seed',seed,'%.1fs'%(time.time()-t0),flush=True)
    res={}
    for name in accs:
        res[name]={}
        for a in 'ABD':
            pp=perperson[name][a]/nseed
            bs=[]
            rngb=np.random.RandomState(7)
            for b in range(2000):
                i=rngb.randint(0,N,N); bs.append(pp[i].mean())
            res[name][a]={'acc_mean':float(np.mean(accs[name][a])),'acc_sd':float(np.std(accs[name][a])),
                          'bacc_mean':float(np.mean(baccs[name][a])),'bacc_sd':float(np.std(baccs[name][a])),
                          'person_acc':float(pp.mean()),'boot':[float(np.percentile(bs,2.5)),float(np.percentile(bs,97.5))]}
        print('%s %-9s A %.3f+-%.3f  B %.3f+-%.3f  D %.3f+-%.3f | person A %.3f [%.3f,%.3f]'%(tag,name,
              res[name]['A']['acc_mean'],res[name]['A']['acc_sd'],res[name]['B']['acc_mean'],res[name]['B']['acc_sd'],
              res[name]['D']['acc_mean'],res[name]['D']['acc_sd'],res[name]['A']['person_acc'],*res[name]['A']['boot']),flush=True)
    return res,outrows
tag=sys.argv[1]
people,wq=(meta['cohort'],'wave2') if tag=='w1w2' else (meta['cohort3'],'wave3')
r,rows=control(people,wq,tag)
with open(D+'/work/shuffled_%s.csv'%tag,'w',newline='') as f:
    w=csv.writer(f); w.writerow(['arm_tag','seed','readout','arm','acc','bacc']); w.writerows(rows)
json.dump(r,open(D+'/work/e3_%s.json'%tag,'w'),indent=1)
print('rows',len(rows))
