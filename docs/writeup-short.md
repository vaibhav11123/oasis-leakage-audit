# Leakage in the OASIS-1 slice benchmark: what a random-image split hides and what a subject-level split holds

## What this document answers, in her numbering

| her item | where it is answered | note |
| --- | --- | --- |
| task 1, leakage and evaluation audit | sections 1 and 2 | the count that needs no model, Table 1, the cancellation, the sweep |
| task 2, slice position | the longer record, section 7 | accuracy and linear attribution reported there; no CNN saliency map because weights are not held |
| task 3, shortcut and confound probing | the record, section 7, and section 4 here | masking and mean intensity here; head position and extent tested in the record |
| the write-up | this document | |
| the repository, with reproduction instructions | the record, section 6, and the repository README | what ships, what does not, how to rebuild each table |
| the AI-use note | `docs/ai-use.md`, and the note on how this was produced in the record | six cases where the tool was wrong, each with the claim row behind its numbers, including a retained arm total read as the wrong arm |

## 1. The assigned audit

The data are OASIS-1, the cross-sectional MRI release (Marcus et al., *Journal of Cognitive
Neuroscience* 19(9):1498-1507, 2007, doi:10.1162/jocn.2007.19.9.1498), read through the 2D JPEG export uploaded to Kaggle as
OASIS Alzheimer's Detection (Aithal, kaggle.com/datasets/ninadaithal/imagesoasis). Every
OASIS number below is computed on that export.

The starter notebook ships the fault. Its split is a plain train_test_split over images at
70/15/15, stratified on class, seed 0, and she has labelled that cell herself: "NAIVE DEFAULT:
random split over images. Is this ok? (TODO)". Directly beneath it is a TODO to count the
subjects that appear in more than one split. So task 1 is the answer to a question she wrote
into the code: no, it is not ok, and here is what it costs.

The number that decides everything needs no model, no training and no split. Computed over the
embedding dump, which pins one series per subject: 347 subjects times 61 slices gives 21,167
slices, and 95.65 percent of them have another slice of the same person as their nearest
neighbour in that gallery. At five neighbours the rate is 0.9918. A gallery grouped by patient
returns 0.0 at every k by construction, and the split ships as a file whose realised subject overlap
the script computes and prints for both arms rather than asserting it for the grouped one. A slice-level
split is therefore barely a split at all.

Table 1 is four cells, two models, one seed set, only the split changing. Subject level, 347
subjects, four CDR classes:

| | Accuracy | Balanced accuracy | McNemar, subject level |
| --- | --- | --- | --- |
| Linear, slice-random | 0.830 [0.804, 0.856] | 0.528 [0.365, 0.693] | 22 vs 0 |
| Linear, patient-grouped | 0.767 [0.746, 0.787] | 0.274 [0.254, 0.297] | p = 4.8e-07 |
| CNN, slice-random (this box, CPU) | 0.8588 [0.8242, 0.8963] | 0.4892 [0.4324, 0.6942] | 105 vs 26 |
| CNN, patient-grouped (this box, CPU) | 0.6311 [0.5793, 0.6830] | 0.3272 [0.2944, 0.4584] | p = 1.9e-12 |

The two CNN rows print four decimals where the rest print three: the run behind them reports to
four, and rounding it to fit the column would change the number the claim table carries. Intervals
resample subjects, not slices. Two things there are worth more than the point
estimates. The McNemar is 22 against zero: every patient the grouped split gets right the leaky
split also gets right, and the leak adds twenty-two patients while losing none. And under
grouping neither model gets a mild subject right, and neither predicts moderate at all, on a
support of 2. Two of four classes are effectively unreachable once the person is held out.

## 2. The accuracy cancellation

I expected accuracy to hide a leak and balanced accuracy to show it. The false half of that is
the interesting result.

