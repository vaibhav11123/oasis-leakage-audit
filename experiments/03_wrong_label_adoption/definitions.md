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

Do not call the unadjusted quantity "movement" and the adjusted one "pull", or the reverse: three times in one
night a value was carried under the other's label. Use the four names above, spelled out.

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
