# The pinned run, and what it changes against the unpinned one

`crossover_pinned_v2.jsonl`, 15 rows, one per representation by readout, produced from shards
extracted under the fully pinned stack: python 3.10.22, numpy 2.2.6, scipy 1.15.3,
scikit-learn 1.7.2, pillow 12.3.0.

## What the run owner recorded

- The notebook gate asserts all five versions before either script runs, and raises if any differs.
- Shard comparison against the pre-pinning shards: 5,668 arrays, identical keys, shapes, dtypes and
  byte sizes, 0 differing. Pillow 12.3.0 against 13.0.0 produced bit-identical volumes.
- `extract.py` ran under the pinned interpreter in 407 s, 1,417 acquisitions, 0 failures.
- Crossover from the new shards: 15 of 15 rows identical to the accepted pinned run, timing
  excluded.
- Notebook: https://www.kaggle.com/code/vaibhavsinghismysir/notebook46f2751d06/edit (private). The
  pinned environment is a private dataset, `oasis-py310-pinned-env`, because internet is disabled
  on the account pending phone verification.

## The three files, and what differs between them

Three files now sit in this directory, and the comparisons below were run here rather than taken
on trust. `crossover_pinned_v1.jsonl` is the accepted pinned run, produced from the pre-pinning
shards; `crossover_pinned_v2.jsonl` is the pinned run from shards freshly extracted under the same
stack; `crossover_unpinned_kaggle.jsonl` is the earlier run on the Kaggle default image.

| comparison | differing fields, timing excluded | rows | largest difference |
| --- | --- | --- | --- |
| v1 against v2, both pinned | 0 | none | 0.0 |
| v1 against the unpinned run | 18, all MLP | `full - mlp`, `interior - mlp`, `aligned - mlp` | 0.0172 |

Two things follow, and they are the point of the exercise. Extraction reproduces end to end: the
same stack on freshly extracted shards returns the accepted pinned rows to the last digit, with
nothing differing anywhere. And the MLP is stable when the environment is held fixed, so the 18
fields are the pinned-against-unpinned difference, which is the difference already reported, not a
reproducibility failure. If v1 and v2 had disagreed on the MLP rows the finding would have been
that the MLP is not reproducible even pinned; they do not, and that is the answer recorded here.

## What the pinned and unpinned files do and do not share

Checked here, row by row, against `crossover_unpinned_kaggle.jsonl` rather than taken on trust:
same 15 rows, same keys in the same order, and identical values everywhere except three rows, the
MLP ones. 18 fields differ, all of them in `full - mlp`, `interior - mlp` and `aligned - mlp`, and
the largest difference on any numeric field is 0.0172.

That is the expected shape and it is worth stating rather than smoothing: the MLP is the only
stochastic readout in the set, its weights depend on the library that trains it, and the unpinned
run used scikit-learn 1.6.1 against this run's 1.7.2. The deterministic readouts, 1-NN, 5-NN,
nearest centroid and logistic, are identical to the last digit. So the environment does not move
the conclusion; it moves the one readout whose fit is not closed-form, by at most 1.7 points, and
the pinned file is the one to quote for it.

Neither file is the session's own bytes: both were rebuilt from the notebook's `cat` of the file
and re-parsed line by line, so values and key order are unchanged but they are not the bytes as
written to disk. See the README.
