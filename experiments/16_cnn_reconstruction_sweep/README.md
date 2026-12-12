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
grouped accuracy from 0.4323 to 0.7233, so never reaching the published 0.775; and two
constructions at or above the published balanced-accuracy inflation of 28.2 points, both at
capacity 16-32-64-128 with three epochs: mean softmax at 0.2858 with accuracy inflation 0.4495,
and mean logits at 0.3418 with accuracy inflation 0.4870, the sweep's largest. Both sit at
grouped accuracy 0.4323, the sweep's minimum.

## What ships, and what does not

Shipped: the run's own documents, its scripts in `code/`, `regenerate.sh`, `commands.sh`,
`inputs.sha256`, the package's `checksums.sha256`, and the thirteen aggregate files in
`results/`.

`results/position_curve.csv` is the fourteenth, added after the package was delivered and
written by `code/position_table.py` from the archive's per-slice export. It is 32 rows, one per
slice position and split, with slices, subjects, accuracy, balanced accuracy and mean
confidence, and it carries no subject identifier, no per-slice label and no image, so it goes in
under the same rule as the run1 cells and not as an exception to it. `docs/pages/task2-slice-position.md`
is the page that reads it.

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

## regenerate.sh, run end to end

The script has been run from an empty directory against the verified export, with `REFIT`
unset so the default re-scoring path ran:

    OASIS_ZIP=/downloads/imagesoasis.zip ./regenerate.sh /tmp/regen-sweep

What it printed, quoted from its own output rather than summarised:

```
== input: /downloads/imagesoasis.zip
-rw-r--r-- 1 sandbox sandbox 1322017985 Dec 12 14:33 /downloads/imagesoasis.zip
   sha256 ok, 1,322,017,985 bytes expected
== fresh directory: /tmp/regen-sweep
== rebuild the derived arrays from the zip
{"slices": 86437, "subjects": 347, "class_slices": [67222, 13725, 5002, 488], "class_subjects": [266, 58, 21, 2], "series": 1417}
decode complete: 22672 images in 19s total; mean 41.86 std 42.05
== compare against the shipped tables
rows 51; subject-level max abs difference 0.00e+00 over 4 columns
slice-level max abs difference 3.00e-04 over 4 columns (float16 exports, tolerance 1e-3)
PASS: tables reproduce
real	1m0.085s
user	0m57.889s
sys	0m0.974s
```

What a reader diffing the tables will see, stated so the diff does not have to be read as
drift:

- Subject level: 0 of the 204 printed values differ.
- Slice level: 63 of the 204 printed values differ, none by more than 3.00e-04, which is the
  tolerance the run reports. The shipped slice cells come from float16 exports.
- One per-class predicted count differs by one subject, at population `sample`, seed 7, three
  epochs, capacity 16-32-64, majority vote: `very_mild` 63 becomes 64 and `mild` 26 becomes 25,
  with accuracy identical at 0.8703. That is a float16 rounding flip between two adjacent
  classes that leaves the subject right. The script's own comparison covers the four numeric
  columns per level and not the count dicts, which is why it reports a clean subject level.
- `results/run1_cells.json`: eleven fields differ between the shipped file and the regenerated
  one. Nine are the `.npz` input hashes, which change because `np.savez_compressed` writes a
  fresh archive each time. The other two are the export hashes, explained next.

The two export hashes are not drift and the fields identify the files the regenerating run
wrote, not the shipped copies. `slice_export_sha256` hashes a gzip file that pandas writes, and
its header carries the write time, so the bytes change on every run even when the rows do not:
two runs gave `e8f0b95c` and then `3f20d8f9` for that reason alone. Its decompressed content is
6,596,803 bytes against 6,596,800 shipped, because the rows come from float16 arrays restored
to float32 and formatted at six decimals. `subject_export_sha256` hashes an uncompressed CSV,
so it is stable across runs and both runs printed `c1569b30`; it differs from the shipped
`236a2000` only because the probabilities are the float16 copies restored to float32 at six
decimals rather than the run owner's original float32 arrays. The shipped exports are still
`7a4eb1e4` and `236a2000`, exactly as the section above says.

`REFIT=1` is not feasible in this environment, and this is the record of that rather than an
excuse: there is no torch installed, the machine is 1 vCPU with about 2 GB of RAM, the 165 fits
take about four hours on one CPU, and the sandbox terminates a process when the shell call that
started it returns. `REFIT=0`, the path that re-scores every table from the held arrays and
diffs the result against `results/all_combinations.csv`, is demonstrated above.

## Where the paper names it

`docs/writeup.md`, the construction record's row for the from-scratch CNN arm: "grouped cells
regenerate; slice-random predictions not retained; the 51-construction sweep ships with the
reconstruction package in this repository".
