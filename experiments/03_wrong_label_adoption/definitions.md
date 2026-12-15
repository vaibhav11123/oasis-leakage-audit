# Definitions for the wrong-label panel

## FIELD GLOSSARY (read this before quoting any number)

person-specific movement, 65-swap = mean over the 65 targeted subjects of sign_i * ( p_i(65-swap) - p_i(correct) ).
control                          = the same expression under the unrelated-swap arm, on the same 65 subjects.
control-adjusted movement        = person-specific movement - control. This is the value in readout_table.csv,
                                   results_variant_*.json, figure_series.csv and Table 2's third column.
                                   Equivalently: sign_i * ( p_i(65-swap) - p_i(unrelated-swap) ), averaged over the 65.
person-specific movement, 140-swap = the same as the first line with the 140-swap arm substituted.
control-adjusted movement, 140-swap = person-specific 140-swap - control. The 140-swap arm has NO control of its
                                   own: the only control arm is the 65-flip unrelated swap, so this value is not
                                   magnitude-matched (140 flips against 65) and must be labelled as such.

adopt (decision rule)             = the readout makes the imposed class its decision. For a majority rule, at least
                                   three of the five neighbours carry the imposed class, and a 2-2 tie with the fifth
                                   neighbour abstaining is not adoption; for an argmax rule, the imposed class has
                                   the strictly largest score. Adoption is a share of people and a decision; score
                                   movement is a probability-point quantity on the same people. They are reported
                                   in different columns and never added, subtracted or converted into each other.

untouched spillover movement      = mean over the 75 untouched subjects of sign_i * ( p_i(65-swap) - p_i(correct) ).
                                    Movement caused in people whose own labels were left alone, by the flips
                                    happening elsewhere. Much smaller than the table's fifth column:
                                    +0.0042 nearest centroid and -0.0145 logistic against column values of
                                    -0.066 and -0.085, -0.0054 MLP, and only on 5-NN close to it, +0.0347
                                    against +0.027; 0.0000 on 1-NN. NOT Table 2's fifth column.
untouched own-swap movement       = mean over the same 75 subjects of sign_i * ( p_i(140-swap) - p_i(correct) ).
                                    The same people with their own labels flipped: the 140-swap arm flips
                                    every paired subject, so for these 75 it is their own swap. Large and
                                    positive, +0.3964 nearest centroid, +0.3124 logistic, +0.8712 MLP.
                                    Not a claim row and not the table column.
untouched unrelated-arm movement  = mean over the same 75 subjects of sign_i * ( p_i(unrelated-swap) - p_i(correct) ).
                                    The unrelated-swap arm flips the 65 unpaired donor controls and leaves
                                    these 75 alone, so this term is the control for the untouched group:
                                    +0.0703 nearest centroid, +0.0705 logistic, -0.0145 MLP.
untouched control-adjusted movement = spillover minus the unrelated-arm term, that is mean over the same
                                    75 subjects of sign_i * ( p_i(65-swap) - p_i(unrelated-swap) ). This is
                                    Table 2's fifth column: movement toward the wrong label in people whose
                                    own labels were never flipped, net of what flipping somebody else's
                                    labels does on its own. The same estimator as control-adjusted movement
                                    on the targeted subjects, applied to the untouched group.

Do not call the unadjusted quantity "movement" and the adjusted one "pull", or the reverse: three times in one
night a value was carried under the other's label. Use the names above, spelled out, and say which
arm the 75-subject ones are taken from.

## The three conditions

Every quantity here is measured on the same frozen evaluation acquisition, each subject's last raw
repeat, which no arm trains on. Only the labels on the training acquisitions change:

- recorded: both training acquisitions carry the subject's recorded label.
- own-person corruption: the targeted subject's own training acquisitions carry the imposed class
  (the 65-swap arm on the 65 targeted subjects, the 140-swap arm on all 140).
- unrelated corruption: other subjects' training acquisitions carry the imposed class and the
  subject scored is left alone (the unrelated-swap arm, 65 unpaired controls, same count of changes).

Signed movement toward the imposed label is s_i * ( p_i(own) - p_i(recorded) ), with p_i the score for
class 1 and s_i = +1 for an upward flip and -1 for a downward one, so both directions count as
movement toward the imposed class. Control-adjusted movement subtracts the unrelated baseline,
s_i * ( p_i(own) - p_i(unrelated) ). Swapping the baselines or dropping s_i changes the quantity;
test_signed.py in this directory is the synthetic check that fails in both cases.

## wrong-label pull, paired (the quantity in readout_table.csv and results_variant_*.json)
For subject i with recorded label y_i (0 = control, 1 = impaired), held-out evaluation scan E_i, and readout score
p_i = P(impaired) for that scan:

  sign_i   = +1 if y_i = 0, -1 if y_i = 1
  d_person = mean over the 65 targeted subjects of  sign_i * ( p_i(arm 65-swap) - p_i(arm correct) )
  d_ctrl   = mean over the same 65 subjects of     sign_i * ( p_i(arm unrelated-swap) - p_i(arm correct) )
  wrong-label pull = d_person - d_ctrl

