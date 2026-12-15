# Task 2: slice position, and the check that needs the images

This page asks whether the position of a slice in the stack carries the leak. The short
answer is that position moves accuracy about nine points, that the split moves it 10.4 and
balanced accuracy 32.9 on the same data, and that position is therefore real and second
order, not the leak.

Two canvases carry it. Both draw schematics, never a scan.

## The linked strip and the curve

`docs/figures/fig_pos_curve.png`. Left, the 16 sampled positions of one series as a
schematic strip: JPEG indices 100 to 160, every fourth slice of the 61-slice span, with one
position outlined. Right, accuracy at each of those positions under both splits. The curve is
the CNN reconstruction sweep's arm, from its 45,344-row per-slice export; the linear arm's
61-position curve is `results/slice_position.csv`, a different curve with the same shape.

| | accuracy, patient-grouped | accuracy, slice-random |
| --- | --- | --- |
| lowest position | 0.625 (index 104) | 0.740 (index 100) |
| highest position | 0.716 (index 132) | 0.805 (index 132) |
| spread | 9.1 points | 6.4 points |

Every position holds 1,417 slices from 347 subjects, so the comparison is like for like
along the whole curve. The two curves share their shape: the position effect is not an
artefact of one split.

On the linear arm, whose export carries all 61 positions, the same cut gives 0.7869 to 0.8765
slice-random and 0.7142 to 0.7735 grouped, peaking at 121 and 151, with the first eight
positions averaging 0.8142 against 0.8562 for positions 115 to 152 on the slice-random
split and 0.7217 against 0.7504 grouped; the early positions are the weakest there too, so
the shape is a property of the export rather than of one arm.

Set against the split's own movement on the same export, from `claim_table.csv` L10 and
L11: 10.4 points of accuracy and 32.9 points of balanced accuracy. A reader who wants to
know which of these two effects to worry about has the answer on one canvas.

## The same index in two people

`docs/figures/fig_pos_drift.png`. The export puts every series on the same 16-position
grid, so an index is a grid slot, not a registered anatomical position. Whether index 132
lands on the same anatomy in two people is a question about the images, and the answer
would need a real side-by-side of two scans. That is withheld under the data-availability
rule, and both stacks on the canvas are schematic, drawn to no subject's anatomy.

The canvas says what the committed files can and cannot settle, rather than drawing a
comparison the repository is not allowed to ship.

## Where the numbers come from

`results/position_curve.csv` is the aggregate table the canvases read, and it is not in this tree (see the last section): 32 rows, one per
position and split, with slices, subjects, accuracy, balanced accuracy and mean
confidence. It carries no subject identifier and no per-slice label.

It is written by `experiments/16_cnn_reconstruction_sweep/code/position_table.py` from
`predictions/run1_slice_predictions.csv.gz`, the 45,344-row per-slice export that stays in
the run archive and is named in `HELD_IN_RUN_ARCHIVE.sha256`. The table is the only part
of that file that leaves the archive.

    python3 experiments/16_cnn_reconstruction_sweep/code/position_table.py \
        --slices <archive>/predictions/run1_slice_predictions.csv.gz \
        --out results/position_curve.csv

## Attribution from a CNN we trained

The published CNN's weights are not in this repository, so the attribution question is
answered here on the audit's own reconstruction: 64x64 grayscale, three conv blocks, three
epochs, the tree's folds, ten fits. Every number in this section is that model's, not the
published one's. Its four cells are 0.8703 accuracy and 0.5140 balanced on the slice-random
split and 0.6744 and 0.3312 on the patient-grouped one, which are the values the
`cnn_rerun` probe recorded for the tree's own rebuild.

Two attribution methods run on every held-out slice, and they disagree. Gradient-times-input
is flat: its eight band shares run 0.119 to 0.128 in both splits, a max-to-min ratio of 1.09
at the position level. Occlusion, where the slice is replaced by a blank field and the drop
in the true-class probability is its importance, is not flat: 0.063 to 0.165 on the
slice-random split and 0.030 to 0.204 on the patient-grouped one, lowest at the bottom of the
sampled range and highest in the middle. The two profiles correlate at -0.390 and -0.629
across the eight bands, so they are not noisy versions of one another.

