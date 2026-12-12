# README_RUN - does smoothing explain the readout?

Run of 2026-12-12. Model under test: the readout chain (24^3 from native RAW slices, 12^3
features, per-feature standardisation inside the fold, logistic C = 1.0, max_iter 3000),
not the CNN. Pre-registration written and timestamped 09:00, before any number:
`PRE_REGISTRATION_smoothing.md`.

## What the test is

The smoothing arm is the identical chain applied to images pre-smoothed with a Gaussian,
so sigma is the only thing that differs between the model and the baseline. Sigma is
fitted on one half of the people by AUROC and then everything that decides the verdict is
measured on the other half, with AUROC and transfer produced by the same script in the
same run.

## Result in one paragraph

Sigma is not identified. The fitting-half AUROC falls monotonically as sigma grows in
three of four arms, so the fit picks the smallest value in the grid, 0.5 mm, which is an
edge hit; the fourth arm picks 3.5 mm from a non-monotone curve that spans 0.003. On the
untouched half the smoothed baseline and the model are indistinguishable at every sigma in
the grid: the AUROC gap runs from -0.001 to +0.015 and the transfer gap from -0.008 to
+0.027, and at the fitted sigmas the paired intervals sit inside plus or minus 0.004
(AUROC) and plus or minus 0.013 (transfer). The readout's performance survives up to 4 mm
of smoothing, so it is carried by coarse structure. Smoothing is therefore not a competing
explanation that a well-chosen sigma could establish, because no sigma is preferred.

Two things the paper must carry with this result. The pre-registered rule's second clause
was implemented in the code with the sign reversed relative to the wording: as computed,
two arms read "smoothing explains the readout" and two "inconclusive"; read against the
wording, all four are inconclusive because the model is ahead by 0.0001 to 0.0026 in three
of them. Both readings are in `out/smoothing.json` (`verdict` field) and both are reported.
And the smoothing arm shares the model's entire architecture, so the test can show that the
model does not need fine detail; it cannot show that a smoothing-only classifier would
reproduce the model.

## Sigma in physical units

The kernel is 2D in-plane (primary) and 3D isotropic (secondary). The slice is the plane at
fixed position along the A-P axis of the release volume, so its in-plane spacings are
1.25 mm across rows and 1.00 mm along columns. The grid is 0.5, 1.0, 1.5, 2.0, 2.5, 3.0,
3.5, 4.0 mm, fixed before the run; at 0.5 mm that is 0.40 x 0.50 pixels, at 4.0 mm 3.20 x
4.00 pixels.

## Files

| file | what it is |
|---|---|
| `PRE_REGISTRATION_smoothing.md` | thresholds, grid, decision rule, written before the run |
| `code/smoothing_run.py` | the sweep and the test, exactly as it ran; one output file, no switch emits AUROC without transfer |
| `code/cache_slices.py` | builds the native-slice cache (slices, interior mask, crop box) from the release discs |
| `code/write_folds.py` | materialises the fold assignment from the same seed, verified against the counts in the run's JSON |
| `code/regenerate_smoothing.sh` | end-to-end rebuild and re-run in an empty directory, then checksum verification |
| `inputs/manifest_routeA_162.csv` | the 162-person Route A panel |
| `inputs/oasis_cdr.csv`, `inputs/oasis_cross-sectional.xlsx` | the release workbook and its parsed CDR column, the source of the AUROC arm's labels |
| `inputs/disc_sha256.txt` | sha256 of the 12 release discs |
| `inputs/cache_sha256.txt` | sha256 of all 706 cached acquisitions the run consumed |
| `out/smoothing.json` | every sigma row for both kernels and both representations: fitted-half and untouched-half AUROC, transfer, per-person held-out scores and movements, and the verdicts |
| `out/folds_smoothing.csv` | for every subject, arm and role (fitting or untouched) |
| `out/smoothing.log` | stdout of the run |
| `out/checksums.sha256` | sha256 of every file in the package |

## Claim rows

The block's requirement this backs: smoothing tested on untouched people, transfer and
AUROC measured together, a paired interval against a pre-stated tolerance, and sigma in
millimetres with the resolution and the kernel's dimensionality stated. The rows to quote:

| quantity | value |
|---|---|
| fitted sigma, 2D interior / 2D full | 0.5 mm (edge) / 0.5 mm (edge) |
| fitted sigma, 3D interior / 3D full | 0.5 mm (edge) / 3.5 mm |
| untouched AUROC, model vs smoothed at the fitted sigma, 2D interior | 0.6221 vs 0.6221, diff -0.0001 [-0.0034, +0.0034] |
| untouched AUROC, 2D full | 0.6117 vs 0.6119, diff +0.0002 [-0.0024, +0.0026] |
| untouched transfer, 2D interior | 0.452 vs 0.449, diff -0.0025 [-0.0073, +0.0020] |
| untouched transfer, 2D full | 0.418 vs 0.415, diff -0.0026 [-0.0126, +0.0066] |
| fitted-half values beside each of the above | in `out/smoothing.json`, `*_fitted_half` fields, and in the report sent with this package |
| AUROC and transfer gap at every sigma | `out/smoothing.json`, `modes.2d[*]` and `modes.3d[*]` |

## Can it be re-run from this package alone, in a fresh directory?

Yes, with the same single external dependency as the other packages: the 12 release discs,
18 GB, pinned by sha256 and fetched by `code/regenerate_smoothing.sh`, which then rebuilds
the 706-acquisition cache, verifies it against `inputs/cache_sha256.txt`, reruns the sweep
and compares the outputs against `out/checksums.sha256`. Everything else is inside the
package. The run is deterministic: seed 0, no other randomness.

The checksum-verification half of that script was exercised on this machine (the cache was
rebuilt and its hashes checked); the full empty-directory pass is what the next report
covers.

## Known limits, named rather than buried

- Edge hit on the sigma fit in three of four arms: the estimate is not bracketed and the
  grid was not extended, per the pre-registration.
- The decision rule's second clause is implemented with the opposite sign in the code. Both
  readings are reported.
- The interior arm's fitted-half AUROC is 0.5436, barely above chance, against 0.6221
  untouched; the interior readout is the unstable one, as the pipeline test also showed.
- The comparator shares the model's architecture (see the result paragraph).
