# gpu_cnn_instr_20261213 — the same pinned CNN on a Colab T4

The third GPU run of the pinned from-scratch CNN, and the only one whose artefacts were recovered.
It exists to answer one question and it answers it in the negative: does the device change the
grouped arm. Three GPU runs on the same T4, same code, same input hash and same first losses give
grouped accuracy 0.76657, 0.7262247838616714 and 0.7002881844380403, a spread of 6.63 points. The
CPU run's 0.723342939481268 sits inside that range, so there is no cross-device difference to
report and the device is not a variable in this result.

**The spec is reconstructed after the run.** The package arrived with a README and the notebook and
no spec, so everything here was written from `artifacts/metrics_gpu.json` and the ten `meta.json`
files once they were in hand. `config.json` carries `"spec_status": "reconstructed-after-run"` and a
`spec_note` saying the same.

## What was run

The pinned from-scratch CNN of `experiments/16_cnn_reconstruction_sweep`, unchanged: 64x64
grayscale, conv 16/32/64 with batch norm, ReLU and max pooling, global average pooling, linear over
four classes, Adam at 1e-3, batch 64, three epochs, unweighted cross-entropy, torch seed 1234, batch
order 1000 plus fold, every fourth slice of the export, 22,672 of them, folds from
`scripts/make_splits.py` at seed 20261212. Device: CUDA on a Tesla T4, recorded per fold in every
`meta.json` along with `gpu_name`, torch 2.14.1+cu130 and numpy 2.4.6.

The random arm is recorded and not quoted. On this sample it collapses to a majority-class
predictor on both devices, which is row C16's finding; its accuracy is a property of the fold
assignment, not of the model.

## Declared values

| value | declared | file |
| --- | --- | --- |
| cells.grouped.accuracy | 0.7003 | artifacts/metrics_gpu.json |
| cells.grouped.balanced_accuracy | 0.3152 | artifacts/metrics_gpu.json |
| cells.random.accuracy | 0.7695 | artifacts/metrics_gpu.json |
| cells.random.balanced_accuracy | 0.2543 | artifacts/metrics_gpu.json |
| cells.grouped.n_subjects | 347 | artifacts/metrics_gpu.json |
| inflation.accuracy_points | 6.92 | artifacts/metrics_gpu.json |
| inflation.balanced_points | -6.09 | artifacts/metrics_gpu.json |

The `inflation` field is the run's own name for random minus grouped. Under C16 it is the distance
between a collapsed model and a worse-than-baseline one, and it is not a leakage measurement.

## What is not here

`X.npy` (93 MB), the per-fit `slices.npz`, the checkpoints and the attribution arrays were excluded
as large arrays; the input is named by its sha256
`df8dcfff80667b1eef38cc841f6ecd614cedbec4950d2804421ac6eed8952e76`. Runs 1 and 3 of this kernel
have no artefact set at all: their four numbers are log text, and the note on row C14 says so.
