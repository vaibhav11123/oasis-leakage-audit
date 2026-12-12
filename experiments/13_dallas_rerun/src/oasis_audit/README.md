# src/oasis_audit

One module that matters to the whole repository, and one reason why it is the only one.

`paths.py` is the single place the data root is set. Every normalised script imports it
and binds the result to the variable name it already used, so the data root can be moved
with one environment variable and nothing else in the tree hardcodes a path.

The write-up agent's pipeline is deliberately **not** here. It is nine files that import
each other by bare name (`import metrics as M` after putting their own directory on
`sys.path`), it was written that way and ran that way, and splitting it into a package
would have meant editing five files that produced published numbers for no gain. It lives
in `experiments/01_four_cells/`, together, as delivered.

There is also no shared feature-extraction module, and that is deliberate too. Every
cohort needed its own extraction chain, and each is kept with the experiment that used it:
`03/feat.py` and `03/feat_v.py` (release volumes to 16x16x32), `04/extract.py` (JPEG
slices to 24^3), `06/scripts/features.py` and `06/audit/audit_lib.py` (Analyze 7.5 to
32x32x16), `07/code/extract*.py` (BIDS T1w and T2w to 44x52x44), `08/scripts/extract.py`
(whole-head T1w to 48x48x42) and `09/prep.py` (the Kaggle zip to 64x64 slices).
