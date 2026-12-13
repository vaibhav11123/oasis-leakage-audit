# 04 Smoothing tolerance: can the cue be weakened without destroying the representation

**Paper:** section 4, from "Whether the cue can be weakened" to the end of the section.
**Claim rows:** V01-V06, N25, N40, N41.

## Scripts

| script | what it produces | paper name |
| --- | --- | --- |
| `extract.py` | the Kaggle JPEG slices to 24^3 float16 volumes in three representations (full, interior, aligned); deterministic, no randomness | the input to everything below |
| `analyze.py` | the measurement: wrong-label transfer (arm 11 against arm 00) and unseen-person AUROC, per representation, resolution and readout, with an optional Gaussian blur sweep (`--blur`) | V01, V02 (sigma 8 endpoints), the machinery behind V03-V06 |
| `boot.py` | the paired bootstrap on the 58 matched pairs, sigma 6 primary and sigma 4 secondary: transfer and the panel AUROC recomputed inside the same resample, fits and folds held fixed | V03, V04, N25 (58-pair baseline AUROC) |
| `route_a.py` | the same measurement on the 81-pair widened panel, positive class CDR 0.5 or worse, blur 0, 4 and 6, paired bootstrap over the pairs | V05, V06, N40, N41 (81-pair baseline AUROC) |
| `crossover.py` | the two-by-two crossover table: cells 00, 10, 01 and 11, the excess over the 00 baseline, the interaction S11 - S10 - S01 + S00 with a paired bootstrap over matched pairs, the A/B asymmetry S10 - S01, and the unrelated-swap conflict control | the crossover table the sigma work is built on |
| `donor.py` | the donor arm in leave-one-person-out form: the person's own two acquisitions removed and nothing added, reporting the flip rate and mean confidence next to the in-training numbers | the donor arm, N26 and N37 |
| `NOTES_tolerance.md` | the tolerance arithmetic: measured half-widths at 58 and 81 pairs, the sqrt scaling check, and the pair counts each tolerance would need | the 0.02 and 0.045 bars in V03-V06 and N40 |
| `exp4.py` | the 58-pair crossover arms from the wrong-label run: both-correct, both-wrong, A-wrong, B-wrong, unrelated-swap, over five readouts; writes `scores_crossover.csv` | the substrate 05's rules are fitted on |
| `export.py` | the per-subject Route A export, not shipped | the export |
| `README_export.md` | the Route A export's own README, as delivered | it records that the two file names it was asked to match are not its files, and gives its own |

## Where these files came from

| file | bundle it arrived in |
| --- | --- |
| `extract.py`, `analyze.py`, `route_a.py`, `boot.py`, `export.py`, `README_export.md` | the Route A export tar, delivered with its own README |
| `crossover.py`, `donor.py`, `NOTES_tolerance.md` | the crossover source, which arrived later as individual files |
| `exp4.py` | the wrong-label and crossover bundle, the same one that carried 03's scripts |
| `README.md` | written for this repository |

`boot.py` and `route_a.py` arrived twice: once in the export tar and once as individual
files. The two copies are identical apart from the data-root substitution recorded in
`CHANGES.md`, and the copy here is the export tar's, which is the one that was checked
first.

## Dependencies a reader will hit at once

- Every script here imports `analyze.py` as a module, from its own directory. `analyze.py`
  must stay beside them, and it does.
- `route_a.py` imports `auc` from `boot.py`, so `boot.py` must sit in the same directory as
  `route_a.py`. It does.
- `experiments/05_magnitude/magnitude.py` is not imported by anything here, and nothing here needs to
  be beside it.

## Seeds and resampling

Blur grid 0, 4 and 6 for the pre-registered paired tests; the sigma 8 endpoints in V01
and V02 come from the same `analyze.py` with `--blur 0,8`, whose result files were not
part of the delivery.

**The blur unit, which the paper does not state and this directory did not either.**
`analyze.py:50` applies `gaussian_filter(v, blur, mode='nearest')` inside `downsample()`,
called on the volume at line 153 after it has already been built at 24 cubed
(`extract.py:26 RES = 24`, `analyze.py:29 NAT = 24`), and no spacing is passed or divided
out. **Sigma is therefore in voxels of the 24-cubed representation, not millimetres.** One
voxel is a twenty-fourth of the in-plane field that representation covers: the whole frame
for `full`, the acquisition-level interior crop for `interior`, and a head-relative window
of side about 2.6r for `aligned`. So sigma 4 is one sixth of the frame width. In
millimetres that is **an estimate from the resize geometry, not a measurement and not
something the tree records**: at the release's in-plane spacings (1.25 mm rows, 1.00 mm
columns) and a 256-pixel frame, one voxel is about 10.7 to 13.3 mm and sigma 4 lands near
43 to 53 mm for `full`; the crops are narrower, around 6 to 8 mm per voxel, putting sigma 4
near 25 to 32 mm. Nobody should quote those figures as if they were recorded. What is
recorded is the unit, and the unit is voxels of the 24-cubed grid.

Bootstrap: `default_rng(1)`, 2,000 draws, in both `boot.py`
(58 pairs) and `route_a.py` (81 pairs); the folds are the fixed patient-grouped
5-fold partition and are not resampled. Unseen-person AUROC is computed from those
fixed out-of-fold predictions, so the bootstrap captures subject sampling only.

## Inputs

`$OASIS_AUDIT_DATA_ROOT/kaggle/Data` (the JPEG tree: 86,437 slices, 1,417
acquisitions, 347 subjects) and `$OASIS_AUDIT_DATA_ROOT/crossover/vol` (the 24^3
volumes `extract.py` writes). The JPEG export is public; the volumes are derived and
are not shipped. `wrong_label/` supplies the 58-pair arm's features for `exp4.py`.

## The tolerance the paper tests

0.045 was fixed before the widened panel ran, and 0.02 before the narrow one. The
paper's reading is that the 0.02 tolerance could not be resolved at 58 pairs and that
the 81-pair panel certifies 0.045, with brain-interior as the primary reading. Both
outcomes are reported in `claim_table.csv` and neither is withdrawn.
