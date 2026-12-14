# cnn_arm_rerun_20261214

Ten fits of the from-scratch CNN arm on the documented method, run on 2026-12-14 to replace six quoted
numbers with numbers whose inputs, predictions and fitted state are all in this folder.

## What it found

| | slice-random | patient-grouped |
| --- | --- | --- |
| accuracy | 0.8703 [0.8357, 0.9049] | 0.6744 [0.6254, 0.7233] |
| balanced accuracy | 0.5140 [0.4542, 0.7243] | 0.3312 [0.2974, 0.4623] |
| per-class recall | 0.9887 / 0.4483 / 0.6190 / 0.0000 | 0.7556 / 0.5690 / 0.0000 / 0.0000 |

McNemar on paired subject correctness, slice-random against patient-grouped: 84 vs 16 at p = 2.6e-12.
Inflation +19.59 accuracy points and +18.28 balanced points.

This is the committed rebuild's computation, not a similar-looking one. The ten per-fit probability
arrays hash to exactly the values in `experiments/16_cnn_reconstruction_sweep/results/run1_cells.json`,
and the per-subject prediction export hashes to the same sha256 as that rebuild's. What that folder
does not hold, and this one does, is the arrays themselves, the fitted checkpoints, the per-slice
predictions and the exact command.

## What it does not reproduce

The 2026-12-13 probe (`research/cnn_rerun_20261213`) reported 0.8588 / 0.4892, grouped 0.6311 /
0.3272, McNemar 105 vs 26, inflation +22.77 / +16.20. This run does not land on those values, and the
reason is the input: that probe recorded `X.npy` sha256 `df8dcfff80667b1e`, while this box builds
`a6b2013ad0d02305` from the same zip with the repository's own prep step. `results/input_rebuild.log`
holds that rebuild: the prepared array deleted first, 22,672 images decoded in 17 seconds, the
runbook's own line `mean 41.86 std 42.05`. So the array the 13 December probe trained on is not one
this box produces, and its numbers have weaker standing than these, whose every input is shipped.

## Files

| path | what it is |
| --- | --- |
| `spec.md` | the question, population, recipe, statistic, decision rule and falsifier, written before the run |
| `config.json` | every parameter, the input hash, the declared expectation, and the observed values |
| `results/run1_cells.json` | the cells, intervals, McNemar, inflation, per-class recall and predicted counts |
| `results/probs/` | the ten per-fit probability arrays, one per arm and fold |
| `results/state/` | the ten fitted checkpoints, model and optimiser state as the fit left them |
| `results/meta/` | the ten per-fit records: seed, batch order, epochs, positions, eval count |
| `results/run1_slice_predictions.csv.gz` | 45,344 per-slice predictions, both arms, with the four probabilities |
| `results/run1_subject_predictions.csv` | 694 subject decisions, both arms, after mean-softmax aggregation |
| `results/run.log` | every command the run issued, with per-fit timing and batch rate |
| `results/command.txt` | the exact invocation, the zip, the work directory, versions and core count |
| `results/manifest.sha256` | the hash of every file above, which `verify.py` checks before it recomputes anything |
| `run.py` | re-runs the whole thing from the zip, using the repository's code unmodified |
| `verify.py` | recomputes every number above from the retained per-slice predictions, with no torch and no export |

## Regenerate

```sh
OASIS_ZIP=/path/to/imagesoasis.zip python3 research/cnn_arm_rerun_20261214/run.py --work /tmp/cnn-arm
python3 research/cnn_arm_rerun_20261214/verify.py
```

The ten fits took 33 minutes on one vCPU here, about 200 seconds each. `run.py` accepts `--stage fit`
and `--stage retain` so a slow box can run the fits in chunks under a wall-clock cap, which is how
this probe was run; `--stage all` does everything in one call. `run.py` needs torch; `verify.py` does not.
