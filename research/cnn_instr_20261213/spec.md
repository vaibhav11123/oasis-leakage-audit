# cnn_instr_20261213 — the pinned CNN, instrumented, both arms, on CPU

The question this run answers is narrow: what do the two arms of the pinned from-scratch CNN
score when the recipe is held fixed and the run is instrumented, and how much of the gap between
them survives a change of device. It is the CPU half of a device comparison; the GPU half lives at
`research/gpu_cnn_instr_20261213/` when its artefacts land.

**The spec is reconstructed after the run, and this is recorded rather than hidden.** The package
arrived with a README and the code, and no spec and no declared values. Everything below was
written from `artifacts/metrics.json` and the ten `meta.json` files after they were in hand, so it
declares what the run produced rather than what it was required to produce. `config.json` carries
`"spec_status": "reconstructed-after-run"` for the same reason.

## What was run

The pinned from-scratch CNN of `experiments/16_cnn_reconstruction_sweep`: 64x64 grayscale input,
conv 16/32/64 with batch norm, ReLU and max pooling, global average pooling, a linear layer over
four classes; Adam at 1e-3, batch 64, three epochs, unweighted cross-entropy; torch seed 1234;
batch order 1000 plus the fold index; every fourth slice of the export, 22,672 of them; folds from
the repository's own `scripts/make_splits.py` at seed 20261212. Both arms run the same recipe: the
image-level split and the subject-grouped split.

Device: CPU, one vCPU. No file in the package records it, which is why the claim row cites
`README.md` for that line and not a `meta.json`.

## Declared values

| value | declared | file |
| --- | --- | --- |
| cells.grouped.accuracy | 0.7233 | artifacts/metrics.json |
| cells.grouped.balanced_accuracy | 0.3455 | artifacts/metrics.json |
| cells.random.accuracy | 0.7695 | artifacts/metrics.json |
| cells.random.balanced_accuracy | 0.2543 | artifacts/metrics.json |
| cells.grouped.n_subjects | 347 | artifacts/metrics.json |
| cells.grouped.n_slices | 22672 | artifacts/metrics.json |
| inflation.accuracy_points | 4.61 | artifacts/metrics.json |
| inflation.balanced_points | -9.12 | artifacts/metrics.json |
| mcnemar.random_only_right | 43 | artifacts/metrics.json |
| mcnemar.grouped_only_right | 27 | artifacts/metrics.json |
| mcnemar.p_exact | 0.072238 | artifacts/metrics.json |
| do_nothing.accuracy | 0.7666 | artifacts/baseline.json |
| do_nothing.balanced_accuracy | 0.25 | artifacts/baseline.json |
| do_nothing.correct | 266 | artifacts/baseline.json |
| arms.random.correct_minus_do_nothing | 1 | artifacts/baseline.json |
| arms.grouped.correct_minus_do_nothing | -15 | artifacts/baseline.json |

The McNemar p is 0.0722 and is not significant at the usual threshold.

**What this run does not measure, and cannot.** The random arm collapsed to the majority class:
recalls 1.0 / 0.0172 / 0 / 0, accuracy 0.7694524495677233, which is 267 of 347, against a do-nothing
baseline of 266 of 347 at balanced accuracy 0.25. The grouped arm scores 251 of 347, fifteen below
that baseline. The `inflation` field is the run's own name for random minus grouped and it is the
distance between a collapsed model and a worse-than-baseline one, so it measures class collapse and
not leakage. No sentence in this repository may read these cells as inflation caused by leakage, and
this configuration cannot be used as a leakage instrument at all. Row C16 records the collapse; row
C15 carries the baseline.

## What is not here

The per-slice arrays, the checkpoints and the derived jsons were not kept in the tree. The input
array is not shipped either: the run read `X.NPY` with sha256
`df8dcfff80667b1eef38cc841f6ecd614cedbec4950d2804421ac6eed8952e76`, and that hash is how the row
names it. `verify.py` therefore checks the numbers the package does carry, and `run.py` stops
without the array rather than pretending to re-run.
