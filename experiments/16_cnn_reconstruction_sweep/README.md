# The 51-construction reconstruction sweep

The from-scratch CNN's four unrecorded choices, swept once each and reported in full. This
is what the paper's construction record and claim rows C08 to C12 stand on: fold population,
torch seed, training budget, capacity and slice-to-subject aggregation, 51 constructions, every
one reported rather than selected.

The sweep was declared before it ran. `SWEEP.md` is the design, timestamped 07:29 IST on
2026-12-12, and `RUNBOOK.md` is the run owner's account of the two rebuilt arms it sits on.
Both are the run owner's files, unedited.

## What it backs

`results/all_combinations.csv` is the table, one row per construction, with both arms' cells,
intervals, McNemar counts and per-class predictions. Checked against it here rather than taken
from the summary: 51 rows; accuracy inflation positive in all 51, from 0.0317 to 0.4870;
grouped accuracy from 0.4323 to 0.7233, so never reaching the published 0.775; and exactly one
construction at the published balanced-accuracy inflation, 0.2858, which is capacity
16-32-64-128 with mean softmax at three epochs.

## What ships, and what does not

Shipped: the run's own documents, its scripts in `code/`, `regenerate.sh`, `commands.sh`,
`inputs.sha256`, the package's `checksums.sha256`, and the thirteen aggregate files in
`results/`.

Not shipped: `predictions/`. That directory holds the per-fit arrays the scoring reads
(`slices/run1.npz`, `slices/sweep.npz`, `slices/capacity.npz`, `slices/manifest.csv`), 30
per-fit subject-level probability files in `run2/`, and two per-slice exports,
`run1_slice_predictions.csv.gz` and `run1_subject_predictions.csv`. Those carry per-subject
probability vectors keyed to OASIS subject IDs with the true label attached, and a per-slice
dump of 45,344 rows with subject and true label. The repository does not ship per-subject
predictions or derived arrays, for any dataset, and `CHANGES.md` section 7 records that rule
and the files it has already kept out. They stay in the run archive.

`HELD_IN_RUN_ARCHIVE.sha256` is the record of what those files are: 36 lines, one per file,
with the hash each one had in the delivered package. It is a record, not a check, so
`sha256sum -c` against it will report 36 missing files and that is the correct answer here.
The two per-slice exports and the arrays are named there, and the package's own
`checksums.sha256` names them too, because it was written before the subset was assembled.

## regenerate.sh has not been run here

The script rebuilds every table in `results/` from the public Kaggle export and refuses any
file whose sha256 is not `441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0`.
It has not been executed in this repository. There is no 1.3 GB export in the environment that
assembled the tree, and Kaggle's download endpoint refuses anonymous requests from it. The
script is the run owner's and was tested from an empty directory in the full package; the copy
here differs only by dropping `manifest/` and the one line in `regenerate.sh` that referenced
it. Fits are not re-run by default: the script re-scores every table from the per-fit arrays
and diffs the result against `results/all_combinations.csv`, and `REFIT=1` also re-runs the
165 fits. Re-scoring needs the archive, because the arrays are held there.

## Where the paper names it

`docs/writeup.md`, the construction record's row for the from-scratch CNN arm: "grouped cells
regenerate; slice-random predictions not retained; the 51-construction sweep ships with the
reconstruction package in this repository".
