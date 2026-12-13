# Probe: border_auroc_20261213

Written 2026-12-13, after the run. Status: reconstructed-after-run. The delivery arrived as 28
rows with their intervals, models, slice budgets, subject counts, resampling and verification
kind, and with no spec and no code. Sections 1 to 5 describe what the rows show the run did.

## 1. Question

Do the border, mask and widened-panel rows of the claim table reproduce from this delivery, and
does the AUROC end of the blur tradeoff support a preservation claim against the 0.045 tolerance
fixed before the run?

## 2. Eligible population

- The Kaggle export, 86,437 slices over 347 subjects, sha256 441c7790...b3d0 as recorded in the
  delivery. Person-grouped five-fold split with no subject shared, 16 of 61 positions and 22,672
  slices per arm.
- The widened mechanism panel: 81 matched pairs, 162 evaluation subjects, positive class CDR 0.5
  or worse.
- The ring composition rows: nine subjects, three per clinical group.
- Out of scope here: the 58-pair panel's sigma-8 arm (V01, V03), which is not in this delivery,
  and the per-slice intensity maxima (D22), which are a different measurement.

## 3. Statistic

- Border and mask readouts: subject-level balanced accuracy and accuracy, mean softmax within
  subject then argmax, with a class-stratified subject bootstrap over 2000 draws at seed
  20261212 for every interval.
- Panel rows: paired transfer (control-subtracted wrong-label movement) and unseen-person AUROC
  at sigma 0, 4 and 6, each with a paired interval. `run.py` recomputes each difference from the
  endpoints and reports the file's own value beside it, because the file's endpoints are rounded
  to four decimals and a difference of rounded endpoints can move in the last digit.
- Tolerance reading: a preservation claim needs the LOWER bound of the AUROC difference to exclude
  a loss larger than the tolerance, so the check is whether the lower bound is greater than minus
  0.045, not whether the upper bound is below plus 0.045.

## 4. Decision rule

A claim row is repointed only when every clause reproduces at the precision it is written. A
preservation claim is recorded as certified only if the lower bound excludes the tolerance.

## 5. What would falsify it

- Any border readout recomputing away from the value the row quotes.
- An AUROC interval whose lower bound sits above minus 0.045, which would certify the tolerance
  and make the correction in this probe wrong.
- A sigma-4 AUROC interval that contains zero on either representation, which would make the
  "not robust" reading wrong and the sigma-6 reading the general one.

## 6. Declared values

