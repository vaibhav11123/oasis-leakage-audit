import os,sys,time,json
ROOT=os.environ.get('OASIS_AUDIT_DATA_ROOT','/tmp/hf')
os.makedirs(ROOT+'/vol',exist_ok=True)
os.chdir(ROOT)
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
BASE='https://huggingface.co/datasets/ProbioticFarmer/oasis-1-lab-processed/resolve/main/'
s=pd.read_parquet('sessions.parquet')
doc=s[(s.cdr.isin([0.0,0.5]))&(s.n_raw_mprage_scans>=3)].copy()
def vols(r):
    pl=json.loads(r) if isinstance(r,str) else list(r)
    return sorted(pl,key=lambda p:int(p.split('mpr-')[-1].split('_')[0]))
need=[]
for _,r in doc.iterrows():
    vs=vols(r.raw_mprage_paths)
    need += vs[:2]                      # training acquisitions
    if r.subject_id in set(): pass
# evaluation acquisitions: last repeat, for the 140 paired subjects -> add all and let exp2 pick
# simpler: add last repeat for every panel subject (superset, 205 files)
for _,r in doc.iterrows():
    vs=vols(r.raw_mprage_paths); need.append(vs[-1])
need=sorted(set(need))
deadline=time.time()+float(sys.argv[1])
def get(p):
    out='vol/'+os.path.basename(p)
    if os.path.exists(out) and os.path.getsize(out)>1000000: return 'skip'
    os.system(f"curl -sL --max-time 60 -o {out}.part '{BASE}{p}' && mv {out}.part {out}")
    return 'ok'
todo=[p for p in need if not (os.path.exists('vol/'+os.path.basename(p)) and os.path.getsize('vol/'+os.path.basename(p))>1000000)]
print('need',len(need),'todo',len(todo),flush=True)
with ThreadPoolExecutor(max_workers=8) as ex:
    futs=[]
    for p in todo:
        if time.time()>deadline: break
        futs.append(ex.submit(get,p))
    for f in futs: f.result()
done=len([f for f in os.listdir('vol') if f.endswith('.nii.gz') and os.path.getsize('vol/'+f)>1000000])
print('downloaded',done,'of',len(need),flush=True)