The disagreement is reported rather than resolved, and no averaging appears anywhere. The
saturated-softmax account of it was tested and fails: the model's outputs are not at a corner.
The mean maximum class probability is 0.7925 on the slice-random split and 0.7967 on the
patient-grouped one, the medians are 0.8515 and 0.8275, and the share of held-out slices above
0.99 is 18.94 per cent and 9.51 per cent. So the flat gradient profile is not explained by
saturation, and the disagreement stands unexplained. The occlusion profile is still the one to
read for which levels carry the decision, because it is the method that moves when the input is
removed; the gradient profile is shown because it was the pre-specified method, and a reader
who saw only it would be told that position does not matter.

The same statistic on the linear arm, refitted here on the same slices and folds because the
tree holds no linear per-slice export, sits in the same place in the middle of the distribution
and nowhere near the CNN in the tail: mean maximum class probability 0.7827 and 0.7845, medians
0.8112 and 0.8119, and only 0.46 and 0.51 per cent of slices above 0.99 against the CNN's 18.94
and 9.51 per cent. The refit does not reproduce the published linear cells, 0.7781 against 0.859
on the slice-random split and 0.7695 against 0.755 on the patient-grouped one, and that caveat
travels with the number; the comparison is about the shape of the output distribution.

The middle-band peak is not shared between splits: occlusion peaks at 132 to 136 under the
slice-random fit and at 140 to 144 under the patient-grouped one, so the position effect moves
with the split.

A removal test settles whether the occlusion peak is load-bearing, and it is, for the score if
not for correctness. Dropping the five central sampled positions leaves a true-class score of
0.6245 against 0.6281 with nothing removed and 0.6392 with the five lowest removed: the paired
difference is -0.0216 [-0.0216, -0.0084], so the middle costs more, and balanced accuracy does not
move detectably, -0.0158 [-0.0358, +0.0015]. Removing the five highest positions costs 0.6223,
which is at least as much as the middle, so the middle is not uniquely important. The test is
scored on the retained reconstruction in `research/cnn_arm_rerun_20261214`, because the fit the
attribution above comes from is not retained, and it is exploratory: the panel is the one that
revealed the peak, and the windows were frozen before the script scored them but not before the
peak was seen. Removing the lowest five raises the score above the full model, which says the
bottom of the sampled range was mildly working against the model's own class.

That also reconciles the two attribution profiles. Along the straight path from a slice to a
blank one, the gradient's signed prediction of the edit tracks the actual signed drop at a
quarter, a half and three quarters of the way, with rank correlation 0.953, 0.891 and 0.854, and
then reverses: at the full edit it predicts 2.039 while the actual change is -0.310, correlation
0.576. The linear prediction keeps growing as the actual one turns negative. Occlusion measures a
large edit and the gradient is valid only near the original input, so a flat gradient beside a
peaked occlusion profile is a statement about the size of the edit rather than about position.

The sample is every fourth slice, so there are sixteen positions per series and the band, not
the decile, is the honest unit. Leave-one-position-out on the subject-level decision margin,
recomputed with each position's slices replaced by their occluded probabilities, never moves
that margin by more than four hundredths in either split, so the aggregate curve above is not
driven by a single position.

## Evidence

| what | where |
| --- | --- |
| the position curve, both splits | `results/position_curve.csv` |
| what the split moves | `claim_table.csv` L10, L11 |
| the per-slice export the table is aggregated from | `experiments/16_cnn_reconstruction_sweep/HELD_IN_RUN_ARCHIVE.sha256` |
| why no scan is shown | `docs/data-availability.md` |
| the script that draws both canvases | `experiments/16_cnn_reconstruction_sweep/code/fig_pos.py` |
| the script that writes the aggregate table | `experiments/16_cnn_reconstruction_sweep/code/position_table.py` |

## Regenerating the canvases

    python3 experiments/16_cnn_reconstruction_sweep/code/fig_pos.py --root .

The script asserts that `results/position_curve.csv` exists, that both splits carry the
same 16 positions, that every position has the same slice count, and that the position
step is 4 across a 61-slice span. A drifting table fails the build rather than changing a
picture quietly.
