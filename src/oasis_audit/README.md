# Shared modules

Code used by more than one experiment, or by the repository itself.

| module | what it does | used by |
| --- | --- | --- |
| `paths.py` | the one place the data root is set (`OASIS_AUDIT_DATA_ROOT`) | every normalised script |
| `metrics.py` | accuracy, balanced accuracy, macro F1, macro AUC, subject bootstrap, exact McNemar | 01 |
| `aggregate_slices.py` | slice predictions to subject predictions, mean softmax then argmax | 01 |
| `adapt_predictions.py` | the wide subject-score export to the canonical long CSV | 01 |
| `make_splits.py` | both splits from an image manifest, printing the realised overlap | 01 |
| `record_provenance.py` | command, seed, input hashes and script version per result | 01 |

There is no shared feature-extraction module, and that is deliberate. Every cohort in
this project needed its own extraction chain, and each one is kept with the experiment
that used it: `03/feat.py` and `03/feat_v.py` (release volumes to 16x16x32),
`04/extract.py` (JPEG slices to 24^3), `06/scripts/features.py` and
`06/audit/audit_lib.py` (Analyze 7.5 to 32x32x16), `07/code/extract*.py` (BIDS T1w and
T2w to 44x52x44) and `08/scripts/extract.py` (whole-head T1w to 48x48x42). Folding
them into one module would have meant rewriting five chains that produced published
numbers, which is the one thing this repository does not do.
