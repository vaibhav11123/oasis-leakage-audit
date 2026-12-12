#!/bin/bash
# Rebuild this run from the public dataset in a fresh workspace.
# Needs python3 with numpy scipy scikit-learn nibabel and curl. 1 CPU, ~6 min, 2 GB disk.
set -e
WORK=${1:-${OASIS_AUDIT_DATA_ROOT:-$HOME/oasis-audit-data}/onharmony}; mkdir -p "$WORK"/{img,json,feat,reg3}; cd "$WORK"
SD="$(cd "$(dirname "$0")" && pwd)/scripts"
curl -sL https://raw.githubusercontent.com/OpenNeuroDatasets/ds004712/main/dataset_description.json -o dd.json
curl -sL https://raw.githubusercontent.com/OpenNeuroDatasets/ds004712/main/participants.tsv -o participants.tsv
curl -sL "https://api.github.com/repos/OpenNeuroDatasets/ds004712/git/trees/main?recursive=1" -o tree.json
curl -sL https://s3.amazonaws.com/openneuro.org/ds004712/scan_delays.csv -o scan_delays.csv
python3 - <<'PY'
import json
d=json.load(open('tree.json')); p=[t['path'] for t in d['tree']]
open('t1json_list.txt','w').write('\n'.join(x for x in p if x.endswith('_T1w.json'))+'\n')
open('t1img_list.txt','w').write('\n'.join(x for x in p if x.endswith('_T1w.nii.gz'))+'\n')
PY
cat t1json_list.txt | xargs -P 8 -I{} sh -c 'curl -sL "https://s3.amazonaws.com/openneuro.org/ds004712/{}" -o json/$(echo {} | tr "/" "_")'
while read -r p; do o="img/$(echo "$p" | sed 's#/#__#g')"; [ -s "$o" ] || curl -sL --retry 2 "https://s3.amazonaws.com/openneuro.org/ds004712/$p" -o "$o"; done < t1img_list.txt
python3 "$SD/extract.py"
python3 "$SD/register3.py"
python3 "$SD/analysis.py"
echo "done: results.json and predictions*.csv in $WORK"
