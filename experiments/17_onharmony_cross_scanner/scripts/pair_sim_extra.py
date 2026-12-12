"""Addendum: phase A and phase B similarity arms (they include the GE scanners,
which the four shared scanners do not), and the vendor grouping of the 12
ordered pairs. Same frozen feature step, same readout, one run."""
import os, glob, json, collections
import numpy as np
from sklearn.decomposition import PCA
exec(open('pair_sim.py').read().split("# ---------- arm 1")[0])  # reuse frozen pca_feats, index, F

PA = ['NOT1ACH','NOT2ING','NOT3GEM','OXF1PRI','OXF2PRI','OXF3TRI']
PB = ['NOT1ACH','NOT2ING','NOT4GEP','OXF1PRI','OXF2PRI','OXF4GEP']
PAp = sorted(people_with['NOT3GEM']); PBp = sorted(people_with['OXF4GEP'])
VEND = {'NOT1ACH':'Philips','NOT2ING':'Philips','OXF1PRI':'Siemens','OXF2PRI':'Siemens',
        'NOT3GEM':'GE','OXF3TRI':'Siemens','NOT4GEP':'GE','OXF4GEP':'GE'}
SITE = {'NOT1ACH':'Nottingham','NOT2ING':'Nottingham','NOT3GEM':'Nottingham',
        'OXF1PRI':'Oxford','OXF2PRI':'Oxford','OXF3TRI':'Oxford','NOT4GEP':'Nottingham','OXF4GEP':'Oxford'}

def collect(S, P):
    per = collections.defaultdict(lambda: dict(same=[], diff=[], contrast=[], auc=[])); pairtab={}
    for (A,B) in [(a,b) for a in S for b in S if a!=b]:
        Pab=[p for p in P if (p,A) in have and (p,B) in have]
        gi=[index[(p,A,1)] for p in Pab]; qi=[index[(p,B,1)] for p in Pab]
        Z=pca_feats(F[np.array(gi+qi)], np.arange(len(gi)))
        S_=unit(Z[len(gi):])@unit(Z[:len(gi)]).T
        for j,p in enumerate(Pab):
            same=S_[j,j]; diff=np.delete(S_[j],j)
            per[p]['same'].append(float(same)); per[p]['diff'].append(float(diff.mean()))
            per[p]['contrast'].append(float(same-diff.mean())); per[p]['auc'].append(auc_person(np.array([same]),diff))
        pairtab[f'{A}->{B}']=dict(n=len(Pab), same=float(np.mean(np.diag(S_))),
            diff=float(np.mean(S_[~np.eye(len(Pab),dtype=bool)])),
            auc=float(np.mean([auc_person(np.array([S_[j,j]]), np.delete(S_[j],j)) for j in range(len(Pab))])))
    return per, pairtab

def summ(per):
    return dict(n_people=len(per),
        mean_same=float(np.mean([np.mean(v['same']) for v in per.values()])),
        mean_diff=float(np.mean([np.mean(v['diff']) for v in per.values()])),
        mean_contrast=float(np.mean([np.mean(v['contrast']) for v in per.values()])),
        mean_contrast_ci=boot_ci([np.mean(v['contrast']) for v in per.values()]),
        mean_auc=float(np.mean([np.mean(v['auc']) for v in per.values()])),
        mean_auc_ci=boot_ci([np.mean(v['auc']) for v in per.values()]),
        per_pair={})

out=json.load(open('pair_sim/pair_sim.json'))
for tag,S,P in (('phaseA',PA,PAp),('phaseB',PB,PBp)):
    per,pairtab=collect(S,P); s=summ(per); s['per_pair']=pairtab
    out[f'cross_{tag}']=s
# vendor grouping of the 12 four-scanner pairs
pp=out['cross_4shared']['per_pair']
grp=collections.defaultdict(list)
for k,v in pp.items():
    A,B=k.split('->')
    key='same vendor' if VEND[A]==VEND[B] else 'different vendor'
    grp[key].append(v)
out['vendor_group']={k:dict(n_pairs=len(v), same=float(np.mean([x['same'] for x in v])),
    diff=float(np.mean([x['diff'] for x in v])), auc=float(np.mean([x['auc'] for x in v])),
    pairs=[round(x['auc'],3) for x in v]) for k,v in grp.items()}
# site grouping
grp2=collections.defaultdict(list)
for k,v in pp.items():
    A,B=k.split('->'); grp2['same site' if SITE[A]==SITE[B] else 'different site'].append(v)
out['site_group']={k:dict(n_pairs=len(v), same=float(np.mean([x['same'] for x in v])),
    auc=float(np.mean([x['auc'] for x in v]))) for k,v in grp2.items()}
json.dump(out, open('pair_sim/pair_sim.json','w'), indent=1)
for tag in ('cross_phaseA','cross_phaseB'):
    v=out[tag]; print(tag,'n=%d'%v['n_people'],'same %.3f diff %.3f contrast %.3f %s AUC %.3f %s'%(
        v['mean_same'],v['mean_diff'],v['mean_contrast'],[round(x,3) for x in v['mean_contrast_ci']],
        v['mean_auc'],[round(x,3) for x in v['mean_auc_ci']]))
print('vendor', json.dumps(out['vendor_group'], indent=1))
print('site', json.dumps(out['site_group'], indent=1))
