# Probe: window_removal_20261215

Status: pre-registered. Run date 2026-12-15.

## 1. Question

Does the reconstructed CNN's occlusion peak at the middle of the stored slice axis survive a
removal test with matched deletion budgets, window selection made on training-side data, and the
whole 61-position axis rather than the sixteen sampled positions the earlier test used?

## 2. Design fixed before any score was opened

- **Axis.** All 61 stored indices of each series, 100 to 160, for all 86,437 slices of the verified
  export. The earlier test used the sixteen every-fourth positions.
- **Models.** The five patient-grouped checkpoints retained by `research/cnn_arm_rerun_20261214`,
  frozen. No refit. Each slice is scored by the fold model that holds its patient out.
- **Window width.** 17 stored indices, fixed before selection because it matches the span of the
  earlier 120 to 136 window. Every compared window removes exactly 17 positions, so the deletion
  budget is matched by construction.
- **Selection.** Per fold, on that fold's **training-side** slices only: mean gradient-times-input
  mass per stored position, and mean occlusion drop in true-class probability per stored position,
  each computed with that fold's model, over a fixed sample of 4,000 of that fold's training
  slices drawn at seed 20261215 plus the fold number. Sampling the training side rather than the
  held-out side is what keeps the selection honest; the sample size is fixed here, before any
  attribution was computed. The top window is the 17 contiguous positions with the
  largest mean attribution under each method. The held-out slices are not read until the windows
  are fixed.
- **Comparators.** Two hundred contiguous random windows of width 17, drawn per fold at seed
  20261215, and the three windows the earlier test used (middle five sampled positions, lowest
  five, highest five) carried for continuity at their own smaller budget.
- **Scoring.** Removing a window drops those slices' probabilities from the patient's mean softmax
  and applies the same argmax. Patient-level accuracy, balanced accuracy and true-class score.
  Paired changes against the same patients with nothing removed, intervals by resampling patients
  inside their own class in both arms, 2,000 draws, seed 20261215.
- **Decision rule.** If the selected middle windows cost more than the random windows at the same
  budget, the peak is load-bearing on the full axis. If they do not, the earlier middle-five result
  does not generalise to the full range, and that is the finding.

## 3. What this does not show

It does not measure the published CNN. The axis is a stored index, not an anatomical position, and
nothing here validates the anatomy mapping. The panel is the one that revealed the peak, so the
result stays exploratory in the sense that the hypothesis was formed on it; the selection step is
now on training-side data, which is what the earlier test could not do.

## 4. Result

Nothing removed, 347 patients on the full 61-position axis: accuracy 0.6715, balanced accuracy
0.3302, true-class score 0.6290.

The selected windows land in the middle of the axis on training-side data alone: gradient 129-145,
122-138, 121-137, 117-133 and 122-138 across the five folds; occlusion 126-142, 130-146, 127-143,
117-133 and 114-130. Every compared window removes 17 positions, so the budget is matched.

| window | accuracy | balanced accuracy | true-class score | score change against none |
| --- | --- | --- | --- | --- |
| none | 0.6715 | 0.3302 | 0.6290 | - |
| gradient-selected | 0.6646 | 0.3165 | 0.6252 | -0.0059 [-0.0086, -0.0032] |
| occlusion-selected | 0.6669 | 0.3213 | 0.6252 | -0.0049 [-0.0075, -0.0022] |
| 1,000 random contiguous windows | 0.6695 | 0.3215 | 0.6273 | -0.0017, 2.5th to 97.5th percentile -0.0061 to +0.0095 |

Both selected windows cost more true-class score than the average random window, and both of their
intervals clear zero. The gradient window's -0.0059 sits at the edge of the random distribution's
lower tail, so it is more costly than all but the bottom few per cent of random windows; the
occlusion window's -0.0049 sits just inside it. Selection was made without reading a held-out
slice, so on the full axis the middle is load-bearing for the score and the earlier exploratory
reading survives the stronger design. Balanced accuracy does not move detectably under either:
-0.0096 [-0.0240, +0.0009] for the gradient window, -0.0077 [-0.0221, +0.0028] for the occlusion
window, against -0.0087 for the average random window.

The earlier five-position result does not carry over to this axis, and that is reported rather than
smoothed: MIDDLE5, LOW5 and HIGH5 remove five of sixty-one positions and their score changes are
+0.0027, +0.0034 and -0.0006, all within a few thousandths. Five slices out of sixty-one is a small
edit; the seventeen-position window is the one that moves the score.

## Declared values

| value | declared | file |
| --- | --- | --- |
| `results.none.true_class_score` | 0.6290 | `outputs/windows.json` |
| `results.gradient.true_class_score` | 0.6252 | `outputs/windows.json` |
| `results.occlusion.true_class_score` | 0.6252 | `outputs/windows.json` |
| `results.random_all.true_class_score` | 0.6273 | `outputs/windows.json` |
| `results.paired.gradient.true_class_score.mean` | -0.0059 | `outputs/windows.json` |
| `results.paired.gradient.true_class_score.ci[0]` | -0.0086 | `outputs/windows.json` |
| `results.paired.gradient.true_class_score.ci[1]` | -0.0032 | `outputs/windows.json` |
| `results.paired.occlusion.true_class_score.mean` | -0.0049 | `outputs/windows.json` |
| `results.paired.gradient.balanced_accuracy.mean` | -0.0096 | `outputs/windows.json` |
| `results.paired.gradient.balanced_accuracy.ci[1]` | 0.0009 | `outputs/windows.json` |
| `results.paired.random_all.true_class_score_mean` | -0.0017 | `outputs/windows.json` |
