# Frozen protocol spec — Dallas Lifespan Brain Study identity protocol (v1)

Frozen at 2026-12-12T06:18 IST, before any Dallas number was computed. Nothing below may
change after the first result exists. Deviations found necessary are reported, not applied.

## Provenance
- Data: OpenNeuro ds004856 v1.3.0, CC0, BIDS. Park et al., Sci Data 12, 846 (2025),
  doi 10.1038/s41597-025-04847-7. Dataset DOI 10.18112/openneuro.ds004856.v1.3.0.
- Protocol source: the OASIS-1 identity run on this project (cross-session identity,
  rank-1 retrieval + shuffled-label arms A/B/D, 25 seeds, readouts centroid / logistic /
  1-NN / MLP). Code reproduced from that run's audit2.py, kept verbatim where possible.

## Cohort (fixed rule, applied before any image is scored)
participants.tsv rows with AgeMRI_W1 and AgeMRI_W2 both non-null and AgeMRI_W1 >= 60,
AND a wave-1 and wave-2 T1w file present on the server, AND passing image QC below.
Expected N from the spreadsheet: 162. The realised N is whatever survives QC.

## Image QC (declared in advance; none of it uses the outcome)
A volume is excluded if any of:
  - it fails to load, or its block volume is not (44,52,44);
  - its head-mask nonzero fraction is outside [0.30, 0.80];
  - its affine-to-template NCC after refinement is < 0.70;
  - its sha256 duplicates another volume (identical scan reused).
Reported, not excluded: NCC in [0.70,0.82] (flagged "low alignment"), and multiple
T1w runs in a session (run-1 is used, by sorted filename).

## Preprocessing (the OASIS chain, held fixed)
Per volume: world-grid resample (1 mm, 176x208x176, RAS, affine from header), head mask
(intensity > 0.10 x 99.5th pct, largest component, hole-filled, background zeroed),
block-mean 4 -> (44,52,44), per-volume division by mean of nonzero voxels, 12-parameter
affine refinement to a cohort template built from the wave-1 volumes only
(NCC objective, Powell, 2 mm working grid).
Stacked: X /= mean of nonzero voxels per row, log1p, per-voxel standardisation fitted on
wave-1 rows only, PCA(120, random_state=0) fitted on wave-1 rows only, then global z-score.
No wave-2 (or wave-3) pixel enters any fitted transform.

## Why the input differs from OASIS, stated in advance
OASIS's primary input was the release's own skull-stripped, atlas-registered
T88_111 *_t88_masked_gfc volumes. ds004856 ships no lab-processed structural release, so
the closest documented arm of the same protocol is used: whole head with background
removed (the OASIS secondary feature set, "unmasked"), with the affine-to-template
alignment standing in for the release's atlas registration. No skull stripping is
attempted, because no stripping tool is available and a hand-rolled substitute would be a
new preprocessing stage rather than a held-fixed one. This is a substitution of input
preparation, not of the pipeline; it is reported as such.

## Experiments
E1 Rank-1 recovery. Gallery = wave-1 images of all N people, query = wave-2.
   Correct if the query's nearest gallery entry by cosine similarity is its own wave-1.
   Statistic: k/N, Clopper-Pearson 95% interval over people. Also ranks 1/2/3/5/10 and
   the self-match cosine margin.

E2 Identity readouts. Train on wave-1 (label = person), predict wave-2 identity.
   - 1-NN (k=1, Euclidean), 5-NN (k=5, uniform vote, sklearn tie rule), nearest class
     centroid (Euclidean), multinomial logistic (C=1.0, max_iter=2000),
     MLP (hidden 256, alpha 1e-3, max_iter=800, random_state=0).
   One result per person, accuracy with Clopper-Pearson 95% interval.
   Note recorded in advance: with one gallery image per person, nearest-centroid is
   algebraically identical to 1-NN, so the panel has four distinct readouts.

E3 Shuffled-label control, as in the OASIS run. 25 seeds, 1000..1024.
   Per seed: balanced binary labels (floor(N/2) zeros, rest ones) permuted over people,
   the same per-person label used in every arm.
   - Arm A (identity available): train on wave-1 of all N people, evaluate wave-2 of all N.
   - Arm B (identity unavailable): person-level 5-fold; each fold trains on wave-1 of the
     other folds and evaluates wave-2 of this fold; predictions pooled over folds.
   - Arm D (deranged): same folds and same training images as A, but each evaluation
     person's wave-1 label replaced by another evaluation person's label of that fold.
   Readouts: the same five. Statistics: accuracy and balanced accuracy, mean/sd over seeds,
   person-level mean accuracy with a bootstrap over people (5000 resamples, seed 7).
   Chance: 0.5 by construction (balanced labels); balanced-accuracy chance 0.5.

E4 Wave-1 vs wave-3 arm. Same three experiments restricted to people with a wave-3 T1w
   (gallery wave-1, query wave-3). Gap roughly 8 years. Reported separately, never pooled.

E5 Descriptive only, no hypothesis test: accuracy by wave-1 age band (60-69, 70-79, 80+),
   and Spearman correlation between per-person correctness and the wave-1-to-wave-2
   interval. Reported as description of this cohort, not as an effect.

## Statistics
Clopper-Pearson via scipy.stats.beta.ppf. Person-level bootstrap resamples people, never
images. No p-values are attached to the primary rate: the control is the shuffled-label
distribution, as in the OASIS run.

## Constraints
No participant is identified beyond the recovery test itself, which is reported as a rate
and as per-person correct/incorrect without names. No image or derived array leaves this
workspace. All seeds, hashes, manifests, predictions and checksums are in this folder.