I ran a from-scratch CNN on the same export, the same folds, the same aggregation and the same
bootstrap, four times on four hosts and two devices. Every run leaks and no two agree on the digits:
accuracy inflation runs from 19.59 to 22.77 points and balanced-accuracy inflation from 16.20 to 26.61,
slice-random accuracy sits between 0.8588 and 0.8876 against grouped accuracy between 0.6311 and 0.6744,
and McNemar between 89 against 14 and 105 against 26. The four runs, with host, device and array hash,
are `research/cnn_refit_20261215/run_table.json`, and this document quotes that table rather than one
host's point estimate. The leak shows in accuracy as well as balanced accuracy on every machine tried,
and the two models agree in direction on the same contamination. A leakage audit reporting three
decimals without saying which machine produced them is not reproducible in the way it appears to be. The claim this section tests is the
published arm's, whose accuracy gap was near zero and whose McNemar had no direction; that arm's
outputs were never retained, so it is named here and not tabulated. The 51-construction sweep below
agrees with the re-run, and what stands from the published arm is the sensitivity of the measured
inflation to the settings it never recorded.

The sweep. All 51 configurations produced positive accuracy gaps, from +3.2 to +48.7 points, and
grouped accuracy ranged from 0.432 to 0.723, below the published grouped value. Two configurations reach
or exceed the published balanced-accuracy gap, both at the four-block capacity: mean softmax at
+28.6 with accuracy +45.0, and mean logits at +34.2 with accuracy +48.7. The original
cancellation remains unverified, and the contribution is the measured sensitivity of the
inflation to choices the original run never recorded, not the cancellation itself.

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

On her notebook's own configuration, unmodified. Run as it ships, with only the dataset path
corrected, it gives an accuracy inflation of between 13.21 and 16.98 points across three readings,
and which one holds is settled as neither: two committed runs of the same kernel, with the same
code, settings, inputs and accelerator, print 0.8679 with 13.21 points and 0.8491 with 15.09
points, and the console reconstruction prints 0.8302 with 16.98. All three agree on the image-level
arm, 1.000 with recall 1.0 on all four classes, and on every split size, and part only in the
grouped arm, so that arm is not reproducible run to run at about four points. The published minus
0.3 does not reproduce on her own configuration either, and the gap is of the same kind and order as
our rebuild of the documented recipe at plus 22.8. The balanced-accuracy half cannot be tested on this
split at all: the grouped test set holds 53 subjects and no subject of one of the four classes, so
that class's recall is undefined and balanced accuracy with it, the raw recalls being 0.0,
undefined, 0.9512 and 0.5556. The nan is structural: a class's grouped recall is the mean over the
test subjects carrying it, so with none it is the mean of an empty series, and balanced accuracy is
the mean over four recalls, so one absent class makes it nan by construction. A 53-subject test
split without a whole class is a split artefact,
and a model that scores 0.830 while never getting one class right is not 83 per cent of anything
clinically meaningful.

The composition makes that structural: 266 non-demented subjects, 58 very mild, 21 mild and 2
moderate, so at most two of five disjoint folds can carry a moderate subject. The gap decomposes by
class on supports reproduced from the recorded split parameters, since the artefact carries no
supports: 21 mild against 3, 2 moderate against none, 266 non-demented against 41, 58 very mild
against 9, with recalls 1.000 against 0.000, 1.000 against absent, 1.000 against 0.9512 and 1.000
against 0.5556. Weighted by each arm's own prevalence the contributions are 6.05, 0.58, 3.07 and
7.28 points, summing to the artefact's 16.98; holding the image arm's prevalence fixed gives 17.80,
and the difference is the prevalence term, the two arms scoring 347 subjects against 53. The replay
reproduces the run's counts exactly and is insensitive to file ordering, so the input-ordering
question is closed, while exact fold membership remains unverifiable from the artefact.

