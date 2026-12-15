# Probe: cnn_refit_20261215

Status: run and verified. Run date 2026-12-15.

## Question

Can the from-scratch CNN arm's four cells be produced by a refit that this box reproduces today,
whose ten per-fit probability arrays are retained, and whose bundle states the commit, the code
hashes, the frame hash and every invocation?

## Recipe

The repository's documented from-scratch CNN arm, unchanged: 64x64 grayscale, three conv blocks
16/32/64 with batch norm and max pool, global average pool, linear to four classes, Adam 1e-3,
batch 64, three epochs, unweighted cross-entropy, no pretraining, torch seed 1234, batch-order seed
1000+fold, mean softmax within patient then argmax. Folds from `make_splits.py` at seed 20261212 on
the full 86,437-row manifest; the every-fourth-slice sample, 22,672 slices over 347 subjects.

## Inputs

The verified Kaggle export, sha256 `441c7790`, read from disk rather than from a Kaggle mount.
Frame sha256 `dcbaab19`, prepared `X.npy` `a6b2013a` and `idx.npz` `77012f08`.

## What this probe adds over `cnn_arm_rerun_20261214`

A frame check that prints the row count and the hash of the frame actually loaded before any fit,
and a checkpoint guard: `run1_fit.py` refuses to start from an existing checkpoint without
`--resume` and records `started_from` in every meta file. The 14 December run's record could not say
whether two of its fits began from earlier weights, and this probe exists so that question cannot
recur.

## Verdict

The numbers are the 2026-12-13 probe's set, not the 14 December run's: slice-random 0.8588 / 0.4892,
patient-grouped 0.6311 / 0.3272, McNemar 105 vs 26 at p = 1.9e-12, inflation +22.77 / +16.20
points. Both sets are recorded in `refit_receipt.json` under `number_sets`; they differ because the
same code, inputs and seeds trained differently on two hosts, each of which reproduces itself.

    python3 research/cnn_refit_20261215/verify.py
