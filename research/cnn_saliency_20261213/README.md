# cnn_saliency_20261213

Which slice positions carry the audit's reconstructed CNN's decision, and do two attribution
methods agree? They do not agree, and that is the result.

| band | gradient share, slice-random | occlusion share, slice-random |
| --- | --- | --- |
| 100-104 | 0.127 | 0.063 |
| 108-112 | 0.128 | 0.091 |
| 116-120 | 0.128 | 0.117 |
| 124-128 | 0.127 | 0.136 |
| 132-136 | 0.126 | 0.165 |
| 140-144 | 0.123 | 0.153 |
| 148-152 | 0.121 | 0.149 |
| 156-160 | 0.119 | 0.126 |

Gradient-times-input is flat, max-to-min 1.09 at the position level in both splits. Occlusion
is not: its bands run 0.063 to 0.165 on the slice-random fit and 0.030 to 0.204 on the
patient-grouped one, lowest at the bottom of the range and highest in the middle. The two
profiles correlate at -0.390 and -0.629 across the eight bands.

## The mechanism was tested, and it failed

A flat gradient beside a peaked occlusion profile is what a saturated softmax would produce, so
that was measured rather than asserted. It is not saturated: mean maximum class probability
0.7925 on the slice-random split and 0.7967 on the patient-grouped one, medians 0.8515 and
0.8275, and 18.94 and 9.51 per cent of held-out slices above 0.99. The disagreement therefore
stands unexplained, and it is reported as unexplained.

The occlusion peak also moves between splits: 132 to 136 under the slice-random fit, 140 to 144
under the patient-grouped one. A position effect that depends on the split is a weaker claim
than one that does not, and both bands are stated.

## The same statistic for the linear arm

The linear arm was refitted on the same 22,672 slices and folds (16 by 16 by 4x4 block average,
multinomial logistic, L2 1e-3, L-BFGS), because the tree holds no linear per-slice export. It
does not reproduce the published cells, 0.7781 against 0.859 on the slice-random split and
0.7695 against 0.755 on the patient-grouped one, so the caveat travels with the number. Its
confidence profile matches the CNN's in the middle and not in the tail: mean maximum class
probability 0.7827 and 0.7845, medians 0.8112 and 0.8119, but 0.46 and 0.51 per cent of slices
above 0.99 against the CNN's 18.94 and 9.51 per cent.

## What ran

The tree's own pipeline, end to end: `manifest_from_zip.py` over the verified export,
`run1_folds.py`, `run1_prep.py`, ten `run1_fit.py` fits (five folds in each split), then
`code/run1_saliency.py` for both methods on every held-out slice. The model is the audit's
reconstruction, not the published CNN, and every sentence that carries these numbers says so.

## Limits, both stated in the probe text

The sample is every fourth slice, so there are sixteen positions per series and the band, not
the decile, is the honest unit. And the weights are ours: the four cells this run produces,
0.8703 and 0.5140 on the slice-random split and 0.6744 and 0.3312 on the patient-grouped one,
are the same values the `cnn_rerun` probe recorded for the tree's own rebuild, not the
published model's.
