# Probe: smoothing_crossover_20261213

Written 2026-12-13, before the run. Status: pre-registered.

The design in sections 1 to 5 is not new and is not mine. It is the design the repository's own
crossover code already fixes: `experiments/04_smoothing_tolerance/extract.py`,
`analyze.py`, `boot.py` and `route_a.py`, run on the public Kaggle OASIS-1 JPEG export with
their own default arguments. This probe re-runs those arms to see whether the six claim rows
that cite the 2026-12-12 crossover run reproduce. No parameter, sigma, seed or readout is chosen
here; the only choices recorded are the ones needed to turn a script's stdout into a file.

## 1. Question

Do the six smoothing rows of the crossover run, `V01`, `V02`, `V03`, `V04`, `N25` and `N41`,
reproduce from a fresh run of this repository's own smoothing arms on the public OASIS-1 JPEG
export, at the precision each row writes them?

## 2. Eligible population

- Input: the Kaggle OASIS-1 2D slice export, `imagesoasis.zip`, 1,322,017,985 bytes, sha256
  `441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0`, unpacked to
  `kaggle/Data/`. 86,437 slices, 347 subjects, 1,417 series of 61 slices. Every acquisition of
  ten slices or more is extracted; nothing is sampled.
- The 58-pair panel is built by `analyze.build_panel` and `analyze.match`: a subject enters if
  it has a `MR1` series with at least three MPRAGE repeats including `mpr-1` and `mpr-2`; the
  two training acquisitions are `mpr-1` (A) and `mpr-2` (B) and the held-out evaluation
  acquisition is the last repeat (E). `Very mild Dementia` subjects are matched to
  `Non Demented` subjects one-to-one on the interior-volume intensity sum, greedily, in
  ascending order of the very-mild value. 58 pairs is the ceiling: there are 58 very-mild
  subjects.
- The unrelated-swap control uses 23 dementia subjects and 23 non-demented subjects not in the
  pairs, whose labels are swapped within the control set.
- The 81-pair widened panel is built by `route_a.main`: positive class CDR 0.5 or worse
  (`Very mild`, `Mild`, `Moderate`), matched to non-demented subjects by the same rule. 81
  pairs is the ceiling: there are 81 dementia subjects.
- The unseen-person AUROC is measured on the same 347-subject population through a
  patient-grouped five-fold split, and the panel reading restricts the out-of-fold scores to
  the 116 (or 162) panel subjects.
- Out of scope: the sigma-0 two-by-two crossover panel (`experiments/20_crossover_mechanism`),
  which is a different artefact and is not in question here; anything behind a login; and the
  OASIS-1 release discs, which this measurement does not need.

## 3. Statistic

- Representation: `extract.py` writes three 24^3 float16 volumes per acquisition (full,
  interior, aligned). `analyze.downsample` applies an optional `gaussian_filter(v, sigma,
  mode='nearest')` and then block-means 24^3 to 12^3. **Sigma is in voxels of the 24^3 grid,
  not millimetres**, as `experiments/04_smoothing_tolerance/README.md` records.
- Readout: logistic regression, `C=1.0`, `max_iter=3000`, on features standardised with the
  training mean and standard deviation. The claim rows name the logistic readout; the MLP,
  1-NN, 5-NN and nearest-centroid rows are not in question and are not run.
- Wrong-label transfer: for each of the 116 (or 162) evaluation scans, the score under the
  person's recorded label minus the score under the flipped label, signed toward the wrong
  class, averaged over the two acquisitions of each pair; the reported transfer is the mean of
  those 58 (or 81) per-pair means. The unrelated-swap control is the same movement measured
  against its own unswapped reference.
- Unseen-person AUROC: out-of-fold logistic scores over all subjects, two acquisitions each,
  from the fixed patient-grouped five-fold partition, computed on the panel subjects
  (`auc_panel`) and on the whole cohort (`auc_all`).
- Intervals: paired bootstrap over pairs, 2,000 draws. `boot.py` uses `default_rng(0)` and 58
  pairs; `route_a.py` uses `default_rng(1)` and 81 pairs; `analyze.boot_ci` uses `default_rng(0)`.
  Fits and folds are held fixed; only pair sampling is resampled.
- The sigma grid is 0, 4, 6 and 8. Sigma 0 and 8 give the endpoints `V01` and `V02` quote
  (`analyze.py --blur 0,4,6,8`); sigma 6 is the primary paired test and sigma 4 the secondary
  (`boot.py`), and `route_a.py` repeats both on the widened panel.

## 4. Decision rule

A claim row is repointed to this probe only when every number it writes reproduces at the
precision it is written: a row writing three decimals must match at three decimals, a row
writing four must match at four, with the same sign and, where the row writes an interval, the
same two ends to the same precision. A row that reproduces is repointed. A row that does not is
left `unverified`, with a sentence naming the row's value and the rerun's value, and its
`note` is not adjusted to fit.

## 5. What would falsify it

- Full-frame logistic transfer at sigma 0 away from 0.946, or at sigma 8 away from 0.411.
- Unseen-person AUROC at sigma 8 and at sigma 0 that does not give 0.830 and 0.834 in the
  representation `V02` names.
