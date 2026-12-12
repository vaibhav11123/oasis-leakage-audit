# Dallas Lifespan Brain Study - identity protocol run (v1)

OpenNeuro ds004856 v1.3.0 (CC0). Park et al., Sci Data 12, 846 (2025), doi 10.1038/s41597-025-04847-7.
Dataset DOI 10.18112/openneuro.ds004856.v1.3.0. Protocol: the OASIS-1 identity run, held fixed; see SPEC.md (frozen before any number was computed).

## Headline

- Cohort after QC: **162 people** with wave-1 and wave-2 T1w, aged 60 to 89 at wave 1.
- Rank-1 recovery, wave 1 gallery vs wave 2 query: **49/162 = 0.3025**, Clopper-Pearson 95% [0.2329, 0.3795]. Chance 1/162 = 0.0062.
- Wave 1 vs wave 3 (88 people, gap about 8 years): **29/88 = 0.3295** [0.2330, 0.4379]. Chance 1/88.
- Shuffled-label control: arm A above chance, arm B and the deranged arm at chance, in every readout and both arms.

## Identity readouts (train wave-1, predict wave-2 identity)

| readout | correct | n | accuracy | CP 95% |
|---|---|---|---|---|
| knn1 | 32 | 162 | 0.1975 | [0.139, 0.267] |
| knn5 | 17 | 162 | 0.1049 | [0.062, 0.163] |
| centroid | 32 | 162 | 0.1975 | [0.139, 0.267] |
| logreg | 52 | 162 | 0.3210 | [0.250, 0.399] |
| mlp | 51 | 162 | 0.3148 | [0.244, 0.392] |

| readout | w1->w3 correct | n | accuracy | CP 95% |
|---|---|---|---|---|
| knn1 | 20 | 88 | 0.2273 | [0.145, 0.329] |
| knn5 | 6 | 88 | 0.0682 | [0.025, 0.143] |
| centroid | 20 | 88 | 0.2273 | [0.145, 0.329] |
| logreg | 28 | 88 | 0.3182 | [0.223, 0.426] |
| mlp | 28 | 88 | 0.3182 | [0.223, 0.426] |

Note: with one gallery image per person, nearest-centroid is algebraically identical to 1-NN. knn1 and centroid differ here only because knn1 is Euclidean while rank-1 uses cosine.

## Shuffled-label control, wave 1 vs wave 2 (25 seeds 1000-1024)

| readout | arm A acc | arm B acc | deranged acc | A-B |
|---|---|---|---|---|
| centroid | 0.566 +- 0.048 | 0.495 +- 0.052 | 0.503 +- 0.048 | +0.071 |
| logreg | 0.604 +- 0.042 | 0.500 +- 0.042 | 0.498 +- 0.037 | +0.104 |
| knn1 | 0.591 +- 0.031 | 0.489 +- 0.040 | 0.490 +- 0.043 | +0.102 |
| knn5 | 0.565 +- 0.035 | 0.487 +- 0.039 | 0.494 +- 0.044 | +0.078 |
| mlp | 0.629 +- 0.039 | 0.489 +- 0.043 | 0.491 +- 0.035 | +0.140 |

## Shuffled-label control, wave 1 vs wave 3 (25 seeds 1000-1024)

| readout | arm A acc | arm B acc | deranged acc | A-B |
|---|---|---|---|---|
| centroid | 0.540 +- 0.054 | 0.484 +- 0.048 | 0.485 +- 0.054 | +0.056 |
| logreg | 0.578 +- 0.042 | 0.482 +- 0.052 | 0.491 +- 0.047 | +0.095 |
| knn1 | 0.591 +- 0.040 | 0.476 +- 0.050 | 0.490 +- 0.039 | +0.115 |
| knn5 | 0.555 +- 0.055 | 0.481 +- 0.048 | 0.491 +- 0.044 | +0.074 |
| mlp | 0.592 +- 0.048 | 0.481 +- 0.056 | 0.483 +- 0.033 | +0.111 |

## Descriptives

- w1w2: same-person cosine 0.4336, different-person 0.1679, median rank 6, 91 of 162 inside the top 10. Age bands: 60-69 n=68 rate 0.294, 70-79 n=68 rate 0.279, 80-99 n=26 rate 0.385. Gap vs rank Spearman rho 0.015 (p 0.854).
- w1w3: same-person cosine 0.3621, different-person 0.1600, median rank 9, 45 of 88 inside the top 10. Age bands: 60-69 n=45 rate 0.422, 70-79 n=32 rate 0.281, 80-99 n=11 rate 0.091. Gap vs rank Spearman rho 0.076 (p 0.479).

## Files

- SPEC.md: frozen protocol, hashed at 2026-12-12T06:17 IST before the first number.
- inputs/: participants.tsv, keys.tsv (S3 inventory), manifest.csv (412 volumes with sha256, size, QC metrics).
- code/: extract1.py (resample+mask+block), extract2.py (template+affine refine), prep.py (QC gate+PCA120), exp_e1e2.py, exp_e3.py, exp_e5.py, common.py.
- results/: all JSON/CSV outputs. predictions/: per-person identity predictions and the wave-1 template.
- checksums.sha256, regenerate.sh, commands.log.

## Post-hoc controls (added after the frozen run; they do not change any frozen number)

These were run at 06:23 IST, after the primary results existed, and are labelled post hoc. They bound the interpretation of the primary rate; they are not part of the frozen protocol and nothing in the frozen pipeline was changed.

- Intensity-histogram-only control: each volume reduced to a 64-bin intensity histogram plus its nonzero fraction, so no spatial information at all. Rank-1 13/162 = 0.0802, CP [0.043, 0.133], against chance 0.0062. The identity signal is therefore mostly spatial anatomy, not global intensity composition; the residual above chance in histogram alone says tissue composition carries a little identity.
- PC-count sensitivity on a 324-row recomputation (wave 1 and wave 2 only, so the global z-score is taken over a different row set and the 120-PC row reads 0.2901 rather than the frozen 0.3025): 30 PCs: 0.1481, 60 PCs: 0.2346, 120 PCs: 0.2901, 160 PCs: 0.3457. Rank-1 rises monotonically with components up to 160, the maximum a 162-row fit allows, so 120 was not overfitting the gallery; the frozen number is conservative rather than flattering.

## Verified acquisition fact (added after the frozen run; no number changed)

Park et al., Sci Data 12, 846 (2025), doi 10.1038/s41597-025-04847-7,
https://www.nature.com/articles/s41597-025-04847-7, MRI Data acquisition: waves 1 and 2 on a single
3 T Philips Achieva at UT Southwestern; at wave 3 "a newer 3 T Achieva scanner at UTSW was used with
the same imaging parameters, though the original 8-channel head coil was retained". The wave-1-versus-
wave-3 arm (29/88) therefore crosses a scanner change as well as an eight-year gap. The caveat
sentence for the primary result describes waves 1 and 2 only and is unaffected.
