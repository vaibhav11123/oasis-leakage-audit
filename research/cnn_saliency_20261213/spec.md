# Probe: cnn_saliency_20261213

Status: pre-registered for the design, reconstructed for the second method. Run date 2026-12-13.

The slice-position task asked for an attribution of the CNN's decision to positions in the
volume. The tree held no CNN weights, so this probe trains the audit's own reconstruction and
attributes from that. The design was fixed before the run: the tree's own recipe, the
every-fourth-slice sample, gradient-times-input as the attribution, the eight bands the linear
arm's page uses, and leave-one-position-out on the subject-level decision margin. A second
method, occlusion, was added at 07:58 by instruction, after the first method's numbers were
visible, and it is recorded as a later addition rather than as part of the pre-registered
design. It is reported beside the first and not averaged with it.

## 1. Question

Which slice positions carry the reconstructed CNN's decision, and do two attribution methods
agree on the profile?

## 2. Eligible population

The Kaggle 2D slice export, 86,437 slices over 347 subjects and 1,417 series of 61 slices. The
run trains and attributes on every fourth slice, 22,672 slices, which is the sample the tree's
CNN arm uses. Splits are the tree's own: five folds from `experiments/01_four_cells/make_splits.py`
at seed 20261212, once grouped by subject and once drawn row by row over images. The two
splits give the four cells; attribution is computed on every held-out slice of every fold.

## 3. Model

The audit's reconstruction, not the published CNN: 64x64 grayscale, three conv blocks 16/32/64
with batch norm and max pool, global average pool, linear to four classes, Adam 1e-3, batch 64,
three epochs, unweighted cross-entropy, no pretraining. Every table, caption and sentence that
carries a number from this probe says "our model" for that reason.

## 4. Statistic

Two attribution methods on the same held-out slices.

- Gradient-times-input: the gradient of the true-class logit with respect to the 64x64 input,
  summed absolute value, is the slice's attribution mass.
- Occlusion: the slice is replaced by a blank 64x64 field, and the drop in the true-class
  probability is the slice's importance. The reference is a blank input, the same reference for
  every slice, so the profile measures how much each slice's own content drives the true class
  against nothing.

Both are averaged by slice position and reported as each position's share of the total across
the 16 sampled positions, then summed into the eight contiguous bands the linear arm's page
uses. Sixteen positions, so a decile would be one or two positions and the band is the honest
unit. Leave-one-position-out is the same figure in both cases: the subject-level decision
margin recomputed with that position's slices replaced by their occluded probabilities, minus
the full margin.

## 5. Result

The two methods disagree, and the disagreement is the finding.

Gradient-times-input is flat: band shares run 0.119 to 0.128 in the slice-random fit and 0.119
to 0.128 in the patient-grouped fit, a max-to-min ratio of 1.09 at the position level in both.
Occlusion is not flat: band shares run 0.063 to 0.165 in the slice-random fit and 0.030 to 0.204
in the patient-grouped fit, lowest at the bottom of the sampled range, 100 to 104, and highest
in the middle, 132 to 144. Correlating the two eight-band profiles gives -0.390 for the
slice-random fit and -0.629 for the patient-grouped fit, so they are not merely noisy versions
of one another; they point in opposite directions.

The saturated-softmax account was tested rather than offered, and it is wrong. If the model's
outputs sat at the corner, a flat gradient beside a peaked occlusion profile would follow. They
do not sit at the corner: the mean maximum class probability is 0.7925 on the slice-random split
and 0.7967 on the patient-grouped one, the median is 0.8515 and 0.8275, and the share of held-out
slices above 0.99 is 18.94 per cent and 9.51 per cent. Most predictions are well short of a
corner, so saturation does not explain the disagreement, and the disagreement stands unexplained.
That is the honest outcome and it is reported as one. The occlusion profile is still the one to
read for which levels carry the decision, because it is the method that moves when the input is
removed, but no mechanism is claimed for why the gradient profile is flat.

