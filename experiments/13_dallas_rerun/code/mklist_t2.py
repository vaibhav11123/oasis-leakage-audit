"""T2 download list. Derived from code/mklist.py, which selects T1w only.

Only difference from mklist.py: the modality suffix is T2w instead of T1w and the
output is need_t2.txt instead of need.txt. Same cohort rule, same run-1-by-sorted-
filename rule. Added for this rerun because the T2 list generator was not delivered
with the tree (extract1_t2.py consumes the files but nothing in the tree writes the list).
"""
import csv,sys,collections
D=sys.argv[1]
rows=list(csv.DictReader(open(D+'/participants.tsv'),delimiter='\t'))
def num(x):
    try: return float(x)
    except: return None
co=[r['participant_id'] for r in rows if num(r['AgeMRI_W1']) is not None and num(r['AgeMRI_W2']) is not None and num(r['AgeMRI_W1'])>=60]
inv=collections.defaultdict(list)
for line in open(D+'/keys.tsv'):
    k=line.split('\t')[0]
    if k.endswith('T2w.nii.gz'):
        p=k.split('/'); inv[(p[1],p[2])].append(k)
want=[]
for s in co:
    for ses in ('ses-wave1','ses-wave3'):
        if (s,ses) in inv: want.append(sorted(inv[(s,ses)])[0])
open(D+'/need_t2.txt','w').write('\n'.join(want)+'\n')
print('need_t2',len(want))
