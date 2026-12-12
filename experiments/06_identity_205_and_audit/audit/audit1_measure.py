
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
REL = _root("oasis_release")
# --- end shim ---

import numpy as np, json, os, sys, time
from audit_lib import read_analyze, subject_index, raw_files
import pandas as pd
lo, hi = int(sys.argv[1]), int(sys.argv[2])

def corr_f(a, b):
    a = a - a.mean(); b = b - b.mean()
    return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()))

d = pd.read_excel(REL+'/oasis_cs.xlsx')
d['sess'] = d.ID.str.extract(r'_(MR\d+)$')
mr1 = d[d.sess=='MR1']
ids205 = sorted(mr1[mr1.CDR.isin([0.0,0.5])].ID.tolist())
idx = subject_index()
t0=time.time()
for k in range(lo, min(hi, len(ids205))):
    sid = ids205[k]; out = fREL+'/t1/{sid}.json'
    if os.path.exists(out): continue
    rf = raw_files(idx[sid])
    r = dict(id=sid, k=k, cdr=float(mr1.loc[mr1.ID==sid,'CDR'].iloc[0]), reps=sorted(rf))
    if '1' not in rf or '2' not in rf:
        r['error']='missing mpr-1 or mpr-2'; json.dump(r, open(out,'w')); continue
    a1,h1 = read_analyze(rf['1']); a2,h2 = read_analyze(rf['2'])
    f1 = a1.astype(np.float64); f2 = a2.astype(np.float64)
    r['shape1'], r['shape2'] = h1['shape'], h2['shape']
    if h1['shape']==h2['shape']:
        r['r12'] = corr_f(f1,f2)
        diff = np.abs(a1.astype(np.int32)-a2.astype(np.int32))
        p995 = float(np.percentile(a1,99.5))
        r.update(bitwise_identical=bool(np.array_equal(a1,a2)), maxabsdiff=int(diff.max()),
                 frac_voxels_differ=float((diff>0).mean()), p995=p995,
                 near_identical=bool(r['r12']>=0.9999 and int(diff.max())<=0.01*p995))
        del diff
    if '3' in rf:
        a3,h3 = read_analyze(rf['3']); r['shape3']=h3['shape']
        if h1['shape']==h3['shape']: r['r13'] = corr_f(f1, a3.astype(np.float64))
        del a3
    # between-subject floor vs previous subject in id order
    if k>0:
        prf = raw_files(idx[ids205[k-1]])
        if '1' in prf:
            pa,_ = read_analyze(prf['1'])
            if pa.shape==f1.shape: r['r_between'] = corr_f(pa.astype(np.float64), f1)
            del pa
    G={};P={}
    for tag, arr in (('g',a1),('p',a2)):
        af = arr.astype(np.float32)
        x = af/np.float32(np.percentile(af,99.5))
        G[tag] = x.reshape(32,8,32,8,16,8).mean(axis=(1,3,5)).ravel().astype(np.float32)
    np.savez(fREL+'/t1/{sid}.npz', g=G['g'], p=G['p'])
    keep=('pixdim','orient','generated','scannum','cal_max','cal_min','glmax','glmin','descrip','originator','exp_date','exp_time','hdr_md5','shape','endian')
    r['hdr1']={q:h1[q] for q in keep}; r['hdr2']={q:h2[q] for q in keep}
    json.dump(r, open(out,'w')); del a1,a2,f1,f2
print('chunk',lo,hi,'elapsed %.1f'%(time.time()-t0), flush=True)
