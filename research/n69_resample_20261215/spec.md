# Probe: n69_resample_20261215

Status: pre-registered. Run date 2026-12-15.

## 1. Question

N69 says that removing the five central sampled slice positions instead of the five lowest does
not move person-level correctness detectably. The interval behind that sentence was computed by
resampling one number per patient and averaging the resampled vector over all 347 patients. That
average weights each class by its share of the panel, so it estimates a frequency-weighted recall
rather than the macro recall the sentence reports. This probe recomputes the same paired change on
the statistic the sentence names, and re-bases the removal test onto a fit whose per-slice scores
are retained.

## 2. Why the withdrawn interval is not a macro-recall interval

`slice_removal.py` of `research/cnn_saliency_20261213` builds, for each patient, 1 if the patient
is predicted correctly within its own class, then bootstraps the mean of that vector over all
patients. On a panel with 266, 58, 21 and 2 patients a class, that mean is
`(266 r0 + 58 r1 + 21 r2 + 2 r3) / 347`, which is not `(r0 + r1 + r2 + r3) / 4`. The regression
fixture states the size of the error where it is largest: eight majority patients and two
minority patients, all predicted majority, give accuracy 0.80 and macro recall 0.50, and the
withdrawn statistic returns 0.80. The fixture is in `selftest.py` and runs in `make test`.

The corrected interval resamples patients inside their own class in both arms within each draw, so
every draw keeps the class supports, and takes the difference of two macro recalls.

## 3. Eligible population and model

The 347 patient-grouped test patients and their 22,672 held-out slices, the every-fourth-slice
sample of the hash-verified export at stored positions 100 to 160 step 4. The per-slice
probabilities are the ones `research/cnn_arm_rerun_20261214` retained from the documented
from-scratch CNN recipe: 64x64 grayscale, three conv blocks 16/32/64, Adam 1e-3, batch 64, three
epochs, five patient-grouped folds at seed 20261212. Its cells are 0.6744 accuracy and 0.3312
balanced accuracy on this arm.

The fit that `research/cnn_saliency_20261213` scored its removal test on is not retained: its
checkpoints and its per-slice probabilities are gone, and only its aggregate JSON survives. So the
removal test moves to the retained fit, and the earlier numbers stay in that probe's own record as
its exploratory first pass. Both models are the same documented recipe; they differ because the
2026-12-13 run trained on a prepared array this box does not build from the same zip.

## 4. Conditions

Frozen in `slice_removal.py` before it scored them, and unchanged here: `MIDDLE5` the five central
sampled positions (120 to 136), `LOW5` the five lowest (100 to 116), `HIGH5` the five highest (144
to 160), and `none`. Removal drops the selected positions' probabilities from the patient's mean
softmax and applies the same argmax rule. `HIGH5` is carried because a high-end window that costs
as much as the middle one is what stops the middle being read as uniquely important.

## 5. Statistic and interval

Patient-level accuracy, macro recall over the four classes present, true-class score, and per-class
recall, in every condition. Paired changes are taken patient by patient: macro recall with the
within-class patient resample, true-class score and accuracy with a patient-level resample. 2,000
draws, seed 20261215, percentile interval. The interval is conditional on the five folds and on
this reconstruction.

Every arm is asserted to score the same 347 patients in the same order, with no duplicated id and
identical labels; a mismatch raises rather than aligning.

## 6. Decision rule, fixed before the run

- If the corrected balanced-accuracy interval for `MIDDLE5` minus `LOW5` excludes zero, N69's
  "does not move detectably" is withdrawn and replaced by a detected movement.
- If it includes zero, N69 keeps its wording and carries the corrected interval instead of the
  withdrawn one.
- The true-class-score contrast is reported on the same fit, and N68 takes these values with its
  exploratory label intact.

## 7. Result

On the retained reconstruction, 347 patients:

| condition | accuracy | balanced accuracy | true-class score |
| --- | --- | --- | --- |
| none | 0.6744 | 0.3312 | 0.6281 |
| MIDDLE5 | 0.6628 | 0.3173 | 0.6245 |
| LOW5 | 0.6801 | 0.3330 | 0.6392 |
| HIGH5 | 0.6715 | 0.3167 | 0.6223 |

`MIDDLE5` minus `LOW5` is -0.0158 [-0.0358, +0.0015] on balanced accuracy, so correctness still
does not move detectably and N69 keeps its wording with the corrected interval. The same pair is
-0.0147 [-0.0216, -0.0084] on the true-class score, so the middle costs more score than the lowest
five and the interval clears zero, which is N68's direction on this fit. `LOW5` minus `none` is
+0.0111 [+0.0064, +0.0160] on the score, so the bottom of the sampled range was working mildly
against the model's own class. `HIGH5` sits at 0.6223, below `MIDDLE5`'s 0.6245: removing the five
highest positions costs at least as much as removing the middle five, so the middle is not uniquely
important.

The withdrawn statistic, recomputed on the same panel for the record, is -0.0173 [-0.0403, +0.0058].
It is the accuracy difference under another name, and its closeness to the corrected value here is
a property of this panel, not a defence of it: the fixture shows the two statistics separating by
0.30 when the classes are unbalanced in the direction the panel is.

## 8. What this does not show

It does not reproduce the 2026-12-13 removal numbers, whose fit is not retained; it does not
measure the published CNN; and the panel is the one that revealed the occlusion peak, so the whole
comparison stays exploratory. The axis is 16 sampled stored positions, not 61 and not an anatomy.

## Declared values

| value | declared | file |
| --- | --- | --- |
| `conditions.none.accuracy` | 0.6744 | `outputs/n69_resample.json` |
| `conditions.none.balanced_accuracy` | 0.3312 | `outputs/n69_resample.json` |
| `conditions.none.true_class_score` | 0.6281 | `outputs/n69_resample.json` |
| `conditions.MIDDLE5.balanced_accuracy` | 0.3173 | `outputs/n69_resample.json` |
| `conditions.MIDDLE5.true_class_score` | 0.6245 | `outputs/n69_resample.json` |
| `conditions.LOW5.balanced_accuracy` | 0.3330 | `outputs/n69_resample.json` |
| `conditions.LOW5.true_class_score` | 0.6392 | `outputs/n69_resample.json` |
| `conditions.HIGH5.true_class_score` | 0.6223 | `outputs/n69_resample.json` |
| `paired.MIDDLE5_minus_LOW5_balanced_accuracy.mean` | -0.0158 | `outputs/n69_resample.json` |
| `paired.MIDDLE5_minus_LOW5_balanced_accuracy.ci[0]` | -0.0358 | `outputs/n69_resample.json` |
| `paired.MIDDLE5_minus_LOW5_balanced_accuracy.ci[1]` | 0.0015 | `outputs/n69_resample.json` |
| `paired.MIDDLE5_minus_LOW5_true_class_score.mean` | -0.0147 | `outputs/n69_resample.json` |
| `paired.MIDDLE5_minus_LOW5_true_class_score.ci[0]` | -0.0216 | `outputs/n69_resample.json` |
| `paired.MIDDLE5_minus_LOW5_true_class_score.ci[1]` | -0.0084 | `outputs/n69_resample.json` |
| `paired.LOW5_minus_none_true_class_score.mean` | 0.0111 | `outputs/n69_resample.json` |
| `withdrawn.MIDDLE5_minus_LOW5_balanced_accuracy.mean` | -0.0173 | `outputs/n69_resample.json` |