Because a grouped fold without a moderate subject cannot form a balanced accuracy at all, the
documented recipe was also run on five outer folds with the two moderate subjects in different test
folds: pooled out-of-fold patient balanced accuracy 0.2957, pooled accuracy 0.7723 over 347
patients, pooled recalls 0.9925, 0.0000, 0.1905 and 0.0000 on supports 266, 58, 21 and 2, moderate
recall 0 over 2. Against the delivered export's single fold that is a move of about a point, with the class that
fold had to leave out now countable.

## 3. A deliberately wrong label, on a scan the model never saw

If the model memorises people, a wrong label attached to a person should follow them to an
acquisition it never saw. The design holds that to a number: 70 disjoint same-sex nearest-age
pairs from the 70 CDR 0.5 subjects, 65 targeted by seed, 65 unpaired controls as the donor and
swap pool, training on mpr-1 and mpr-2, evaluation on the last raw repeat, five readouts, a
2,000-draw subject bootstrap.

Wrong-label adoption on the 65 targeted subjects is 1.000 for 1-NN ({{anchor:adoption}}) against 0.000 on the 75
untouched subjects, and 0.738 to 0.985 against 0.040 to 0.227 across the learned readouts. On
the targeted subjects the MLP's control-adjusted movement toward the wrong label is +0.935
[+0.901, +0.963], against a ten-point threshold specified before the run. The untouched group's
movement is not zero either, so the difference in differences is smaller, 1.000, 0.926, 0.483,
0.491 and 0.364 across the five readouts. Person-specific movement, which needs no control, is
1.000 and 1.000 for 1-NN, 0.375 and 0.388 for 5-NN, 0.441 and 0.455 for nearest centroid, 0.448
and 0.397 for logistic and 0.956 and 0.952 for the MLP under a 65-label and a 140-label swap;
logistic is the exception and falls on both readings. The 140-swap arm carries no
magnitude-matched control of its own, so the adjusted 140 figures are computed against a control
of half the size and are indicative rather than like-for-like; the person-specific quantity needs
no control and is the primary statement.

Table 2 gives the per-readout detail behind those sentences. Adoption is the share of the 65
targeted subjects whose prediction moves to the wrong label; movement is the control-adjusted
contrast on those subjects; the fourth column is the untouched group's adjusted movement, which
is the same quantity on the 75 subjects whose labels never changed.

| Readout | Adoption, targeted | Adoption, untouched | Movement [+interval] | Untouched |
| --- | --- | --- | --- | --- |
| MLP | 0.985 | 0.040 | +0.935 [+0.901, +0.963] | +0.009 |
| Nearest centroid | 0.738 | 0.200 | +0.417 [+0.303, +0.523] | -0.066 |
| Logistic | 0.800 | 0.213 | +0.406 [+0.324, +0.486] | -0.085 |
| 5-NN | 0.754 | 0.227 | +0.391 [+0.323, +0.464] | +0.027 |
| 1-NN | 1.000 | 0.000 | +1.000 [+1.000, +1.000] | 0.000 |

The fourth column is not the difference between the two adoption columns, which is why the MLP
row reads 0.935 where those two columns differ by 0.945: movement is measured against the
equal-count unrelated swap on the targeted set, not against the whole resampled set.

A rerun of the same protocol against the mirror's own volumes
(`ProbioticFarmer/oasis-1-lab-processed` on Hugging Face, an unaffiliated upload of the
lab-processed OASIS-1 release whose licence field names the OASIS agreement) reproduces the
adoption cells to
three decimals on all four learned readouts, 0.9846, 0.7385, 0.8000 and 0.7538, with their
untouched cells matching too. It reports one movement row, the MLP's, at +0.954 against the
+0.935 here, 0.019 higher with intervals that overlap. The other three movements have no
counterpart there, so they stand on the earlier run alone.

