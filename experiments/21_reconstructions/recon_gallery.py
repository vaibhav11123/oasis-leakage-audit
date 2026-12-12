"""RECONSTRUCTION of the frozen-gallery nearest-neighbour count.

Inputs: the 258-feature dump. Gallery: one series per subject (mpr-1), 21,167
slices. For every query slice, nearest neighbour in that gallery under two
exclusions, plus the same statistic against the full multi-series gallery.

prints: same-person nearest-neighbour counts for (a) own slice index excluded,
(b) own index and its two neighbours excluded, and (c) the full gallery.
"""
import os, sys
ROOT = os.environ.get('OASIS_AUDIT_DATA_ROOT')
if not ROOT:
    sys.exit('OASIS_AUDIT_DATA_ROOT is not set; point it at the directory holding the dump, labels and clinical table')
def path(name):
    p = os.path.join(ROOT, name)
    if not os.path.exists(p):
        sys.exit(f'missing input: {p}')
    return p
DUMP = path('feat258_compact.npz')
LABELS = path('feat258_labels.npz')

import numpy as np, time
z=np.load(DUMP, allow_pickle=True)
px=z['px']; n=px.shape[0]
F=np.empty((n,256),dtype=np.float32); F[:,:256]=px.astype(np.float32)/255.0
sub=z['subject'].astype(str); mpr=z['mpr'].astype(str); sl=z['slice'].astype(np.int16)
# one series per subject: all rows of the lowest-numbered series available, MR1 preferred
ses=z['session'].astype(str)
us=np.array(sorted(set(sub.tolist())))
keep=[]; missing=[]
for s_ in us:
    done=False
    for se in ('MR1','MR2'):
        for k in range(1,7):
            m=(sub==s_)&(mpr==f'mpr-{k}')&(ses==se)
            if m.any():
                keep.extend(np.where(m)[0].tolist()); done=True; break
        if done: break
    if not done: missing.append(s_)
G=np.array(sorted(keep))
print('subjects with no series:', missing)
Gf=F[G]; Gsub=sub[G]; Gsl=sl[G]; gn=(Gf.astype(np.float64)**2).sum(1)
print('gallery slices', len(G), 'subjects', len(set(Gsub.tolist())))
def counts(excl):
    """excl: 'self' or 'self+neighbours'. Queries are the gallery itself."""
    hit=0; tot=0; t0=time.time()
    for a in range(0,len(G),256):
        idx=G[a:a+256]; Q=F[idx].astype(np.float64)
        d=(Q**2).sum(1)[:,None]-2*Q@Gf.astype(np.float64).T+gn[None,:]
        for r,qi in enumerate(idx):
            same=Gsl==sl[qi]
            if excl=='self': mask=same
            else: mask=same|(np.abs(Gsl-sl[qi])==1)
            d[r,mask]=np.inf
            j=int(d[r].argmin()); tot+=1
            if Gsub[j]==sub[qi]: hit+=1
        if a==0: print('   first chunk %.1fs' % (time.time()-t0), flush=True)
    return hit,tot
for excl in ('self','self+neighbours'):
    h,t=counts(excl); print(f'one-series gallery, exclude {excl}: {h} of {t}')
# full multi-series gallery on a fixed query subsample
rng=np.random.default_rng(20261212); qs=rng.choice(n,2000,replace=False)
Fn=(F.astype(np.float64)**2).sum(1); hit=0; t0=time.time()
for a in range(0,len(qs),100):
    idx=qs[a:a+100]; Q=F[idx].astype(np.float64)
    d=(Q**2).sum(1)[:,None]-2*Q@F.astype(np.float64).T+Fn[None,:]
    for r,qi in enumerate(idx):
        d[r, np.abs(sl-sl[qi])<=1]=np.inf
        j=int(d[r].argmin())
        hit+=int(sub[j]==sub[qi])
print(f'full gallery (86,437), 2,000 query slices, own index and neighbours excluded: {hit} of {len(qs)} | {time.time()-t0:.1f}s')
