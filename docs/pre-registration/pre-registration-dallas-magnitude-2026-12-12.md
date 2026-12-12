sha256=209c30c27101fc220f7bc3749456ed55cca1d0fc73a74004d160ea43d24ac145 frozen=2026-12-12T06:04:44+05:30 source=pre-registration-dallas-magnitude-2026-12-12.md status=frozen | the line above this one is the only addition; everything below is byte-identical to source, check with: tail -n +2 pre-registration-dallas-magnitude-2026-12-12.md | sha256sum
# Pre-registration: the magnitude test on the Dallas cohort, and the heavy-smoothing mechanism test

Frozen 06:04:44 IST on Saturday, 12 December 2026 (00:34:44 UTC). Nothing in this document has been run. No Dallas result existed when it was written.

## 0. What this document is

This fixes, in writing and before any Dallas number exists, the four locks the record already requires before a magnitude test: the model, the error metric, the comparison baseline, and a fresh panel that has not been used to choose any of the first three. It then states the decision rule so that it can fail, and adds a second, shorter pre-registration for the mechanism test that the 58-pair panel could not resolve.

It does not run anything, does not select a hypothesis by looking at an outcome, and does not change any claim in the research record. If a number in this document is wrong, the run is wrong, so the numbers are stated with their source.

## 1. The position this rests on

The record, as it stands:

- **GR-01, the graded rule on the similarity residual.** The direction generalises: held-out AUC 0.815 and 0.792 on the signed similarity difference. The magnitude does not: held-out AUC 0.470 and 0.453 for the same quantity. The threshold rule is not restored as the claim.
- **The flip rule itself.** On the MLP, per-subject accuracy 0.725 over 280 subject-arm observations from 140 people, sensitivity 0.729, specificity 0.721, errors symmetric at 39 against 38, permutation p at the 0.0005 floor of 2,000 draws. The rule predicts which acquisition dominates; it does not say by how much.
- **Three magnitude attempts have already failed out of sample.** The magnitude of the signed similarity difference predicts nothing (0.470 and 0.453). The near-tie threshold rule gives held-out accuracy 0.693 against a 0.707 majority baseline and 0.686 against 0.743, sensitivity 0.000, permutation p 1.00 and 0.30. The low-margin threshold rule gives 0.721 against 0.707 and 0.686 against 0.743, sensitivity 0.049, p 0.08 and 0.10. All three are worse than, or indistinguishable from, always predicting no error.
- **The locks, as the execution plan states them.** "One magnitude test, run only after four things are locked: the model, the error metric, the comparison baseline, and a fresh test panel that has not been used to choose any of them."
- **The baseline, as the execution plan states it.** "Predicting the training-set average shift for every person, so that the test asks whether a rule beats the obvious thing rather than whether it beats nothing."
- **The failure branch, as the execution plan states it.** "If the rule does not beat the training-set average shift, the claim locks at what is already true: the rule ranks flip risk, and the tested magnitude models did not improve on a simple baseline."

A fourth hunt on the same 140 people would make the holdout part of the development. That is why the panel has to be fresh and why this document exists before the panel is scored.

## 2. Lock 1: the model

**The readout.** The MLP readout of the frozen OASIS swap pipeline, the code path that produced CN-01's MLP row and GR-01's per-subject outcomes. Its documented properties, each of which must be unchanged:

- Trained on the development panel: 205 documented OASIS-1 subjects, 135 at CDR 0 and 70 at CDR 0.5. The person's first two raw MPRAGE repeats are the two labelled training acquisitions. A third raw repeat is the evaluation acquisition, never trained on and never used to fit any transform.
- One hidden layer, 32 units, trained to convergence. Five seeds, as CN-01 records for this row.
- Features: brain-masked, per-voxel standardisation fitted on training volumes only, each raw acquisition processed independently, no averaged volume anywhere in the chain. The swap panel's readouts operate on raw acquisitions at 16 by 32 by 32, and the similarity rule uses cosine similarity in that same standardised feature space.
- Label: binary, CDR 0 against CDR 0.5.
- No refitting, no architecture search, no hyperparameter change, no re-standardisation against fresh-panel volumes. The evaluation volumes enter no transform.

