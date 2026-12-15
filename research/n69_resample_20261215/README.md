# n69_resample_20261215

N69 said that removing the five central sampled slice positions instead of the five lowest does
not move person-level correctness detectably. Its interval was computed on the wrong statistic.
This probe recomputes the same paired change on macro recall, and moves the removal test onto a
fit whose per-slice scores are retained.

## The defect, and the fixture that pins it

The withdrawn interval resampled one number per patient, 1 when the patient was predicted
correctly within its own class, and averaged the resampled vector over all 347 patients. That
average weights each class by its frequency, so it is not the mean of four recalls the row
reports. On eight majority and two minority patients all predicted majority it returns 0.80 where
balanced accuracy is 0.50. `selftest.py` asserts both, plus a paired edit that moves minority
recall and leaves majority recall fixed, and it runs in `make test`.

## The corrected result

On the retained reconstruction (`research/cnn_arm_rerun_20261214`, cells 0.6744 / 0.3312), 347
patients, 22,672 held-out slices:

| condition | accuracy | balanced accuracy | true-class score |
| --- | --- | --- | --- |
| none | 0.6744 | 0.3312 | 0.6281 |
| middle five (120-136) | 0.6628 | 0.3173 | 0.6245 |
| lowest five (100-116) | 0.6801 | 0.3330 | 0.6392 |
| highest five (144-160) | 0.6715 | 0.3167 | 0.6223 |

Middle minus low is -0.0158 [-0.0358, +0.0015] on balanced accuracy, so correctness still does not
move detectably and N69 keeps its wording with the corrected interval. The same pair is -0.0147
[-0.0216, -0.0084] on the true-class score, so the middle costs more score, and the highest five
cost as much as the middle, so the middle is not uniquely important.

## What moved and why

The 2026-12-13 probe's own removal numbers (0.5811 / 0.5996 / 0.5848) came from a fit whose
checkpoints and per-slice probabilities are not retained. They stay in that probe's record as its
exploratory first pass and are no longer quoted; N68 and N69 carry this run's values instead. The
exploratory label travels: the panel is the one that revealed the occlusion peak.

## Files

| path | what it is |
| --- | --- |
| `spec.md` | question, population, conditions, statistic, decision rule, declared values |
| `config.json` | inputs, conditions, resampling scheme, seed and the command |
| `paired.py` | macro recall, the within-class paired resample, and the withdrawn statistic |
| `selftest.py` | the 8-majority / 2-minority regression fixture |
| `run.py` | the replay, from the retained per-slice predictions |
| `verify.py` | declared values, the arithmetic inside the output, and the fixture |
| `outputs/n69_resample.json` | the aggregates above, plus the withdrawn interval for the record |

Per-patient predictions stay in the private data root, at
`$OASIS_AUDIT_DATA_ROOT/results/n69_resample_20261215/subject_conditions.csv`.
