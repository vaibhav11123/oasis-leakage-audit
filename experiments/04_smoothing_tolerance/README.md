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
| `exp4.py` | the 58-pair crossover arms from the wrong-label run: both-correct, both-wrong, A-wrong, B-wrong, unrelated-swap, over five readouts; writes `scores_crossover.csv` | the substrate 05's rules are fitted on |
| `export.py` | the per-subject Route A export, not shipped | the export |
| `README_export.md` | the Route A export's own README, as delivered | it records that the two file names it was asked to match are not its files, and gives its own |

## Where these files came from

| file | bundle it arrived in |
| --- | --- |
| `extract.py`, `analyze.py`, `route_a.py`, `boot.py`, `export.py`, `README_export.md` | the Route A export tar, delivered with its own README |
| `exp4.py` | the wrong-label and crossover bundle, the same one that carried 03's scripts |
| `README.md` | written for this repository |

The pure crossover source, which produced the sigma sweep inside `analyze.py`, is a
separate bundle that has not arrived. When it does, its files join the first row of this
table and nothing already here is replaced without an entry in `CHANGES.md`.

## Seeds and resampling

Blur grid 0, 4 and 6 for the pre-registered paired tests; the sigma 8 endpoints in V01
and V02 come from the same `analyze.py` with `--blur 0,8`, whose result files were not
part of the delivery. Bootstrap: `default_rng(1)`, 2,000 draws, in both `boot.py`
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
