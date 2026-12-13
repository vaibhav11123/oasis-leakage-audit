# Probe: pooled_oof_20261213

Status: written after the run, and regenerated. The recipe is the repository's documented CNN arm
(`experiments/16_cnn_reconstruction_sweep`), run here over five outer folds built for the purpose.

## 1. Question

What is the documented CNN recipe's balanced accuracy on the patient-grouped split, when every
class's recall is computable? The published fold cannot answer it: its grouped test set carries no
moderate subject, so that class's recall is undefined and averaging the other three measures a
different quantity.

## 2. Eligible population

The every-fourth-slice sample the documented arm trains on: 22,672 slices of 86,437 over 347
subjects, from the hash-verified export (sha256
`441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0`). Subject classes are 266
non-demented, 58 very mild, 21 mild, 2 moderate.

## 3. Design

Five outer folds over subjects, class-stratified at seed 20261213, with the two moderate subjects
placed in folds 0 and 2 so that no outer test fold can hold both and every fit still sees a
moderate subject in training after the validation fold (the next fold) is carved off. Each fit
trains on the other three folds and is scored on its own held-out fold. Recipe unmodified: 64x64
grayscale, Conv 16/32/64 with batch norm, ReLU and max pool, global average pooling, linear to four
classes, Adam 1e-3, batch 64, unweighted cross-entropy, three epochs, torch seed 1234, batch order
seed 1000 plus the fold.

## 4. Statistic

One held-out prediction per patient, the mean of that patient's slice probabilities. The four-class
confusion counts are summed across the five folds, each class's recall is computed from the pooled
counts, and the four recalls are averaged. This measures the pooled cohort and is not an average of
fold scores; three of the five folds cannot produce a balanced accuracy at all.

## 5. Result

Pooled out-of-fold patient balanced accuracy 0.2957, pooled accuracy 0.7723 over 347 patients.
Pooled recalls 0.9925, 0.0000, 0.1905, 0.0000 on supports 266, 58, 21, 2. Moderate recall is 0 over
2. Pooled confusion counts, rows true and columns predicted in the order above: 264 0 2 0; 54 0 4
0; 17 0 4 0; 1 0 1 0. Per-fold accuracies 0.7500, 0.7681, 0.7857, 0.7794, 0.7794 on 72, 69, 70, 68
and 68 patients; per-fold balanced accuracy is undefined on three folds for want of a moderate.

## 6. What this does not show

It is not the published arm's number. The published grouped row is 0.775 accuracy and 0.285
balanced accuracy on one fold; this is the same recipe on five folds with a pooled reading. The
agreement is close, which is why the pooled reading is offered as a like-for-like replacement for a
metric the published fold cannot form, not as a reproduction of it.

## 7. Declared values

| value | declared | file |
| --- | --- | --- |
| `n_patients` | 347 | `outputs/pooled.json` |
| `pooled_accuracy` | 0.7723 | `outputs/pooled.json` |
| `pooled_oof_patient_balanced_accuracy` | 0.2957 | `outputs/pooled.json` |

| `moderate_recall_shown_as` | 0 over 2 | `outputs/pooled.json` |
| `recall_pooled[0]` | 0.9924812030075187 | `outputs/pooled.json` |
| `recall_pooled[1]` | 0.0 | `outputs/pooled.json` |
| `recall_pooled[2]` | 0.19047619047619047 | `outputs/pooled.json` |
| `recall_pooled[3]` | 0.0 | `outputs/pooled.json` |

## The three readings of the notebook, and where each lives

| reading | run id | artefact |
| --- | --- | --- |
| 16.98 accuracy points, grouped accuracy 0.8302 | the console reconstruction, before the notebook had a saved version | `outputs/historical_results_archive.json` |
| 13.21 accuracy points, grouped accuracy 0.8679 | `kaggle_notebookab8fa5af0c_v1` | `outputs/kaggle_version1_results.json` |
| 15.09 accuracy points, grouped accuracy 0.8491 | `kaggle_notebookab8fa5af0c_v2` | `outputs/kaggle_version2_results.json` |

The two committed runs are the same kernel with the same code, settings, inputs and accelerator, and their grouped
accuracies differ by 1.89 points, which is the same 1.89 by which their inflations differ. The range across the three
readings is 13.21 to 16.98 accuracy points. Claim rows N72, N77 and N86 carry the three.
