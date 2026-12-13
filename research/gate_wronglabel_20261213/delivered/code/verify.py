import json, os, re, sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
new=json.load(open(os.path.join(R,'rerun_out','gate_results.json')))
ref=json.load(open(os.path.join(R,'gate_results.json')))
bad=[k for k in ref if abs(new[k]['pull']-ref[k]['pull'])>1e-6 or abs(new[k]['identity_use']-ref[k]['identity_use'])>1e-6]
print('readouts compared:',len(ref),'mismatched:',bad)
txt=open(os.path.join(R,'reproduction','output_rerun.txt')).read()
# Label corrected in this repository on 2026-12-13. The number this line used to print as
# "MLP pull" was the d3m field, which is movement on the targeted set, not the
# control-adjusted pull. The pull is the diff field, 0.954. The comparison above is
# unchanged; only the label was wrong. Original file sha256 fd7e096d4fa37ac4e938ac468238a82c3a962ecdc35d18fe6be6e931dcd75679.
m=re.search(r"mlp \{'d3m': ([0-9.]+),.*?'diff': ([0-9.]+)",txt)
print('reproduction MLP d3m (targeted movement):',m.group(1) if m else 'not found',
      'diff (control-adjusted pull):',m.group(2) if m else 'not found','reference diff 0.954')
sys.exit(1 if bad else 0)
