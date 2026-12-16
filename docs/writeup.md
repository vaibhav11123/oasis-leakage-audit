# Leakage in the OASIS-1 slice benchmark: what a random-image split hides and what a subject-level split holds

## What this document answers, in her numbering

| her item | where it is answered | note |
| --- | --- | --- |
| task 1, leakage and evaluation audit | sections 1 and 2 | the count that needs no model, Table 1, the cancellation, and the 51-configuration sweep |
| task 2, slice position | section 7 | Accuracy by slice position for both splits. The linear arm reports logit-contribution mass of 0.089 to 0.108 across slice deciles and leave-one-position-out sensitivity capped at 0.0015. No CNN saliency map: the weights are not held. |
| task 3, shortcut and confound probing | section 7 item by item, and section 4 | Masking and mean intensity are covered. Head position and extent were tested: 0.35 to 0.42 balanced accuracy against 0.25 chance, with the splits differing by 0.004. |
| the write-up | this document | the shorter version in the repository is the submission copy |
| the repository, with reproduction instructions | section 6, the repository README, and `docs/HANDOVER.md` | what is shipped, what is deliberately not, how to rebuild each table, and what is left for him to decide |
| the AI-use note | `docs/ai-use.md`, and the note on how this was produced in section 6 | six cases where the tool was wrong, each with the number that was wrong and the claim row that corrects it: the border blackout, a withdrawn permutation, a share of effect, a mislabelled re-run comparison, and a retained arm total read as the wrong arm |

## 1. The assigned audit

The data are OASIS-1, the cross-sectional MRI release (Marcus et al., *Journal of Cognitive
Neuroscience* 19(9):1498-1507, 2007, doi:10.1162/jocn.2007.19.9.1498), read through the 2D JPEG export uploaded to Kaggle as
OASIS Alzheimer's Detection (Aithal, kaggle.com/datasets/ninadaithal/imagesoasis), which is
what every OASIS number here is computed on. The citations, the identifiers and the terms each
source carries are in the repository's `CREDITS.md`; the references are repeated at the end of
this document.

The starter notebook ships the fault. Its split is a plain train_test_split over images at
70/15/15, and she has labelled that cell herself: "NAIVE DEFAULT: random split over
images. Is this ok? (TODO)". Directly beneath it is a TODO to count the subjects that
appear in more than one split. So task 1 is the answer to a question she wrote into the
code: no, it is not ok, and here is what it costs.

The number that decides everything needs no model, no training and no split. It is
computed over the embedding dump, which pins one series per subject: 347 subjects times
61 slices gives 21,167 slices, and 95.65 percent of them have another slice of the same
person as their nearest neighbour in that gallery. The dump is not the export, which
holds 86,437 slices over the same 347 people, so the two populations are different and
the denominator here is the dump's. At five neighbours the rate is 0.9918. A gallery
grouped by patient returns 0.0 at every k by construction, and the split ships as a file whose
realised subject overlap the script computes and prints for both arms rather than asserting it for the
grouped one. A slice-level split
is therefore barely a split at all, and the published accuracies near 0.99 are
retrieval, not dementia classification.

Table 1 is four cells, two models, one seed set, only the split changing. Subject
level, 347 subjects, four CDR classes. Trace this result: {{anchor:split}}.

| | Accuracy | Balanced accuracy | McNemar, subject level |
| --- | --- | --- | --- |
| Linear, slice-random | 0.830 [0.804, 0.856] | 0.528 [0.365, 0.693] | 22 vs 0 |
| Linear, patient-grouped | 0.767 [0.746, 0.787] | 0.274 [0.254, 0.297] | p = 4.8e-07 |
| CNN, slice-random (this box, CPU) | 0.8588 [0.8242, 0.8963] | 0.4892 [0.4324, 0.6942] | 105 vs 26 |
| CNN, patient-grouped (this box, CPU) | 0.6311 [0.5793, 0.6830] | 0.3272 [0.2944, 0.4584] | p = 1.9e-12 |

The two CNN rows print four decimals where the rest print three: the run that produced them reports to four,
and rounding it to fit the column would change the number the claim table carries. Two rows sit under that
table and belong beside it. At image level, pooling slices rather than
averaging within subject, the linear arm reads 0.833 [0.816, 0.851] accuracy and 0.542 [0.436,
0.650] balanced under the leaky split, and 0.755 [0.736, 0.773] and 0.300 [0.281, 0.320] under
grouping. And the constant baselines are 0.778 at image level and 0.767 at subject level, so the
CNN's grouped 0.6311 sits nine points below always predicting the majority class, which is the honest
reading of that cell. The map prints wider upper bounds on the two grouped balanced-accuracy
cells, 0.380 and 0.402 against 0.303 and 0.327 here; this record keeps its own because its
bootstrap resamples within class, which is the defensible method for a class-averaged metric,
and C04's note records the correction.

Intervals resample subjects, not slices. Every row but the CNN's slice-random one was
re-run with seed 20261212: a re-seeded bootstrap moves an endpoint by up to 0.005 and
leaves the point estimates unchanged, and the CNN's slice-random row is quoted from the
earlier run because it does not regenerate from the delivered files. Two things in that
table are worth more than the point estimates. The McNemar is 22 against zero: every patient the grouped split
gets right the leaky split also gets right, and the leak adds twenty-two patients
while losing none. And under grouping neither model gets a mild subject right: the linear arm predicts
mild seven times and is correct on none of the 21, the CNN predicts it five times and is
correct on two. Neither predicts moderate at all, on a support of 2. So two of four
classes are effectively unreachable once the person is held out. The recalls are 0.951, 0.155, 0.000 and 0 of 2.

## 2. The accuracy cancellation

I expected accuracy to hide a leak and balanced accuracy to show it. The false half of that
is the interesting result.

I ran a from-scratch CNN on the same export, the same folds, the same aggregation and
the same bootstrap, four times on four hosts and two devices. Every run leaks and no two agree on the
digits: accuracy inflation runs from 19.59 to 22.77 points and balanced-accuracy inflation from 16.20 to
26.61 ({{anchor:cnn-cells}}), slice-random accuracy sits between 0.8588 and 0.8876 against grouped
accuracy between 0.6311 and 0.6744, and McNemar between 89 against 14 and 105 against 26. The four runs,
with host, device, per-batch time and array hash, are `research/cnn_refit_20261215/run_table.json`, and
this document quotes that table rather than one host's point estimate. The leak shows in accuracy as well
as in balanced accuracy on every machine tried, and the two models agree in direction on the same
contamination. A leakage audit reporting three decimals without saying which machine produced them is
not reproducible in the way it appears to be; the claim is reproducible, the digits are not. The claim this section
tests is the published arm's, whose accuracy gap was near zero and whose McNemar had no direction;
that arm's outputs were never retained, so it is named here and not tabulated. The 51-construction
sweep in section 6 agrees with the re-run ({{anchor:sweep}}), and what stands from the published arm is the
sensitivity of the measured inflation to the settings it never recorded.

A re-run of that arm on the documented recipe, with every artefact kept, is the one this document
reports ({{anchor:cnn-cells}}). It does not reproduce any of the six rows that quote the published arm,
and it reproduces this repository's own rebuild of the arm to the bit on this box: the same ten per-fit
probability arrays and the same per-subject decisions. That agreement is local, which is the finding of
the four runs above: Kaggle's CPU gives a different array and lands on the 14 December numbers instead,
a T4 gives a third, and a fold refitted twice on the GPU does not agree with itself. Bit-level agreement
is a property of a host, not of the recipe, so every number here names the host that produced it. The box
was measured before that was read: the
same fold, run three times from an empty state, gives byte-identical per-slice probabilities each
time, so the gap between the published arm and the re-run is not run-to-run noise here. An earlier
probe of the same recipe landed between the two, and the prepared input array it trained on hashes
differently from the one this box builds from the delivered zip, which is where that reading came
from. Each of the six claim rows keeps the published value in its note and carries the re-run's value
as its estimate, because the published one is the claim under test and the re-run's is what the tree
can stand behind.

**What the settings nobody recorded can and cannot explain.** The published arm's classifier was
never written down: its regularisation, its solver and its iteration budget are all open, so one re-run
at one setting cannot separate a bad reconstruction from a lost record. I fixed a grid before fitting
anything, sixteen settings across those three choices, and report every point on it. None reproduces the
published cells. The closest, C = 10 with lbfgs at 200 iterations, gives 0.8473 and 0.5766 on the leaky
arm against the published cells, 0.7637 and 0.2760 under grouping against them, and a McNemar of
29 against 0 where the published row says 36. At C = 10 with a longer budget the accuracy alone comes inside the
0.005 tolerance, at 0.8559, while balanced accuracy overshoots to 0.7178 against 0.606: the accuracy
figure is nearly reachable and the pair is not, which is what says the published cell is not a point on
this family. What the grid does settle is the direction. Accuracy inflation is exactly 0.00 at the two
weakest settings, where both arms collapse to a single predictor, positive at the other fourteen, and
reaches +8.93 points; nothing on it cancels. The grid, the rule it was judged by and every point are in
`research/linear_settings_sweep_20261214`, with the subject decisions each figure is computed from.

