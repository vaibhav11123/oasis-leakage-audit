"""Independent label check straight from the release's own spreadsheet.

Produces: the 205-subject CDR 0 or 0.5 panel out of the 235 subjects with a documented
CDR, the 135/70 split, the count excluded from the panel but documented, and the
duplicate-id check. Reads only oasis_cs.xlsx from the release site; no
intermediate file from any earlier work.
"""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
REL = _root("oasis_release")
# --- end shim ---

import pandas as pd

d = pd.read_excel(REL+'/oasis_cs.xlsx')
d['sess'] = d.ID.str.extract(r'_(MR\d+)$')
mr1 = d[d.sess == 'MR1']
print('rows in file', len(d), '| MR1 rows', len(mr1), '| MR2 (reliability) rows', len(d[d.sess == 'MR2']))
print('duplicate IDs anywhere:', int(d.ID.duplicated().sum()))
subj = mr1.ID.str.extract(r'^(OAS1_\d{4})')[0]
print('distinct subjects in MR1:', subj.nunique(), '| repeated subject ids:', int(subj.duplicated().sum()))
print('CDR value counts over MR1 rows:')
print(mr1.CDR.value_counts(dropna=False).sort_index().to_string())
doc = mr1[mr1.CDR.notna()]
print('subjects with any documented CDR:', len(doc))
panel = mr1[mr1.CDR.isin([0.0, 0.5])]
print('CDR 0 or 0.5 panel:', len(panel),
      '| CDR 0:', int((panel.CDR == 0.0).sum()), '| CDR 0.5:', int((panel.CDR == 0.5).sum()))
print('excluded from the panel but documented:', len(doc) - len(panel))
