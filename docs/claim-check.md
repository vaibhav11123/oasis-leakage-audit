> **Status: historical / maintainer notes.** Not the FAU 3-page argument; see [docs/submission.pdf](submission.pdf) and the root [README](../README.md).

# Claim check against the delivered exports

Run 2026-12-12 on the two delivered files after conversion:
`oasis_subject_scores_kaggle-9d892b4f.csv` (subject level, both readouts, one arm) and
`oasis_slice_predictions_kaggle-4505ee3e.csv` (slice level, one readout, both arms),
the second converted by `scripts/aggregate_slices.py`.

Result: **10 pass, 0 fail, 2 not computable.**

The two that are not computable are the CNN's slice-random cells. That arm was run
earlier and its per-slice predictions were not retained, so they are quoted permanently
and closing them would need the arm retrained and re-exported, not re-aggregated.

## Pass

Subject level, linear model, both arms, from the slice export aggregated by mean
softmax then argmax:

```
OK   L01 accuracy           computed 0.8588  claimed 0.859
OK   L02 balanced_accuracy  computed 0.6056  claimed 0.606
OK   L03 accuracy           computed 0.7550  claimed 0.755
OK   L04 balanced_accuracy  computed 0.2766  claimed 0.277
```

Image level, linear model, both arms, from the same slice rows (intervals still
resample subjects):

```
OK   L05 accuracy           computed 0.8457  claimed 0.846
OK   L06 balanced_accuracy  computed 0.6447  claimed 0.645
OK   L07 accuracy           computed 0.7461  claimed 0.746
OK   L08 balanced_accuracy  computed 0.3059  claimed 0.306
```

Subject level, CNN, patient-grouped, from the subject-score export:

```
OK   C03 accuracy           computed 0.7752  claimed 0.775
OK   C04 balanced_accuracy  computed 0.2849  claimed 0.285
```

Three results that are not claim rows but follow from the same file:

- McNemar on paired subject-level correctness, linear model: **36 against 0, exact
  p = 2.91e-11**, which is L09 to the digit.
- Accuracy inflation, linear model: **10.4 points [7.2, 13.8]**, against 10.4 claimed.
- Balanced-accuracy inflation, linear model: **32.9 points [16.6, 49.6]**, against 32.9
  claimed.

The aggregation check the reproduction depends on: the grouped cells recomputed from
the slice file agree with the grouped cells from the independent subject-score export
on `y_pred` for all 347 subjects, so the two delivered files describe the same run.

## Not computable (2)

```
NOT COMPUTABLE C01: no subject-level rows for cnn-from-scratch split=slice_random
NOT COMPUTABLE C02: no subject-level rows for cnn-from-scratch split=slice_random
```

The slice export carries one probability block per slice, and that readout is the
linear model: its grouped cells reproduce the linear claims, not the CNN's. The CNN
appears only in the subject-score export, which carries the patient-grouped arm. So
the CNN's slice-random cells, its McNemar of 49 against 50, and the minus 0.3 and 28.2
points that follow from them are quoted from the earlier run and are not yet
re-derivable from a delivered file. One more export, the CNN scored under the
image-level split, closes them.

## Intervals

Point estimates match exactly. Bootstrap endpoints differ by up to 0.004 (L03 upper
0.801 against 0.798 in one run, L01 lower 0.827 against 0.824), because the original
run's bootstrap seed is not recorded and the check recomputes with seed 20261212 and
2,000 draws. That is resampling variation, not a disagreement about the estimate.