**On her notebook's own configuration, unmodified.** Run as it ships, with only the dataset path
corrected for Kaggle's current mount layout, the starter notebook gives an accuracy inflation of
between 13.21 and 16.98 points across three readings of it. Two of the three are committed runs of
the same kernel with the same code, settings, inputs and accelerator: Version 1's own log prints a
grouped accuracy of 0.8679 with recalls 0.3333, undefined, 0.9756 and 0.5556, an inflation of 13.21
points, and Version 2's prints 0.8491 with recalls 0.3333, undefined, 0.9756 and 0.4444, an
inflation of 15.09 points. The third is the console reconstruction, 0.8302 with recalls 0.0,
undefined, 0.9512 and 0.5556, an inflation of 16.98 points, transcribed before the notebook had a
saved version. All three agree on the whole image-level arm, 1.000 with recall 1.0 on all four
classes, and on every split size; they part only in the grouped arm. Because the two committed runs
differ while nothing about their execution differs, the grouped arm is not reproducible run to run
at about four points, and that is a property of the arm rather than of how it was executed: this
repository's box was measured deterministic first, the same fold run three times from an empty state
giving byte-identical per-slice probabilities. What does not move is the sign. Inflation is positive
in every reading, between 13.21 and 16.98 points, and none of them comes near the published minus
0.3, so the cancellation does not reproduce on her own configuration either, and the gap is of the
same kind and order as our rebuild of the documented recipe at plus 22.8. No single number from this
arm is quoted as the number; the range is quoted with its three members. The balanced-accuracy half of the
published claim cannot be tested on this split at all: the grouped test set holds 53 subjects and no
subject of one of the four classes, so that class's recall is undefined and balanced accuracy with
it.

The mechanism is in the notebook's own scoring. A class's grouped recall is the mean over the test
subjects carrying that class, so with no such subject it is the mean of an empty series, which is
nan, and balanced accuracy is the mean over the four recalls, so one absent class makes it nan by
construction rather than by a missing measurement.

The missing class is its own finding. A 53-subject test split without a whole class is a split
artefact, not a rounding effect, and it is what a subject-level split does to a four-class problem
with 347 people in it. A model that scores 0.830 while never getting one class right is not 83 per
cent of anything clinically meaningful.

The composition is what makes the missing class structural rather than unlucky: the export holds
266 non-demented subjects, 58 very mild, 21 mild and 2 moderate, so across five disjoint folds at
most two can carry a moderate subject and three must report none.

The gap decomposes by class. The supports are reproduced from the recorded split parameters rather
than read from the artefact, which carries accuracy, balanced accuracy, recall by class and subject
counts and no supports: 21 mild subjects against 3, 2 moderate against none, 266 non-demented
against 41, 58 very mild against 9. Recalls are 1.000 against 0.000, 1.000 against absent, 1.000
against 0.9512 and 1.000 against 0.5556. Weighting each class's recall by its own arm's prevalence
gives contributions of 6.05, 0.58, 3.07 and 7.28 points, which sum to 16.98 and are the artefact's
16.98. Holding the image arm's prevalence fixed and applying only the recall change gives 17.80
instead; the difference between the two figures is the prevalence term, because the two arms score
different subject populations, 347 against 53. The 16.98 is the decomposition of the artefact's
number and the 17.80 is what a reader gets by holding prevalence fixed.

**The metric the published fold cannot form.** Because a grouped fold that carries no moderate
subject cannot produce a balanced accuracy at all, the documented recipe was run on five outer folds
over subjects, with the two moderate subjects placed in different test folds and every fit checked
to keep a moderate in training after the validation fold was carved off. One held-out prediction per
patient, confusion counts pooled across the folds, each class's recall computed from the pooled
counts and the four averaged: pooled out-of-fold patient balanced accuracy is 0.2957, pooled
accuracy 0.7723 over 347 patients, and moderate recall 0 over 2. The pooled recalls are 0.9925,
0.0000, 0.1905 and 0.0000 on supports 266, 58, 21 and 2. The delivered export's grouped row is a
single fold, so pooling moves the reading by about a
point while making the class that fold had to leave out countable, and three of the five folds
still cannot form a balanced accuracy on their own, which is why the recalls are pooled rather than
averaged across folds. This is the documented recipe, not her configuration; the same pooled
reading on her configuration is a separate run.

The replay behind those supports reproduces the run's counts exactly, 60505, 12966 and 12966 at
image level and 60512, 12627 and 13298 over 242, 52 and 53 subjects when the split is made by
subject. It is also insensitive to the order the files are read in: replaying from the archive's
own order and from a sorted order gives identical splits, which closes the input-ordering question
rather than leaving it open. Exact membership of the original folds is still not verifiable from
the artefact, and that limit stands.

The mechanism is arithmetic: the leaky split gains on the classes the honest model cannot
separate and on the class that carries the prior, and gives back part of the gain where the honest
model was already placing its very mild subjects. On the re-run the mild recall goes from 0.0000 to
0.5714 and non-demented from 0.6880 to 0.9887, while very mild falls from 0.6207 to 0.3966.
Accuracy is the prior-weighted sum of per-class recall, so the two gains carry it and the loss
offsets part of them, which is why the accuracy inflation is the smaller of the two figures here.
Balanced accuracy weights every class equally and sees the mild gain without the prior's weight
behind it.

The scope matters, so I state it against myself. On the official OASIS-1 release the
same leak does not hide from accuracy at all. Rebuilt on the release's own 205-subject
workbook, an acquisition-level MLP with probabilities averaged within subject goes from 0.9951
accuracy and 0.9929 balanced accuracy under the naive split to 0.6488 and 0.5820 under the
patient-grouped split, a cost of 34.6 and 41.1 points, McNemar 71 against 0 at an exact p of
8.5e-22: the grouped split gets nothing right that the naive split gets wrong. This is a
re-implementation that lands above the published cells, not a reproduction of them. The published
0.607 and 0.549 sit inside the rebuilt grouped intervals, 0.5805 to 0.7122 and 0.5166 to 0.6485,
while the published 0.937 and 0.924 sit below the rebuilt naive ones, 0.9854 to 1.0000 and
0.9766 to 1.0000, so the naive half of the gap is genuinely larger in our hands rather than
merely noisier. The published arm reported no McNemar. Nothing was tuned: one fixed recipe, one
run, on the repository's own unmodified feature chain. What generalises is not "accuracy hides leakage". It is that whether a leaky
benchmark looks inflated, unchanged or deflated depends on where the model's recall
pattern puts the sign change relative to the class mix. One line a reader can apply to
their own data before computing anything: if the gap between accuracy and balanced
accuracy is about 0.05 or less, every class is gaining and the relation is a repair; at
0.3 or more, one class is paying for the others and accuracy can report zero inflation
while 28 points are missing.

The cancellation was attacked directly and not closed. In a matched-exposure control on
the same export, exposure reproduced the audit's per-class directions in sign, r = 0.81
across the four classes after averaging three seeds, at a fifth or less of its magnitude,
left accuracy flat within three points, and could not be separated from fit noise, because a
three-epoch fit on this data collapses to a single class whose identity is largely a
property of the seed; 25 of the 30 fits pick Non Demented. Thirty fits over 347 subjects, three seeds and five folds, one
arm trained on the person's own acquisitions with their correct labels against an unexposed
arm: seed-averaged, accuracy moves +0.0041 [-0.017, +0.026] and balanced accuracy +0.0560
[+0.030, +0.088]. On the ten same-basin fold-seed pairs the balanced-accuracy difference is
+0.0747 with sd 0.1344, t95 [-0.0214, +0.1709], positive in 7 of 10 at sign test p 0.172,
against +0.0115 [-0.0211, +0.0440] for accuracy, and the paired difference between the two
movements is +0.0633 [-0.0321, +0.1586]. What separates is the negative half: accuracy is
pinned within about three points of zero while balanced accuracy is imprecise rather than
reliably positive.

## 3. A deliberately wrong label, on a scan the model never saw

The audit says the split hands the model the person. The next question is whether the
label attached to that person travels with them, which is a different claim and a
harder one to make.

 205 subjects at CDR 0 or 0.5, out of the 235 whose CDR is documented, and with at least
three raw MPRAGE repeats, 135 at CDR 0 and 70 at CDR 0.5, give 70 disjoint same-sex nearest-age
pairs. Training uses the first two repeats. The third is frozen: never trained on,
never used to fit any transform, with every normalisation and projection fitted per
arm on training data only. Three arms plus a control: the person's own acquisitions
with their recorded labels, the same images with labels swapped within the matched
pairs, a donor arm that replaces the person with matched training-only controls, and
an equal-count swap of labels drawn from unrelated people. That last arm is what
separates a person-specific effect from generic label noise.

