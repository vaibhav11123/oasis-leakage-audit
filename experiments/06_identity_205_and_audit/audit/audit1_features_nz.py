
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
REL = _root("oasis_release")
# --- end shim ---

import numpy as np, os, sys, time
from audit_lib import read_analyze, subject_index, raw_files
import pandas as pd
lo,hi=int(sys.argv[1]),int(sys.argv[2])
d=pd.read_excel(REL+'/oasis_cs.xlsx'); d['sess']=d.ID.str.extract(r'_(MR\d+)$')
mr1=d[d.sess=='MR1']; ids=sorted(mr1[mr1.CDR.isin([0.0,0.5])].ID.tolist())
idx=subject_index(); t0=time.time()
for k in range(lo,min(hi,len(ids))):
    sid=ids[k]; out=fREL+'/t1nz/{sid}.npz'
    if os.path.exists(out): continue
    rf=raw_files(idx[sid]); G={}
    for tag in ('1','2'):
        a,_=read_analyze(rf[tag]); af=a.astype(np.float32)
        nz=af[af!=0]; p=float(np.percentile(nz,99.5))
        x=af/np.float32(p)
        G[tag]=x.reshape(32,8,32,8,16,8).mean(axis=(1,3,5)).ravel().astype(np.float32)
        del a,af
    np.savez(out,g=G['1'],p=G['2'])
print('chunk',lo,hi,'%.1fs'%(time.time()-t0),flush=True)
