# 20 Crossover mechanism: the 2x2 interaction panel, one unpinned run

**Paper:** none yet as a result of this file. The rows that cite this run are `V01`, `V03`, `V04`,
`N25`, `N41` and `D22` in `claim_table.csv`. This directory holds one artefact from one run, not
the run package, and it changes none of those rows. The six smoothing rows were re-measured on
2026-12-13 by `research/smoothing_crossover_20261213`, which ran this tree's own arms
(`experiments/04_smoothing_tolerance`) on the public Kaggle export: all six reproduce, and they
now name that probe's outputs. `D22` is untouched and still `unverified`.

## What is here

Three files, all 15 rows, one per representation by readout.

`crossover_pinned_v1.jsonl` is the accepted pinned run from the pre-pinning shards and
`crossover_pinned_v2.jsonl` the pinned run from freshly extracted shards; the two are identical on
every field, timing excluded, which is what shows extraction reproduces end to end and that the
MLP is stable when the environment is held fixed.

`crossover_pinned_v2.jsonl` is the pinned run: python 3.10.22, numpy 2.2.6, scipy 1.15.3,
scikit-learn 1.7.2, pillow 12.3.0, with the notebook asserting all five before either script runs.
It is the file to quote. `RUN_pinned_v2.md` records what the run owner logged and the row-by-row
comparison made here: identical to the unpinned file everywhere except the three MLP rows, whose
largest difference is 0.0172, which is the only stochastic readout in the set and the only place
the scikit-learn version can move a number.

`crossover_unpinned_kaggle.jsonl`, 15 rows, one per representation by readout, from a Kaggle
notebook run on the real JPEG tree with both scripts unmodified: `extract.py` wrote 1,417
acquisitions across four shards with no FAIL lines, and `crossover.py` exited 0 in 94 seconds on
default arguments. 58 matched pairs, 116 evaluation scans. Each row carries the four cells
`S00`, `S10`, `S01`, `S11`, the unrelated-swap control `Sctrl`, the interaction
`S11 - S10 - S01 + S00` with its paired-bootstrap interval, the asymmetry, and the movement terms.

## The environment is not the pinned one

This ran on the Kaggle default image: python 3.13.18, numpy 2.1.3, scipy 1.16.3, sklearn 1.6.1,
against `requirements.txt`'s python 3.10, numpy 2.2.6, scipy 1.15.3, sklearn 1.7.2. The code was
byte-identical to the GitHub blobs, sha256 checked file by file, so the environment is the only
thing unpinned. A pinned rerun is in flight; when it lands it is a second file with its own name
and a note comparing the two, never a replacement of this one.

## The bytes are a rebuild, not the session's own

The jsonl could not be downloaded from the Kaggle session through the browser bridge. It was
rebuilt from the notebook's own `cat` of the file, captured verbatim, with every line re-parsed as
JSON to check it is well formed before it was written here. Values and key order are unchanged,
but these are not the bytes as written to disk. If the pinned run can hand over the session bytes
directly, they replace this file and this paragraph goes with them.

## What a reader should not do with it

Do not promote a claim row on the strength of this file alone: it is one unpinned run, and the
rows that cite the crossover run need the run package, which is still not in the tree.
