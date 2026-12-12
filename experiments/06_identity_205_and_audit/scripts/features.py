"""RAW OASIS-1 individual acquisitions -> feature array (32x32x16 uint8 per volume).

Exactly the chain the existing within-session identity arm used:
Analyze 7.5 header parse, 99.5th percentile of positive voxels, 8x8x8 block mean.
"""
import numpy as np, glob, os, json, argparse, time
ap=argparse.ArgumentParser()
for f in ('--raw','--cohort','--out'): ap.add_argument(f,required=True)
ap.add_argument('--start',type=int,default=0); ap.add_argument('--end',type=int,default=10**9)
a=ap.parse_args(); t0=time.time()
co=json.load(open(a.cohort)); coh=co['cohort']; N=len(coh); D=32*32*16
mode='r+' if os.path.exists(a.out) else 'w+'
mm=np.memmap(a.out,dtype=np.uint8,mode=mode,shape=(N,4,D))
def load_img(path):
    hdr=open(path.replace('.img','.hdr'),'rb').read(348)
    dim=np.frombuffer(hdr,dtype='>i2',count=8,offset=40)
    dt={2:'u1',4:'>i2',8:'>i4',16:'>f4'}[int(np.frombuffer(hdr,dtype='>i2',count=1,offset=70)[0])]
    shape=tuple(int(d) for d in dim[1:1+dim[0]])
    return np.fromfile(path,dtype=dt).reshape(shape,order='F').astype(np.float32)
hi=min(a.end,N)
for k,p in enumerate(coh[a.start:hi],start=a.start):
    for acq in range(4):
        f=glob.glob(os.path.join(a.raw,'disc*',p['id'],'RAW',f"{p['id']}_mpr-{acq+1}_anon.img"))
        if not f: continue
        v=load_img(f[0]); pos=v[v>0]
        q=np.percentile(pos,99.5) if pos.size else 1.0
        b=np.clip(v/max(q,1e-6),0,1).reshape(32,8,32,8,16,8).mean(axis=(1,3,5))
        mm[k,acq]=(b*255).astype(np.uint8).ravel()
mm.flush()
open(a.out+'.done_%d'%a.start,'w').write(str(hi))
print('features rows %d-%d of %d elapsed %.1f empty_per_acq %s'%(a.start,hi,N,time.time()-t0,[int((mm[:,x].sum(1)==0).sum()) for x in range(4)]))
