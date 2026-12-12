import numpy as np, json, csv, sys, os
from sklearn.metrics import balanced_accuracy_score
from common import cp, readouts, D
def rank1(G,Q):
    Gn=G/np.linalg.norm(G,axis=1,keepdims=True); Qn=Q/np.linalg.norm(Q,axis=1,keepdims=True)
    S=Qn@Gn.T; r=np.array([int(np.where(np.argsort(-S[i])==i)[0][0])+1 for i in range(len(G))])
    marg=[float(S[i,i]-np.max(np.delete(S[i],i))) for i in range(len(G))]
    return r,marg,S
def run_arm(tag,G,Q,nseed=25):
    N=len(G); r,marg,S=rank1(G,Q); k=int((r==1).sum()); lo,hi=cp(k,N)
    out={'n':N,'rank1':k,'rate':k/N,'cp':[lo,hi],'chance':1/N,'median_rank':int(np.median(r)),
         'top10':int((r<=10).sum()),'cos_own':float(np.mean([ (G[i]/np.linalg.norm(G[i]))@(Q[i]/np.linalg.norm(Q[i])) for i in range(N)]))}
    print('%s N=%d rank1 %d/%d = %.4f [%.3f,%.3f] chance %.4f medrank %d top10 %d'%(tag,N,k,N,k/N,lo,hi,1/N,out['median_rank'],out['top10']),flush=True)
    y=np.arange(N); out['readouts']={}; preds={}
    for name,f in readouts(0).items():
        p=f(G,y,Q); out['readouts'][name]={'k':int((p==y).sum()),'n':N,'acc':float((p==y).mean()),'cp':cp(int((p==y).sum()),N)}
        preds[name]=p
        print('   %-9s %.4f [%.3f,%.3f]'%(name,out['readouts'][name]['acc'],*out['readouts'][name]['cp']),flush=True)
    # shuffled-label control
    accs={m:{a:[] for a in 'ABD'} for m in readouts(0)}; baccs={m:{a:[] for a in 'ABD'} for m in readouts(0)}
    pp={m:{a:np.zeros(N) for a in 'ABD'} for m in readouts(0)}
    for s in range(nseed):
        rng=np.random.RandomState(1000+s)
        yl=rng.permutation(np.array([0]*(N//2)+[1]*(N-N//2))); fold=rng.permutation(N)%5
        for name,f in readouts(s).items():
            pa=f(G,yl,Q); accs[name]['A'].append((pa==yl).mean()); baccs[name]['A'].append(balanced_accuracy_score(yl,pa)); pp[name]['A']+=(pa==yl)
            cb=np.zeros(N,bool); cd=np.zeros(N,bool)
            for kf in range(5):
                te=np.where(fold==kf)[0]; tr=np.where(fold!=kf)[0]
                pb=f(G[tr],yl[tr],Q[te]); cb[te]=(pb==yl[te])
                d=rng.permutation(len(te))
                while len(te)>1 and np.any(d==np.arange(len(te))): d=rng.permutation(len(te))
                yd=yl.copy(); yd[te]=yl[te][d]
                pd=f(G,yd,Q[te]); cd[te]=(pd==yl[te])
            accs[name]['B'].append(cb.mean()); accs[name]['D'].append(cd.mean())
            baccs[name]['B'].append(balanced_accuracy_score(yl,np.where(cb,yl,1-yl))); baccs[name]['D'].append(balanced_accuracy_score(yl,np.where(cd,yl,1-yl)))
            pp[name]['B']+=cb; pp[name]['D']+=cd
    out['shuffled']={}
    for name in accs:
        out['shuffled'][name]={}
        for a in 'ABD':
            p_=pp[name][a]/nseed; rngb=np.random.RandomState(7)
            bs=[p_[rngb.randint(0,N,N)].mean() for _ in range(2000)]
            out['shuffled'][name][a]={'acc_mean':float(np.mean(accs[name][a])),'acc_sd':float(np.std(accs[name][a])),
                'bacc_mean':float(np.mean(baccs[name][a])),'person_acc':float(p_.mean()),
                'boot':[float(np.percentile(bs,2.5)),float(np.percentile(bs,97.5))]}
        print('   shuffled %-9s A %.3f B %.3f D %.3f'%(name,out['shuffled'][name]['A']['acc_mean'],out['shuffled'][name]['B']['acc_mean'],out['shuffled'][name]['D']['acc_mean']),flush=True)
    out['preds']=np.stack([preds[k] for k in ['centroid','logreg','knn1','knn5','mlp']])
    out['ranks']=r; out['margins']=marg
    return out
which=sys.argv[1]
res={}
if which in ('arm2','both'):
    G=np.load(D+'/work/arm2_G.npy'); 
    for lab,Qf in (('2P','arm2_Q_2P'),('2S','arm2_Q_2S')):
        print('=== ARM 2 readout',lab,'(T1 gallery wave1 vs T2 query wave1) ===',flush=True)
        r=run_arm('arm2_'+lab,G,np.load(D+'/work/%s.npy'%Qf))
        np.save(D+'/work/preds_arm2_%s.npy'%lab,r.pop('preds'))
        json.dump({k:(v if k not in ('ranks','margins') else [int(x) for x in v] if k=='ranks' else v) for k,v in r.items()},
                  open(D+'/work/T2_arm2_%s.json'%lab,'w'),indent=1)
if which in ('arm1','both'):
    print('=== ARM 1 (T2 gallery wave1 vs T2 query wave3, eight years) ===',flush=True)
    r=run_arm('arm1',np.load(D+'/work/arm1_G.npy'),np.load(D+'/work/arm1_Q.npy'))
    np.save(D+'/work/preds_arm1.npy',r.pop('preds'))
    json.dump({k:(v if k not in ('ranks','margins') else [int(x) for x in v] if k=='ranks' else v) for k,v in r.items()},
              open(D+'/work/T2_arm1.json','w'),indent=1)
print('done',which)