Result. Wrong-label adoption on the 65 targeted subjects is 1.000 for 1-NN ({{anchor:adoption}}) against
0.000 on the 75 untouched subjects, and 0.738 to 0.985 against 0.040 to 0.227 across
the learned readouts. On the targeted subjects the MLP's control-adjusted movement toward the wrong
label is +0.935 [+0.901, +0.963], against a ten-point threshold specified before the run. The untouched group's control-adjusted
movement is not zero either, so the difference in differences the design asks for is smaller: 1.000, 0.926, 0.483, 0.491 and 0.364 across the five readouts. The MLP
headline is 0.926 on that reading rather than 0.935, and it clears the threshold
either way. The partial-swap evidence is what makes this about the person rather than about
relabelling: under a 65-label swap the targeted subjects move fully while the untouched
subjects do not, and on four of the five readouts they move as much under a full 140-label
swap as under the 65-label swap. Person-specific movement, 65 against 140, is 1.000 and
1.000 for 1-NN, 0.375 and 0.388 for 5-NN, 0.441 and 0.455 for nearest centroid, 0.448 and
0.397 for logistic and 0.956 and 0.952 for the MLP; control-adjusted it is 1.000 and 1.000,
0.391 and 0.403, 0.417 and 0.431, 0.406 and 0.355, 0.935 and 0.931. Logistic is the
exception and falls on both readings. The 140-swap arm carries no magnitude-matched control
of its own, because the only control in the design is the 65-flip unrelated swap matched to
65 flips, so the adjusted 140 figures are computed against a control of half the size and
are indicative rather than like-for-like. The person-specific quantity needs no control and
is the primary statement; the adjusted one is the secondary reading.

**Where the movement comes from.** For 5-NN the movement decomposes exactly: a subject's
movement is the net change in flipped-class votes among its five nearest training rows, divided by
five, and each changed vote belongs either to the subject's own acquisitions or to the rest of the
gallery. Recomputed with the tree's own code on the public mirror, because the retained artefacts
carry per-subject scores and cumulative vote counts but no neighbour identities, one held
neighbour list reproduces every retained figure:

| arm, over 65 targets and 325 vote slots | changed-class votes | from own rows | from the gallery |
| --- | --- | --- | --- |
| recorded labels | 102 | 0 | 102 |
| 65 unrelated controls flipped, the control arm | 97 | 0 | 97 |
| the 65 targets flipped | 224 | 130 | 94 |
| all 140 evaluation subjects flipped | 228 | 130 | 98 |

The retained 224 is the 65-target swap, and reading it as the 140-swap is what makes it look
inconsistent. Read as the arm it is, every contrast lands on its published value: own minus
recorded is (224-102)/325 = 0.37538 on the 65 swap and (228-102)/325 = 0.38769 on the 140 swap,
own minus unrelated is (224-97)/325 = 0.39077 and (228-97)/325 = 0.40308, which are the 0.375,
0.388, 0.391 and 0.403 above.

The own rows add 0.400 to the movement in both swaps, since 130 of the 325 slots are the person's
own corrupted rows; the gallery supplies the remainder, -0.02462 against recorded labels and
-0.00923 against the control on the 65 swap, -0.0123 and +0.00308 on the 140 swap. So two of the
five neighbours are the person's own corrupted rows on every one of the 65 targets, and those are
the votes that move. Across all 140 evaluation subjects the movement is 0.4343, own rows 1.9857
votes and gallery 0.1857, an own share of 91.4 per cent, and every subject holds at least one own
row among its five. The movement is not a diffusion through the gallery. It is the person's own
acquisitions coming back.

**What a fresh run reproduces, and what it does not.** A rerun of the same protocol against the
mirror's own volumes reproduces the adoption cells to three decimals on all four learned
readouts, 0.9846, 0.7385, 0.8000 and 0.7538, with their untouched cells matching too, and 1-NN
at 1.000 and 0.000. The movement carries less well. That package reports one movement row, the
MLP's, at +0.954 against the +0.935 above, 0.019 higher with intervals that overlap, so the
point estimate moves and the reading does not. The other three movements, +0.417, +0.406 and
+0.391, have no counterpart there at all, because the package reports a single movement row,
so those three stand on the earlier run alone and a reader who re-runs this will find exactly
that.

Trace this result: {{anchor:adoption}}.

Table 2. Wrong-label adoption on the held-out acquisition, per readout: the share of
subjects whose frozen scan is assigned the wrong class, targeted against untouched, then
the targeted group's control-adjusted movement toward the wrong label, with its bootstrap
interval, and beside it the same estimator applied to the untouched group, sign times the
65-swap arm minus the unrelated arm, on people whose own labels were never flipped. The control
is the equal-count
unrelated swap, measured on the same targeted subjects as the person-specific term rather than
over the whole resampled set. The fourth column is not the difference between the two adoption
columns, which is why the MLP row reads 0.935 where those two columns differ by 0.945;
subtracting the fifth column from it gives the difference in differences.

| Readout | Adoption, targeted (65) | Adoption, untouched (75) | Control-adjusted movement | Untouched, control-adjusted |
| --- | --- | --- | --- | --- |
| 1-NN | 1.000 | 0.000 | +1.000 [+1.000, +1.000] | 0.000 |
| MLP | 0.985 | 0.040 | +0.935 [+0.901, +0.963] | +0.009 |
| Nearest centroid | 0.738 | 0.200 | +0.417 [+0.303, +0.523] | -0.066 |
| Logistic | 0.800 | 0.213 | +0.406 [+0.324, +0.486] | -0.085 |
| 5-NN | 0.754 | 0.227 | +0.391 [+0.323, +0.464] | +0.027 |

What is ours, stated precisely. That this
benchmark leaks is not in question: Santhoshkumar and Lanitha (*Scientific Reports*, 14 November
2026, doi 10.1038/s41598-026-77108-1) report accuracy falling from 100 to about 46 under
patient-aware evaluation, Yagis et al. (*Scientific Reports*
11:22544, 2021, doi 10.1038/s41598-021-01681-w) measure slice-level inflation of 28 to 45
points on OASIS, and Young et al. (*Diagnostics* 15(18):2348, 2025) find subject-wise
splits at 66 to 90 percent against 95 to 99 in high-risk ones. That training exposure moves predictions is published with its sign (Knolle et al., arXiv
2609.17223), as is the non-collapsibility of metrics across subpopulations (Matos et al., arXiv
2608.30568). What is narrower here is the asymmetry, that the accuracy difference does not survive
correction while the balanced-accuracy difference does, and the design that isolates it, which section 3
sets out. The separation is the contribution. The effect size is not, and neither is the existence of the leak.

## 4. The explanation that failed

I specified a rule before computing any per-subject outcome: in the same standardised
feature space the readouts use, predict a flip toward the wrong label when the
wrong-labelled acquisition is the more similar of the person's two training scans. It
predicts 0.725 of the MLP's 280 subject-arm observations ({{anchor:baselines}}), sensitivity 0.729,
specificity 0.721, with errors symmetric at 39 and 38 and a permutation p below 0.0005.
So it predicts *who* flips, and it does not predict *how much*.

That second half is a failed hypothesis, and it now has a pre-registered test behind it
rather than a post-hoc one. The signed similarity difference gives held-out AUC 0.815 and
0.792. The magnitude of the gap gives 0.470 and 0.453, which is chance. Before any number existed, at 07:10, the magnitude test was fixed:
out-of-sample R squared at least 0.05 in both directions, bootstrap lower bound above zero,
and out-of-sample MAE below the training-mean baseline, failing if R squared is at or below
zero in either direction. Pairs split together, so both members of a matched pair stay in one
half and each half keeps its own class balance, 40 pairs against 41 and 80 people against 82,
and nothing from the held-out half enters the fit, standardisation statistics included. On the full-frame export the two directions give
R squared minus 0.170 [-0.320, -0.064] with MAE 0.534 against a baseline of 0.503, and plus
0.046 [-0.057, +0.156] with MAE 0.532 against 0.546. Twenty alternative pair-level splits put
the median at minus 0.079 and the range at minus 0.459 to plus 0.046; the native RAW full
frame gives minus 0.166 and plus 0.028 with a median of minus 0.058; the per-acquisition RAW
full frame gives minus 0.219 and plus 0.030 with a median of minus 0.056. The brain-interior
arm cannot be evaluated as a linear relation at all: at 80 training people the logistic
saturates, the training-half movement becomes near-constant, the slope explodes, and held-out
R squared runs from minus 41 to minus 240,000 across the six brain-interior cells. The magnitude hypothesis fails on
every representation that can be tested, and two post-hoc accounts of the same variation had
already failed out of sample: the near-tie rule scored 0.693 against a 0.707 majority
baseline, and the low-confidence rule 0.721 against 0.707. Those two accuracies are marked
unsupported in the claim table, because nothing in this repository or in its delivered
packages computes either rule or contains those values: they are carried from the earlier
run, and the rules are named here without the standing of a delivered result.

The mechanism is worth more than the failure, because it explains all three. The movement is
a property of the person, and it is only visible where the person was in the fit: on the
full-frame arms, mean movement among the people a model was fitted on is 0.40 to 0.45, and
among people that same model never saw it is 0.05 to 0.25. The person-level half is a
pre-specified test, and it is the second test in this section to fail the account it was
written against. Refitting the wrong-label model on two disjoint training halves of the same
people, one acquisition to each fit, and scoring the same held-out volume under both, a
person's movement under one fit correlates with their movement under the other at 0.749
[0.658, 0.823] for 5-NN, 0.834 [0.745, 0.899] for nearest centroid, 0.834 [0.762, 0.887] for
logistic and 0.773 [0.576, 0.876] for the MLP, over 140 people and 70 pairs. The two correct
arms, which share the people and see different halves, agree at 0.844 to 0.979, and a
pair-preserving permutation of one fit's movement gives -0.035 to 0.025, so the correlation is
not an artefact of the marginals. A fit-level quantity would not reproduce across halves; this
one does. What the fit decides is not whether a person moves but whether the movement can be
seen at all, and the association above does not reappear inside a held-out half either, plus
0.19 one way and minus 0.12 the other on the export's full frame: a rule fitted on one half
does not carry to the other. That is why three attempts failed the same way, and it is why the
signed-similarity rule above is the exception worth keeping, since it predicts who flips on
features both halves share.