Where that movement comes from. For 5-NN it decomposes exactly into votes, a subject's movement
being the net change in flipped-class votes among its five nearest training rows divided by five.
Recomputed with the tree's own code, because the retained artefacts carry no neighbour identities,
one held neighbour list reproduces every retained total: 102 changed-class votes over the 325
slots under recorded labels, 97 with 65 unrelated controls flipped, 224 with the 65 targets
flipped, of which 130 are the person's own rows and 94 the gallery, and 228 with all 140
evaluation subjects flipped, 130 own and 98 gallery. The retained 224 is the 65-target swap, and
read as that arm both contrasts reproduce exactly: own minus recorded 0.37538 on the 65 swap and
0.38769 on the 140 swap, own minus unrelated 0.39077 and 0.40308. The own rows add 0.400 to the
movement in both swaps; the gallery supplies the rest. Across all 140 evaluation subjects the own
share is 91.4 per cent, and every subject holds at least one own row among its five, so the
movement is the person's own acquisitions coming back rather than a diffusion through the gallery.

Prior art. The audit reconciles fifteen published results against their primary sources: seven
survive as estimates of subject-level performance, six do not, and two cannot be audited because
their papers do not state the split. The papers this document quotes are listed under Sources;
the audit's own table is not in the repository. Nothing here re-runs anyone's
training, and the slice-level McNemar is descriptive only.

## 4. The explanation that failed

The obvious explanation is that the movement is just magnitude: labels sit at different
distances, so a wrong label pulls harder. It fails on every representation that can be tested.
Held-out R squared runs from minus 41 to minus 240,000 across the six brain-interior cells,
because at 80 training people the logistic saturates and the slope explodes. The movement is
a property of the person, and it is only visible where the person was in the fit: on the
full-frame arms the mean movement among the people a model was fitted on is 0.40 to 0.45, and
among people that same model never saw it is 0.05 to 0.25. The person-level half is a
pre-specified test, and it fails the fit-level reading it was written against: refitting on two
disjoint training halves of the same people and scoring the same held-out volume under both, a
person's movement under one fit correlates with their movement under the other at 0.749
[0.658, 0.823] for 5-NN, 0.834 [0.745, 0.899] for nearest centroid, 0.834 [0.762, 0.887] for
logistic and 0.773 [0.576, 0.876] for the MLP, over 140 people and 70 pairs.

What survives is narrower and more useful. Heavy smoothing removes most of the cue: on the
full-frame representation the logistic readout starts at 0.946 control-subtracted transfer and at
sigma 8 it falls to 0.411, while unseen-person AUC moves from 0.834 to 0.830. A pre-registered
test on 60 people held out of the fit finds the readout survives up to 4 mm of smoothing, so it
is carried by coarse structure; it is pre-registered rather than one of the two post-hoc rules that
had already failed out of sample. Sigma is one stated parameter on a fixed grid in physical units
rather than a value fitted per arm, the choice that stops the smoothing from choosing itself, and it
is not identified because the fit lands on the grid edge. With the tolerance fixed at 0.045 before it ran, on 81 pairs and 162 evaluation
subjects, brain-interior transfer falls from 0.950 to 0.495 and full frame from 0.957 to 0.423,
and both transfer intervals clear zero: the transfer bar is met. The AUROC tolerance is not. The
AUROC change is minus 0.0111 on the interior with an interval of minus 0.0550 to plus 0.0315 and
minus 0.0095 on the full frame with minus 0.0636 to plus 0.0420, so the data are compatible with a
loss of 0.055 and 0.064 against a 0.045 tolerance. A preservation claim needs the lower bound to
exclude a loss larger than the tolerance, and here the lower bound is the wrong side of it.

The blur grid says the same thing from the other side: at sigma 4 the AUROC cost on this panel is
a real loss on both representations, both paired intervals excluding zero and both larger than at
sigma 6. What holds across the grid is the transfer fall, not the AUROC cost; the reading that the
cost is almost nothing is specific to the mildest point on it and does not survive one step down.

## 5. What I am unsure about