- A sigma-4 AUROC cost on either representation that is not both negative and clear of zero,
  or that is not near minus 0.064 and minus 0.066, which is what would make `V03`'s "two folds,
  both intervals exclude zero" true.
- A sigma-6 transfer fall, AUROC change or interval end away from 0.336, 0.446, minus 0.02,
  minus 0.00, plus 0.026 and plus 0.060 (`V04`, `N25`).
- A baseline panel AUROC away from 0.777 on 58 pairs or 0.758 on 81 pairs (`N41`).

## 6. Declared values

Filled after the run. `verify.py` reads this table and fails on any value the outputs do not
reproduce. A number is compared at the precision it is written with.

| value | declared | file |
| --- | --- | --- |
| `["full.blur0"].transfer_w` | 0.946 | `outputs/arms.json` |
| `["full.blur8"].transfer_w` | 0.411 | `outputs/arms.json` |
| `["full.blur0"].cv_auc` | 0.834 | `outputs/arms.json` |
| `["full.blur8"].cv_auc` | 0.830 | `outputs/arms.json` |
| `["interior_4"].d_auc` | -0.064 | `outputs/boot.json` |
| `["interior_4"].d_auc_ci[0]` | -0.1156 | `outputs/boot.json` |
| `["interior_4"].d_auc_ci[1]` | -0.0155 | `outputs/boot.json` |
| `["full_4"].d_auc` | -0.066 | `outputs/boot.json` |
| `["full_4"].d_auc_ci[0]` | -0.1248 | `outputs/boot.json` |
| `["full_4"].d_auc_ci[1]` | -0.0061 | `outputs/boot.json` |
| `["interior_6"].transfer_0` | 0.924 | `outputs/boot.json` |
| `["interior_6"].d_transfer` | -0.336 | `outputs/boot.json` |
| `["full_6"].transfer_0` | 0.946 | `outputs/boot.json` |
| `["full_6"].d_transfer` | -0.446 | `outputs/boot.json` |
| `["interior_6"].d_auc` | -0.0205 | `outputs/boot.json` |
| `["full_6"].d_auc` | -0.0018 | `outputs/boot.json` |
| `["interior_6"].d_auc_ci[1]` | 0.026 | `outputs/boot.json` |
| `["full_6"].d_auc_ci[1]` | 0.060 | `outputs/boot.json` |
| `["interior_6"].auc_panel_0` | 0.777 | `outputs/boot.json` |
| `["interior_6"].auc_panel_s` | 0.756 | `outputs/boot.json` |
| `["interior_6"].auc_panel_0` | 0.758 | `outputs/route_a.json` |
| `["interior_6"].transfer_0` | 0.950 | `outputs/route_a.json` |
| `["interior_6"].transfer_s` | 0.495 | `outputs/route_a.json` |
| `["interior_6"].d_transfer` | -0.455 | `outputs/route_a.json` |
| `["interior_6"].d_auc` | -0.0111 | `outputs/route_a.json` |
| `["full_6"].d_transfer` | -0.533 | `outputs/route_a.json` |
| `V01.verdict` | reproduced | `outputs/claim_rows.json` |
| `V02.verdict` | reproduced | `outputs/claim_rows.json` |
| `V03.verdict` | reproduced | `outputs/claim_rows.json` |
| `V04.verdict` | reproduced | `outputs/claim_rows.json` |
| `N25.verdict` | reproduced | `outputs/claim_rows.json` |
| `N41.verdict` | reproduced | `outputs/claim_rows.json` |

## Notes

This probe measures the arms again; it does not restore the 2026-12-12 run. The original run's
outputs were never kept, so a reproduction here is a second measurement that agrees with the
row, not the first one recovered. Where a row does not reproduce, the original is still the
original and this run is still a new measurement, and both values are reported.

The rerun is not the original environment. It is python 3.10.12 with numpy 2.2.6, scipy 1.15.3,
scikit-learn 1.7.2 and pillow 12.3.0, against the pinned 3.10.22. The logistic readout is
deterministic given the fixed partition, so a version difference is not expected to move it,
and `experiments/20_crossover_mechanism/RUN_pinned_v2.md` records that only the MLP moved
between environments. That is a reason to expect stability, not evidence that this run is the
original.

The rerun's six rows, against the table as written:

| row | the row says | this run gives | verdict |
| --- | --- | --- | --- |
| V01 | 0.946 to 0.411 | 0.9460 to 0.4112 | reproduced |
| V02 | 0.830 vs 0.834 | 0.8297 smoothed vs 0.8344 baseline | reproduced |
| V03 | minus 0.064 and minus 0.066 | minus 0.0643 and minus 0.0661, intervals minus 0.1156 to minus 0.0155 and minus 0.1248 to minus 0.0061 | reproduced |
| V04 | transfer 0.336 and 0.446; AUROC minus 0.02 and minus 0.00 | 0.3361 and 0.4457; minus 0.0205 and minus 0.0018 | reproduced |
| N25 | upper bounds plus 0.026 and plus 0.060 | plus 0.0260 and plus 0.0596 | reproduced |
| N41 | 0.777 on 58 pairs, 0.758 on 81 pairs | 0.7769 and 0.7580 | reproduced |

No row needed adjusting to fit, so no row is left unverified and none is rewritten.