One process note, given this document's subject. The first version of this run refitted the
logistic inside the held-out half, which is a leak, and the run caught it before reporting
anything. The version above is the leak-free one, and it fails. A paper about leakage that hid
a leak it caught in its own analysis would be worse than one that reports the failure.

Whether the cue can be weakened without destroying the representation depends on how hard you
smooth; in these arms sigma is counted in voxels of the 24-cubed grid, where sigma 4 is tens of millimetres. On the full-frame
representation the logistic readout starts at 0.946 control-subtracted transfer, and at
sigma 8 it falls to 0.411 while unseen-person AUC moves from 0.834 to 0.830. The
endpoint is 0.411, not the 0.343 an earlier draft carried, found only inside an unrelated interval.
That is not a free repair; the thresholds are entries SM-02 and SM-03, dated 12 December. At sigma 4 the AUROC
cost is detected, minus 0.064 and minus 0.066 with intervals excluding zero, so moderate
smoothing trades utility for the cue. At sigma 6 transfer falls by 0.336 and 0.446 with
intervals clearing the 0.20 bar, while the AUROC drop is bounded rather than absent:
the point estimates, minus 0.02 and minus 0.00, sit inside the tolerance, and the
equivalence test fails on interval width, upper bounds plus 0.026 and plus 0.060 against a 0.02
tolerance 58 pairs cannot resolve. Heavy smoothing
removes most of the cue with an AUROC cost not detectable here: a bounded absence within
about 0.06, not a demonstration that the cost is zero. A pre-registered test measures this on 60 people held out of the fit, transfer and AUROC from one
run, sigma on a fixed 0.5 to 4 mm grid in physical units, 2D in-plane primary at 1.25 by 1.00 mm and
3D isotropic secondary; the readout survives to 4 mm. At the fitted sigma the two arms are
indistinguishable on both outcomes in all four arms, every paired interval containing zero: AUROC
gaps minus 0.0121 to plus 0.0002, transfer gaps minus 0.003 to plus 0.0218, and no arm reaches
does-not-explain. In the 3D full arm the AUROC interval, minus 0.0382 to plus 0.0115, is wider than
the band, so there the test cannot separate within-tolerance from inconclusive, which the
pre-registration said would be said. Sigma is not identified, three arms hitting the grid edge at 0.5 mm and the fourth
picking 3.5 mm off a curve spanning 0.003, so it is a stated limit, not a fitted value. Read against
the wording one arm reads explains and three inconclusive; the code reversed the AUROC half's sign
and would read two and two, and the wording governs. Every arm whose label changes does so on an
AUROC gap of 0.0001 to 0.0002, a hundredth of the band: the clause decides on noise. What the test
cannot show is that a smoothing-only classifier would reproduce the model, because the smoothed arm
shares the model's whole architecture.

With the tolerance fixed at 0.045 before it ran, on 81 pairs and 162 evaluation subjects, positive
class CDR 0.5 or worse,
brain-interior transfer falls from 0.950 to 0.495 and full frame from 0.957 to 0.423, with paired
intervals of minus 0.534 to minus 0.386 and minus 0.607 to minus 0.467, so the transfer bar is met
on both representations. The AUROC tolerance is not met on either. The AUROC change is minus 0.0111
on the interior with an interval of minus 0.0550 to plus 0.0315, and minus 0.0095 on the full frame
with minus 0.0636 to plus 0.0420, so the data are compatible with a loss of 0.055 and 0.064 against
a 0.045 tolerance. A preservation claim needs the lower bound to exclude a loss larger than the
tolerance; here the lower bound is on the wrong side of it, and an earlier version of this
paragraph read the upper bound as the one that matters, which certified the tolerance in the
direction that flattered the result. Brain-interior remains the primary reading, on the intensity
signature below rather than on a tighter bound.

The blur grid says the same thing from the other side. At sigma 4 the AUROC cost on this panel is a
real loss on both representations, on the interior and on the full frame, with both paired
intervals excluding zero and both larger than at sigma 6. So what holds across the grid is the
transfer fall and not the AUROC cost: the reading that the cost is almost nothing is specific to
the mildest point on it, sigma 6, and does not survive one step down. The full-frame
representation also carries an acquisition-level brightness and contrast factor that per-feature
standardisation does not cancel, since it standardises each feature across subjects: per-slice
maxima on the audited subject run 221 to 255 with only 11 to 13 of 61 slices pinned at 255, ruling out both a
single global map and a per-slice max-to-255 rule. A native-RAW rebuild would confirm the same
thing from the release side, and it has not run: it needs the OASIS-1 release under a data use
request and the volume shards built from it, neither of which is held here. The signature
therefore rests on the within-release analysis above, not on that arm. So its transfer figure carries a session-level intensity signature and its
identity cue is not purely anatomical, a second reason brain-interior is primary; that arm shares
the scaling, so the two stay comparable. Not quantified, because its size has not been measured. The
sigma-0 AUROC here, 0.758, is not to be differenced against 0.777 on the narrower panel,
because the panel and the clinical contrast both changed, and the unrelated-swap control
cannot be built at this contrast at all, since every dementia subject sits in the panel, so
the control values above do not carry across. The 0.02 failure stands in the record as a failure of the narrower design; on the wider panel the
transfer passes at its tolerance and the AUROC tolerance is still not certified, and both are
reported.

## 5. What I am unsure about

**The claim most likely to fall is section 2's, and one run would settle it.** The CNN arm's
configuration is unsourced rather than merely unrecorded: no code, run record or log stands behind
any field of it, and the description that has circulated in this repository traces back to the claim
table's own note, which cited nothing. So its cancellation is unverified rather than refuted, and no
analysis of the delivered files can move it. The only run that can be made honestly from here is the
starter notebook's own configuration, run as a comparability arm and never described as the original,
because it is not the run that produced the cancellation; if that configuration cancels, the central
negative result falls. It is the only unknown in this section that can invert a result rather than
bound one, and three readings of it now give 16.98, 15.09 and 13.21 points with the image-level arm
identical in all of them, so the arm carries about four points of run-to-run spread in the grouped
accuracy and no single number from it is quoted as the number. The linear arm has the same gap in a milder form: its export records predictions rather than how
they were made, and its regularisation, solver and iteration budget are unrecorded, which is why
section 2 reports a sweep of those three rather than a reproduction.


**Two results I held back are resolved, and neither was what it looked like.** The donor
arm was a reporting problem rather than a failed control. Its balanced accuracy is 0.500
for four readouts and 0.507 for 5-NN, and the MLP, nearest centroid and logistic predict a
single class for all 140 evaluation subjects, so the collapse is the reading rather than a
null. What the arm does measure is the score moving toward the donor's class, every donor
being CDR 0: against the correct arm, over all 140 subjects, it rises by 0.334 to 0.464
across the family. That is neither a per-targeted quantity nor net of a control, and the
donor arm's control-adjusted movement is a different number, 0.169 to 0.462, to be read as
such.
The matched-pair disagreement was three cohorts rather than one measured three ways, so they
are reported as three cohorts, not one number with three estimates.

**The first identity numbers are measured on the easiest 20 people in the cohort.** All 20
held-out people are aged 19 to 34 and non-demented, because that is the reliability subset
the release provides. On masked brain-only features, subject level over 25 seeds,
1-NN recovers the person at 1.000 and so does the MLP ({{anchor:identity}}), logistic at 0.758 and nearest
centroid at 0.700, against chance 0.500. The controls are what make that credible: with
those twenty people withheld from training every readout falls to chance, 0.460 to
0.482, and with them present but each carrying another person's label every readout
stays at chance, 0.494 to 0.512. What the controls establish is narrower than the readouts
suggest: the match requires the person to have been in training and requires their own label.
Whether that is retrieval or a strong learned representation these numbers do not separate, and
the 1-NN row, which does no fitting at all, is retrieval by construction. That is an existence proof, not a population estimate,
and the caveat belongs beside the number every time it appears. The delivered identity protocol itself regenerates cell for cell on the 205-subject
panel, so the existence proof is reproducible here and not only measured.

Run as the protocol above describes it, those twenty people give 1.000 on 1-NN and on the MLP, so
two of the four readouts reproduce exactly, and the deranged arm stays at chance. The centroid and
the logistic come back at 1.000 where the published numbers are 0.700 and 0.758. Both published
values sit below what a fit on these twenty produces, which points at those two readouts having been
fitted on the wider 205-panel array and applied to the twenty; that variant is not in this tree, so
the rows keep their published numbers and are recorded as not what a fit on these twenty produces,
not as numbers shown wrong. The withheld-person control lands below its published range as well,
0.388 to 0.452 against 0.460 to 0.482, so the arm holds qualitatively and its range does not. The
1-NN ceiling belongs to the input rather than to the readout: on raw volumes the same protocol tops
out at 0.778.

