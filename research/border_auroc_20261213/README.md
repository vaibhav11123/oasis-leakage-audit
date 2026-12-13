# border_auroc_20261213

The border, mask and widened-panel delivery of 2026-12-13, migrated into the tree.

## What was delivered

Two files carrying the same 28 rows in two forms, pinned by sha256 in `config.json` and re-checked
by `verify.py`:

| file | what it is |
| --- | --- |
| `delivered/numbers.json` | 28 rows with estimate, interval, model, split, slice budget, subject count, metric level, resampling and verification kind, plus the export name, its sha256 and its seed |
| `delivered/numbers.csv` | the same rows flat, for a reader who wants to sort them |

`run.py` recomputes every difference the claim rows quote from the endpoints, checks the two files
against each other, and writes `outputs/auroc_border_summary.json`. It needs no data root.

## Where it came from

The delivery names its own export: `ninadaithal/imagesoasis`, sha256 441c7790...b3d0, 86,437
slices, 347 subjects, and a bootstrap seed of 20261212. It carries no code, which is why
`config.json` records `reconstructed-after-run`.

## What it carries

Seven border rows reproduce in full and now name it: **N45, N46, N47, N48, N49, N50, N53**.
**V05** and **V06** reproduce to every digit, and the extra check in `verify.py` compares them
against the claim table's own text rather than against the delivery's self-description.

Two rows needed a reconciliation rather than a promotion. **N51** and **N52** quote minus
0.299, minus 0.1943 and minus 0.028; the summary's own d-values are minus 0.2969, minus
0.1942 and minus 0.0254. The run's own arm means settle it: 0.3008 minus 0.6000, 0.5402
minus 0.7345 and 0.6527 minus 0.6809 give the rows' numbers, so the rows were right and the
summary was the transcription. Both now name this probe on the arm means. N54, the export-to-native slice comparison, is not in this delivery at all.

## The two corrections that came with it

1. **The AUROC tolerance was read from the wrong end.** V05's and V06's notes said the upper bound
   sat below the 0.045 tolerance. A preservation claim needs the lower bound to exclude a loss
   larger than the tolerance; the lower bounds are minus 0.0550 and minus 0.0636, so neither
   representation certifies preservation. The estimates did not change. The notes, the two
   write-ups and the shortcut page now say what the interval says.
2. **Sigma 4 is a real loss.** On the same panel the AUROC cost is minus 0.0487
   [minus 0.0941, minus 0.0076] on the interior and minus 0.0732 [minus 0.1261, minus 0.0234] on
   the full frame. Both exclude zero and both are larger than at sigma 6, so the transfer fall is
   what holds across the blur grid and the AUROC cost is not. The "costs almost nothing" reading
   is specific to the mildest point on the grid.

## What it cannot claim

That the delivery reproduces from the images. Its code was not delivered, and the export it names
is public rather than local.