**The claim most likely to fall is section 2's, and one run would settle it.** The original CNN
arm's configuration is unsourced rather than merely unrecorded: no code, run record or log stands
behind any field of it, and the description that circulated traces back to the claim table's own
note, which cited nothing. So its cancellation is unverified rather than refuted, and no analysis of
the delivered files can move it. The only run that can be made honestly from here is the starter
notebook's own configuration, as a comparability arm and never as the original, because it is not the
run that produced the cancellation; if that configuration cancels, the central negative result falls.
It is the only unknown in this section that can invert a result rather than bound one. The linear arm has the same gap in a milder form: its export records predictions rather than how
they were made, and its regularisation, solver and iteration budget are unrecorded, which is why
section 2 reports a sweep of those three rather than a reproduction.

The identity result is an existence proof, not a population estimate ({{anchor:identity}}): on the 20 reliability
people, who are young and non-demented because that is what the release provides, 1-NN recovers
the person at 1.000 against chance 0.500, and every readout falls to chance when those people are
withheld from training, 0.460 to 0.482, or carry another person's label, 0.494 to 0.512. Two further cohorts put rates on it. The Dallas
Lifespan Brain Study (Park et al., *Scientific Data* 12:846, 2025, doi:10.1038/s41597-025-04847-7; OpenNeuro
ds004856, CC0)
gives 162 cognitively normal people aged 60 to 89 on a different scanner and
institution, rank-1 recovery 49 of 162, 0.3025 [0.2329, 0.3795] against chance 0.0062, and 35 of 86,
0.407 [0.302, 0.518], after eight years and a change of scanner. ON-Harmony (Warrington et al., *Scientific Data* 12:609, 2025, doi:10.1038/s41597-025-04822-2;
OpenNeuro ds004712, CC0)
gives 20 participants across eight scanner instances
at five sites and three vendors, cross-scanner 1-NN 0.5292 against chance 0.05, with the
frozen-feature cosine contrast at +0.560 [0.495, 0.623] and AUC 0.925 [0.892, 0.955]; identity
travels, but the feature space is vendor-locked, similarity collapsing at the vendor change while
rank order survives. Three limits belong with that number. The same-scanner advantage is measured
on nine people with genuine repeats, and two of the four intervals exclude zero, so direction is
established and size is not: the rank-1 drop is 0.189 [0.011, 0.352] and the similarity margin
+12.84 [5.64, 19.81], leave-one-person-out +11.10 to +15.41 and never crossing zero. The two are
the same contrast on two scales rather than two tests, since with one reference per person a
positive margin is exactly a rank-1 hit; what the margin buys is resolution the rate cannot have,
because five queries per person move a rate in steps of 0.2.

A second release adds a second provenance trap. OpenNeuro ds008792 (Warrington et al., CC0) gives
126 paired participants, 77 usable after 49 are dropped because their Olomouc sessions run a
different sequence, transverse at a 1.17 s inversion time and 0.9 mm slices against sagittal at
0.90 s and 1.0 mm, read from the 252 DICOM sidecars rather than inferred. Within the 77 the
same-model different-unit margin is +0.115 [+0.040, +0.187], rank-1 in both directions 56.1 per
cent on 41 people; Prisma against Cima.X is -0.020 [-0.096, +0.056] on 36, which straddles zero;
pooled +0.052 on 77; K = 50 primary by pre-registration, 20 and 100 sensitivity only. That margin
is a squared distance on its own scale and is not comparable with the ON-Harmony margin, which is
bounded; each is quoted on its own scale and no figure combines them. The loss is concentrated rather than
diffuse: six of the nine people have no same-scanner failure at all, and three of them carry
twelve of the fourteen misses. The GE arms sit at n=10 and are where the match nearly
fails, AUC 0.556 to 0.844. And the cross-scanner figure is conditional on a PCA fitted on the
twenty gallery rows, since fitting it on all 165 volumes takes the contrast to 0.000 and AUC to
0.505.