**A second cohort puts a rate on that existence proof.** The Dallas Lifespan Brain Study
(Park et al., *Scientific Data* 12:846, 2025, doi:10.1038/s41597-025-04847-7; OpenNeuro
ds004856, CC0) gives 162 cognitively normal people aged 60 to 89 at wave 1, MMSE 26
to 30, one 3T scanner, mean rescan interval 3.86 years (2.51 to 5.07), 58 male and 104
female, on a spec hashed before any number existed. Rank-1 recovery from wave 1 to wave 2
is 49 of 162, 0.3025 [0.2329, 0.3795], against chance 0.0062, median rank 6, 91 of 162 in
the top ten, same-person cosine 0.434 against 0.168. Wave 1 to wave 3 is 29 of 88, 0.3295 [0.2330, 0.4379], median rank 9, over eight years
and a change of scanner: epochs 1 and 2 were one 3 T Philips Achieva at UT Southwestern, and
epoch 3 a newer 3 T Achieva with the same imaging parameters and the original 8-channel head
coil retained for consistency (Park et al., Scientific Data, 2025, doi
10.1038/s41597-025-04847-7). Of the 162, 88 carry a wave-3 T1w, so the eight-year arm is 88. Interval does not predict success:
rho 0.015 at p 0.85 over four years, 0.076 at p 0.48 over eight. The shuffled-label
controls repeat, arm A 0.566 to 0.629, arm B 0.487 to 0.500, derangement 0.490 to 0.503,
with readouts of 32 of 162 for 1-NN and nearest centroid, 17 for 5-NN, 52 for logistic and
51 for MLP-256; one gallery image per person makes centroid algebraically 1-NN, so four
distinct readouts rather than five. Two differences travel with this. OASIS used
skull-stripped atlas-registered volumes, ds004856 ships raw T1w with no processed structural
release, so this ran the documented whole-head arm, a 12-parameter affine to a cohort
template and no skull stripping: the same physical 4 mm resolution, 100,672 dimensions
against 56,980, a replication of the pipeline on a different cohort rather than a
reimplementation. And 20 of 20 on the reliability subset against 49 of 162 here is the
point: an existence proof in twenty young volunteers against a rate in 162 older adults,
both carried.

**A T2 arm says the signal is not anatomy, and a second T2 arm says it is not the machine.**
On the same visit and the same 162 people, a T1 gallery against a T2 query recovers the
person at rank 1 in 10 of 162, 0.0617 [0.030, 0.111], against 49 of 162 for T1 to T1, with
median rank 60 and 32 of 162 in the top ten. Standardising the 120 PCA scores per modality,
which removes any global intensity offset, gives 9 of 162, 0.0556 [0.026, 0.103], so the loss
is contrast-specific structure rather than an offset. Readouts are 1-NN 9, nearest centroid
9, logistic 10, MLP 7 and 5-NN 5, and the shuffled-label controls sit at chance throughout:
arm A 0.513 to 0.518, arm B 0.486 to 0.491, deranged 0.484 to 0.503. A T2 gallery against a
T2 query over eight years, 86 people and 85 components, recovers 35 of 86, 0.4070
[0.302, 0.518], against chance 0.0116, median rank 2, 65 of 86 in the top ten, with readouts
1-NN 35, nearest centroid 35, logistic 35, MLP 34 and 5-NN 10, and controls arm A 0.623 to
0.690, arm B 0.479 to 0.499, deranged 0.494 to 0.507. That arm crosses eight years and a
change of scanner, as the T1 arm does.

**0.407 against 0.303 is not a comparison to make**, because those galleries are 86 and 162
people. At matched gallery size, 86 each, T2 across eight years and a change of scanner
equals T1 across four years, 35 of 86 and 0.407, and beats T1 across eight years and a change
of scanner at 29 of 86, 0.337. T2 is not a weaker carrier of identity. The lower T1 headline
is a gallery-size effect, and a reader who takes the two raw rates at face value draws the
opposite conclusion.

**What is left is structure specific to the acquisition.** Within a modality identity survives
eight years and a change of scanner at 0.34 to 0.41 and barely decays; across modalities at
the same visit, the same person in the same scanner, it collapses to 0.06. Anatomy is what
the two contrasts share and contrast is what they do not, so the recoverable signal is
structure that is stable for years and specific to the acquisition, not anatomy that
generalises across acquisitions. That is what this pipeline does, not a claim about brains in
general. Section 4 points the same way: most of the transfer cue is removable by heavy smoothing
while unseen-person performance holds within tolerance. Three limits were declared before the
run: T2 carries weaker grey-white contrast than T1, so this is a T1-versus-T2 test rather than
a clean anatomy-versus-contrast test; the two modalities are aligned to their own templates,
so a residual registration difference sits inside the 0.06; and the T2 arm runs 85 components
against the T1 arm's 120, an asymmetry left uncorrected because correcting it would mean
recomputing the T1 space. The claim this document makes is about identity leakage within a
single-modality benchmark.

**A third site changes the scanner, and the feature space is vendor-locked.** ON-Harmony
(Warrington et al., *Scientific Data* 12:609, 2025, doi:10.1038/s41597-025-04822-2; OpenNeuro
ds004712, CC0) gives 20 participants and 165 T1w volumes across eight scanner instances
at five sites and three vendors, regenerated from the public data through the repository's own
scripts and reproducing the published table to the digit. Cross-scanner 1-NN recovers the
person at 0.5292 against chance 0.05: closed-set rank-1 over the twelve ordered pairs of the
four scanners that scanned all twenty people, each pair a gallery of 20 images and 20 queries,
240 person-queries in all. On the frozen features the same-person cosine is +0.328 [0.250,
0.408] across scanners against -0.232 between people, a contrast of +0.560 [0.495, 0.623] and
AUC 0.925 [0.892, 0.955], with the shuffled control at 0.494. Identity travels; the feature
space is vendor-locked. The degradation has a shape worth more than its size: same-vendor pairs
reach AUC 0.984 at a mean same-person cosine of +0.790, different-vendor pairs 0.896 at +0.097,
so similarity collapses at the vendor change while the rank order survives it. Vendor and
institution are perfectly confounded across the twelve ordered pairs, so the two cannot be
separated here.

Three limits belong with that number rather than beside it. The paired comparison rests on nine
people with genuine repeats, five acquisitions each. Their same-scanner reference is 0.6889 and
their matched cross-scanner rate 0.500, a drop of 0.189 [0.011, 0.352]; that 0.500 exists only
as the cross-scanner side of this pairing and is not a second cross-scanner estimate, since it
averages thirty ordered pairs per person, galleries of 20 images where the scanner is one of
the four shared ones and 10 where it is phase-specific, 270 person-queries at a mean chance of
0.0667. Three of the nine repeat on scanners only ten people visited, so their reference has a
10-image gallery and a chance of 0.10, and two of the five gallery scanners in their cross
condition are also 10-image; the drop is paired per person so this does not bias it, but the
reference is not measured against one gallery size across the nine. The same-scanner advantage
is positive on every measure, and two of the four intervals exclude zero. The rank-1 drop is
0.189 [0.011, 0.352]. The similarity margin, which asks how far the correct reference sits from
the nearest rival rather than only whether it wins, is +12.84 [5.64, 19.81], leave-one-person-out
+11.10 to +15.41 and never crossing zero: the correct reference beats the best rival by 7.05 on
the squared-distance scale of this readout in the same condition, and loses to it by 5.79 across
scanners. The two intervals are not independent evidence and are not offered as two. With one
reference per person a positive margin is exactly a rank-1 hit, so the margin is the same contrast
on a continuous scale rather than a second test; what it buys is resolution the rate cannot have,
because five queries per person move a rank-1 rate in steps of 0.2. The cosine contrast drop 0.219
[-0.023, 0.458] and the AUC drop 0.067 [-0.079, 0.249] still cover zero. A rate is a thresholded reading of the same similarities and nine people is a
thin base for an interval, so the direction holds and the size does not. The loss is concentrated
rather than diffuse, which is what a confusable pair looks like. Six of the nine people have no
same-scanner failure at all. 14229, 14230 and 16974 carry twelve of the fourteen misses, and for
14229 and 16974 every miss is against a single fixed other person. Across scanners the modal rival
accounts for only 0.20 to 0.75 of a person's failures, so the cross condition is diffuse where the
same condition is not. The GE arms sit at n=10
and are where the match nearly fails, AUC 0.556 to 0.844 depending on direction. And the
condition that matters most: the frozen feature step fits PCA on the twenty gallery rows,
nineteen components, and fitting it on all 165 volumes instead takes the cross-scanner contrast
to 0.000 and AUC to 0.505. The person signal in this feature space lives entirely in the
low-rank subspace the gallery defines. That is the recipe OASIS and Dallas used, so the
comparison is like for like, and it is stated here as a condition on the number.

