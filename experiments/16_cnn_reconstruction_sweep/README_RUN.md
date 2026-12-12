# The 51-construction CNN sweep, as it ships with the reconstruction package

This directory is the sweep-bearing subset of the run folder `oasis-rebuild-2026-12-12`,
delivered on 2026-12-12. It is what the paper's construction record and claim rows C08 to
C12 stand on: the 51 constructions of the from-scratch CNN over fold population, seed,
epochs, capacity and aggregation, every one of them reported rather than selected.

## What it backs

- accuracy inflation positive in all 51, from +3.2 to +48.7 points
- grouped accuracy from 0.432 to 0.723, never reaching the published 0.775
- exactly one construction at or above the published balanced-accuracy inflation of 28.2
  points: capacity 16-32-64-128 with mean softmax, at 28.58

`results/all_combinations.csv` is the table, one row per construction, with both arms'
cells, intervals, McNemar counts and per-class predictions. `results/all_combinations.md`
is the same for reading.

## What is here

    RUNBOOK.md          the run owner's account of both rebuilt arms and the sweep
    SWEEP.md            the sweep design: which choices were swept and why
    regenerate.sh       rebuilds every table in results/ from the public export
    code/               every script that ran, including the scoring and comparison code
    results/            run1_cells, run2_cells, budget_probe, capacity_probe, seed_sweep,
                        all_combinations.{csv,md,json}
    inputs.sha256       hashes of the inputs
    checksums.sha256    hashes of every file in the delivered package
    commands.sh         the commands, in order

## What is not here, and how it comes back

The Kaggle export is not redistributable and is not shipped. `regenerate.sh` takes it as
`OASIS_ZIP` and refuses any file whose sha256 is not
`441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0` (1,322,017,985 bytes).
`manifest/` is not shipped either: the script rebuilds `manifest/images.csv` from the zip
and asserts the documented counts (86,437 images, 22,672 in the quarter sample, 347
subjects).

    OASIS_ZIP=/path/to/imagesoasis.zip ./regenerate.sh /tmp/regen-sweep

Fits are not re-run by default, because 165 fits cost about four hours on one CPU; the
script re-scores every table from the shipped per-fit arrays and diffs the result against
`results/all_combinations.csv`. `REFIT=1` also re-runs the fits.

## What this repository does not ship

The `predictions/` directory is held in the run archive rather than in the tree: the per-fit
arrays the scoring reads (`slices/run1.npz`, `slices/sweep.npz`, `slices/capacity.npz`,
`slices/manifest.csv`), the 30 per-fit subject-level probability files in `run2/`, and the two
per-slice exports, `run1_slice_predictions.csv.gz`
(`7a4eb1e497cee0338fa48ec644f64e3d7600c9bc5dbbbc2c0e84ab43446de406`) and
`run1_subject_predictions.csv`
(`236a20006c3fc9249df747948db6a7caa1a164669f0180d2cf3c9fa79c201c14`). Those files carry
per-subject probability vectors keyed to OASIS subject IDs with the true label attached, and a
per-slice dump of 45,344 rows with subject and true label, and the repository does not ship
per-subject predictions or derived arrays for any dataset. `HELD_IN_RUN_ARCHIVE.sha256` lists
all 36 of them with their hashes as delivered, and the package's `checksums.sha256` names them
as well, so a `sha256sum -c` against either reports missing files: that is the record of what
is held, not a corrupt package. Re-scoring with `REFIT=0` needs that archive; the shipped
`results/` tables are the ones the claim rows cite.

## Provenance, stated plainly

The run folder, its scripts and its tables are the run owner's work of 2026-12-12, and the
full package was regenerated from an empty directory there. This subset was assembled from
that package by removing `manifest/` and the `manifest/` copy line in `regenerate.sh`, and
by nothing else. It has not been executed end to end in the environment that assembled it,
because the 1.3 GB export is not present there and the Kaggle download endpoint refuses
anonymous requests.