Accuracy blindness may not generalise: it is one architecture on one export, and the official
release contradicts it outright. The CNN's slice-random thresholds are contaminated twice, by
the split and by fitting the threshold on out-of-fold predictions from the same subjects.

**The heatmaps carry no attribution claim.** The mask-only control was run on the 258-feature
linear instrument and returned mixed: the own mask beats another person's mask of the same area
in both fills, and neither own-mask effect clears the floor an arbitrary mask sets. Its first
pass resampled slices rather than subjects and is kept only as a superseded record, whose
narrower intervals are never quoted.

**Two questions are left open, and neither is measured here.** Whether the inflation this audit
measures also appears outside OASIS: the arms that measure inflation are OASIS arms, so nothing in
this document answers it. And whether a change of scanner moves the margin: no cohort we hold pairs
the same people across two scanners, so nothing here measures a scanner change. Both questions are
answerable in principle, by a cohort of people with repeat scans and a diagnosis, and by people
imaged on two machines; neither is answered here, and neither is left out.

## 6. What ships with this

The repository holds the longer version of this document, the full construction record for
every arm, and a claim table with one row per number, each row naming the script, run package or
path its value was read from and whether that artefact is in the tree. Where this paper is
shorter than the record, the record is where the detail lives: the donor arm, the restricted
cohort, the intensity signature, the sigma fit, the threshold contamination and the per-arm
construction record are all there, each with its row.

Every number in this paper resolves to a row in that table, and every row carries where its
value came from. Two scripts guard the gap
between text and table: one re-extracts the numeric tokens from the paper and fails if any has no
row, the other fails if either document stops quoting that census row, so a stale census cannot
pass a green build.

## 7. Submission notes

Two requirements sit outside the work itself, in her words.

| requirement | her wording | status |
| --- | --- | --- |
| student id or institutional email | "You can also include your student id number or institutional email id during submission." | optional, at my discretion, with the submission |
| proof of enrolment | "You will need to submit proof of student enrollment once you are selected for the internship." | after selection, not part of the 20 December submission |

One gap named rather than filled: neither message says where the submission goes. No address, form
or drive link appears in either of them, and the only address they carry is her own, in the
signature. The deadline is 20 December, with no time of day and no timezone.

## 8. Provenance and reproducibility

Every number in this paper resolves to a row of `claims/claim_table.csv`, and every row carries a
provenance field naming where its artefact lives.

The table's own census row puts the split as 172 path, 72 archive, 5 quoted, 35 no artefact in repo, 1 unsupported: the path rows
name a file in the repository, 72 a run package that ships with the record, 5 a published source
with its citation and locator, 35 a number that exists and was run where this repository does not
hold what a reviewer would need to regenerate it, the script with the exact settings or the input
it was computed from, and one, N24, names nothing at all. 