**Where the record and the code disagree, the code is the model.** The record does not put every hyperparameter of this readout in prose: width is recorded for the same readout family elsewhere, seeds and the transfer figures at CN-01, and nothing records the optimiser settings or the epoch rule in one place. That is precisely why the lock binds to the artifact rather than to this paragraph. Before the fresh panel is scored, the frozen code path and its run folder must exist and be hashed: command, seeds, input hashes, manifests, predictions, checksums, and a regenerate script. If this prose and the code disagree, the disagreement is reported before scoring and the code governs.

**The rule whose magnitude is under test.** M-hat = a + b times s, where s is the signed cosine similarity difference in the same standardised feature space, taken as similarity to the wrongly-labelled acquisition minus similarity to the correctly-labelled one, and a and b are least-squares estimates fitted on the development panel only and frozen at the values recorded in the freeze block. This is the record's graded rule in its least expressive form: monotone in the same signed quantity that already ranks correctly, with two parameters. It is chosen here, before any fresh-panel result, so that the magnitude test cannot win by flexibility. No refitting on the fresh panel, no per-panel rescaling, no interaction terms.

## 3. Lock 2: the error metric

**What is being predicted.** M, the per-person magnitude of wrong-label pull, exactly as CN-01 defines pull: the mean per-subject signed score movement toward a deliberately wrong label, minus the same quantity under an equal-count unrelated swap, in probability points on P(impaired), measured on the person's held-out acquisition. One number per person.

**How the error is scored.** Mean absolute error over the panel's people, in probability points: mean of |M-hat minus M|. Mean absolute error is the deciding metric because the claim is about the size of a movement, not its ranking, and an absolute error in probability points is the unit the claim is stated in. Reported beside it, and not deciding: root mean squared error, the Pearson correlation between M-hat and M, and the share of people whose predicted direction agrees with the observed one.

**How a subject with more than one scan is handled.** The unit of analysis is the person, not the scan. A person enters the panel only with two training acquisitions and one held-out acquisition, so exactly one held-out scan per person, exactly one M and exactly one M-hat per person. On Dallas the two training acquisitions are wave 1 and wave 2 and the held-out acquisition is wave 3, so a person with a fourth wave or a repeat at wave 3 still contributes one observation, the one the inclusion rule pre-declares. No person is weighted, no scan is pooled, no cluster correction is applied, and the bootstrap resamples people. A person who fails quality control or lacks three usable acquisitions is excluded by the inclusion rule before any error is computed, not after seeing their error.

## 4. Lock 3: the comparison baseline

The baseline predicts the training-set average shift for every person, and nothing else.

**Exactly what it computes.** One constant, mu, equal to the mean per-person wrong-label pull on the development panel: the mean of M over the 140 people of the OASIS panel, in probability points, computed from the saved development predictions. The record's CN-01 value for this readout is 0.937 with a seed standard deviation of 0.003; the value used in the test is regenerated from the frozen development predictions and recorded in the freeze block, not quoted from the record.

**Exactly what it uses about a fresh-panel person.** Nothing. Not age, not sex, not site, not similarity, not the person's own arm assignment, not the number of acquisitions. The prediction for every person is the same number, mu.

**Exactly how it is scored.** The same metric on the same people: mean of |mu minus M|. Implementation is one line, `prediction = mu` for every row, which is the point: a rule that cannot beat it has not earned a magnitude claim.

## 5. Lock 4: the fresh panel

**The cohort.** OpenNeuro ds004856, the Dallas Lifespan Brain Study, CC0, no agreement and no account. Dataset DOI 10.18112/openneuro.ds004856.v1.3.0. Cite Park et al., Scientific Data 12, 846 (2025), doi 10.1038/s41597-025-04847-7. 3T Philips Achieva at UT Southwestern, three waves.

**Inclusion criteria.** Age at wave 1 of 60 or over (AgeMRI_W1 of 60 or more); a T1-weighted MRI present at wave 1, wave 2 and wave 3; one T1 per wave; each acquisition passing the pipeline's own quality control.

**Panel size before quality control.** 88 people. 162 people are 60 or over at wave 1 and carry an MRI at both waves 1 and 2. Of those, 88 carry a wave-3 MRI age in the participant table and 88 have wave-3 T1w files on the server; 103 carry some wave-3 record and only 88 have an MRI at that wave. Both counts come from the participant table and the file listing, not from any image or prediction.

