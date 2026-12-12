#!/usr/bin/env python3
"""Build the image manifest from the Kaggle zip listing, and assert the documented counts.

Input : <data>/imagesoasis.zip  (1,322,017,985 bytes, sha256 441c7790...)
Output: manifest/images.csv    path,class,subject,series,slice
        manifest/zip_listing.sha256  sha256 of the sorted namelist
No image is decoded here.
"""
import hashlib
import json
import os
import re
import sys
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("OASIS_ZIP", str(Path(os.environ.get("OASIS_AUDIT_DATA_ROOT") or Path.home() / "oasis-audit-data") / "imagesoasis.zip")))
MAN = Path(os.environ.get("OASIS_AUDIT_DATA_ROOT") or Path.home() / "oasis-audit-data")
MAN.mkdir(parents=True, exist_ok=True)

CLASSES = ("non_demented", "very_mild", "mild", "moderate")
FOLDER = {
    "Non Demented": "non_demented",
    "Very mild Dementia": "very_mild",
    "Mild Dementia": "mild",
    "Moderate Dementia": "moderate",
}
EXPECT = {"slices": 86437, "subjects": 347, "class_slices": [67222, 13725, 5002, 488],
          "class_subjects": [266, 58, 21, 2], "series": 1417}

PAT = re.compile(r"(OAS1_\d+)_(MR\d+)_mpr-(\d+)_(\d+)\.jpg$")

if not DATA.is_file():
    sys.exit(f"missing input: {DATA}; see REPRODUCE.md, step 2")
z = zipfile.ZipFile(DATA)
names = sorted(n for n in z.namelist() if n.lower().endswith(".jpg"))
rows = []
for n in names:
    m = PAT.search(n)
    if not m:
        sys.exit(f"unparsed filename: {n}")
    parts = n.split("/")
    if len(parts) != 3 or parts[0] != "Data" or parts[1] not in FOLDER:
        sys.exit(f"unexpected path shape: {n}")
    rows.append(dict(path=n, cls=FOLDER[parts[1]], subject=m.group(1),
                     session=m.group(2), series="mpr-" + m.group(3),
                     slice=int(m.group(4))))

df = pd.DataFrame(rows).rename(columns={"cls": "class"})
counts = df["class"].value_counts().reindex(list(CLASSES)).fillna(0).astype(int).tolist()
subs_per_class = [df.loc[df["class"] == c, "subject"].nunique() for c in CLASSES]
nseries = df.groupby(["subject", "session", "series"]).ngroups

got = {"slices": len(df), "subjects": df["subject"].nunique(),
       "class_slices": counts, "class_subjects": subs_per_class, "series": int(nseries)}
print(json.dumps(got))
bad = {k: (got[k], EXPECT[k]) for k in EXPECT if got[k] != EXPECT[k]}
if bad:
    sys.exit(f"manifest does not match the documented export: {bad}")

df.to_csv(MAN / "images.csv", index=False)
h = hashlib.sha256("\n".join(names).encode()).hexdigest()
(MAN / "zip_listing.sha256").write_text(h + "  images.csv (sorted namelist)\n")
print("wrote", MAN / "images.csv", "listing sha256", h)
print("slices per series:", df.groupby(["subject", "session", "series"]).size()
      .value_counts().to_dict())