**A second release, and a second provenance trap.** OpenNeuro ds008792 (Warrington et al., CC0)
yields 126 paired participants, of whom 77 are usable: 49 are dropped because their Olomouc
sessions run a different sequence, transverse with a 1.17 s inversion time and 0.9 mm slices
against sagittal at 0.90 s and 1.0 mm, and the sequence of each session is read from the 252
DICOM sidecars rather than inferred from the file names. Within the 77, the same-model
different-unit margin is +0.115 with a 95 per cent interval of +0.040 to +0.187, and rank-1 in
both directions 56.1 per cent on 41 people; Prisma against Cima.X is -0.020 with an interval of
-0.096 to +0.056 on 36, which straddles zero; pooled across the 77 the margin is +0.052. K = 50
is the primary analysis by pre-registration, and 20 and 100 are sensitivity only. The margin here
is a squared distance on this release's own scale and is not comparable with the ON-Harmony
margin above, which is bounded: the two are reported as two measurements, each on its own scale,
and no figure combines them. The Olomouc exclusion is the point of the paragraph. A public
four-scanner test-retest release carries one scanner on a different sequence, so a reader who took
its 126 pairs at face value would be comparing acquisitions that are not the same acquisition.

**The restricted-cohort rerun is done**, on the 22,672-slice quarter sample, and its table is the
version to quote; I do not restate its numbers, since they are not in the delivered exports.

**Accuracy blindness may not generalise.** It is one architecture on one export, and
the official release contradicts it outright. I would not predict it for a pretrained
network, and I have not tested one.

**The CNN's slice-random thresholds are contaminated twice**, by the split and by
fitting the threshold on out-of-fold predictions from the same subjects. The argmax
metrics and the McNemar are unaffected; no sensitivity figure is quoted from that arm.

**The heatmaps carry no attribution claim.** The mask-only control was run on the 258-feature
linear instrument and returned mixed: the scan's own mask beats another person's mask of the same
area in both fills, and neither own-mask effect clears the floor an arbitrary mask of the same
area sets, so the mask carries some information but not more than an arbitrary mask does. Its
first pass resampled slices rather than subjects; that pass is kept only as a superseded record
and its narrower intervals are never quoted. This is a result about a linear model over a coarse
grid and is not evidence about her architecture.

**Two questions are left open, and neither is measured here.** Whether the inflation this audit
measures also appears outside OASIS: the arms that measure inflation are OASIS arms, so nothing in
this document answers it. And whether a change of scanner moves the margin: no cohort we hold pairs
the same people across two scanners, so nothing here measures a scanner change. Both questions are
answerable in principle, by a cohort of people with repeat scans and a diagnosis, and by people
imaged on two machines; neither is answered here, and neither is left out.

**What the audit does not attempt**, said plainly because it is the difference between
an audit and a survey. It is fifteen published results on this benchmark, reconciled one at a time
against their primary sources: seven survive as estimates of subject-level performance, six do
not, and two cannot be audited because their papers do not state the split. It does not estimate how common the
error is across the literature, it does not re-run anyone's training, and its slice-level McNemar is
descriptive only: 249 slices per subject put the design effect near 249, and only the
subject-level test carries the claim.

## 6. Construction record

Every choice a stranger needs to rerun an arm; unrecorded where the original run recorded none.


<!--table:construction-->
| arm | input | split, seed | model, seed | aggregation | level | metric, bootstrap | artefact |
| --- | --- | --- | --- | --- | --- | --- | --- |
| linear 16x16, Kaggle export | slice export, 86,437 rows per partition; sha256 in the provenance record | slice-random and patient-grouped, 5 folds, seed 20261212 | linear 16x16; initialisation and training budget unrecorded | mean slice probability within subject, argmax | slice and subject | accuracy, balanced accuracy, macro F1, AUC; 2,000 subject resamples, seed 20261212 | table1_four_cells.csv in results/ |
| from-scratch CNN, same export | same export | same folds, seed 20261212 | torch seed, widths, epoch count, budget and naive-fold manifest never recorded, nor whether its cells came from the same fits as its McNemar | same | slice and subject | same | grouped cells regenerate; slice-random predictions not retained; the 51-construction sweep ships with the reconstruction package in this repository |
| MLP-3D, official release | 205-subject workbook, 12 release discs by sha256, feature array 95b2ac16 | 5 folds, seed 20261212 | MLP(256), alpha 1e-3, max_iter 800, random_state 1000; PCA 120, random_state 0 | mean acquisition probability within subject, argmax at 0.5 | acquisition and subject | accuracy, balanced accuracy, recall, exact McNemar; 2,000 resamples, seed 20261212 | official_mlp_20261212 archive, out/metrics.json |
| wrong-label transfer, Route A | 162 people, 70 matched pairs, 12-cubed features | pair-level, seeds 0 and 100 to 119 | 1-NN, 5-NN, centroid, logistic, MLP-256; init seeds and budget unrecorded | acquisition to subject | subject | adoption share, movement, control-adjusted movement; bootstrap seed 20261212 | Table 2 re-run, no movement contrast |
| identity, OASIS and Dallas | 20-person reliability subset; ds004856, 162 people | held-out people, 25 seeds; waves 1 to 2 and 1 to 3 | 1-NN, nearest centroid, logistic, MLP | within subject | subject | accuracy on a shuffled binary label with a person-withheld arm and a deranged-label arm for OASIS; rank-1 recovery, median rank and top-ten count for Dallas; chance from gallery size | the identity rerun recorded in the claim table, for OASIS; not in the delivered files for Dallas |
| magnitude test | export 12-cubed features and the RAW rebuild; 162 people | pair-level, seeds 0 and 100 to 119 | least squares on m = a + b s | person-level | person | out-of-sample R squared and MAE; 2,000 resamples, seed 20261212 | routeA-predictive package, out/predictive.json |

The published arm showed a near-zero subject-level accuracy gap (slice-random minus
subject-grouped) alongside a large balanced-accuracy gap; that is the claim section 2 tests. We tested
51 reconstruction configurations because the original training and evaluation settings were
incompletely recorded. All 51 produced positive accuracy gaps (+3.2 to +48.7 points), and grouped
accuracy ranged from 0.432 to 0.723, below the published grouped value. Two configurations reach or exceed the
published balanced-accuracy gap, both at the four-block capacity: mean softmax at +28.6 with accuracy
+45.0, and mean logits at +34.2 with accuracy +48.7, the largest accuracy inflation in the sweep. The
original cancellation remains unverified.

*A note on how this was produced.* The audit, design and write-up were developed with an AI
assistant working from my direction, and every number here is regenerated from saved outputs. That
process produced errors a check caught and reading did not: an early version claimed balanced
accuracy was stable across model class, and four readouts gave a spread that withdrew the claim.
Which cells regenerate is listed per arm in the claim table, one row per number with the run that
carries it and a provenance field saying where each artefact lives. Four of the cases where the tool was wrong,
and the number each one turned on, are set out in `docs/ai-use.md`: a border blackout whose
obvious design read as barely an effect at all, a permutation that was withdrawn, a share of effect that the pooled
arithmetic does not give, and a re-run comparison that was mislabelled.

## 7. Task 2 and task 3: slice position, and the confounds behind it

Task 2 asks for accuracy and attribution as a function of slice index within the volume, and a
statement about which anatomical levels carry the signal. Numbers attributed to the research map
in this section come from generation 32, revision 01M9KPEBCM1GNTYPBK1VCBXJ6B. The delivered export gives
accuracy by slice position, and the linear arm has a reported attribution analysis. The CNN
weights are not held, so this record cannot produce a CNN saliency map. Task 3's shortcut and
confound probes are reported at the end of this section.

The export is 86,437 slices per split in 1,417 series of 61, so every one of the 61 positions
carries 1,417 slices from 347 subjects. No position rests on a handful of subjects, so none of
the numbers below is a small-sample accident.

**Accuracy against position, slice level.** Under the image-level split it runs 0.787 to 0.877,
lowest at the last position and highest at 121. Under grouping it runs 0.714 to 0.774, lowest at
103 and highest at 151. Both fall away at the two ends of the series; the image-level curve peaks
early-middle, the grouped curve late.

**The leak is not localised.** With mean-of-softmax aggregation, the paired subject-level
difference runs from +0.055 at the last position to +0.147 at 120 ({{anchor:position}}), and
all 61 intervals exclude zero. There is no band of the volume where grouping costs nothing, so
this is not a leak carried by one anatomical region that a reader could excise.

**Deciding from a single position.** Taking the subject decision from one position's slices
alone scores 0.775 to 0.882 under the image-level split, best at 121, and 0.709 to 0.770 under
grouping, best at 150. Fourteen of the 61 positions under grouping reach or exceed what the
61-position average achieves, 0.755. Averaging the whole volume buys nothing over the grouped
decision, and the best single position matches the mean of all of them.

Table 3 recomputes the subject decision from eight position bands alone. Both splits keep their
ordering in every band, and the grouped arm stays between 0.718 and 0.767 while the image-level
arm runs 0.821 to 0.873.

