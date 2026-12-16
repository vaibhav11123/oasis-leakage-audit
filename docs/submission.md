# Leakage in the OASIS-1 slice benchmark: what a random-image split hides and what a subject-level split holds

Prepared for Dr Sheethal Bhat. Every number below resolves to a row of `claims/claim_table.csv`
in the accompanying repository, pinned at the revision these numbers were checked at.

[https://github.com/vaibhav11123/oasis-leakage-audit/tree/4a7aab3](https://github.com/vaibhav11123/oasis-leakage-audit/tree/4a7aab3)

**The finding.** The mechanism needs no model: under the slice-random split all 347 subjects share at
least one slice with their own fold's training set, and under the patient-grouped split none do, 0 of
347 (claim row N89). A model trained and tested on a random split of *slices* scores 0.830 accuracy
and 0.528 balanced accuracy on the same 347 people, scored at patient level. The same model, same
features, on the same five-fold budget, with the split drawn over *people*, scores 0.767 and 0.274.
Two things differ between the arms, not one: the unit of the split, and the stratification, since the
subject arm is stratified by class and the image arm is not. The accuracy and balanced-accuracy gaps
reported here are between these two measured protocols, not a pure isolation of patient overlap alone.
Splitting over images inflates accuracy by 6.3 points [4.0, 8.9] and balanced accuracy by 25.4 points
[9.2, 41.6]. Under grouping the model's accuracy, 0.767, is the do-nothing line exactly, 266 of 347
patients, and its balanced accuracy falls to 0.274 with zero recall on the mild patients and none of
the 2 moderate patients: the collapse of the minority classes is the number to quote.

The four evaluation cells were independently re-scored from the retained predictions. This bundle
includes the aggregate counts and a command to verify the headline metrics. Full score replay requires
separately authorized access to the prediction arrays.

![The two split assignments and the four cells they produce. Linear 16x16 arm, patient level, 347 patients, five folds at seed 20261212, fresh run `research/linear_converged_20261215`; claim rows L01 to L04 and the inflations L10 and L11. The two protocols also differ in class stratification.](../figures/fig_page1_two_by_two.png){w=52}

The same gap appears at the image level (accuracy 0.833 vs 0.755; balanced accuracy 0.542 vs 0.300),
and the paired test on patient-level correctness is 22 against 0 with p = 4.8e-07. Both rows are read
from the same out-of-fold predictions of the same ten fits. Under patient grouping the linear arm
gained seven correct Very Mild predictions and lost seven correct Non Demented ones against always
predicting Non Demented, so accuracy stayed at 266/347 while balanced accuracy moved from 25.00% to
27.36%.

The from-scratch CNN, refitted on the same verified export across hosts, leaks the same way and
further. On this box (CPU) 0.8588 and 0.4892 on the slice-random split against 0.6311 and 0.3272
grouped, a gap of 22.77 and 16.20 points, 105 against 26; on Kaggle's CPU 0.8703 / 0.5140 against
0.6744 / 0.3312, 19.59 and 18.28 points, 84 against 16 (C01–C07). Digits differ by machine; the
leakage claim does not. The grouped CNN is worse than the do-nothing line on accuracy (0.6311–0.6744
against 0.7666) with zero mild/moderate recall. Each row regenerates from saved out-of-fold
predictions with a scorer that fits nothing.

**The count that needs no model.** 0.9565 of the 21,167 slices in the one-series-per-subject dump have
their nearest neighbour in pixel space in the same person; at five neighbours the rate is 0.9918
(quoted). Split replay: 347 of 347 share a training slice under slice-random, none under grouping (N89).

**What to report for unseen patients.** Always-predict Non Demented: 76.66% accuracy / 25.00% balanced.
Patient-grouped linear 16×16: 76.66% (0.746–0.787) / 27.36% (0.254–0.297). This report's grouped CNN
(this box, CPU): 63.11% / 32.72%. For unseen patients: split by patient, aggregate to one prediction
per patient, pool out-of-fold confusion counts, report balanced accuracy, accuracy and recall by class.

**Task 2 · where in the volume.** Position moves accuracy along the stored slice axis. Fold-routed
removal of a middle window costs true-class score (occlusion −0.0044 [−0.0072, −0.0018]; gradient
−0.0026 [−0.0056, +0.0004]) against a random-window mean of −0.0019; both selected changes sit inside
that **random-window spread**, which is not the same object as a paired CI. Anatomy of a JPEG index is
unverified without the images. Attribution remains exploratory on a reconstructed CNN.

**What exposure buys.** On 347 patients and a fixed gallery, eight exposure slices per patient take
accuracy from 0.7522 to 0.8646 and balanced accuracy from 0.2731 to 0.5476: +11.2 [7.8, 14.4] and
+27.5 [11.4, 43.1] points (5-NN, nothing fitted). Matched sham at dose 8: same-person minus unrelated
**+10.95** points [7.78, 14.12] (ES01); displayed 86.46% − 75.50% rounds to 10.96 (ES02).

**Task 3 · what the border carries.** Frozen-model refit `border_refit_20261215`, four arms: original
AUROC 0.788, self-paste Δ 0 (edit control), same-class donor 0.881, opposite-class donor 0.582
(RF01–RF04). Headline **0.788 → 0.582**. Shell and mask are separate experiments.

![Frozen four-arm border refit. Unweighted AUROC from `scores.json`; RF01–RF04; self-paste = edit control; donor arms substitute the border.](../figures/fig_task3_frozen_four.png){w=52}

**Wrong-label transfer.** Relabelling a person's own training scans moves the decision on a held-out
scan. Five readouts on the same corrupted training set and frozen scan:

| readout | adoption, 65 targeted | control-adjusted movement |
| --- | --- | --- |
| 1-NN | 1.000 | +1.000 |
| MLP | 0.985 | +0.935 |
| logistic | 0.800 | +0.406 |
| 5-NN | 0.754 | +0.391 |
| nearest centroid | 0.738 | +0.417 |

A parameter-free rule adopts completely, so the leak is not an over-fit artefact. Donor and
direction-matched controls (0.200 [0.105, 0.297] on 33 upward-matched targets) are in the long copy;
December blackout/swap means (N52, N51) sit beside the frozen four-arm result above.

**What is reproducible.** Every number resolves to `claims/claim_table.csv`. `make check` / `make test`
verify shipped artefacts; Inspect opens files; Replay needs authorised bundles; the linear cold refit
receipt is `research/linear_converged_20261215/results/refit_receipt.json`. Tables 1–2 are that
converged run, not the unreproduced published cells.

**Where the tool was wrong.** The AI-use note records six cases. Lead: blacking the border moved the
own-class score by 0.028 (N52), reading as barely used; swapping another subject's border moved it by
0.1943 (N51). The obvious design erred reassuringly. The frozen four-arm refit separates edit from donor.

**How it was run.** From the Kaggle 2D slice export, 86,437 slices, 347 subjects, 1,417 series, four CDR
classes: five folds at a fixed seed, drawn twice from one generator, over images and over subjects, the
subject arm stratified by class and the image arm not. Slice scores are averaged within a subject and
scored once.

**Limits.** Attribution methods still disagree on the full axis; scanner-margin needs a larger paired
cohort; transfer in both directions needs matched flips. In the notebook I would default to a
subject-level split, aggregate before scoring, report balanced accuracy beside accuracy, and treat
border and scaling as part of the input pipeline. Removal bounds where the score lives, not where the
model looks.

