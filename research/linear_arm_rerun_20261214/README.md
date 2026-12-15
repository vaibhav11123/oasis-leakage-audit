# linear_arm_rerun_20261214

The linear 16x16 arm re-run from the delivered images on 2026-12-14, with the input, the ten per-fit
probability arrays, the per-slice and per-subject predictions, the cells, the log and the exact
command retained, to give N07 and the four linear cells a file a reviewer can recompute.

## What it found

| | slice-random | patient-grouped | published |
| --- | --- | --- | --- |
| accuracy | 0.8329 | 0.7666 | 0.859 / 0.755 |
| balanced accuracy | 0.5398 | 0.2736 | 0.606 / 0.277 |
| per-class recall | 0.9812 / 0.3448 / 0.3333 / 0.5000 | 0.9737 / 0.1207 / 0.0000 / 0.0000 | grouped 0.951 / 0.155 / 0.000 / 0 of 2 |

McNemar on paired subject correctness: 23 vs 0 at p = 2.4e-07, against the published 36 vs 0.
Inflation +6.63 accuracy points and +26.62 balanced points, against 10.4 and 32.9.

It does not land on the published cells. The published arm's classifier settings are not recorded:
its regularisation, solver and iteration budget are open, and this probe fixed them before the run at
C = 1.0, lbfgs, 200 iterations, so the gap is consistent with choices nobody wrote down. By the
probe's own pre-registered rule that means no published number changes and N07 keeps its
declaration; what the run gives is a retained comparison a reader can repeat, and the starting point
for a recorded sweep over those three settings if the arm is to be matched.

## Files

| path | what it is |
| --- | --- |
| `spec.md` | question, population, recipe and the open choices, statistic, decision rule, written before the run |
| `config.json` | every parameter, the targets, and the observed values with the comparison |
| `results/cells.json` | both arms' cells, per-class recall, the McNemar and the two inflations |
| `results/probs/` | the ten per-fit probability arrays, one per arm and fold |
| `results/slice_predictions.csv.gz` | 86,437 per-slice predictions per arm, with the four probabilities |
| `results/subject_predictions.csv` | 694 subject decisions, both arms, after mean-softmax aggregation |
| `results/run.log`, `results/command.txt` | every command, the timings, the invocation, versions and core count |
| `results/manifest.sha256` | the hash of every file above, checked before `verify.py` recomputes anything |
| `run.py` | `--stage prep` builds the manifest, the folds and the 16x16 matrix; `fit` runs the ten fits; `retain` copies and hashes |
| `verify.py` | recomputes every number above from the retained per-slice predictions, with no export |

## Regenerate

```sh
OASIS_ZIP=/path/to/imagesoasis.zip python3 research/linear_arm_rerun_20261214/run.py --work /tmp/lin --stage all
python3 research/linear_arm_rerun_20261214/verify.py
```

The feature build takes about 60 seconds for 86,437 slices and the ten fits about 80 seconds in all.

## The run log is not part of the shipped manifest, 2026-12-15

`results/manifest.sha256` used to pin `run.log`. That entry could never verify outside the machine that
wrote it: the log is not shipped in the tree, and every rerun appends to it, so the pin was a trap rather
than evidence. A cold-refit rerun on 2026-12-15 appended to it and the probe's own verifier failed with
`hash drift: run.log` while the numbers were untouched. The entry is removed and the log stays a working
file, not a pinned artefact. Everything that carries a number (cells, probabilities, per-subject and
per-slice predictions, metadata, this manifest) is still pinned. The drifted copy of that run is kept
outside the tree at `/tmp/run.log.drifted-20261215` and the refit receipt records the rerun.