**Roles.** Wave 1 and wave 2 are the two labelled training acquisitions. Wave 3 is the held-out probe: never trained on, never used to fit any transform, and the only acquisition on which M is measured.

**Known deviation from the frozen OASIS pipeline, recorded rather than hidden.** ds004856 does not ship skull-stripped, atlas-registered volumes, so this run uses the protocol's whole-head arm with affine alignment to a cohort template. The deviation was decided on data availability before any result existed, it is confined to preprocessing, and it is not a licence to change anything else. If the whole-head arm cannot be run as specified, the test does not run and that is what gets reported. A reader will find this deviation first, so it belongs in the locks.

**Freshness.** No modelling choice in this document was made using any Dallas result. At the time of freezing, no Dallas identity, transfer, or AUROC number had been seen by the author of this document. The panel description is drawn from the participant table, the dataset card, and the file listing. This document is frozen and hashed before the panel is scored, and the timestamp and hash are recorded where a reader can check them.

**The one property of this panel that blocks the test as written, stated here rather than discovered later.** The magnitude test needs a per-person binary class label to carry the wrong label. Dallas's participant table carries no diagnostic label. Its columns are: participant id, four age columns, sex, race, ethnicity, education years and a composite, handedness, height, weight and body mass index at two waves, MMSE at three waves, and the inter-wave intervals. There is no CDR, no diagnosis and no clinical group. MMSE at wave 1 is 26 to 30 for the eligible group. So on Dallas as it stands there is no wrong label to attach and no pull to measure, and the same is true of any AUROC that needs a positive class. This is a property of the panel, not a result, and it was found in the participant table, not in the run.

The label must therefore be fixed by the user before the test runs. Three routes, recorded with what each can certify:

- **D-1a, Dallas with sex as the label.** Runnable immediately, and it does test whether the rule predicts magnitude mechanically. It does not close the explanation block: the label is not clinical, and the claim in the block is about a wrong clinical label. It would be reported as a mechanical check beside the block, never as the magnitude result.
- **D-1b, hold the test for a labelled fresh cohort.** MIRIAD gives AD against control with about 22 controls, so at most about 22 pairs and a mechanism tolerance of 0.10 (arithmetic in section 7), which is a weak panel. ADNI gives 562 back-to-back pairs and a tolerance of 0.02, the only candidate that can certify a bound that tight, and it cannot contribute before February. OASIS-2 carries documented clinical status and repeat acquisitions, but the record already holds that it cannot be verified disjoint from OASIS-1, so it is not a fresh panel for a model developed on OASIS-1 and would be reported as its own cohort rather than as this test.
- **D-1c, a label manufactured from MMSE on Dallas.** Rejected and recorded so that it is not revived quietly. A split inside the normal range gives an AUROC with no clinical contrast, and both tests would become vacuous.

Until that decision is made, the magnitude test is not runnable and the claim stays exactly where it is.

## 6. The decision rule, stated so that it can fail

**What counts as the rule beating the baseline.** Both conditions, jointly:

1. Mean absolute error of the rule is at least 0.10 probability points lower than the baseline's: MAE_rule is at most MAE_base minus 0.10.
2. The 95 percent paired bootstrap interval on that difference, 2,000 draws over people with seed 20261212, excludes zero.

**What counts as not beating it.** Either condition failing. That includes the case where the point estimate clears 0.10 but the interval includes zero, and the case where the interval excludes zero but the margin is under 0.10.

**Why 0.10.** The record's existing bars are stated on a 10 probability point scale: the transfer threshold fixed before the run is 10 percentage points, and the mechanism test's transfer tolerance is 0.20 against an AUROC tolerance. Fixing the magnitude margin on the same scale keeps the bar in the unit the claim is stated in. It is fixed here for the first time and it cannot move after the result.

**What the claim locks at if it does not beat the baseline.** The claim locks at what is already true: the rule ranks flip risk, held-out AUC 0.815 and 0.792 on the signed similarity difference, and the tested magnitude models did not improve on a simple baseline. This would be the fourth failed magnitude attempt, and it is reported as a boundary in the same sentence form as the first three rather than as a disappointment.

**What happens if it does beat the baseline.** The magnitude is predictable within the stated margin, on this panel, under the label named in the decision. Nothing wider is claimed: not another panel, not another label, not a larger margin, not a mechanism.

