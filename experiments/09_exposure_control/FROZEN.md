# Exposure-bridge experiment: frozen spec (written before any fit, 2026-12-12 05:27 IST)

## Question
Does same-person exposure in training produce the same per-class error pattern that the
leakage audit observed between its image-random and patient-grouped splits, holding the
evaluation panel and the training budget fixed?

## Data
Kaggle `ninadaithal/imagesoasis`, downloaded whole (1,322,017,985 bytes). Verified:
86,437 JPEGs, 347 subjects (OAS1_XXXX), classes Non Demented 67,222 / Very mild 13,725 /
Mild 5,002 / Moderate 488, subjects per class 266 / 58 / 21 / 2. 366 MR sessions;
19 subjects carry an MR2 second acquisition, all Non Demented (4,636 images).

## Sampling
Every 4th slice within each (subject, session) sorted by slice index -> 21,622 images
(audit's sample scale was 22,672). 64x64 grayscale, pixel/255.

## Folds
Subject-level 5-fold, stratified by class, seed 2026. Identical in both arms.
Panel (held-out subjects) per fold: 70/70/69/69/69.

## Evaluation set (fixed, identical in both arms)
20% of each panel subject's sampled slices, drawn once per fold (seed 4242), never used in
any training set, no transform fitted on it. Total 4,251 images.

## Arm A (exposed)
Train = panel subjects' remaining 80% slices (with their recorded labels) + training-only
subjects' slices, capped per class at 80% of that class's sampled images. 17,298 images.

## Arm B (unexposed, matched)
Train = training-only subjects' slices only, same count and same per-class composition as
arm A, slice-index matched (evenly spaced draw from the sorted training-only pool).
Where the training-only pool of a class is exhausted, arm B is smaller by exactly that
shortfall (max 1.2%, folds reported).

## Model (frozen, from the audit's rebuild spec)
64x64x1 input; Conv(1->16,3x3,pad1)+BN+ReLU+MaxPool2 -> Conv(16->32)+BN+ReLU+MaxPool2 ->
Conv(32->64)+BN+ReLU+MaxPool2 -> global average pool -> Linear(64->4). Adam lr 1e-3,
batch 64, 3 epochs, cross-entropy (unweighted), no pretrained weights, torch seed 1234,
batch order seed 1000+fold (identical across arms).

## Scoring
Per-slice softmax -> per-subject mean over its evaluation slices -> argmax.
Subject-level accuracy, balanced accuracy (mean of 4 per-class recalls), per-class recalls.
Slice-level recalls reported as a secondary readout. Pooled out-of-fold over 347 subjects.
Paired A-B difference with 1000-resample subject-level bootstrap (seed 7), percentile 95% CI.