| position band | accuracy, image-level | accuracy, grouped | balanced, image-level | balanced, grouped |
| --- | --- | --- | --- | --- |
| 100-107 | 0.821 | 0.718 | 0.518 | 0.297 |
| 108-114 | 0.856 | 0.741 | 0.593 | 0.286 |
| 115-122 | 0.867 | 0.732 | 0.645 | 0.294 |
| 123-129 | 0.873 | 0.749 | 0.655 | 0.324 |
| 130-137 | 0.844 | 0.755 | 0.729 | 0.309 |
| 138-145 | 0.847 | 0.741 | 0.704 | 0.286 |
| 146-152 | 0.850 | 0.767 | 0.694 | 0.327 |
| 153-160 | 0.824 | 0.749 | 0.526 | 0.296 |

**Attribution.** It exists, computed by logit contribution, the contribution of a slice to the
logit of its own predicted class, which is exact for a linear model: attribution mass runs 0.089
to 0.108 across the position deciles with zero empty slices, so it is flat, and the flatness is
the result rather than a failure to measure. The arm's weights are not in this repository, so
this record cannot recompute it. What the delivered probabilities do support is a sensitivity,
the change in the subject-level decision margin when a position's slices are removed from that
subject's average. It never exceeds 0.0015 in absolute value at any position
under the image-level split, 0.0011 under grouping, with a median of 0.0003. That is not a
statement that anatomy is irrelevant. It is a statement that under a mean over 61 positions no
single position is decisive, so this aggregation cannot rank levels for attribution at all. The
separate CNN saliency analysis needs model weights that are not held; it is outside this
linear-arm result.

**What the data supports about levels.** Positions 115 to 152 carry the most signal in both
splits, the first eight positions the least, and the gap between the splits is widest in the
middle of the volume. Mapping a
position to an anatomical level is a separate step that has not been done here: the filenames
give session, series and slice index, which is position within a series and not a verified
anatomical level, and turning one into the other needs registration to a template. The landmark
work behind the repository's anatomical page is the AFIDs protocol (Lau et al., *Human Brain
Mapping* 40(14):4163-4179, 2019, doi:10.1002/hbm.24693) applied to its OASIS annotation release (Lau et al., Zenodo,
doi:10.5281/zenodo.7641090), and the tissue labels that page measures the shell with come from
the lab-processed release named in the references, FSL FAST (Zhang, Brady and Smith, *IEEE Transactions on Medical Imaging* 20(1):45-57, 2001)
with the FSL version unrecorded. The claim
this document can make is about positions in this export, not about ventricles.

The position figure in the repository, `docs/figures/fig_pos_curve.png`, shows the CNN
reconstruction sweep's curve at the 16 sampled positions. Its source is
`experiments/16_cnn_reconstruction_sweep/results/position_curve.csv`. For the linear arm's
curve at all 61 positions and both splits, see `results/slice_position.csv` and
`docs/figures/fig_linear_slice_position.png`. Table 3's source is `results/slice_position_bands.csv`.

**Native-slice interpretation.** Across the 40 panel subjects, median mask bounds were j 43
and j 214. The declared midpoint rule maps export 115 to 152 to median j 111 to j 148,
or 0.41 to 0.63 of the masked extent. This is consistent with the ventricular-level
hypothesis, not a test of it: the mapping centres each export window on its mask midpoint,
and no ventricular segmentation was validated. The bands' nearest edges are eight indices
apart under the mapping. The research map's reported 30 to 35 index spread affects absolute
placement, not that fixed gap. We do not distinguish the bands anatomically or report
Talairach coordinates.

### Task 3, item by item

Her four items in her order, with the numbers the research map holds and the ones this record
holds, kept apart where they are different experiments.

- **Head position.** Tested, and it carries a class signal with no leakage: head position, head
  extent and the empty fraction of the frame predict class at 0.35 to 0.42 balanced accuracy
  against 0.25 chance, and the two splits differ by 0.004, so the signal is a property of the
  images rather than of the split. Background fraction rises with severity, 0.594, 0.633, 0.645
  and 0.667 across the four classes; brain-mask area falls, 0.382, 0.329, 0.336 and 0.274; head
  height holds at 0.957 to 0.982 while the mask shrinks. That is disease-related, because
  background fraction is a proxy for brain volume, but it is geometry rather than the tissue
  texture the task implies, which is the distinction she invited.
- **Borders.** Probed, and it is not a class shortcut. On a clean split the border probe sits
  near chance, balanced accuracy 0.30 to 0.32 with intervals touching the null and plain
  accuracy 0.46 to 0.53, below the 0.767 prior. Its leaky-split gain is the largest of any small
  probe, 0.315 to 0.625, and it grows with frame width: the border carries identity, not
  diagnosis.
- **Mean intensity.** Measured in two places. The map has background fraction, mask area and
  head height above; this record has per-slice maxima 221 to 255 with 11 to 13 of the 61 slices
  pinned at 255, which rules out both a global map and a per-slice max-to-255 rule, and an
  acquisition-level brightness and contrast factor in the full-frame representation that
  per-feature standardisation does not cancel, with its size unmeasured.
- **Brain masking.** Two experiments, both negative for the objection that this is a framing
  artefact. On the image probe, masking does not remove the inflation: 0.138 unmasked against
  0.133 masked, with grouped 0.582 plain and 0.370 balanced unmasked against 0.597 and 0.364
  masked, and slice-random 0.720 and 0.830 against 0.729 and 0.709. On the official-release
  features, section 4's brain-interior arm is the primary reading throughout, the transfer fall
  clears its bar on both representations and the AUROC tolerance is certified on neither. Cropping does not fix the leak;
  only the grouped split does.
- **Clean negatives.** Two of her hints come back empty, which is a result. JPEG file size sits
  at its null, p 0.49 and 0.60, and slice index, acquisition index and session together sit at
  0.222 with p 0.65, so the filenames carry no class shortcut.

## 8. Submission notes

Two requirements sit outside the work itself, in her words.

| requirement | her wording | status |
| --- | --- | --- |
| student id or institutional email | "You can also include your student id number or institutional email id during submission." | optional, at my discretion, with the submission |
| proof of enrolment | "You will need to submit proof of student enrollment once you are selected for the internship." | after selection, not part of the 20 December submission |

One gap named rather than filled: neither message says where the submission goes. No address, form
or drive link appears in either of them, and the only address they carry is her own, in the
signature. The deadline is 20 December, with no time of day and no timezone.

## 9. The check this audit recommends

The audit describes a fault and prices it. The remedy is a check anyone can run on their own
data before training anything: scripts/check_split.py, documented at docs/check-split.md.
It needs no labels and no model. It reports three numbers, the same-subject nearest-neighbour
rate against the chance rate for that gallery, the number of subjects present on both sides, and
the near-duplicate rate in training at a stated correlation, then prints a verdict with the
thresholds it used and exits 0 for clean, 1 for leaking and 2 for unusable inputs. On this
export the quantity it measures is the one the audit found: the nearest neighbour of a slice is
another slice of the same person 95.65 per cent of the time in the historical dump; that figure is not independently verified here. The page's worked example is
synthetic and says so; it shows the shape of the report, not a result.

## 10. Provenance and reproducibility

Every number in this document resolves to a row of `claims/claim_table.csv`, and every row carries a
provenance field naming where its artefact lives. This section says what that field holds, and then
what happened when the rows with nothing behind them were rerun.

The table's own census row puts the split as
178 path, 72 archive, 5 quoted, 35 no artefact in repo, 1 unsupported ({{anchor:census}}): the path rows name a file in the repository, 72 a
run package that ships with it, 5 a published source with the citation and the locator it is
quoted from, 35 a number that exists and was run where this repository does not hold what a
reviewer would need to regenerate it, the script with the exact settings or the input it was
computed from, and one, N24, names nothing at all. The field is machine-checked, and so is that sentence, so a row that points nowhere, or a
document that states an older census, stops the build. 

Two lists of rows follow, and neither is a census of the table. The first two partition the
twenty-four rows the rerun campaign touched: fourteen came back at the value the row states, and ten
did not, each naming the run that contradicted it. The third list is the thirty-six rows that name nothing a reviewer can open, which is the other side of the census above. Twenty-four
plus thirty-six is sixty, and every row not named in those two lists is one the campaign did not touch,
because it already named a file, a shipped run package or a published source before it began.

**Came back and reproduced, 14 rows.** The donor arm, N26, N37, N38 and N39; the smoothing arms,
V01, V02, V03, V04, N25 and N41; the per-slice maxima, D22; and the identity readouts, I01, I02 and
I05. Each of those rows now points at the probe that reproduced it.

**Came back different, 10 rows.** The identity rows I03, I04, N35 and N36, where the published
nearest-centroid and logistic values sit below what a fit on the twenty test-retest people produces,
and the CNN rows C01, C02, C05, C06, C07 and N10, none of which reproduce on a box measured
deterministic before the numbers were read. Ten is every row the campaign reran whose artefact
disagrees with the row.

**Not settled, thirty-six rows.** The thirty-five rows marked `no artefact in repo` and the one unsupported
row, N24. Of the thirty-six, eleven come from the working research map, which is in the repository
at research/research-map-20261213.pdf and is superseded by this document wherever the two disagree,
and which is not counted as an artefact because it is the document the claims were drafted in; six
need the gated native OASIS-1 volumes; three need the feature dump the gallery and identity
reconstructions read, which is not shipped; six are records with nothing to recompute from; three
are the ds008792 paired-participant rows, whose run's outputs were not delivered; two, P22 and P24,
had a rerun attempted that did not reproduce, and they are counted here and not in the ten above
because the artefact their attempt produced does not carry the row's number, which is the test this
column applies; one, P32, is partly reproduced; one, N76, names a per-query table another agent
holds outside this repository; and two, N91 and N92, were produced by no run in this repository at all, N91 a set of attribution
readouts reported during the project and N92 the invented probabilities of a worked example. Eleven
plus six plus three plus six plus three plus two plus one plus one
plus two is thirty-five, and N24 is the thirty-sixth.