Two lists follow, and neither is a census of the table. The first two partition the twenty-four
rows the rerun campaign touched: fourteen came back
at the value the row states (the donor arm N26, N37, N38 and N39; the smoothing arms V01 to V04,
N25 and N41; the per-slice maxima D22; the identity readouts I01, I02 and I05), and ten did not, of
which the four identity rows I03, I04, N35 and N36 name the probe that contradicted them, their
published centroid and logistic sitting below what a fit on the twenty produces, and the six CNN
rows C01, C02, C05, C06, C07 and N10 name nothing a reviewer can open, none of them reproducing
on a box measured deterministic first). The third list is the rows that name nothing a
reviewer can open: the thirty-five marked `no artefact in repo`, of which eleven come from the
working research map, which is in the repository and is superseded by this paper wherever the two
disagree, so it is not counted as an artefact, six need the gated native OASIS-1 volumes, three need
the feature dump the gallery and identity reconstructions read, which is not shipped, six are
records with nothing to recompute from, three are the ds008792 paired-participant rows whose run's
outputs were not delivered, two, P22 and P24, had a rerun attempted that did not reproduce, counted
here and not in the ten because their attempt's artefact does not carry the row's number, one, P32,
is partly reproduced, one, N76, names a table another agent holds outside this repository, and two, N91 and N92, were produced
by no run in this repository at all, N91 a set of attribution readouts reported during the project
and N92 the invented probabilities of a worked example: eleven plus six plus three plus six plus
three plus two plus one plus one plus two is thirty-five, and the one unsupported row, N24,
makes thirty-six. Seven further rows name a file that does not carry the number they assert and are
listed with their reason in `claims/declared_limits.csv`. Twenty-four rows the campaign touched,
thirty-six that name nothing a reviewer can open and seven whose named file does not carry their
number make sixty-seven, and every other row names a file in the repository, a run package that
ships with it, or a published source.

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
| patient-grouped accuracy and balanced accuracy | 0.6311 (0.5793 to 0.6830) and 0.3272 (0.2944 to 0.4584) | 0.7723 and 0.2957 |
| grouped recalls | near complete on non-demented, low on very mild, zero on mild and on both moderate | near complete on non-demented, 0.1905 on mild, zero on very mild and on both moderate |
| slice-random accuracy and balanced accuracy (this box, CPU) | 0.8588 (0.8242 to 0.8963) and 0.4892 (0.4324 to 0.6942) | reported with its own folds in its own output |
| purpose | the report's CNN, and the one whose ten probability arrays were reproduced by a second clean fit | a sensitivity result: same recipe, different protocol |

Two consequences, and they are the point of the table. The grouped cell is not stable across the two:
0.6311 against 0.7723. And the difference cannot be attributed to the fold seed alone, because three
things change at once, the fold construction, the validation fold withheld from fitting, and the class
placement that the pooled run controls deliberately.

The earlier near-zero cancellation reported during the project is an unreconstructed historical result:
it is kept in the research archive with its own scope and is not quoted as a measurement in this
document.

## Sources

OASIS-1: Marcus et al., *J Cogn Neurosci* 19(9):1498-1507, 2007, doi:10.1162/jocn.2007.19.9.1498.
The 2D export used here: Aithal, Kaggle, kaggle.com/datasets/ninadaithal/imagesoasis, a JPEG
derivative of that release whose images stay under the OASIS agreement. Prior art: Yagis et al.,
*Sci Rep* 11:22544, 2021, doi:10.1038/s41598-021-01681-w; Santhoshkumar and Lanitha, *Sci Rep*,
2026, doi:10.1038/s41598-026-77108-1; Young et al., *Diagnostics* 15(18):2348, 2025,
doi:10.3390/diagnostics15182348; Knolle et al., arXiv:2609.17223; Matos et al., arXiv:2608.30568.
Cohorts: Park et al., *Sci Data* 12:846, 2025, doi:10.1038/s41597-025-04847-7 (ds004856, CC0);
Warrington et al., *Sci Data* 12:609, 2025, doi:10.1038/s41597-025-04822-2 (ds004712, CC0).
Anatomy and tissue labels: Lau et al., *Hum Brain Mapp* 40(14):4163-4179, 2019,
doi:10.1002/hbm.24693; AFIDs-OASIS, doi:10.5281/zenodo.7641090; FSL, Jenkinson et al.,
*NeuroImage* 62(2):782-790, 2012; FAST, Zhang, Brady and Smith, *IEEE TMI* 20(1):45-57, 2001.
Lab-processed volumes: `ProbioticFarmer/oasis-1-lab-processed`, Hugging Face, commit `9cffa667`.
Full citations, access routes and terms: `CREDITS.md`.

Acknowledgement, as the OASIS data use agreement requires: "Data were provided [in part] by
OASIS. Principal Investigators: D. Marcus, R. Buckner, J. Csernansky, J. Morris. Grant numbers:
P50 AG05681, P01 AG03991, P01 AG026276, R01 AG021910, P20 MH071616, U24 RR021382."
