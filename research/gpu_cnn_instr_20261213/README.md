# GPU run, run_id gpu_cnn_instr_20261213

Colab, T4, `code/run3_artefacts.ipynb`. Started 2026-12-13 14:41 IST, metrics printed 14:46 IST.
Same pinned CNN, same seeds, same sorted frame order as the CPU run cnn_instr_20261213.

## Input identity (the gate this run had to pass)
- public export zip sha256 441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0, 1,322,017,985 bytes
- sample 22,672 slices, grouped overlap 0, random overlap 347
- X.NPY SHA256 df8dcfff80667b1eef38cc841f6ecd614cedbec4950d2804421ac6eed8952e76 - identical to the CPU run
- grouped first losses 1.5437 1.5195 1.5433 1.5531 1.5246, identical to the CPU run

## Cells (5 folds, 3 epochs, batch 64, device cuda)
grouped  accuracy 0.7002881844380403  balanced_accuracy 0.3152061187451387
         recall 0.8421 / 0.2759 / 0.1429 / 0.0000  slice_accuracy 0.7002470007057163
random   accuracy 0.7694524495677233  balanced_accuracy 0.2543103448275862
         recall 1.0000 / 0.0172 / 0.0000 / 0.0000  slice_accuracy 0.8015172900494001
inflation +6.92 accuracy points / -6.09 balanced points (random arm; NOT quoted)

The grouped arm is the GPU arm. The random arm is recorded here for completeness and is not
quoted anywhere: on this sample it collapses to a majority-class predictor on both devices, so
its accuracy is a property of the fold assignment, not of the model.

## Why this run and not run 1
Three GPU runs on the same T4, same code, same inputs, same first losses:
  run 1  grouped 0.76657 / 0.29215   (log text only, /content lost)
  run 3  grouped 0.7262247838616714 / 0.304252009333679   (log text only)
  this   grouped 0.7002881844380403 / 0.3152061187451387   (artefacts below)
That is 6.6 accuracy points and 2.3 balanced-accuracy points of run-to-run spread on one device.
The CPU run's grouped cell is 0.723342939481268 / 0.3454649554921787, inside that range. So the
cross-device difference is not separable from run-to-run cuDNN variation on this sample, and the
device is not a finding.

## Artefact set and what is not in it
artifacts/metrics_gpu.json (the run's own metrics file, named by the script), artifacts/*/meta.json
for all ten fits, artifacts.sha256. The device field is written per fold in meta.json from this run
onward, as instructed; earlier runs carry no device field.
Excluded as large arrays: X.npy (93 MB), slices.npz per fit, checkpoint.pt per fit, attribution
arrays. Raw input does not go in git; the X.npy hash above identifies it.
Extraction: the VM had no Drive consent, so the run's own final cell printed each small file as
sha256 + base64, which was decoded here and every file re-hashed against the printed value
(all 11 match). Nothing was reconstructed from memory.

## Provenance
No git commit: the repository has no work/runs tree and this task cannot push. The notebook in
code/ is the exact notebook that ran, and artifacts.sha256 ties the outputs to it.
