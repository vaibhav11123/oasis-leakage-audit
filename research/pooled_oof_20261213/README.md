# pooled_oof_20261213

The documented CNN recipe's balanced accuracy when every class's recall is computable, because the
published fold cannot form one.

Pooled out-of-fold patient balanced accuracy 0.2957, pooled accuracy 0.7723 over 347 patients, each
in exactly one test fold. Pooled recalls 0.9925, 0.0000, 0.1905, 0.0000 on supports 266, 58, 21, 2;
moderate recall 0 over 2.

The two moderate subjects are placed in different outer test folds and every fit keeps a moderate
in training after the validation fold is carved off, so the pooled counts score the class the
published fold had to leave out. Three of the five folds still cannot produce a balanced accuracy
on their own, which is why the four recalls are computed from pooled counts rather than averaged
across folds.

    OASIS_ZIP=/path/to/imagesoasis.zip python3 run.py --fold N     # N = 0..4
    python3 run.py --collect

Needs `experiments/16_cnn_reconstruction_sweep/work/{X.npy,idx.npz}`, built by that experiment's
`code/manifest_from_zip.py`, `code/run1_folds.py` and `code/run1_prep.py`. One fold is about a
minute on one CPU core.

`outputs/historical_results_archive.json` is the starter notebook's own results.json, kept here
because the notebook has no saved version: it is a reconstruction from console reads rather than a
byte copy, since the console truncates output, and its sha256 covers the reconstruction.
