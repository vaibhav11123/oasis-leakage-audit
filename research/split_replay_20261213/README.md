# split_replay_20261213

The split step replayed on this box from the hash-verified Kaggle export, at seed 20261212, using
the repository's own `scripts/manifest_from_zip.py` and `scripts/make_splits.py` unmodified.

It reproduces: 86,437 slices over 347 subjects in 1,417 series of 61; five folds under each split;
zero subjects shared between a grouped fold and its training set, and all 347 shared under the
image-level split. The fold sizes and the sha256 of the manifest and of both fold files are in
`outputs/split_replay.json`, so a reader with the export can rebuild the files and compare.

What it does not do: train anything, decode an image, or show that any published cell came from
these fold files. The fold files carry a row per slice with its subject and are not shipped.

Run it with `OASIS_ZIP=<path to imagesoasis.zip> python3 run.py`; verify with
`python3 verify.py`, which is what `make check` runs.
