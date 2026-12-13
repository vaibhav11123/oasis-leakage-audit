# cross_session_identity_20261213

The cross-session identity rows (I01-I05, N35, N36) run as the protocol the tree's prose says
they describe: a shuffled binary label over the 20 OASIS-1 test-retest subjects, gallery MR1,
probe MR2, masked brain-only features, 25 seeds, four readouts, three arms.

## What it found

1-NN 1.000 and MLP 1.000 reproduce exactly, and only on the release's skull-stripped,
atlas-registered `t88_masked_gfc` volume, which is the input the write-up calls masked
brain-only. Nearest centroid and logistic come out at 1.000 where the rows say 0.700 and
0.758, so the arm-A pattern reproduces in half. The withheld control lands at 0.388-0.452
against a published 0.460-0.482; the deranged control at 0.492 against 0.494-0.512. Neither
arm-A pair nor either control is jointly reproducible across the 42 cells of the declared
grid.

## What it corrects

`experiments/04_identity/identity_2afc.py` and `identity_sweep.py` are the tree's only
numbers for these rows, and they implement a two-alternative own-versus-competitor task. The
rows do not describe that task: chance 0.500 with a withheld arm and a deranged arm, both at
chance, is what a permuted binary label gives. So the sweep's verdict, and the statement in
`docs/withheld.md` that these rows are uncheckable from the record, were measured on a
different protocol. `docs/models.md` line 32 describes the row as rank-1 recovery, which is
also inconsistent with chance 0.500.

## Run it

    OASIS_AUDIT_DATA_ROOT=/path/to/staged python3 research/cross_session_identity_20261213/run.py
    make probe-verify NAME=cross_session_identity_20261213

The staged root needs `relvol/` (160 raw acquisitions), `t88/` (40 t88_masked_gfc volumes)
and `sessions.parquet`. All three come from the public mirror
`huggingface.co/datasets/ProbioticFarmer/oasis-1-lab-processed`; the manifest's sha256 is in
`config.json`.

## What it cannot claim

It cannot say what the original run did with the learned readouts. The published 0.700 and
0.758 sit below what a fit on the 20 people gives, which points at a fit on the 205-panel
array, and that array is not in this tree. It also cannot claim the original feature chain
for the t88 arm: the block size is the 06 chain's 8x8x8 applied to the 1 mm t88 grid, which is
a declared reading rather than a recorded one. No volume or per-subject row ships here.
