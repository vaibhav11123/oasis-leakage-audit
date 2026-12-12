# Independence audit of the 205-panel identity result

Code for the audit only. It was written from the written pipeline description and the
release, without reading the original implementation. Paths are hardcoded to /downloads.

Order of execution:

1. audit1_measure.py         -> t1/<subject>.json and t1/<subject>.npz
2. audit1_summary.py         -> the repeat-acquisition distributions (reads t1/*.json)
3. audit1_features_nz.py     -> t1nz/<subject>.npz (alternative percentile reading)
4. audit2_retrieval.py       -> accuracy, the single error, component sweep, variants
5. audit3_labels.py          -> panel counts and duplicate check (reads the release xlsx only)
6. build_manifest.py         -> manifest.json

audit_lib.py holds the hand-written Analyze 7.5 header parser and the subject index.

Not in this repository, because they are the release itself:

- oasis_cross-sectional_disc1..12.tar.gz from download.nrg.wustl.edu (about 16 GB, about
  50 GB extracted). Every URL is in manifest.json.
- oasis_cross-sectional.xlsx (the release's demographics sheet, the only source used for
  the label check) and oasis-cross-sectional_facts pdf, from the OASIS-1 page. Both URLs
  and sha256 are in manifest.json.

No seeds: SVD, percentile, block mean and 1-NN are deterministic. No folds: one fixed
gallery (mpr-1) / probe (mpr-2) split. Hyperparameters are in manifest.json.
