# Leakage in the OASIS-1 slice benchmark: what a random-image split hides and what a subject-level split holds

Prepared for Dr Sheethal Bhat. Every number below resolves to a row of `claims/claim_table.csv`
in the accompanying repository, pinned at the revision these numbers were checked at.

[https://github.com/vaibhav11123/oasis-leakage-audit/tree/70ea5653fce4a51f5c681c10e1cbd64607d1bca2](https://github.com/vaibhav11123/oasis-leakage-audit/tree/70ea5653fce4a51f5c681c10e1cbd64607d1bca2)

**The finding.** A model trained and tested on a random split of *slices* scores 0.830 accuracy
and 0.528 balanced accuracy on held-out people. The same model, same features, same folds, with the
split drawn over *people*, scores 0.767 and 0.274. Splitting over images inflates accuracy by 6.3
points [4.0, 8.9] and balanced accuracy by 25.4 points [9.2, 41.6]. The accuracy gap is the smaller
half of the story. Under grouping the model's accuracy, 0.767, is the do-nothing line exactly, 266
of 347 patients, and its balanced accuracy falls to 0.274 with zero recall on the mild and moderate
patients: the collapse of the minority classes is what says it has stopped recognising them, and it
is the number to quote.

| | slice-random split | patient-grouped split |
| --- | --- | --- |
| accuracy | 0.830 (0.804 to 0.856) | 0.767 (0.746 to 0.787) |
| balanced accuracy | 0.528 (0.365 to 0.693) | 0.274 (0.254 to 0.297) |

*Table 1. Linear 16x16 arm, patient level, 347 patients, four CDR classes, five folds at seed
20261212. Fresh run `research/linear_converged_20261215`, every fit converged; intervals resample
patients.*

The same gap appears at the image level, where the unit is the slice rather than the person, and
the paired test on patient-level correctness is 22 against 0 with p = 4.8e-07.

| image level | slice-random split | patient-grouped split |
| --- | --- | --- |
| accuracy | 0.833 (0.816 to 0.851) | 0.755 (0.736 to 0.773) |
| balanced accuracy | 0.542 (0.436 to 0.650) | 0.300 (0.281 to 0.320) |

*Table 2. Linear 16x16 arm, image level, 86,437 slices, five folds at seed 20261212, intervals
resampling patients.*

**The count that needs no model.** 0.9565 of slices have their nearest neighbour in pixel
space in the same person, and at five neighbours the same-person rate is 0.9918. A random
slice split therefore puts a person's other slices on both sides of the fence almost every
time. That is the mechanism, it is arithmetic on the export, and it does not depend on any
model being right. The split itself is replayed in `research/split_replay_20261213`: under the
slice-random split all 347 subjects share at least one slice with their own fold's training set, and
under grouping none do (claim row N89).

**What to report for unseen patients.** Three numbers on the same 347 patients and the same four
CDR classes, supports 266 non-demented, 58 very mild, 21 mild and 2 moderate.

| what is reported | accuracy | balanced accuracy |
| --- | --- | --- |
| always predict non-demented | 76.66% | 25.00% |
| patient-grouped linear baseline, 16x16 | 76.66% (0.746 to 0.787) | 27.36% (0.254 to 0.297) |
| documented CNN, pooled patient-grouped out-of-fold run | 77.23% | 29.57% |

*Table 4. Each row is one model's own patient-level score, not a paired comparison, and the rows are not
on the same folds. Linear: `runs/delivered/table1_four_cells.csv`, rows L03 and L04, over all 86,437
slices. CNN: `research/pooled_oof_20261213`, every-fourth-slice sample, its own five folds with the two
moderate patients in separate folds, recomputed from one out-of-fold prediction per patient. Majority:
`research/cnn_instr_20261213/artifacts/baseline.json`.*

The CNN's pooled recalls are 0.9925 for non-demented, 0.1905 for mild, and zero for very mild and
for moderate, which is the number to read beside its headline: it calls no very-mild patient and no
moderate patient correctly, so what separates it from the do-nothing line is balanced accuracy and
not accuracy. The patient-grouped linear baseline is the clean case of the same point: its accuracy
is the do-nothing line to four decimals, 266 of 347 patients, while its balanced accuracy is 0.274
because it reaches seven very-mild patients by giving up seven non-demented ones. What to report for a number that means unseen patients: split by patient, aggregate
slice probabilities to one prediction per patient, pool the out-of-fold confusion counts rather than
averaging fold scores, and report balanced accuracy, accuracy and recall by class. The run is
`research/pooled_oof_20261213` in the repository, with the per-class recalls and confusion counts in
`outputs/pooled.json`. This is a four-class benchmark and stays separate from the three-class
follow-up recommended below.

**Where in the volume the model looks.** The attribution here is exploratory and uses a
reconstructed CNN, because the original model weights were unavailable. The gradient and occlusion
profiles disagree and the occlusion peak moves between splits, so no position claim is made from
it. The profiles, the moving peak and the slice-removal test are on `docs/pages/attribution.md` in
the repository and in the long document's evidence appendix.

**What exposure buys.** On a fixed panel of 347 patients, a fixed gallery of 16,775 to 17,019 rows and the same
13 evaluation slices at every dose, adding other acquisitions of the evaluated patients to the gallery
moves the score: 0.7522 accuracy and 0.2731 balanced accuracy with none, 0.7752 and 0.2907 at four
slices per patient, and 0.8646 and 0.5476 at eight, which is 11.2 accuracy points [7.8, 14.4] and 27.5
balanced-accuracy points [11.4, 43.1] against the same patients at zero. Nothing else moves between
doses, and every fit exposes the whole evaluated panel, so this is the effect of exposing the panel
rather than of one patient's own scans alone. Curve, per-dose CSV and command:
`research/exposure_curve_20261215/`.

**What is reproducible.** Every number in this document resolves to a row of
`claims/claim_table.csv`, and each row names the file behind it. The research registry links each probe to its specification and available
verification artifacts; `make check` runs them all, and `make test` runs the pipeline's own
assertions. The published linear cells are no longer quoted here: Tables 1 and 2 are a fresh run of the
documented recipe under both split policies, recorded as `research/linear_converged_20261215`,
whose ten per-fold probability arrays are retained and whose every fold converged to the specified solver tolerance. The
published arm's settings were never recorded, so the long copy still reports a sweep of them
against the published cells: sixteen settings fixed before the fits, none reproducing the published
cell within 0.005.

**What each probe found.**

- Starter notebook, N01: its split is 70/15/15 over images at its own seed, drawn
  before any subject grouping exists. The leak is in the code she was given.
- Wrong-label adoption, N16: relabelling a person's own training scans moves the MLP's score
  toward the wrong label by +0.935 [0.901, 0.963], so the model is reading the person.
- Gate sweep, N19: 5-NN adoption is 0.754 and the control-adjusted movement is +0.391, which
  is the same effect on a readout with no parameters at all.
- Interventions, N45: a per-slice crop and a threshold head mask leave balanced accuracy at
  0.2827 [0.255, 0.319], so neither removes the transfer.
- Path 3, the direction-matched control: 0.200 [0.105, 0.297] against an unrelated comparator,
  which is the effect with the confound taken out.
- Border probe, N53: the model reads the image border; blacking it out moves the own-class score
  by 0.028 where swapping in another subject's border moves it by 0.1943.
- Export maxima, D22: per-slice maxima run 221 to 255 with 11 to 13 of 61 slices pinned at 255,
  which is a scaling artefact in the export itself.
- Cross-session identity, I01: 1-NN recovers the person from the other acquisition at 1.000,
  20 of 20.
- Anatomy: AFIDs raters agreed within 0.32 mm at the commissures and 0.72–0.76 mm at the
  frontal horns (P23). These are rater-agreement measurements. Mapping the landmarks to exported
  slices still requires access to the native volumes and a validated registration. Whether the
  model uses anatomical cues remains open.
- Smoothing, V01: control-subtracted transfer falls from 0.946 to 0.411 by sigma 8, so the cue
  can be weakened but not removed for free.
- Split-half movement, N55: a person's movement toward a wrong label under one fit correlates
  0.773 [0.576, 0.876] with their movement under a fit that never saw those scans, so the
  movement is a property of the person and only visible where the person was in the fit.
- ON-Harmony identity, N76: the paired similarity margin across nine people with genuine repeats
  is +12.84 [5.64, 19.81], leave-one-person-out +11.10 to +15.41, so the direction is resolved and
  the magnitude is not at nine people, and it is not a second test, because with one reference per
  person a positive margin is exactly a rank-1 hit. The scanner comparison tests how much of a
  person's recognisable image signature survives a change in acquisition, which matters because a
  slice-random split lets the model see that person during training.

**How this maps to the brief.** The leakage and evaluation audit is sections 1 and 2 of the
long copy and the four-cell table above; the slice-position analysis is the attribution section
and its own page, with the caveat that the published model's weights are not available and the
attribution is from our reconstruction; the confound work is the wrong-label, donor, gate and
intervention probes; the write-up you are reading is the three-page copy, with a longer version
in the repository; the repository carries a written spec, a verifier and a registry row for
every probe; and the AI-use note records five cases where the tool gave a
confident answer that turned out to be false, each with the row that corrects it.

**The effect is not an artefact of one readout.** Five rules, from a parameter-free nearest
neighbour to a fitted network, are given the same corrupted training set and the same held-out
scan. Adoption is the share of targeted people whose score moves toward the wrong label;
movement is the paired contrast against the same people under correct labels.

| readout | adoption | movement toward the wrong label |
| --- | --- | --- |
| 1-NN | 1.000 | +1.000 |
| MLP | 0.985 | +0.935 |
| logistic | 0.800 | +0.406 |
| 5-NN | 0.754 | +0.391 |
| nearest centroid | 0.738 | +0.417 |

*Table 3. Wrong-label adoption on the targeted subjects, five readouts.*

A parameter-free rule adopts the wrong label completely, which is the point: this is a property
of the representation and the split, not of a model that was over-fitted or badly tuned. Any
account that needs a particular architecture to explain the leak has to explain why 1-NN does it
perfectly without one.

**What the two controls rule out.** Two designs separate "the model reads the person" from
"the model reads the label". In the donor rerun, I replaced the scans with those of the
nearest-age unpaired CDR 0 control, preferring the same sex, while keeping the target's label fixed
to isolate the effect of changing whose scans the model saw. Balanced accuracy collapses to 0.500
and 0.507, and the score moves toward the donor's class by 0.334 to 0.464. In the
direction-matched comparator, a targeted person's label is flipped and the movement is compared
against an unrelated person whose label was flipped the same way: the effect is 0.200 [0.105,
0.297] on the 33 subjects the comparator can match, against 0.391 pooled. The pooled figure is
larger because it mixes two populations, not because the effect is larger, which is the kind of
arithmetic this audit exists to catch.

**Where the tool was wrong.** The AI-use note records five cases, and one is worth repeating
because it is the shape of the whole exercise. The obvious way to test whether a model reads the
image border is to black it out. Blacking it out moved the model's own-class score by 0.028,
which reads as the model barely using the border. Swapping in another subject's border moved the
same score by 0.1943, and by 0.299 on a class-weighted refit. The obvious design gave an answer far
smaller than the swap, and it erred in the reassuring direction. Every claim in this audit that
was properly checked came out smaller or weaker than the first reading of it.

**Where this is still limited.** To test whether the attribution disagreement persists, compare
both methods on the same frozen CNN across all stored positions with matched slice-removal
controls. To narrow the scanner-margin estimate, use a larger cohort with paired scans within and
across scanners. To estimate wrong-label transfer in both directions, use documented repeat scans
with upward and downward flips matched separately to controls.

**What I would change in the notebook.** Keep the image-level split, but only as the comparison
arm, and never as the headline. Make the subject-level split the default, aggregate slices to a
person before scoring, and report balanced accuracy beside accuracy, because the accuracy number
survives a collapse in the minority classes and the balanced number does not. I kept all four
export classes so both split strategies were compared on the same assigned cohort. I recommend
three for follow-up because two Moderate cases give too little support for a stable class-specific
estimate. And treat the border and the scaling as part of the input pipeline, not as
details, because both move the score by more than the effect being studied.

**How it was run.** Everything starts from the Kaggle 2D slice export: 86,437 slices, 347
subjects, 1,417 series of 61 slices, four CDR classes. Splits are five folds generated once at a
fixed seed, drawn twice from the same generator, once over images and once over subjects, so the
only thing that differs between the two arms is the unit of the split. Slice scores are averaged
within a subject and the subject is then scored once, because a slice-level metric rewards a
model for the number of slices a person happens to have. Intervals are percentile bootstraps,
resampling subjects, and every paired comparison resamples the same unit the pairing uses. Each
probe in the repository carries a written spec before its numbers exist, a declared value for
every figure it reports, and a verifier that fails the build if a value drifts.

**What would change my mind.** The split-half and attribution results rest on a 140-person panel
and a 22,672-slice sample with sixteen sampled positions per series, so a position effect that
moves between splits, as the occlusion peak does, should be treated as a weak claim until it is
measured on the full slice range. Second, the interventions test bounds what a simple crop or
mask does, not what a determined shortcut removal would do.
