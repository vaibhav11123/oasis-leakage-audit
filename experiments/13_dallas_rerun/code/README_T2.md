# T2 arms — results (separate from the frozen T1 protocol)

Spec frozen and hashed 2026-12-12T06:24:26 IST (SPEC_T2.md) before any T2 number. T1 protocol untouched.

OpenNeuro ds004856 v1.3.0 (CC0). Park et al., Sci Data 12, 846 (2025), doi 10.1038/s41597-025-04847-7. Dataset DOI 10.18112/openneuro.ds004856.v1.3.0.

## QC gate (declared before the run)

248 T2w volumes (162 wave 1, 86 wave 3), all through the frozen chain. Zero excluded: nonzero fraction 0.452-0.573; affine-to-template NCC 0.741-0.987, median 0.900.

## Arm 2 — T1 gallery vs T2 query, same visit (162 people)

| readout | 2P correct/162 | 2P rate | CP 95% | 2S correct/162 | 2S rate | CP 95% |
|---|---|---|---|---|---|---|
| centroid | 9 | 0.0556 | [0.026, 0.103] | 6 | 0.0370 | [0.014, 0.079] |
| logreg | 10 | 0.0617 | [0.030, 0.111] | 8 | 0.0494 | [0.022, 0.095] |
| knn1 | 9 | 0.0556 | [0.026, 0.103] | 6 | 0.0370 | [0.014, 0.079] |
| knn5 | 5 | 0.0309 | [0.010, 0.071] | 4 | 0.0247 | [0.007, 0.062] |
| mlp | 7 | 0.0432 | [0.018, 0.087] | 9 | 0.0556 | [0.026, 0.103] |

rank-1 recovery: 2P 10/162 = 0.0617 [0.030, 0.111]; 2S 9/162 = 0.0556 [0.026, 0.103]. Chance 1/162 = 0.0062.
Median rank 2P 60, 2S 50; inside the top 10: 32 and 36.

Shuffled-label control (25 seeds):

| readout | 2P A | 2P B | 2P D | 2S A | 2S B | 2S D |
|---|---|---|---|---|---|---|
| centroid | 0.518 | 0.491 | 0.492 | 0.524 | 0.479 | 0.499 |
| logreg | 0.513 | 0.489 | 0.503 | 0.514 | 0.479 | 0.497 |
| knn1 | 0.516 | 0.486 | 0.495 | 0.519 | 0.495 | 0.500 |
| knn5 | 0.518 | 0.486 | 0.484 | 0.511 | 0.500 | 0.500 |
| mlp | 0.514 | 0.487 | 0.495 | 0.524 | 0.478 | 0.498 |

## Arm 1 — T2 gallery vs T2 query, eight years (86 people, 85 components)

| readout | correct/86 | rate | CP 95% |
|---|---|---|---|
| centroid | 35 | 0.4070 | [0.302, 0.518] |
| logreg | 35 | 0.4070 | [0.302, 0.518] |
| knn1 | 35 | 0.4070 | [0.302, 0.518] |
| knn5 | 10 | 0.1163 | [0.057, 0.203] |
| mlp | 34 | 0.3953 | [0.292, 0.507] |

rank-1 recovery 35/86 = 0.4070 [0.302, 0.518], chance 1/86 = 0.0116, median rank 2, 65 of 86 inside the top 10.

Shuffled-label control: centroid A 0.656 B 0.493 D 0.501 ; logreg A 0.656 B 0.491 D 0.494 ; knn1 A 0.690 B 0.499 D 0.496 ; knn5 A 0.623 B 0.479 D 0.507 ; mlp A 0.666 B 0.491 D 0.499

## Matched-size comparison (derived from frozen T1 features; no frozen number changed)

Arm 1 has an 86-person gallery, so its rate is not directly comparable to the 162-person T1 number. Restricting the frozen T1 features to the same 86 people:

- T1 wave 1 vs wave 3 (eight years), 86 people: 29/86 = 0.3372 [0.239, 0.447], median rank 7.
- T1 wave 1 vs wave 2 (four years), 86 people: 35/86 = 0.4070 [0.302, 0.518], median rank 3.

So at matched gallery size and matched people, T2 across eight years (0.4070) equals T1 across four years (0.4070) and exceeds T1 across eight years (0.3372) on the same 86 people. T2 is not a weaker carrier of identity; the contrast change in arm 2 is what destroys it.

## Deviations and their reasons

- Arm 1 runs at 85 PCA components, not 120: an 86-row gallery cannot supply 120. Declared in SPEC_T2.md and here.
- The 120 PCA scores are standardised on gallery rows only, not over all rows as the OASIS chain did. The spec forbids query pixels entering any fitted transform, so gallery-only is what its own constraint requires. Applied to both T2 arms equally.
- The T1 transform used for arm 2 was rebuilt by replay and verified against the frozen Z: max absolute difference 2.38e-06.

## Files

inputs/manifest_t2.csv (sha256, size, QC per volume), results/T2_arm1.json, T2_arm2_2P.json, T2_arm2_2S.json, matched86.json, prep_t2_meta.json, reg_qc_t2.jsonl, predictions/preds_arm1.npy, preds_arm2_2P.npy, preds_arm2_2S.npy, code/extract1_t2.py, extract2_t2.py, prep_t2.py, exp_t2.py, matched.py, SPEC_T2.md, STATE_T2.md.

## Verified acquisition fact that bears on both eight-year arms

The dataset's own citation, Park et al., Sci Data 12, 846 (2025), doi 10.1038/s41597-025-04847-7
(https://www.nature.com/articles/s41597-025-04847-7), MRI Data acquisition section: waves 1 and 2
were scanned on a single 3 T Philips Achieva at UT Southwestern; "at epoch 3, a newer 3 T Achieva
scanner at UTSW was used with the same imaging parameters, though the original 8-channel head coil
was retained for use with the new scanner, for consistency."

So every wave-1-versus-wave-3 arm in this run folder crosses a scanner change as well as an
eight-year gap: T1 29/88 = 0.330 and T2 35/86 = 0.407. Both were computed before this was checked,
and neither is changed. What it adds is that the within-modality signal survives a change of
physical scanner with the same model, parameters and coil, which is a stronger statement than
surviving an eight-year gap alone, and it makes the contrast result sharper: identity here
tolerates a new scanner but not a new contrast.
