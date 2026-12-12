# results/slice_position.csv: what the columns mean

One row per slice position, 61 rows, both splits side by side. Written by
`experiments/21_reconstructions/position_curve_61.py` from the delivered linear-arm export
(sha256 `777f0d56f43276530f59df58e5cc8072229541bd426201a0bf3176afe1513586`). The arm is the
linear one; the position figure on `docs/pages/task2-slice-position.md` is the CNN
reconstruction sweep's curve at 16 positions and is not this table.

## Two levels, and they are not interchangeable

**Slice level.** `accuracy_slice_random`, `accuracy_patient_grouped` and the balanced
accuracies beside them are per-slice accuracies: one row per slice, 1,417 slices per
position in each split. This is the figure's reading. Subtracting the pair is a
slice-level difference, and it gives +0.048 at position 160.

**Subject level.** `accuracy_subject_slice_random` and `accuracy_subject_patient_grouped`
are per-subject accuracies under the rule used everywhere else in this document: mean of
per-slice probabilities within subject, then argmax. 347 subjects at every position, and
`subjects_paired` records how many of them are in both sides of the pairing.

## The paired difference

`paired_difference` is the mean over the same 347 subjects of the per-subject correctness
difference, slice-random minus patient-grouped, at that position. Because both splits carry
the same subjects at every position, it also equals the difference of the two subject-level
accuracy columns; it is **not** the difference of the slice-level columns.

`ci_low` and `ci_high` are its 95 per cent interval from a paired bootstrap over the
subjects, 2,000 draws, seed 20261212, drawn once in ascending position order.

Read from this table, the numbers section 7 quotes are: `paired_difference` +0.055 at
position 160 (0.0548), +0.147 at position 120 (0.1470), and the smallest lower bound
+0.0288 at position 158. All 61 intervals exclude zero.

## Columns

| column | meaning |
| --- | --- |
| `position` | slice index within the series, 100 to 160 |
| `slices_*`, `subjects_*` | slices and subjects at that position in each split |
| `accuracy_*`, `balanced_accuracy_*`, `mean_confidence_*` | slice level, per split |
| `accuracy_subject_*` | subject level under mean-of-softmax, per split |
| `subjects_paired` | subjects present in both splits at that position |
| `paired_difference`, `ci_low`, `ci_high` | the paired difference and its interval, subject level |