The middle-band peak is not at the same bands in the two splits: occlusion peaks at 132 to 136
under the slice-random fit and at 140 to 144 under the patient-grouped one. A position effect
that moves with the split is a weaker claim than one that does not, and the two bands are stated
rather than one peak being quoted as if it were shared.

## 5a. The same statistic for the linear arm

The tree holds no linear per-slice export and no linear fitting code, so the linear arm was
refitted here on the same 22,672 slices and the same folds, at the recipe the tree names for
its linear readout: 16 by 16 grayscale by averaging each 4x4 block, a multinomial logistic with
L2 1e-3 fitted by L-BFGS. It does not reproduce the published cells, and that caveat travels
with the number: 0.7781 accuracy on the slice-random split against the published 0.859, and
0.7695 against 0.755 on the patient-grouped one, which is what a refit on a quarter-sample of
a differently built 16 by 16 export should do. The comparison is about the shape of the output
distribution, not about re-deriving the accuracy.

Its confidence profile is close to the CNN's in the middle and far from it in the tail: mean
maximum class probability 0.7827 and 0.7845, medians 0.8112 and 0.8119, but only 0.46 and 0.51
per cent of slices above 0.99 against the CNN's 18.94 and 9.51 per cent. So neither arm sits at
a corner on average, and the CNN reaches one about twenty times more often than the linear arm.
That is a difference between the arms rather than an explanation of the attribution
disagreement, and it is recorded as one.

## 6. What this does not show

It does not reproduce the published CNN's attribution: the weights are the audit's rebuild, and
the four cells it produces are the rebuild's, 0.8703 and 0.5140 on the slice-random split and
0.6744 and 0.3312 on the patient-grouped one, which are the same values the `cnn_rerun` probe
recorded for the tree's own rebuild. It does not measure the published model, and no sentence
using these numbers may say it does.

## 7. Declared values

| value | declared | file |
| --- | --- | --- |
| `cells.slice_random.accuracy` | 0.8703 | `outputs/cells.json` |
| `cells.slice_random.balanced_accuracy` | 0.5140 | `outputs/cells.json` |
| `cells.patient_grouped.accuracy` | 0.6744 | `outputs/cells.json` |
| `cells.patient_grouped.balanced_accuracy` | 0.3312 | `outputs/cells.json` |
| `gradient.band_range[0]` | 0.1186 | `outputs/saliency_random.json` |
| `gradient.band_range[1]` | 0.1281 | `outputs/saliency_random.json` |
| `occlusion.band_range[0]` | 0.0633 | `outputs/saliency_random.json` |
| `occlusion.band_range[1]` | 0.1647 | `outputs/saliency_random.json` |
| `band_share_correlation` | -0.390 | `outputs/saliency_random.json` |
| `occlusion.mean_occluded_true_prob` | 0.5343 | `outputs/saliency_random.json` |
| `occlusion.mean_true_prob` | 0.6385 | `outputs/saliency_random.json` |
| `slices` | 22672 | `outputs/saliency_random.json` |
| `saturation.mean_max_prob` | 0.7925 | `outputs/saliency_random.json` |
| `saturation.median_max_prob` | 0.8515 | `outputs/saliency_random.json` |
| `saturation.frac_above_0_99` | 0.1894 | `outputs/saliency_random.json` |
| `occlusion_peak_band` | 132-136 | `outputs/saliency_random.json` |
| `splits.slice_random.mean_max_prob` | 0.7827 | `outputs/linear_saturation.json` |
| `splits.slice_random.median_max_prob` | 0.8112 | `outputs/linear_saturation.json` |
| `splits.slice_random.frac_above_0_99` | 0.0046 | `outputs/linear_saturation.json` |
| `splits.slice_random.accuracy` | 0.7781 | `outputs/linear_saturation.json` |
| `splits.patient_grouped.mean_max_prob` | 0.7845 | `outputs/linear_saturation.json` |
| `splits.patient_grouped.frac_above_0_99` | 0.0051 | `outputs/linear_saturation.json` |
| `subjects` | 347 | `outputs/saliency_random.json` |
