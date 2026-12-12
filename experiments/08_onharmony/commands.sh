#!/bin/bash
# exact sequence used (workspace box, cwd ~/onh)
curl -sL https://raw.githubusercontent.com/OpenNeuroDatasets/ds004712/main/dataset_description.json -o dd.json
curl -sL https://raw.githubusercontent.com/OpenNeuroDatasets/ds004712/main/participants.tsv -o participants.tsv
curl -sL "https://api.github.com/repos/OpenNeuroDatasets/ds004712/git/trees/main?recursive=1" -o tree.json
curl -sL https://s3.amazonaws.com/openneuro.org/ds004712/scan_delays.csv -o scan_delays.csv
cat t1json_list.txt | xargs -P 8 -I{} sh -c 'curl -sL "https://s3.amazonaws.com/openneuro.org/ds004712/{}" -o json/$(echo {} | tr "/" "_")'
while read -r p; do curl -sL "https://s3.amazonaws.com/openneuro.org/ds004712/$p" -o "img/$(echo $p | sed 's#/#__#g')"; done < t1img_list.txt
sha256sum img/*.nii.gz json/*_T1w.json > inputs_sha256.txt
python3 scripts/extract.py
python3 scripts/register3.py
python3 scripts/analysis.py
