# README_RUN - pre-registered cross-person magnitude test

Package assembled 2026-12-12 07:21 IST. This is the run the parent asked to be packaged so
the paper's predictive claim rows are backed by code rather than by a result.

## What the test is

Fit `m_i` on `s_i` in one half of the Route A panel and predict `m_i` for the other half.
Split by pair, so both members of a matched pair stay together and the 81/81 class balance
holds in both halves. Nothing from the held-out half enters the fit, including the
standardisation statistics. Thresholds were fixed before the run and are in
`PRE_REGISTRATION_predictive.md` (pass: out-of-sample R squared at least 0.05 in both
directions, bootstrap lower bound above zero in both, MAE below the training-mean baseline
in both; fail: R squared at or below zero in either direction).

**Result: it fails.** Full-frame arms sit at or below zero in direction 1 and just above it
in direction 2, with the median over 20 alternative pair-level splits negative. The
brain-interior arms are not evaluable as a linear relation, because at 80 training people
the logistic fit saturates, the training-half movement becomes nearly constant and the
fitted slope explodes.

## Files

| file | what it is |
|---|---|
| `code/predictive.py` | the script that computed the test, exactly as it ran. Self-contained: numpy and scikit-learn only. Reads the export features and the RAW feature npz files, writes `predictive.json`, `folds.csv`, `predictions_oos.csv` |
| `code/extract_raw.py` | builds the 24^3 features from the release's native RAW voxels (both intensity rules) |
| `code/driver.py` | drives `extract_raw.py` across the 12 release discs, hash-verifying each and dropping it afterwards |
| `code/regenerate_predictive.sh` | end-to-end rebuild and re-run in a fresh directory: downloads the 12 discs, verifies their sha256, rebuilds the RAW features, reruns the test, compares every output against `out/checksums.sha256` |
| `PRE_REGISTRATION_predictive.md` | the thresholds, written at 07:10 IST before any number existed |
| `inputs/manifest_routeA_162.csv` | the 162-person panel: subject, class, label, pair id, which acquisition is A, B and held out, number of repeats |
| `inputs/features_12cubed_routeA.npz` | the producer's frozen 12^3 features for the export, shape (162, 4, 1728), axis 1 in the order A, B, E, mpr-3, plus `subj`, `label`, `pair`, `spare_ok` |
| `inputs/disc_sha256.txt` | sha256 of the 12 OASIS-1 cross-sectional release discs the RAW arms are built from |
| `inputs/volraw_sha256.txt` | sha256 of the 633 RAW feature files the run consumed, so a rebuild can be checked against exactly these |
| `out/predictive.json` | every metric: both directions of the primary split, bootstrap intervals, and the 20 alternative splits |
| `out/folds.csv` | the fold assignments: for every split seed and every person, train or test. This is what makes the split auditable rather than implied by a seed |
| `out/predictions_oos.csv` | the per-person held-out predictions: subject, s, m, model prediction, baseline prediction, for all six arms and both directions of the primary split |
| `out/run.log` | stdout of the run that produced the files above |
| `out/checksums.sha256` | sha256 of every file in this package |

## Claim rows

The paper's rows are F01 to F10. I do not have the paper's row definitions, so this is a
proposed numbering by arm and direction; the values are what backs them. Six arms times two
directions is twelve numbers, so two of the ten rows are presumably a subset or a merge;
the mapping needs confirming against the paper.

| proposed row | arm | direction | out-of-sample R2 | 95% CI | MAE model / baseline |
|---|---|---|---|---|---|
| F01 | export full frame | 1 | -0.170 | [-0.320, -0.064] | 0.534 / 0.503 |
| F02 | export full frame | 2 | +0.046 | [-0.057, +0.156] | 0.532 / 0.546 |
| F03 | RAW native full frame | 1 | -0.166 | [-0.291, -0.078] | 0.601 / 0.563 |
| F04 | RAW native full frame | 2 | +0.028 | [-0.046, +0.095] | 0.535 / 0.552 |
| F05 | RAW per-acquisition full frame | 1 | -0.219 | [-0.370, -0.111] | 0.598 / 0.549 |
| F06 | RAW per-acquisition full frame | 2 | +0.030 | [-0.060, +0.112] | 0.511 / 0.528 |
| F07 | export brain interior | 1 | -40.96 | [-120.25, +0.02] | 1.235 / 0.578 |
| F08 | export brain interior | 2 | -11341.7 | [-38463.6, -145.8] | 11.413 / 0.551 |
| F09 | RAW native brain interior | 1 | -201499.6 | [-707856.2, -1.7] | 30.722 / 0.480 |
| F10 | RAW native brain interior | 2 | -423.5 | [-1319.9, -23.9] | 3.086 / 0.527 |
| F11 | RAW per-acquisition brain interior | 1 | -239976.8 | [-863921.0, -0.2] | 32.702 / 0.479 |
| F12 | RAW per-acquisition brain interior | 2 | -231.8 | [-730.5, -12.1] | 2.592 / 0.573 |

The interior rows are large negative because the relation is not estimable there, not
because the fit is bad in a small way; the text in `out/predictive.json` carries the slope
and the training-half and held-out means that show the blow-up. Any row presented as a
number should carry that qualifier.

Also in `out/predictive.json` and worth carrying if the paper quotes stability: over 20
alternative pair-level splits the full-frame median out-of-sample R2 is -0.079 (export),
-0.058 (native), -0.056 (per-acquisition).

## Can it be re-run from this package alone, in a fresh directory?

Yes, with one external dependency stated plainly: the 12 OASIS-1 cross-sectional release
discs come from `download.nrg.wustl.edu`, pinned by sha256 in `inputs/disc_sha256.txt`, and
they are not shipped here because they are 18 GB. Everything else needed is inside the
package. `code/regenerate_predictive.sh` does the whole chain in an empty directory:
download and verify the discs, rebuild the 633 RAW feature files, rerun `predictive.py`,
then compare `predictive.json`, `folds.csv` and `predictions_oos.csv` against
`out/checksums.sha256`. The run is deterministic: seeds 0 and 100-119, no other randomness,
and re-running it reproduces the numbers above bit for bit.

## What was inline and is now a file

Nothing in this test existed only as an inline computation. The one thing that was implied
rather than written down was the fold assignment, which lived in the split seeds; `folds.csv`
now materialises it, and `code/predictive.py` writes it on every run.

## Not recoverable from this package

- The paper's own row definitions for F01 to F10 (see the mapping caveat above).
- The export's original JPEGs and its conversion code. The export is represented here by the
  producer's frozen 12^3 feature matrix, which is what the test consumes; the pipeline that
  produced those features is not in this package.