**One test, once.** No second hypothesis class on this panel, no re-run under a different metric, no threshold moved afterwards. If the test is run and fails, the panel is spent for magnitude.

## 7. Second pre-registration: the heavy-smoothing mechanism test

**What the 58-pair panel could not resolve.** SM-02 was the pre-registered paired test at heavy smoothing, and it failed on the AUROC half of its own tolerance: transfer fell 0.336 with an interval of minus 0.438 to minus 0.240 on brain-interior and 0.446 with minus 0.531 to minus 0.358 on the full frame, while the panel AUROC difference was minus 0.0205 with an interval of minus 0.0672 to plus 0.0260 and minus 0.0018 with minus 0.0626 to plus 0.0596. The stated tolerance was transfer falling at least 0.20 while AUROC falls at most 0.02, judged on the upper bound of the interval. SM-03 is the design criticism that belongs with the failure: at 58 pairs the paired AUROC difference has a bootstrap half-width of about 0.03 to 0.06, so any tolerance below roughly 0.06 is straddled whatever the data show, including a true cost of zero. The rule as written could be failed by noise but could not be passed by a true result.

**The comparison, unchanged from SM-02.** Sigma 6 against sigma 0, brain-interior and full frame, the logistic readout, fits and folds held fixed, one draw matrix reused across sigmas and representations so that transfer and AUROC are paired inside each draw. Variance measured is subject sampling only; it includes neither fold assignment nor refitting.

**The pair count, and the tolerance derived from it.** The fresh panel contributes 88 people, each one paired unit, because the AUROC here is person-level and the bootstrap resamples people. Derivation, shown rather than asserted:

- At 58 units the observed half-widths on the AUROC difference were 0.047 on brain-interior and 0.061 on the full frame. Take 0.06 as the 58-unit half-width, the conservative of the two.
- A bootstrap half-width on an AUC difference scales approximately as N to the power minus one half.
- At N of 88: 0.06 times the square root of 58 over 88, which is 0.06 times 0.812, which is 0.0487.
- Rounded up to the next half-hundredth: 0.05.
- For reference by the same arithmetic: 22 units gives 0.10, 162 units gives 0.036, 562 units gives 0.019.

**The tolerance.** Transfer falls at least 0.20 and the AUROC difference falls at most 0.05, judged on the upper bound of the 95 percent paired interval, as SM-02 judged it. A true zero-cost result can pass this bound at this panel size; at 0.02 it could not. The 0.02 stays on the record as the failed attempt and is not reinterpreted. This is a new pre-registration whose only change from SM-02 is the tolerance, and the change is arithmetic on the panel size rather than a response to any result.

**If quality control removes people.** N becomes the post-control count and the tolerance is recomputed by the same arithmetic, in the run folder, before scoring. Never after.

**The same label dependency applies.** Without a per-person binary label there is no AUROC, so this test shares the D-1 decision with section 5. The tolerance is fixed now so that the bound is already on the record the moment a labelled panel is settled.

**The decision.** It passes if, on both representations, the transfer interval's upper bound is at or below minus 0.20 and the AUROC interval's upper bound is at or below 0.05. It fails otherwise. A pass on one representation and a fail on the other is reported as one pass and one fail, never averaged.

## 8. What is left undecided, and why

- **D-1, the label source for the magnitude test and for the AUROC.** Undecided because it is the user's call between three routes with different claims attached, and because Dallas's participant table carries no diagnostic label, so no route is available that both runs tonight and closes the block. Everything else in this document is fixed.
- **The MLP's optimiser settings and epoch rule.** Not recorded in the prose record, so the lock binds to the frozen code path and its run folder instead. That is a limitation of the record, not a gap in the design, and it is why the run folder must be hashed before scoring.
- **The exact post-control denominators on both panels.** They cannot be known before quality control runs. The inclusion rule and the tolerance arithmetic are fixed now, and the denominators are filled in the run folder before scoring, which is the only order that keeps the test honest.

## 9. Freeze

Frozen 06:04:44 IST on Saturday, 12 December 2026, which is 00:34:44 UTC.

The SHA-256 of this file is recorded in the covering document, together with the file name, byte size, and the Drive server timestamps of both files. A reader can download this file, compute its SHA-256, and compare. The hash covers this text exactly as written here, including this section.
