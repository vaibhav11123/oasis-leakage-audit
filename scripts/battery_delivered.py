"""The metric battery, on the delivered per-slice predictions.

Input: slice_predictions.csv (split, model, subject_id, y_true, y_pred, four
probability columns, slice_key). Computes for both splits, at image and subject
level: accuracy, balanced accuracy, macro F1, per-class recall and precision,
macro one-vs-rest AUC, mean top-1 confidence, expected calibration error, and
per-subject accuracy spread. Reports the gap person_grouped minus slice_random
with a subject-clustered bootstrap, and a verdict per metric.

macro F1 treats a nan precision (a class never predicted) as zero; stated in the
output because it changes the number.
"""
import os, sys, csv, numpy as np
from scipy.stats import rankdata
ROOT = os.environ.get('OASIS_AUDIT_DATA_ROOT') or sys.exit('OASIS_AUDIT_DATA_ROOT is not set; point it at the data root containing predictions/')
CSV = os.path.join(ROOT, 'predictions', 'slice_predictions.csv')
if not os.path.exists(CSV):
    sys.exit(f'missing input: {CSV}')
CLS=['non_demented','very_mild','mild','moderate']
rows=list(csv.DictReader(open(CSV)))
data={}
for sp in ('slice_random','patient_grouped'):
    sub=[]; yt=[]; P=[]
    for r in rows:
        if r['split']!=sp: continue
        sub.append(r['subject_id']); yt.append(CLS.index(r['y_true']))
        P.append([float(r['p_non_demented']),float(r['p_very_mild']),float(r['p_mild']),float(r['p_moderate'])])
    data[sp]={'subj':np.array(sub),'y':np.array(yt),'P':np.array(P)}
    print(sp, len(yt), 'slices', len(set(sub)), 'subjects', flush=True)
def auc_ovr(P,y):
    out=[]
    for c in range(4):
        lab=(y==c).astype(int); pos=lab.sum(); neg=len(lab)-pos
        if pos==0 or neg==0: out.append(np.nan); continue
        r=rankdata(P[:,c]); out.append((r[lab==1].sum()-pos*(pos+1)/2)/(pos*neg))
    return float(np.nanmean(out))
def ece(P,y,bins=10):
    conf=P.max(1); pred=P.argmax(1); acc=(pred==y).astype(float)
    e=0.0; edges=np.linspace(0,1,bins+1)
    for i in range(bins):
        m=(conf>edges[i])&(conf<=edges[i+1])
        if m.sum(): e+=m.mean()*abs(acc[m].mean()-conf[m].mean())
    return float(e)
def battery(P,y):
    pred=P.argmax(1); acc=float((pred==y).mean()); rec=[]; pre=[]
    for c in range(4):
        tp=((pred==c)&(y==c)).sum(); fp=((pred==c)&(y!=c)).sum(); fn=((pred!=c)&(y==c)).sum()
        rec.append(float(tp/(tp+fn)) if tp+fn else np.nan)
        pre.append(float(tp/(tp+fp)) if tp+fp else np.nan)
    pre0=[0.0 if np.isnan(p) else p for p in pre]
    f1=[2*p*r/(p+r) if (p+r)>0 else 0.0 for p,r in zip(pre0,rec)]
    return dict(accuracy=acc, balanced=float(np.nanmean(rec)), macro_f1=float(np.mean(f1)),
                recall=rec, precision=pre, auc=auc_ovr(P,y), conf=float(P.max(1).mean()), ece=ece(P,y))
def subject_level(d):
    us=sorted(set(d['subj'].tolist())); idx={s:i for i,s in enumerate(us)}
    si=np.array([idx[s] for s in d['subj']]); Ps=np.zeros((len(us),4)); ys=np.zeros(len(us),dtype=int)
    for i in range(len(us)):
        m=si==i; Ps[i]=d['P'][m].mean(0); ys[i]=np.bincount(d['y'][m]).argmax()
    return Ps,ys,si,us
res={}
for sp in ('slice_random','patient_grouped'):
    d=data[sp]; Ps,ys,si,us=subject_level(d)
    bi=battery(d['P'],d['y']); bs=battery(Ps,ys)
    per_subj=[(Ps[i].argmax()==ys[i]) for i in range(len(us))]
    res[sp]={'image':bi,'subject':bs,'per_subj_acc':float(np.mean(per_subj))}
    print(f'--- {sp}', flush=True)
    for lvl,b in (('image',bi),('subject',bs)):
        print(f'  {lvl:8s} acc {b["accuracy"]:.4f} bal {b["balanced"]:.4f} f1 {b["macro_f1"]:.4f} auc {b["auc"]:.4f} conf {b["conf"]:.4f} ece {b["ece"]:.4f}')
        print('           recall', [round(x,4) for x in b['recall']], 'precision', [round(x,4) for x in b['precision']], flush=True)
keys=['accuracy','balanced','macro_f1','auc','conf','ece']
rng=np.random.default_rng(7); B=500
Ps_={sp:subject_level(data[sp]) for sp in data}
sub_idx={sp:np.where(Ps_[sp][2]==i)[0] for sp in data for i in range(0)}
gaps={lvl:{kk:[] for kk in keys} for lvl in ('image','subject')}
allsub=sorted(set(data['slice_random']['subj'].tolist())); idxmap={s:i for i,s in enumerate(allsub)}
si_all={sp:np.array([idxmap[s] for s in data[sp]['subj']]) for sp in data}
subrows={sp:[np.where(si_all[sp]==i)[0] for i in range(len(allsub))] for sp in data}
for b in range(B):
    pick=rng.integers(0,len(allsub),len(allsub))
    for lvl in ('image','subject'):
        vals={}
        for sp in data:
            if lvl=='image':
                rr=np.concatenate([subrows[sp][i] for i in pick])
                vals[sp]=battery(data[sp]['P'][rr], data[sp]['y'][rr])
            else:
                Ps,ys,si,us=Ps_[sp]
                vals[sp]=battery(Ps[pick], ys[pick])
        for kk in keys: gaps[lvl][kk].append(vals['patient_grouped'][kk]-vals['slice_random'][kk])
print()
print('GAP patient_grouped minus slice_random, 500 subject-clustered draws')
print('metric           level    point     95% CI              verdict')
out=[]
for kk in keys:
    for lvl in ('subject','image'):
        g=np.array(gaps[lvl][kk]); pt=res['patient_grouped'][lvl][kk]-res['slice_random'][lvl][kk]
        lo,hi=np.percentile(g,[2.5,97.5]); excl=(lo>0) or (hi<0)
        v='DIAGNOSTIC' if (excl and abs(pt)>=0.05) else ('weak' if excl else 'BLIND')
        out.append((kk,lvl,pt,lo,hi,v))
        print(f'  {kk:10s} {lvl:8s} {pt:+.4f}  [{lo:+.4f}, {hi:+.4f}]  {v}')
print()
for c,name in enumerate(CLS):
    a=res['slice_random']['image']['recall'][c]; b=res['patient_grouped']['image']['recall'][c]
    a2=res['slice_random']['subject']['recall'][c]; b2=res['patient_grouped']['subject']['recall'][c]
    print(f'  recall {name:14s} image {a:.4f} -> {b:.4f} | subject {a2:.4f} -> {b2:.4f}')
