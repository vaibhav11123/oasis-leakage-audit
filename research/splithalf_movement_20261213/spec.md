# Probe: splithalf_movement_20261213

Status: pre-registered. Run date 2026-12-13.

The design and the decision rule were fixed before the run and before any number from it
existed. At 07:05 on 2026-12-13 the instruction was: refit the wrong-label model on two
disjoint halves of the scans, the same people under both fits, one training volume to A and
one to B, score movement on the same held-out volume under each, and correlate movement
across people with a bootstrap interval; if movement turns out person-level, section 4's
mechanism paragraph is wrong and the number goes to the report before any edit. The run
followed at 07:41. Nothing about the panel, the readouts, the halves or the statistic was
chosen after a value was visible.

## 1. Question

Section 4's mechanism paragraph says the wrong-label movement is fit-dependent rather than a
person-level quantity. If that is true, a person's movement should not survive a change in
which of their own scans the fit was trained on. This probe measures whether it does.

## 2. Eligible population

The panel is `experiments/03_wrong_label_adoption/exp2.py`'s, unchanged: 205 documented
OASIS-1 subjects at CDR 0 or 0.5 with at least three raw MPRAGE repeats, reduced to 70
disjoint same-sex nearest-age pairs, which is 140 evaluation subjects. Each subject
contributes mpr-1 to fit A, mpr-2 to fit B, and the last raw repeat is the evaluation
acquisition, identical for both fits and never trained on. The two training halves are
disjoint scans of the same people; no person moves between halves.

## 3. Statistic

Five readouts from `exp2.py`: 1-NN, 5-NN, nearest centroid, multinomial logistic and the MLP
(64 components, 400 Adam epochs, learning rate 1e-2, L2 1e-3), each fitted at seeds 0, 1 and
2 and averaged over the three fits. With `sign_i = +1` for CDR 0 and `-1` for CDR 0.5,
movement under a fit is `sign_i * (swapped score - correct score)` on the evaluation
acquisition, where the swapped arm relabels both training acquisitions of all 140 evaluation
subjects. The statistic is the Pearson correlation, across the 140 people, between movement
under fit A and movement under fit B, with a percentile interval from 2,000 bootstrap draws
resampling matched pairs (both members of a pair enter or leave together), seed 20261213.
Spearman is reported beside it.

## 4. Decision rule, fixed before the run

A person-level quantity reproduces when the fit never sees the other half of the person's
scans. The fit-level account predicts a correlation near zero, since the movement would then
be a property of the fitting regime and not of the person. The pre-specified reading is: a
correlation whose interval clears zero on the positive side fails the fit-level account and
supports the person-level one; an interval containing zero supports the fit-level account.

## 5. Result

The fit-level prediction fails on every readout that is not degenerate. Movement under fit A
correlates with movement under fit B at 0.749 [0.658, 0.823] for 5-NN, 0.834 [0.745, 0.899]
for nearest centroid, 0.834 [0.762, 0.887] for logistic and 0.773 [0.576, 0.876] for the
MLP. The magnitudes agree as well as the ranks: logistic mean movement 0.356 under A against
0.362 under B, centroid 0.427 against 0.431, MLP 0.865 against 0.846. 1-NN is degenerate:
its movement is 1.000 for every person under fit A, so there is no variation to correlate.

Two controls are recorded with it. The two correct arms, which share the people and share the
evaluation scan but see different training halves, predict with r 0.844, 0.927, 0.918 and
0.979 across the same people, so the arms agree about people and the movement correlation sits
just below that agreement rather than above it. A pair-preserving permutation of movement B
across people gives r between -0.035 and +0.025, so the correlation is not an artefact of the
two marginal distributions.

The basis is 140 people and 70 pairs. The tolerance section quotes 162 subjects and 81 pairs
for a different arm, one that needs a single training volume and so can include people with
two acquisitions; this test needs two, which is why the basis is smaller.

## 6. What this does not show

It does not measure the fitted-on against never-seen contrast in section 4's next sentence,
0.40 to 0.45 against 0.05 to 0.25. That is an axis over people, and this test holds the people
fixed and varies the fit's training data. The two statements stand together only in the form
section 4 now uses: the movement is a property of the person, and it is visible only where
the person was in the fit.

## 7. Declared values

| value | declared | file |
| --- | --- | --- |
| `n_people` | 140 | `outputs/splithalf_movement.json` |
| `n_pairs` | 70 | `outputs/splithalf_movement.json` |
| `readouts.5nn.r` | 0.7489 | `outputs/splithalf_movement.json` |
| `readouts.5nn.r_ci[0]` | 0.6576 | `outputs/splithalf_movement.json` |
| `readouts.5nn.r_ci[1]` | 0.8230 | `outputs/splithalf_movement.json` |
| `readouts.centroid.r` | 0.8344 | `outputs/splithalf_movement.json` |
| `readouts.centroid.r_ci[0]` | 0.7447 | `outputs/splithalf_movement.json` |
| `readouts.centroid.r_ci[1]` | 0.8985 | `outputs/splithalf_movement.json` |
| `readouts.logistic.r` | 0.8335 | `outputs/splithalf_movement.json` |
| `readouts.logistic.r_ci[0]` | 0.7621 | `outputs/splithalf_movement.json` |
| `readouts.logistic.r_ci[1]` | 0.8873 | `outputs/splithalf_movement.json` |
| `readouts.mlp.r` | 0.7727 | `outputs/splithalf_movement.json` |
| `readouts.mlp.r_ci[0]` | 0.5765 | `outputs/splithalf_movement.json` |
| `readouts.mlp.r_ci[1]` | 0.8764 | `outputs/splithalf_movement.json` |
| `readouts.mlp.r_correct_arms` | 0.9788 | `outputs/splithalf_movement.json` |
| `readouts.logistic.r_correct_arms` | 0.9181 | `outputs/splithalf_movement.json` |
| `readouts.centroid.r_correct_arms` | 0.9265 | `outputs/splithalf_movement.json` |
| `readouts.5nn.r_correct_arms` | 0.8439 | `outputs/splithalf_movement.json` |
| `readouts.1nn.degenerate` | True | `outputs/splithalf_movement.json` |
| `readouts.1nn.movement_mean_fitA` | 1.0 | `outputs/splithalf_movement.json` |
| `readouts.1nn.movement_mean_fitB` | 0.9929 | `outputs/splithalf_movement.json` |
| `readouts.logistic.movement_mean_fitA` | 0.3555 | `outputs/splithalf_movement.json` |
| `readouts.logistic.movement_mean_fitB` | 0.3624 | `outputs/splithalf_movement.json` |