Seven more rows name a file that does not carry the number they assert: N07 and N09, whose per-class
recalls came from the delivered predictions; P02, P03, P06 and P07, whose slice-position extremes
came from the per-slice predictions; and N23, whose rule statistics came from the magnitude run.
None of those three artefacts was retained. They are not repointed at the command records they
currently name, because a record of a command is not an artefact that holds a result; each carries
its reason in `claims/declared_limits.csv` instead, and `scripts/check_provenance_values.py` fails
the build on any path row whose named file does not carry the row's headline number unless the row
is on that list. So not settled is forty-three rows: thirty-five with no artefact, one unsupported,
and these seven. Fourteen plus ten plus forty-three is sixty-seven.

## References

Cited in the text above and in the repository's pages, with the identifier a reader needs.
`CREDITS.md` at the repository root adds the access route and the terms for each.

- Marcus DS, Wang TH, Parker J, Csernansky JG, Morris JC, Buckner RL. Open Access Series of
  Imaging Studies (OASIS): cross-sectional MRI data in young, middle aged, nondemented, and
  demented older adults. *Journal of Cognitive Neuroscience* 2007;19(9):1498-1507.
  doi:10.1162/jocn.2007.19.9.1498
- Aithal N. OASIS Alzheimer's Detection [dataset]. Kaggle; page read 13 December 2026.
  https://www.kaggle.com/datasets/ninadaithal/imagesoasis. A 2D JPEG derivative of the release
  above; the images remain OASIS-1 data under the OASIS-1 agreement.
- Yagis E, Atnafu SW, Garcia Seco de Herrera A, Marzi C, Scheda R, Giannelli M, Tessa C, Citi L,
  Diciotti S. Effect of data leakage in brain MRI classification using 2D convolutional neural
  networks. *Scientific Reports* 2021;11:22544. doi:10.1038/s41598-021-01681-w
- Santhoshkumar, Lanitha. Patient-level and duplicate-image data leakage inflate reported
  accuracy in OASIS and KAAD MRI benchmarks. *Scientific Reports* 2026.
  doi:10.1038/s41598-026-77108-1
- Young VM, Gates S, Garcia LY, Salardini A. Data leakage in deep learning for Alzheimer's
  disease diagnosis: a scoping review of methodological rigor and performance inflation.
  *Diagnostics* 2025;15(18):2348. doi:10.3390/diagnostics15182348
- Knolle MA, Menten MJ, Lux L, Roschewitz M, Stanley EAM, Kaissis G, Rueckert D, Glocker B.
  Memorisation bias in medical AI. arXiv:2609.17223, 2026.
- Matos J, et al. Collapsibility of performance metrics in clinical predictive AI.
  arXiv:2608.30568, 2026.
- Park DC, Hennessee JP, Smith ET, Chan MY, Chen X, Dakanali M, Farrell ME, Liu P, Lu H,
  Rofsky N, Sun X, Tamminga C, Moore W, Kennedy KM, Rodrigue K, Wig GS. The Dallas Lifespan
  Brain Study: a comprehensive adult lifespan data set of brain and cognitive aging.
  *Scientific Data* 2025;12:846. doi:10.1038/s41597-025-04847-7. Data: OpenNeuro ds004856,
  doi:10.18112/openneuro.ds004856.v1.3.0, CC0.
- Warrington S, Torchi A, Mougin O, Campbell J, Ntata A, Craig M, Assimopoulos S,
  Alfaro-Almagro F, Miller KL, Jenkinson M, Morgan PS, Sotiropoulos SN. A multi-site, multi-modal
  travelling-heads resource for brain MRI harmonisation. *Scientific Data* 2025;12:609.
  doi:10.1038/s41597-025-04822-2. Data: OpenNeuro ds004712,
  doi:10.18112/openneuro.ds004712.v2.0.1, CC0.
- Lau JC, Parrent AG, Demarco J, Gupta G, Kai J, Stanley OW, Kuehn T, Park PJ, Ferko K, Khan AR,
  Peters TM. A framework for evaluating correspondence between brain images using anatomical
  fiducials. *Human Brain Mapping* 2019;40(14):4163-4179. doi:10.1002/hbm.24693
- Lau JC, Parrent AG, Demarco J, Gupta G, Kai J, Stanley OW, Kuehn T, Park PJ, Ferko K, Khan AR.
  Open Access Series of Imaging Studies (AFIDs-OASIS), version 1.0.1 [computer software].
  Zenodo; 14 February 2023. doi:10.5281/zenodo.7641090
- Taha A, et al. Magnetic resonance imaging datasets with anatomical fiducials for quality
  control and registration. *bioRxiv* 2022.11.21.516173. doi:10.1101/2022.11.21.516173
- Jenkinson M, Beckmann CF, Behrens TEJ, Woolrich MW, Smith SM. FSL. *NeuroImage*
  2012;62(2):782-790. doi:10.1016/j.neuroimage.2011.09.015
- Zhang Y, Brady M, Smith S. Segmentation of brain MR images through a hidden Markov random field
  model and the expectation-maximization algorithm. *IEEE Transactions on Medical Imaging*
  2001;20(1):45-57. doi:10.1109/42.906424
- The lab-processed volumes and the FSL FAST segmentations: `ProbioticFarmer/oasis-1-lab-processed`
  on Hugging Face, commit `9cffa667`, read 13 December 2026. No publication exists behind this
  mirror; its licence field names the OASIS data use agreement, and the data are OASIS-1.

One provenance note on the prior-art audit. Claim row N29 counts fifteen published results on
this benchmark, reconciled one at a time against their primary sources: seven survive as
estimates of subject-level performance, six do not, and two cannot be audited because their
papers do not state the split. Five of the papers the audit covers are quoted in the claim table
as X04 to X08 and are cited above; the audit's own table was not delivered into this repository
and no script was written for it, so the count summarises a record that is not here.

## Acknowledgements

"Data were provided [in part] by OASIS. Principal Investigators: D. Marcus, R. Buckner,
J. Csernansky, J. Morris. Grant numbers: P50 AG05681, P01 AG03991, P01 AG026276,
R01 AG021910, P20 MH071616, U24 RR021382."

The anatomical landmarks are from the AFIDs-OASIS release (Lau et al.), and the two public
cohorts are OpenNeuro ds004856 (Park et al.) and ds004712 (Warrington et al.), both CC0.

## 9. Appendix: the two CNN protocols

The report quotes one CNN, `research/cnn_fresh_20261215`. A second run of the same recipe exists in the
tree and is reported here rather than beside it, because the two differ in protocol and the difference
changes the grouped cell.

| | `research/cnn_fresh_20261215` (the report's CNN) | `research/pooled_oof_20261213` (sensitivity) |
| --- | --- | --- |
| cohort and sample | 347 subjects, 22,672 slices, every fourth slice of 1,417 series | 347 subjects, 22,672 slices, every fourth slice |
| folds | five, seed 20261212, drawn once on the full 86,437-row manifest | five, the probe's own seed and construction |
| fitting | all four non-test folds per outer fold | the next fold is carved from the training portion and withheld from fitting |
| class placement | whatever the shared split assigns | the two moderate subjects placed in outer folds 0 and 2, so every class's recall is computable |
| recipe | Conv(1-16)+BN+ReLU+MaxPool, Conv(16-32), Conv(32-64), global average pool, Linear(64-4); Adam 1e-3, batch 64, unweighted cross-entropy, 3 epochs, no pretraining, no tuning | the documented CNN arm of the reconstruction sweep, same optimiser, learning rate, batch and epochs |
| aggregation | mean softmax within patient, then argmax | mean softmax within patient, then argmax |
| patient-grouped accuracy and balanced accuracy (this box, CPU) | 0.6311 (0.5793 to 0.6830) and 0.3272 (0.2944 to 0.4584) | 0.7723 and 0.2957 |
| grouped recalls | near complete on non-demented, low on very mild, zero on mild and on both moderate | near complete on non-demented, 0.1905 on mild, zero on very mild and on both moderate |
| slice-random accuracy and balanced accuracy (this box, CPU) | 0.8588 (0.8242 to 0.8963) and 0.4892 (0.4324 to 0.6942) | reported with its own folds in its own output |
| purpose | the report's CNN, and the one whose ten probability arrays a second clean fit reproduced on this box | a sensitivity result: same recipe, different protocol |

Two consequences, and they are the point of the table. The grouped cell is not stable across the two:
0.6311 against 0.7723. And the difference cannot be attributed to the fold seed alone, because three
things change at once, the fold construction, the validation fold withheld from fitting, and the class
placement that the pooled run controls deliberately.

The earlier near-zero cancellation reported during the project is an unreconstructed historical result:
it is kept in the research archive with its own scope and is not quoted as a measurement in this
document.
