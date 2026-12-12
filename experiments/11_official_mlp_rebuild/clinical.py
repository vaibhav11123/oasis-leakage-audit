"""Clinical workbook -> cohort definition. Deterministic, no imaging input."""
import openpyxl, glob, os, json, csv, argparse, collections
ap=argparse.ArgumentParser(); ap.add_argument('--xlsx',required=True); ap.add_argument('--raw',required=True); ap.add_argument('--out',required=True)
a=ap.parse_args()
wb=openpyxl.load_workbook(a.xlsx,read_only=True); ws=wb.worksheets[0]
rows=list(ws.iter_rows(values_only=True)); hdr=rows[0]
recs=[dict(zip(hdr,r)) for r in rows[1:] if r[0]]
mr1=[r for r in recs if r['ID'].endswith('_MR1')]
files=sorted(glob.glob(os.path.join(a.raw,'disc*','OAS1_*','RAW','*_mpr-[1-4]_anon.img')))
acq=collections.defaultdict(list)
for f in files:
    sess=os.path.basename(os.path.dirname(os.path.dirname(f)))
    acq[sess].append(os.path.basename(f).split('_mpr-')[1][0])
acq={k:sorted(set(v)) for k,v in acq.items()}
def has3(sid): return len(acq.get(sid,[]))>=3
doc=[r for r in mr1 if r['CDR'] is not None and r['CDR']!='']
coh=[r for r in doc if str(r['CDR']) in ('0','0.5') and has3(r['ID'])]
excl=[r for r in doc if str(r['CDR']) in ('0','0.5') and not has3(r['ID'])]
byc=collections.defaultdict(lambda:[0,0])
for r in doc:
    c=str(r['CDR']); byc[c][0]+=1; byc[c][1]+=(1 if has3(r['ID']) else 0)
json.dump({'cohort':[{'id':r['ID'],'subj':r['ID'][5:9],'cdr':float(r['CDR']),'age':r['Age'],
   'sex':r['M/F'],'mmse':r['MMSE'],'acq':acq[r['ID']]} for r in coh],
   'excluded':[{'id':r['ID'],'cdr':float(r['CDR']),'acq':acq.get(r['ID'],[])} for r in excl],
   'n_documented':len(doc),'cdr_documented_counts':{k:v[0] for k,v in byc.items()},
   'cdr_with3_counts':{k:v[1] for k,v in byc.items()},
   'sessions_on_disk':len(acq),'acq_count_dist':dict(collections.Counter(len(v) for v in acq.values()))},
   open(os.path.join(a.out,'cohort.json'),'w'),indent=1,sort_keys=True)
with open(os.path.join(a.out,'panel.csv'),'w',newline='') as fh:
    w=csv.writer(fh)
    w.writerow(['subject','subject_id','cdr','age','sex','mmse','n_raw_acquisitions','gallery_acquisition','gallery_file','probe_acquisitions'])
    for r in coh:
        n=len(acq[r['ID']])
        w.writerow([r['ID'][5:9],r['ID'],r['CDR'],r['Age'],r['M/F'],r['MMSE'],n,'mpr-1',
                    f"{r['ID']}_mpr-1_anon.img",';'.join('mpr-%d'%i for i in range(2,n+1))])
print('documented',len(doc),'cohort',len(coh),'excluded<3acq',len(excl),'sessions',len(acq),dict(collections.Counter(len(v) for v in acq.values())))
