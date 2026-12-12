# 11 The official-release arm, rebuilt

**Paper:** section 2, the sentence that begins "On the official OASIS-1 release the same
leak does not hide from accuracy at all". **Claim rows:** O01-O05.

One run, `official_mlp_2026-12-12`, rebuilt on 2026-12-12 from the public release because
its original code was never delivered. `README_RUN.md` is the run's own account, written by
the agent that ran it, and it comes first: read it before quoting any number from here.

## This is a rebuild, not a reproduction

Stated first because it decides how the numbers may be used. The recipe was fixed from what
this repository already documents, the run was made once, and nothing was tuned to the
published values. The result lands **above** the published figure in all eight cells, with
the same sign in every one:

| cell | published | rebuilt | interval |
| --- | --- | --- | --- |
| accuracy, naive split | 0.937 | 0.9951 | 0.9854-1.0000 |
| balanced accuracy, naive split | 0.924 | 0.9929 | 0.9766-1.0000 |
| accuracy, patient-grouped | 0.607 | 0.6488 | 0.5805-0.7122 |
| balanced accuracy, patient-grouped | 0.549 | 0.5820 | 0.5166-0.6485 |
| recall control, naive split | 0.967 | 1.0000 | |
| recall impaired, naive split | 0.881 | 0.9857 | |
| recall control, patient-grouped | 0.733 | 0.7926 | |
| recall impaired, patient-grouped | 0.364 | 0.3714 | |

The published grouped cells sit inside the rebuilt intervals. The published naive cells sit
**below** the rebuilt naive intervals, so the naive half of the gap is larger here than in
the original run rather than merely noisier: the leak costs 34.6 accuracy points and 41.1
balanced-accuracy points in this rebuild against the 33 and 38 the paper reports. The
McNemar between the two splits is 71 against 0, exact p = 8.5e-22: every subject the grouped
split gets right the naive split also gets right.

So nothing here says the published numbers are wrong, and nothing here reproduces them.
What it says is that the direction and the size of the effect survive a rebuild on the same
release by an independent recipe, and that the rebuild is more optimistic than the original
in the leaky half.

## The unit, since the paper had it wrong once

The sample row is one raw acquisition, aggregated to the subject by averaging acquisition
probabilities and cutting at 0.5: 793 acquisitions over 205 documented subjects, 178 with
four and 27 with three. It is not a per-2D-slice model. The claim table's model column says
`mlp-3d`, and the only feature construction the repository documents for this panel emits one
32x32x16 volume per raw acquisition. "Slice-random" is the inherited name for folds dealt per
sample row, and it is kept because the published arm used it.

## What it reuses, unmodified

`clinical.py` and `features.py` are byte-identical to the copies in
`experiments/06_identity_205_and_audit/scripts/` (sha256 `0a5be1e3...` and `d75b900b...`).
The splits follow `experiments/01_four_cells/make_splits.py` and the metrics follow
`experiments/01_four_cells/metrics.py`, both stated in `README_RUN.md` and in the run's
`out/manifest.json`. The feature array hashes to
`95b2ac16a3e701c0ea93d8d4ae2534fff64f050996bc3f3d19a47f92cfb4aa9a`, the same value
`README_identity-205.md` records for its own build, which is an independent check that this
run reads the same panel through the same feature chain.

## What is not here

The run wrote four prediction exports: one row per subject and one row per acquisition, each
carrying the subject's diagnosis next to its probability. They are not in this repository,
for the same reason no other per-subject file is: OASIS-1 is under a data use agreement that
forbids redistribution, and a row per person with their diagnosis on it is what the agreement
covers. `out/checksums.sha256` is the run's own manifest and names all four, so it is
provenance rather than a checkable manifest, exactly as `06/out` and `07`'s are. Running
`regenerate.sh` rebuilds them from the discs.

The raw acquisitions (27 GB) and the workbook are also not here; the workbook is regenerated
from the URL in `docs/data-availability.md` and its sha256 is recorded in
`out/inputs.sha256`.

What that means for the word `regenerated` in `claim_table.csv`: a row is `regenerated`
when a delivered file reproduces its number, and for O06 to O12 that delivered file is
this run archive, not an output checked into the repository. The archive carries the
recipe, the exports that can be shipped and the hashes of the ones that cannot, so a
reader can rebuild the per-subject files with `regenerate.sh` and check them against
`out/checksums.sha256`. The repository does not itself contain the number's producing
file, and saying it did would overstate what it reproduces.

## Running it

    bash experiments/11_official_mlp_rebuild/regenerate.sh "$OASIS_AUDIT_DATA_ROOT/official_mlp"

That is the whole chain into a directory of your choosing: twelve discs fetched one at a time
and deleted after extraction, the workbook, the clinical panel, the feature array, then the
training run. `bash regenerate.sh RUN_DIR train` restarts from an existing `data/feat.dat`.
An OASIS account is required for the discs and the workbook; `docs/data-availability.md` has
the request route and the hashes.
