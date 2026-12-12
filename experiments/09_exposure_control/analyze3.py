
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
EXP = _root("exposure")
KG = _root("kaggle")
# --- end shim ---

import json, numpy as np, os
NAMES=['Mild','Moderate','NonDemented','VeryMild']
def load(S):
    P={'A':{},'B':{}}
    for ARM in 'AB':
        for F in range(5):
            p='state/pred_%s_%d_s%d.json'%(ARM,F,S)
            for k,v in json.load(open(p)).items(): P[ARM][k]=v
    return P
def stats(P,ARM,subs=None):
    subs=sorted(P[ARM]) if subs is None else subs
    lab=np.array([P[ARM][s]['label'] for s in subs])
    pr=np.array([P[ARM][s]['probs'] for s in subs]); pred=pr.argmax(1)
    r=[float((pred[lab==c]==c).mean()) if (lab==c).sum() else np.nan for c in range(4)]
    return (pred==lab).mean(), np.nanmean(r), r, lab, pred
out={}
for S in (0,1,2):
    P=load(S); subs=sorted(P['A'])
    for ARM in 'AB':
        acc,bal,r,lab,pred=stats(P,ARM)
        out.setdefault(S,{})[ARM]=dict(acc=float(acc),bal=float(bal),rec=[float(x) for x in r],
                                       pred=np.bincount(pred,minlength=4).tolist())
print('=== pooled per seed (347 subjects) ===')
for S in (0,1,2):
    a,b=out[S]['A'],out[S]['B']
    print('seed %d  A acc %.4f bal %.4f  B acc %.4f bal %.4f   dacc %+.4f dbal %+.4f'%(
        S,a['acc'],a['bal'],b['acc'],b['bal'],a['acc']-b['acc'],a['bal']-b['bal']))
    print('        A rec',[round(x,3) for x in a['rec']],'B rec',[round(x,3) for x in b['rec']])
print()
print('=== per-fold A-B accuracy, every seed (primary result) ===')
print('fold   seed0    seed1    seed2     mean+-sd over seeds')
d={}
for F in range(5):
    row=[]
    for S in (0,1,2):
        P=load(S); sub=[s for s in sorted(P['A']) if s in json.load(open('state/pred_%s_%d_s%d.json'%('A',F,S)))]
        aA=stats(P,'A',sub)[0]; aB=stats(P,'B',sub)[0]; row.append(aA-aB)
    d[F]=row
    print(' f%d   %+.3f   %+.3f   %+.3f     %+.3f +- %.3f'%(F,row[0],row[1],row[2],np.mean(row),np.std(row)))
allg=np.array([d[F][s] for F in range(5) for s in range(3)])
print('fold gaps: mean %+.3f  sd %.3f  min %+.3f  max %+.3f  positive in %d of 15'%(
    allg.mean(),allg.std(),allg.min(),allg.max(),(allg>0).sum()))
print()
print('=== per-fold balanced accuracy A-B ===')
for F in range(5):
    row=[]
    for S in (0,1,2):
        P=load(S); sub=[s for s in sorted(P['A']) if s in json.load(open('state/pred_%s_%d_s%d.json'%('A',F,S)))]
        row.append(stats(P,'A',sub)[1]-stats(P,'B',sub)[1])
    print(' f%d   %+.3f   %+.3f   %+.3f     %+.3f +- %.3f'%(F,row[0],row[1],row[2],np.mean(row),np.std(row)))
print()
print('=== collapse diagnostic: modal predicted class per fit and its share ===')
coll={}
for S in (0,1,2):
    for F in range(5):
        for ARM in 'AB':
            P=json.load(open('state/pred_%s_%d_s%d.json'%(ARM,F,S)))
            pred=np.array([P[s]['probs'] for s in sorted(P)]).argmax(1)
            cnt=np.bincount(pred,minlength=4); m=int(cnt.argmax())
            coll[(S,F,ARM)]=(NAMES[m],cnt[m]/len(pred))
            print(' seed%d f%d %s -> %-11s share %.2f  (dist %s)'%(S,F,ARM,NAMES[m],cnt[m]/len(pred),cnt.tolist()))
# does collapse track seed or arm?
print()
print('=== does the collapsed class agree between arms within a (seed,fold)? ===')
agree_arm=sum(1 for S in (0,1,2) for F in range(5) if coll[(S,F,'A')][0]==coll[(S,F,'B')][0])
print('same collapsed class in both arms: %d of 15 fold-seed pairs'%agree_arm)
for F in range(5):
    print('  f%d:'%F, ' | '.join('s%d A=%s B=%s'%(S,coll[(S,F,'A')][0][:6],coll[(S,F,'B')][0][:6]) for S in (0,1,2)))
print()
print('=== seed-averaged per-class recall change A-B vs audit ===')
drec=np.mean([[out[S]['A']['rec'][c]-out[S]['B']['rec'][c] for c in range(4)] for S in (0,1,2)],axis=0)
sd=np.std([[out[S]['A']['rec'][c]-out[S]['B']['rec'][c] for c in range(4)] for S in (0,1,2)],axis=0)
audit=np.array([0.762,0.0,-0.184,0.551])
for c in range(4):
    print('  %-12s A-B %+.3f (sd over seeds %.3f)   audit %+.3f  sign %s'%(
        NAMES[c],drec[c],sd[c],audit[c],'agree' if np.sign(drec[c])==np.sign(audit[c]) or audit[c]==0 else 'REVERSED'))
print('  pearson r over 4 classes: %.3f'%np.corrcoef(drec,audit)[0,1])
print()
print('=== seed-averaged bootstrap (subjects resampled, arms paired, seeds averaged) ===')
Ps=[load(S) for S in (0,1,2)]
subs=sorted(Ps[0]['A']); lab=np.array([Ps[0]['A'][s]['label'] for s in subs])
prA=np.array([[Ps[S]['A'][s]['probs'] for s in subs] for S in range(3)])
prB=np.array([[Ps[S]['B'][s]['probs'] for s in subs] for S in range(3)])
pA=prA.argmax(2); pB=prB.argmax(2)
rng=np.random.RandomState(7); da=[]; db=[]
for _ in range(1000):
    idx=rng.randint(0,len(subs),len(subs)); l=lab[idx]
    accd=np.mean([(pA[s][idx]==l).mean()-(pB[s][idx]==l).mean() for s in range(3)])
    bald=[]
    for s in range(3):
        ra=[(pA[s][idx][l==c]==c).mean() for c in range(4) if (l==c).sum()]
        rb=[(pB[s][idx][l==c]==c).mean() for c in range(4) if (l==c).sum()]
        bald.append(np.mean(ra)-np.mean(rb))
    da.append(accd); db.append(np.mean(bald))
print('paired A-B accuracy  %+.4f  95%% CI [%+.4f, %+.4f]'%(np.mean(da),*np.percentile(da,[2.5,97.5])))
print('paired A-B balanced  %+.4f  95%% CI [%+.4f, %+.4f]'%(np.mean(db),*np.percentile(db,[2.5,97.5])))
json.dump(dict(out={str(k):v for k,v in out.items()}, foldgap={str(k):v for k,v in d.items()},
               collapse={'%d_%d_%s'%k:list(v) for k,v in coll.items()},
               seedavg_drec=drec.tolist(), seedavg_drec_sd=sd.tolist(),
               ci_acc=np.percentile(da,[2.5,97.5]).tolist(), ci_bal=np.percentile(db,[2.5,97.5]).tolist()),
          open('results_3seed.json','w'), indent=1)
