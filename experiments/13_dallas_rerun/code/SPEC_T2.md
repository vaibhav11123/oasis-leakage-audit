# Frozen protocol spec — Dallas T2 arms (v1), separate from the T1 protocol

Frozen and hashed at 2026-12-12T06:25 IST, before any T2 number was computed. The T1 run
(SPEC.md, dallas_identity_v1) is untouched and is not recomputed. Nothing here is merged
into it: these are two additional arms with their own results files.

Data, citation, constraints: as SPEC.md. OpenNeuro ds004856 v1.3.0, CC0. Park et al.,
Sci Data 12, 846 (2025), doi 10.1038/s41597-025-04847-7; dataset DOI
10.18112/openneuro.ds004856.v1.3.0.

## Why these arms exist
The T1 result (49/162 rank-1 across a four-year gap) cannot say whether identity rides on
anatomy or on the acquisition's contrast, because both images were T1. Arm 2 removes the
contrast and keeps the visit: T1 gallery, T2 query, same session. Arm 1 changes the
interval and keeps the contrast: T2 gallery, T2 query, eight years apart.

## Cohort, fixed before the run
From the same 162 people as the T1 protocol (AgeMRI_W1 >= 60, wave-1 and wave-2 T1w
present, T1 QC passed; 162 realised, 0 excluded).
- Arm 1 (T2 across eight years): people with a T2w at wave 1 and at wave 3. Available: 86.
  Realised N is whatever survives the QC gate below.
- Arm 2 (T1 against T2 at wave 1): all 162. Gallery is the same wave-1 T1 images the T1
  protocol used; query is the wave-1 T2w.

## QC gate (declared in advance, no outcome used)
Identical to the T1 gate, applied to T2 volumes: nonzero fraction inside [0.30, 0.80];
affine-to-T2-template NCC after refinement >= 0.70; no duplicate sha256; run-1 by sorted
filename where a session has two runs (5 such sessions).

## Preprocessing (the frozen chain, applied to T2)
World-grid resample (1 mm, 176x208x176, RAS), head mask (intensity > 0.10 x 99.5th pct,
largest component, hole-filled, background zeroed), block-mean 4 -> (44,52,44),
per-volume division by the mean of nonzero voxels, 12-parameter affine refinement to a
template built from the wave-1 volumes **of that same modality**, Powell on NCC.
Downstream, exactly as frozen: X /= mean of nonzero per row, log1p, per-voxel
standardisation fitted on gallery rows only, PCA(120, random_state=0) fitted on gallery
rows only, global z-score.
Arm 1 gallery = T2 wave 1 (T2 template, T2 fit). Arm 2 gallery = T1 wave 1 (T1 template,
T1 fit, the frozen T1 features); T2 wave-1 query volumes are refined to the T2 template and
then projected into the T1-fitted standardisation and PCA. No query pixel of any arm enters
any fitted transform.

## Arm 2, declared in advance: the contrast mismatch
Projecting a T2 volume into a T1-fitted space carries a systematic global intensity offset,
which can produce a null that is an artefact of contrast rather than of anatomy. Two
readouts are therefore declared now, both reported, neither replacing the other:
- 2P (primary): frozen chain, T2 projected into the T1-fitted standardisation and PCA.
- 2S (secondary, declared): identical, except the 120 PCA scores are standardised per
  modality (each modality's score matrix centred and scaled by its own mean and sd, no
  labels, no outcome). This removes the global scale/offset mismatch and keeps anatomy.
If 2P is at chance and 2S is above it, the honest reading is that the frozen chain cannot
carry a contrast change and that identity is reachable across contrast only after
per-modality alignment. Both numbers are reported either way.

## Experiments (per arm)
E1 Rank-1 recovery by cosine, one result per person, Clopper-Pearson 95% interval, chance
   1/N. Also median rank and the top-10 count.
E2 Identity readouts as frozen: 1-NN, 5-NN, nearest centroid, multinomial logistic
   (C=1.0, max_iter=2000), MLP-256 (alpha 1e-3, max_iter=800, random_state=0).
E3 Shuffled-label control exactly as frozen: 25 seeds 1000-1024, balanced binary labels
   permuted over people, arm A (train on gallery of all N), arm B (person-level 5-fold),
   deranged control, same five readouts, accuracy and balanced accuracy.

## Reporting
Each arm reported separately with its own N, interval and chance. The T1 numbers are not
recomputed, restated as anything other than the frozen values, or adjusted. Anything that
comes out against the identity claim is reported in the same table as everything else.
