import csv,sys,os,collections
D=sys.argv[1]
rows=list(csv.DictReader(open(D+'/participants.tsv'),delimiter='\t'))
def num(x):
    try: return float(x)
    except: return None
co=[r['participant_id'] for r in rows if num(r['AgeMRI_W1']) is not None and num(r['AgeMRI_W2']) is not None and num(r['AgeMRI_W1'])>=60]
inv=collections.defaultdict(list)
for line in open(D+'/keys.tsv'):
    k=line.split('\t')[0]
    if k.endswith('T1w.nii.gz'):
        p=k.split('/'); inv[(p[1],p[2])].append(k)
want=[]
for s in co:
    for ses in ('ses-wave1','ses-wave2','ses-wave3'):
        if (s,ses) in inv: want.append(sorted(inv[(s,ses)])[0])
open(D+'/need.txt','w').write('\n'.join(want)+'\n')
print('need',len(want))
