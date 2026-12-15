# Leakage in the OASIS-1 slice benchmark: what a random-image split hides and what a subject-level split holds

Prepared for Dr Sheethal Bhat. Every number below resolves to a row of `claims/claim_table.csv`
in the accompanying repository, pinned at the revision these numbers were checked at.

[https://github.com/vaibhav11123/oasis-leakage-audit/tree/e1af76c089a42f12154b7296bebbe6a3dcefc470](https://github.com/vaibhav11123/oasis-leakage-audit/tree/e1af76c089a42f12154b7296bebbe6a3dcefc470)

**The finding.** The mechanism needs no model: under the slice-random split all 347 subjects share at
least one slice with their own fold's training set, and under the patient-grouped split none do, 0 of
347 (claim row N89). What that overlap does to a score is the rest of this paragraph. A model trained
and tested on a random split of *slices* scores 0.830 accuracy
and 0.528 balanced accuracy on the same 347 people, scored at patient level. The same model, same
features, on the same five-fold budget, with the split drawn over *people*, scores 0.767 and 0.274.
Two things differ between the arms, not one: the unit of the split, and the stratification, since the
subject arm is stratified by class and the image arm is not. Splitting over images inflates accuracy by
6.3 points [4.0, 8.9] and balanced accuracy by 25.4 points [9.2, 41.6]. The accuracy gap is the smaller
half of the story. Under grouping the model's accuracy, 0.767, is the do-nothing line exactly, 266
of 347 patients, and its balanced accuracy falls to 0.274 with zero recall on the mild patients and
none of the 2 moderate patients: the collapse of the minority classes is what says it has stopped
recognising them, and it is the number to quote.

| | slice-random split | patient-grouped split |
| --- | --- | --- |
| accuracy | 0.830 (0.804 to 0.856) | 0.767 (0.746 to 0.787) |
| balanced accuracy | 0.528 (0.365 to 0.693) | 0.274 (0.254 to 0.297) |

*Table 1. Linear 16x16 arm, patient level, 347 patients, four CDR classes, five folds at seed
20261212. Fresh run `research/linear_converged_20261215`, every fit converged. Intervals resample
patients and are conditional on the fitted models and this fixed split; they do not describe
variation across split seeds.*

The same gap appears at the image level, where the unit is the slice rather than the person, and
the paired test on patient-level correctness is 22 against 0 with p = 4.8e-07. Tables 1 and 2 are one
two-by-two grid, split policy by scoring unit, and both rows are read from the same out-of-fold
predictions of the same ten fits, not from four separate fits.

| image level | slice-random split | patient-grouped split |
| --- | --- | --- |
| accuracy | 0.833 (0.816 to 0.851) | 0.755 (0.736 to 0.773) |
| balanced accuracy | 0.542 (0.436 to 0.650) | 0.300 (0.281 to 0.320) |

*Table 2. Linear 16x16 arm, image level, 86,437 slices, five folds at seed 20261212, intervals
resampling patients.*

For the converged linear baseline, random-slice splitting inflated patient-level accuracy by 6.34
percentage points and balanced accuracy by 25.43 points relative to patient-grouped evaluation.
Under patient grouping, the model gained seven correct Very Mild predictions and lost seven correct
Non Demented predictions compared with always predicting Non Demented. Overall accuracy stayed at
266/347, while balanced accuracy improved from 25.00% to 27.36%.

The same audit on the from-scratch CNN, fitted twice from the verified export:

| | slice-random split | patient-grouped split |
| --- | --- | --- |
| accuracy | 0.8703 (0.8357 to 0.9020) | 0.6744 (0.6282 to 0.7205) |
| balanced accuracy | 0.5140 (0.4509 to 0.5706) | 0.3312 (0.2955 to 0.3643) |

*Table 3. From-scratch CNN, patient level, 347 patients, five folds at seed 20261212,
`research/cnn_fresh_20261215`, every fourth slice, 22,672 of 86,437, intervals resampling
patients.*

The grouped CNN is nine points *worse* than the do-nothing line: 0.6744 against 0.7666 on the same
347 patients, with zero recall on the mild and the moderate patients. Its 0.8703 on the leaky split
is not a better model, it is the same model scored on a split that lets it see the person. Two
checks stand behind this table and they are different checks. The table is regenerated from the
run's saved out-of-fold predictions by a scorer that fits nothing and reads no image, in a
directory of its own. And all ten saved probability arrays hash identically to the ten the earlier
run retained, fold by fold, so a clean full refit reproduces that run rather than a re-score
agreeing with itself.

**The count that needs no model.** 0.9565 of the 21,167 slices in the one-series-per-subject dump
have their nearest neighbour in pixel space in the same person, and at five neighbours the
same-person rate is 0.9918. That is a count on the dump and not on the export, and it is quoted
rather than recomputed here. A random slice split therefore puts a person's other slices on both
sides of the fence almost every time, and no model has to be right for that. The split itself is replayed in `research/split_replay_20261213`: under the
slice-random split all 347 subjects share at least one slice with their own fold's training set, and
under grouping none do (claim row N89).

**What to report for unseen patients.** Three numbers on the same 347 patients and the same four
CDR classes, supports 266 non-demented, 58 very mild, 21 mild and 2 moderate.

| what is reported | accuracy | balanced accuracy |
| --- | --- | --- |
| always predict non-demented | 76.66% | 25.00% |
| patient-grouped linear baseline, 16x16 | 76.66% (0.746 to 0.787) | 27.36% (0.254 to 0.297) |
| this report's CNN, patient-grouped | 67.44% | 33.12% |

*Table 4. Each row is one model's own patient-level score, not a paired comparison, and the rows are
not on the same folds. Linear: claim rows L03 and L04 over all 86,437 slices, from
`research/linear_converged_20261215`. CNN: Table 3's patient-grouped cell, same run. Majority:
`research/cnn_instr_20261213/artifacts/baseline.json`.*

The CNN's grouped cell carries zero recall on the mild patients and none of the 2 moderate patients,
while its non-demented recall stays near complete; on the leaky split the mild and very-mild recalls
are both non-zero, which is the difference the split makes. That is the number to read beside its
headline: what separates it from the do-nothing line is balanced accuracy and not accuracy. What to
report for a number that means unseen patients: split by patient, aggregate slice probabilities to one
prediction per patient, pool the out-of-fold confusion counts rather than averaging fold scores, and
report balanced accuracy, accuracy and recall by class. A second run of the same recipe under a
different protocol, which withholds a validation fold from fitting, is reported in the appendix with
its own run id rather than beside this one.

**Where in the volume the model looks.** The attribution is exploratory and uses a reconstructed CNN,
because the original weights were unavailable, and its gradient and occlusion profiles disagree. On the
full 61-position axis, with 17 positions removed in every comparison, each fold's window removed from
that fold's held-out patients only, and the window chosen on training-side slices before any held-out
score was read, the corrected reading is weaker than the whole-panel one it replaces: the
gradient-selected window costs 0.0026 of true-class score [-0.0056, +0.0004] and the
occlusion-selected one 0.0044 [-0.0072, -0.0018], against 0.0019 for the average of two hundred
fold-routed random windows of the same width. Both selected windows sit inside the random spread, so
neither is distinguishable from a random window of the same width, and the gradient window's interval
includes zero. The middle is not uniquely important, balanced accuracy moves under neither window, and
the five-position result from the sampled axis does not carry over. This corrected analysis is
exploratory: the cohort informed the hypothesis. The whole-panel reading it replaces, which removed
each fold's window from every patient, is retained as history on `docs/pages/attribution.md`.

**What exposure buys.** On a fixed panel of 347 patients and a fixed gallery, each exposure slice
replaces one gallery row matched on class and stored position, so the gallery's size and class
composition never move and only whose rows they are changes. The score goes from 0.7522 accuracy and
0.2731 balanced accuracy at zero to 0.8646 and 0.5476 at eight slices per patient: 11.2 accuracy
points [7.8, 14.4] and 27.5 balanced-accuracy points [11.4, 43.1] against the same patients at zero.
No model is fitted; the readout is 5-NN. `research/exposure_curve_20261215/`.

**What is reproducible.** Every number in this document resolves to a row of
`claims/claim_table.csv`, and each row names the file behind it. The research registry links each
probe to its specification and verification artifacts; `make check` runs every verifier whose artefacts ship, names the three whose arrays stay in the private data root, and `make test`
runs the pipeline's own assertions. The published linear cells are no longer quoted: Tables 1 and 2
are `research/linear_converged_20261215`, whose ten per-fold arrays are retained. The published
arm's settings were never recorded, so the long copy still reports a sweep of sixteen settings
against them, none reproducing the published cell within 0.005.

**What each probe found.** The starter notebook, N01, splits 70/15/15 over images. Wrong-label
adoption, N16: relabelling a person's own training scans moves the MLP's score toward the wrong label
by +0.935 [0.901, 0.963]. Region-only fits, N45 to N50: fitting on a region alone
leaves balanced accuracy between 0.2462 and 0.2827 against a chance line of 0.25, so no region
carries the class, and no mask or crop against the fitted model has been run. Path 3: 0.200 [0.105, 0.297] against an
unrelated comparator. Border probe, N52 and N51: blacking the border out moves the own-class score by
0.028 where swapping in another subject's border moves it by 0.1943; the pair is quoted, both being
the delivery's arm means, which the probe reconciles against its summary's d-values. Cross-session
identity, I01: 1-NN recovers the person at 1.000, 20 of 20. The smoothing, split-half and ON-Harmony
probes are in the long copy with their own rows.

**How this maps to the brief.** The leakage and evaluation audit is sections 1 and 2 of the long copy
and the four-cell table above; the slice-position analysis is the attribution section and its own page,
on a reconstruction because the published weights are unavailable; the confound work is the wrong-label,
donor, gate and intervention probes; every probe under `research/` carries a spec, a verifier and a
registry row, while the ON-Harmony run, N76, is external and carries none; and the AI-use note records
five cases where the tool was confidently wrong.

**The effect is not an artefact of one readout.** Five rules, from a parameter-free nearest
neighbour to a fitted network, get the same corrupted training set and the same held-out scan.
| readout | adoption, 65 targeted | control-adjusted movement, 65 targeted |
| --- | --- | --- |
| 1-NN | 1.000 | +1.000 |
| MLP | 0.985 | +0.935 |
| logistic | 0.800 | +0.406 |
| 5-NN | 0.754 | +0.391 |
| nearest centroid | 0.738 | +0.417 |

*Table 5. Five readouts on the 65 targeted subjects. Adoption is the share whose decision moves to the imposed class under a strict majority or an argmax; movement is control-adjusted, sign x (p imposed minus p unrelated), in probability points. Both columns are aggregate checks on the 2026-12-12 delivery, not re-derivable runs.*

A parameter-free rule adopts the wrong label completely: the leak is a property of the
representation and the split, not of an over-fitted model, and any account needing a particular
architecture must explain why 1-NN does it perfectly without one.

**What the two controls rule out.** Two designs separate "the model reads the person" from "the model
reads the label". In the donor rerun, the scans were replaced with those of the nearest-age unpaired
CDR 0 control, preferring the same sex, keeping the target's label fixed: balanced accuracy collapses
to 0.500 and 0.507 and the score moves toward the donor's class by 0.334 to 0.464. The
verified directional result comes first: on the 33 upward direction-matched targets, where the
comparator's unrelated pool can match the flip, the effect is 0.200 [0.105, 0.297], and that
restriction is retrospective. The 0.391 over all 65 targeted subjects is quoted beside it only with
its difference stated: it mixes 32 downward-flipped targets, whose direction no available subject can
match, so the gap between the two estimates does not measure the size of comparator bias. Movement
throughout is control-adjusted and signed, sign x (p imposed minus p unrelated) in probability points;
adoption is a separate column, a decision under a strict majority rule.

**Where the tool was wrong.** The AI-use note records five cases, and one is the shape of the whole
exercise. Blacking out the image border, the obvious test, moved the own-class score by 0.028, which
reads as the model barely using it. Swapping in another subject's border moved the same score by
0.1943, and by 0.299 on a class-weighted refit.
The obvious design gave a far smaller answer than the swap, and erred in the reassuring direction.
Every claim here that was properly checked came out smaller or weaker than its first reading.

**Where this is still limited, and what I would change.** The two attribution methods still disagree
on the full axis, so what the model reads is bounded by the removal test, not settled by it; the
scanner-margin estimate needs a larger cohort with paired scans within and across scanners, and transfer
in both directions needs documented repeat scans with upward and downward flips matched to controls. In
the notebook I would keep the image-level split only as the comparison arm, make the subject-level split
the default, aggregate slices to a person before scoring, report balanced accuracy beside accuracy, and
treat the border and the scaling as part of the input pipeline rather than as details.

**How it was run.** Everything starts from the Kaggle 2D slice export: 86,437 slices, 347 subjects,
1,417 series of 61 slices, four CDR classes. Splits are five folds at a fixed seed, drawn twice from the
same generator, once over images and once over subjects. The two arms differ in
the unit of the split and in one thing besides: the subject arm is stratified by class and the image
arm is drawn unstratified. Every fit in the converged run reached the solver's tolerance. Slice scores
are averaged within a subject, scored once, because a slice-level metric rewards a model for how many
slices a person has. Intervals are percentile bootstraps resampling subjects, and every paired
comparison resamples its pairing unit.

**What would change my mind.** The removal test bounds where the score lives, not where the model
looks: it cannot separate a window the model reads from one it needs, and it bounds a simple crop or
mask, not a determined removal.
