
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
EXP = _root("exposure")
KG = _root("kaggle")
# --- end shim ---

import json, numpy as np
CLS = ['Non Demented','Very mild Dementia','Mild Dementia','Moderate Dementia']
c2i = {'Mild Dementia':0,'Moderate Dementia':1,'Non Demented':2,'Very mild Dementia':3}
def load():
    P = {'A':{}, 'B':{}}
    for ARM in 'AB':
        for F in range(5):
            for k, v in json.load(open(EXP+'/work/state/pred_%s_%d.json' % (ARM, F))).items():
                P[ARM][k] = v
    return P
def metrics(P, arm):
    subs = sorted(P[arm])
    lab = np.array([P[arm][s]['label'] for s in subs])
    pr = np.array([P[arm][s]['probs'] for s in subs])
    pred = pr.argmax(1)
    acc = float((pred == lab).mean())
    rec = []
    for c in range(4):
        m = lab == c
        rec.append(float((pred[m] == c).mean()) if m.sum() else float('nan'))
    bal = float(np.nanmean(rec))
    return subs, lab, pred, acc, rec, bal
def boot(P, n=1000, seed=7):
    subs = sorted(P['A']); lab = np.array([P['A'][s]['label'] for s in subs])
    prA = np.array([P['A'][s]['probs'] for s in subs]).argmax(1)
    prB = np.array([P['B'][s]['probs'] for s in subs]).argmax(1)
    rng = np.random.RandomState(seed); dacc=[]; dbal=[]
    for _ in range(n):
        idx = rng.randint(0, len(subs), len(subs))
        l, a, b = lab[idx], prA[idx], prB[idx]
        dacc.append((a==l).mean() - (b==l).mean())
        ba=[];bb=[]
        for c in range(4):
            m = l==c
            if m.sum(): ba.append((a[m]==c).mean()); bb.append((b[m]==c).mean())
        dbal.append(np.mean(ba)-np.mean(bb))
    return np.percentile(dacc,[2.5,97.5]), np.percentile(dbal,[2.5,97.5])
def slice_recalls(P, arm):
    lab = np.array([P[arm][s]['label'] for s in sorted(P[arm])])
    sc = np.array([P[arm][s]['slice_counts'] for s in sorted(P[arm])])
    tot = sc.sum(1)
    out=[]
    for c in range(4):
        m = lab==c
        out.append(float(sc[m,c].sum()/tot[m].sum()) if m.sum() else float('nan'))
    return out
P = load()
res = {}
for arm in 'AB':
    subs, lab, pred, acc, rec, bal = metrics(P, arm)
    res[arm] = dict(n=len(subs), acc=acc, bal=bal, recall=rec, slice_recall=slice_recalls(P, arm))
    print(arm, 'subjects', len(subs), 'acc %.4f bal %.4f' % (acc, bal))
    print('   subject-level recalls (ND, VM, Mild, Mod):', [round(x,4) for x in rec])
    print('   slice-level  recalls (ND, VM, Mild, Mod):', [round(x,4) for x in res[arm]['slice_recall']])
da = res['A']['acc']-res['B']['acc']; db = res['A']['bal']-res['B']['bal']
ci_acc, ci_bal = boot(P)
print('paired A-B accuracy  %.4f  95%%CI [%.4f, %.4f]' % (da, ci_acc[0], ci_acc[1]))
print('paired A-B balanced  %.4f  95%%CI [%.4f, %.4f]' % (db, ci_bal[0], ci_bal[1]))
d = np.array(res['A']['recall'])-np.array(res['B']['recall'])
audit = np.array([0.808-0.992, 0.603-0.052, 0.857-0.095, 0.000-0.000])
print('per-class recall diff A-B  :', [round(x,4) for x in d])
print('audit image-random minus grouped:', [round(x,4) for x in audit])
print('sign match:', [bool(np.sign(d[i])==np.sign(audit[i])) for i in range(4)])
print('pearson r over 4 classes:', round(float(np.corrcoef(d, audit)[0,1]),3))
json.dump(dict(res=res, diff_acc=da, diff_bal=db, ci_acc=ci_acc.tolist(), ci_bal=ci_bal.tolist(),
               recall_diff=d.tolist(), audit_diff=audit.tolist()),
          open(EXP+'/work/results.json','w'), indent=1)