Positive means the score moved toward the label that subject was given in that arm, when that label is the
wrong one. Units are probability points on P(impaired), range -1 to +1. The unit of one observation is one
subject, that is one held-out evaluation scan, for one readout.

Arms: correct = both training acquisitions carry the recorded label. 65-swap = the same images, labels
exchanged within 65 of the 70 matched pairs. unrelated-swap = 65 unrelated control subjects' labels flipped,
same count of label changes, no targeted subject touched.

## correct-arm accuracy (the other column in the same table)
Fraction of the 140 held-out evaluation scans whose predicted class (p > 0.5) matches the recorded label when
the model is trained with each subject's own two training acquisitions carrying their recorded labels.
This is identity-assisted accuracy on the person's own other acquisition. It is NOT unseen-person accuracy;
for that see the patient-grouped split in results_leak.json.

## Panel
205 documented subjects (135 CDR 0, 70 CDR 0.5) with at least three raw MPRAGE repeats, from the official
OASIS-1 release. 70 disjoint same-sex nearest-age pairs = 140 evaluation subjects; 65 of them targeted.
Training acquisitions mpr-1 and mpr-2. Evaluation acquisition = the last repeat, never trained on and never
used to fit any transform. 65 unpaired controls form the donor and unrelated-swap pool.

## How this differs from the representation-crossover work
The crossover measures a decision rate: how often a single label swap changes the predicted class, on a
24-cubed grid, across image representations. This panel measures a signed score movement between two arm fits
with an equal-count swap elsewhere subtracted, on raw acquisitions at 16x32x32. Different quantity, different
grid, different unit. The word "transfer" should not be used for both.

## The identity, and the computation that names the fifth column

Table 2's fourth column minus its fifth is the difference in differences, and the paper states
that difference as 1.000, 0.926, 0.483, 0.491 and 0.364 across the five readouts. Against the
published columns:

| readout | adjusted movement | untouched movement | difference |
| --- | --- | --- | --- |
| 1-NN | +1.000 | 0.000 | 1.000 |
| MLP | +0.935 | +0.009 | 0.926 |
| nearest centroid | +0.417 | -0.066 | 0.483 |
| logistic | +0.406 | -0.085 | 0.491 |
| 5-NN | +0.391 | +0.027 | 0.364 |

All five hold to the digit, and they hold because the fifth column carries the control-adjusted
quantity. Subtract it from column four and the paper's difference in differences comes back.

That is a check on the table's arithmetic. It is not a name for the quantity, and it is not
evidence for the spillover reading: put the spillover values into the same subtraction and four
of the five readouts miss the reported difference.

| readout | column four minus spillover | reported difference |
| --- | --- | --- |
| nearest centroid | +0.417 - (+0.0042) = +0.413 | 0.483 |
| logistic | +0.406 - (-0.0145) = +0.421 | 0.491 |
| 5-NN | +0.391 - (+0.0347) = +0.356 | 0.364 |
| MLP | +0.935 - (-0.0054) = +0.940 | 0.926 |
| 1-NN | +1.000 - (0.0000) = +1.000 | 1.000 |

Only 1-NN survives, and there both candidates are 0.000, so that row decides nothing.

## What does name it: the five readouts from the saved predictions

Recomputed on the same 75 untouched subjects from the run's saved per-subject predictions, one
value per candidate definition, against the published fifth column:

| readout | published fifth column | spillover | control-adjusted |
| --- | --- | --- | --- |
| 1-NN | 0.000 | 0.0000 | 0.0000 |
| 5-NN | +0.027 | +0.0347 | +0.0267 |
| nearest centroid | -0.066 | +0.0042 | -0.0661 |
| logistic | -0.085 | -0.0145 | -0.0851 |
| MLP | +0.009 | -0.0054 | +0.0091 |

Control-adjusted reproduces all five to within 0.0003. Spillover does not: on nearest centroid
it is positive where the column is negative (+0.0042 against -0.066), and on 5-NN it is 0.008
away. The other two candidates, on the three readouts where they were computed, are further out
again:

| readout | own-swap | unrelated arm alone |
| --- | --- | --- |
| nearest centroid | +0.3964 | +0.0703 |
| logistic | +0.3124 | +0.0705 |
| MLP | +0.8712 | -0.0145 |

So the fifth column is the untouched control-adjusted movement, and the spillover quantity is a
different, much smaller number that the paper does not print.

One consequence, because it is where the confusion came from: the unrelated-arm term alone is
not the untouched group's figure. It is one term of the difference, and nearest centroid and
logistic carry it at +0.0703 and +0.0705 while their untouched figures are -0.066 and -0.085.
Read on its own it looks like a small positive movement in the untouched group, and it is
neither that nor the spillover quantity.

The check still costs one line and needs nothing but the table: subtract column five from column
four and compare against the difference in differences the text reports. If they disagree, one of
the two columns is not the quantity it claims to be. What the check cannot do is tell you which
of two untouched-group quantities a column holds; only the per-subject recomputation does that.