| value | declared | file |
| --- | --- | --- |
| `sigma6.interior.transfer_0` | 0.950 | `outputs/auroc_border_summary.json` |
| `sigma6.interior.transfer_s` | 0.495 | `outputs/auroc_border_summary.json` |
| `sigma6.interior.file_d_transfer` | -0.455 | `outputs/auroc_border_summary.json` |
| `sigma6.interior.d_transfer_ci[0]` | -0.534 | `outputs/auroc_border_summary.json` |
| `sigma6.interior.d_transfer_ci[1]` | -0.386 | `outputs/auroc_border_summary.json` |
| `sigma6.interior.auc_0` | 0.758 | `outputs/auroc_border_summary.json` |
| `sigma6.interior.auc_s` | 0.747 | `outputs/auroc_border_summary.json` |
| `sigma6.interior.file_d_auc` | -0.0111 | `outputs/auroc_border_summary.json` |
| `sigma6.interior.d_auc_ci[0]` | -0.0550 | `outputs/auroc_border_summary.json` |
| `sigma6.interior.d_auc_ci[1]` | 0.0315 | `outputs/auroc_border_summary.json` |
| `sigma6.full.transfer_0` | 0.957 | `outputs/auroc_border_summary.json` |
| `sigma6.full.transfer_s` | 0.423 | `outputs/auroc_border_summary.json` |
| `sigma6.full.file_d_transfer` | -0.533 | `outputs/auroc_border_summary.json` |
| `sigma6.full.d_transfer_ci[0]` | -0.607 | `outputs/auroc_border_summary.json` |
| `sigma6.full.d_transfer_ci[1]` | -0.467 | `outputs/auroc_border_summary.json` |
| `sigma6.full.auc_0` | 0.759 | `outputs/auroc_border_summary.json` |
| `sigma6.full.auc_s` | 0.749 | `outputs/auroc_border_summary.json` |
| `sigma6.full.file_d_auc` | -0.0095 | `outputs/auroc_border_summary.json` |
| `sigma6.full.d_auc_ci[0]` | -0.0636 | `outputs/auroc_border_summary.json` |
| `sigma6.full.d_auc_ci[1]` | 0.0420 | `outputs/auroc_border_summary.json` |
| `sigma4.interior.file_d_auc` | -0.0487 | `outputs/auroc_border_summary.json` |
| `sigma4.interior.d_auc_ci[0]` | -0.0941 | `outputs/auroc_border_summary.json` |
| `sigma4.interior.d_auc_ci[1]` | -0.0076 | `outputs/auroc_border_summary.json` |
| `sigma4.full.file_d_auc` | -0.0732 | `outputs/auroc_border_summary.json` |
| `sigma4.full.d_auc_ci[0]` | -0.1261 | `outputs/auroc_border_summary.json` |
| `sigma4.full.d_auc_ci[1]` | -0.0234 | `outputs/auroc_border_summary.json` |
| `tolerance.interior_admits_loss_of` | 0.055 | `outputs/auroc_border_summary.json` |
| `tolerance.full_admits_loss_of` | 0.0636 | `outputs/auroc_border_summary.json` |
| `border.B01_full` | 0.2827 | `outputs/auroc_border_summary.json` |
| `border.B01_borderfull` | 0.2755 | `outputs/auroc_border_summary.json` |
| `border.B01_ring` | 0.2727 | `outputs/auroc_border_summary.json` |
| `border.B01_interior` | 0.2640 | `outputs/auroc_border_summary.json` |
| `border.B01_silhouette` | 0.2588 | `outputs/auroc_border_summary.json` |
| `border.B01_outside` | 0.2462 | `outputs/auroc_border_summary.json` |
| `ring.grey_white.percent` | 28.3 | `outputs/auroc_border_summary.json` |
| `ring.grey_white.ci_percent[0]` | 23.0 | `outputs/auroc_border_summary.json` |
| `ring.grey_white.ci_percent[1]` | 35.6 | `outputs/auroc_border_summary.json` |
| `ring.csf.percent` | 14.2 | `outputs/auroc_border_summary.json` |
| `ring.non_brain.percent` | 58.0 | `outputs/auroc_border_summary.json` |
| `ring.slice_brain_in_ring.percent` | 27.2 | `outputs/auroc_border_summary.json` |
| `ring.slice_brain_in_ring.ci_percent[0]` | 23.9 | `outputs/auroc_border_summary.json` |
| `ring.slice_brain_in_ring.ci_percent[1]` | 31.3 | `outputs/auroc_border_summary.json` |
| `ring.interior_grey_white.percent` | 81.8 | `outputs/auroc_border_summary.json` |
| `swap.class_weighted.own_class` | -0.2969 | `outputs/auroc_border_summary.json` |
| `swap.class_weighted.own_class_ci[0]` | -0.318 | `outputs/auroc_border_summary.json` |
| `swap.class_weighted.own_class_ci[1]` | -0.276 | `outputs/auroc_border_summary.json` |
| `swap.original.own_class` | -0.1942 | `outputs/auroc_border_summary.json` |
| `swap.original.own_class_ci[0]` | -0.208 | `outputs/auroc_border_summary.json` |
| `swap.original.own_class_ci[1]` | -0.179 | `outputs/auroc_border_summary.json` |
| `swap.original.blackout` | -0.0254 | `outputs/auroc_border_summary.json` |
| `swap.original.blackout_ci[0]` | -0.045 | `outputs/auroc_border_summary.json` |
| `swap.original.blackout_ci[1]` | -0.006 | `outputs/auroc_border_summary.json` |
| `arms.class_weighted.own_class_swap` | -0.2992 | `outputs/auroc_border_summary.json` |
| `arms.class_weighted.blackout_change` | -0.1108 | `outputs/auroc_border_summary.json` |
| `arms.original.own_class_swap` | -0.1943 | `outputs/auroc_border_summary.json` |
| `arms.original.blackout_change` | -0.0282 | `outputs/auroc_border_summary.json` |



## Notes

**What the delivery carries.** Seven claim rows reproduce in full and now name it: N45, N46, N47,
N48, N49, N50 (the six border and mask readouts) and N53 (the ring composition). V05 and V06
reproduce to every digit, which is what the delivery's own verification column claims and what
the extra check in verify.py confirms against the claim table rather than against the file's
self-description.

**The tolerance was read from the wrong end, and the correction is in the rows.** V05's note used
to say that the AUROC upper bound sits below the 0.045 tolerance, and V06's that the upper bound
clears it by three thousandths. A preservation claim needs the lower bound to exclude a loss
larger than the tolerance. The lower bounds are minus 0.0550 and minus 0.0636, so both
representations are compatible with a loss larger than the bar and neither certifies preservation.
The estimates are untouched; the notes and the write-ups now say what the interval says.

**Sigma 4 is a real loss.** On the same panel the AUROC cost at sigma 4 is minus 0.0487 with an
interval of minus 0.0941 to minus 0.0076 on the interior, and minus 0.0732 with minus 0.1261 to
minus 0.0234 on the full frame. Both exclude zero and both are larger than at sigma 6. What holds
across the blur grid is the transfer fall; the AUROC cost does not, and the reading that it costs
almost nothing belongs to the mildest point on the grid alone.

**Two border rows do not reproduce from the summary, and do from the run's own arms.** The
summary's own point estimates for the two donor-swap rows are minus 0.2969 (class-weighted) and
minus 0.1942 (original), and its blackout estimate is minus 0.0254, which is not what the rows
quote. The rows are right and the summary is the transcription: the run wrote four arm means per
model, and recomputing the deltas from them gives 0.3008 minus 0.6000, that is minus 0.2992, and
0.5402 minus 0.7345, that is minus 0.1943, and 0.6527 minus 0.6809, that is minus 0.0282. Those
are the row's numbers at the row's precision. So N51 and N52 now name this probe, on the arm
means rather than on the summary's d-values, and the probe carries both so a reader can see which
is which.

**What this probe cannot claim.** That the delivery would reproduce from the JPEGs. Its code was
not delivered, and the export it names is the public Kaggle tree rather than anything in this
repository.
