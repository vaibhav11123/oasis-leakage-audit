# Sealed linear mask control, executed 2026-12-13

Protocol: docs/pre-registration/pre-registration-probe-mask-control-2026-12-12.md (body sha256
63e3afdb...). Executed against E15's per-slice dump, not a fresh extraction.

## Input
- `feat258_compact.npz`, 15,734,713 B, sha256 24bdf5b28e7e253e601ea0795ae805add0b10002d286da4fd482c3a719f3c1df.
  px (86,437 x 256) uint8 plus mean and std; the matrix is `concat(px/255, mean, std)`.
- `class_by_subject.csv`, 347 rows. Label definition used: **class_folder**, because it covers all
  347 in the export's own four classes while `cdr` is documented for 200 and blank for 147;
  using `cdr` would pool undocumented subjects into CDR 0.
- Rows are the sorted file list; labels are joined on subject, never on row position.

## Design as run
Multinomial logistic regression, 258 features, L2 1e-3, five folds at seed 20261212 drawn on
subjects and asserted group-disjoint before any fit. Attribution = weight x input per cell for the
predicted class, intercept excluded; mask = the 64 highest of 256 cells, row-major tie break. Own
mask, donor mask (seed-13 derangement of ascending subject ids, matched slice quantile), and 100
uniform masks of the same area as the null floor. Zero fill and blur fill (Gaussian sigma 2 cells
from the unmasked slice). Effect = unperturbed minus masked margin.

**Resampling unit: the participant**, as the seal names it. Effects are averaged within subject and
subjects are resampled, 1,000 draws, seed 20261212; every slice of a chosen subject stays together.

## Result: MIXED
| fill | own | donor | own - donor | 95% interval (subjects) | random-mask 97.5th pct |
| --- | --- | --- | --- | --- | --- |
| zero | 0.7559 | 0.7522 | +0.00372 | [+0.00138, +0.00642] | 1.2719 |
| blur | 0.6277 | 0.3911 | +0.23653 | [+0.19700, +0.27710] | 0.7785 |

Both intervals exclude zero in the own-greater direction; neither own-mask effect clears the
random-mask floor. That is section 7's third branch: both numbers reported, no claim either way.
The sentence for the write-up: the mask carries some information but not more than an arbitrary
mask of the same area does, so the heatmaps carry no attribution claim.

A first pass resampled slices rather than subjects; its intervals are narrower and it is superseded,
shipped only as `results/sealed_out_slice_level_superseded.json`.

## Deviations, recorded not smoothed
1. The sealed text does not name the control class for a four-class model. Implemented as positive =
   the slice's predicted class, control = non_demented, or very_mild when the prediction is
   non_demented.
2. The mask-defining weights come from a refit on all data; the unperturbed margin comes from the
   out-of-fold probabilities. The sealed text does not separate the two fits.

## Panel
347 participants with a predicted class and a donor, above the 300 section 10 requires.
