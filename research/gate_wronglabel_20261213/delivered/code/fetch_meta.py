import os, subprocess, hashlib
ROOT=os.environ['OASIS_AUDIT_DATA_ROOT']; os.makedirs(ROOT,exist_ok=True)
BASE='https://huggingface.co/datasets/ProbioticFarmer/oasis-1-lab-processed/resolve/main/'
EXPECT={'sessions.parquet':'968d85744a634a2f3e77fa7d37a83469800a65a3980e33c71000179866d944ff'}
def digest(p):
    return hashlib.sha256(open(p,'rb').read()).hexdigest() if os.path.exists(p) else ''
SRC={'sessions.parquet':'metadata/sessions.parquet','test_retest_pairs.parquet':'metadata/test_retest_pairs.parquet','oasis_cross-sectional.csv':'oasis_cross-sectional.csv'}
for name,rel in SRC.items():
    out=os.path.join(ROOT,name); exp=EXPECT.get(name)
    for attempt in range(3):
        h=digest(out)
        if h and (exp is None or h==exp): break
        if os.path.exists(out): os.remove(out)
        subprocess.check_call(['curl','-sL','-o',out,BASE+rel])
    h=digest(out)
    print(name,h,'MATCH' if exp and h==exp else ('recorded' if not exp else 'MISMATCH'),flush=True)
