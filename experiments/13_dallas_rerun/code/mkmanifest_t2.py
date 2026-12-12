"""T2 manifest. Derived from code/mkmanifest.py, which handles T1w only.

Differences from mkmanifest.py, and nothing else: the modality filter is T2w
instead of T1w, the per-volume QC features are read from feat_t2/ instead of
feat/, and the output is work/manifest_t2.csv instead of work/manifest.csv.
Same columns, same QC metrics, same hashing. Added for this rerun because the
generator of the run's own manifest_t2.csv was not delivered with the tree.
"""
import csv,sys,os,hashlib,json,collections
import numpy as np
D=sys.argv[1]
rows=list(csv.DictReader(open(D+'/participants.tsv'),delimiter='\t'))
def num(x):
    try: return float(x)
    except: return None
meta={r['participant_id']:r for r in rows}
co=[r['participant_id'] for r in rows if num(r['AgeMRI_W1']) is not None and num(r['AgeMRI_W2']) is not None and num(r['AgeMRI_W1'])>=60]
inv=collections.defaultdict(list)
for line in open(D+'/keys.tsv'):
    k,sz=line.rstrip('\n').split('\t')
    if k.endswith('T2w.nii.gz'):
        p=k.split('/'); inv[(p[1],p[2])].append((k,int(sz)))
def h(p):
    x=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): x.update(c)
    return x.hexdigest()
reg={json.loads(l)['file']:json.loads(l) for l in open(D+'/work/reg_qc_t2.jsonl')}
man=[]
for s in co:
    for wave in ('ses-wave1','ses-wave2','ses-wave3'):
        if (s,wave) not in inv: continue
        key,size=sorted(inv[(s,wave)])[0]
        base=key.replace('ds004856/','').replace('/','_').replace('.nii.gz','')
        fn=D+'/nii/'+base+'.nii.gz'
        if not os.path.exists(fn): continue
        arr=np.load(D+'/feat_t2/'+base+'.npy'); q=reg.get(base+'.npy',{})
        col='AgeMRI_'+wave[-1].upper(); ag=num(meta[s].get(col,''))
        man.append({'participant_id':s,'wave':wave.replace('ses-',''),'key':key,'bytes':size,'sha256':h(fn),
            'n_runs':len(inv[(s,wave)]),'feat_nonzero_frac':round(float((arr>0).mean()),4),
            'feat_mean':round(float(arr.mean()),4),'feat_max':round(float(arr.max()),3),
            'reg_ncc0':round(q.get('ncc0',0),4),'reg_ncc1':round(q.get('ncc1',0),4),
            'AgeMRI':ag if ag is not None else ''})
with open(D+'/work/manifest_t2.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(man[0].keys())); w.writeheader(); w.writerows(man)
print('manifest_t2 rows',len(man))
