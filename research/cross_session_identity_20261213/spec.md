# Probe: cross_session_identity_20261213

Written 2026-12-13, after the run. Status: reconstructed-after-run. See `spec_note` in
`config.json` for exactly what that costs.

## 1. Question

Do the seven claim rows I01-I05, N35 and N36 reproduce under the protocol the tree's own
prose says they describe: a shuffled binary label over the 20 OASIS-1 test-retest subjects,
gallery MR1, probe MR2, masked brain-only features, subject level, 25 seeds, four readouts?

## 2. Eligible population

The 20 subjects the release flags `is_test_retest_rescan`, ages 19-34, CDR blank, four raw
acquisitions in each of MR1 and MR2 (160 volumes). Same people as the rows name. No subject
is added or dropped by the run; the 20 are fixed by the release, not by a seed.

## 3. Statistic

Per cell of the declared grid, per arm, per readout: mean accuracy over seeds 0-24 on 20
people, with min, max and sd across seeds. Units are people, denominator 20, chance 0.500 by
construction because the label is binary and balanced (10 zeros, 10 ones, permuted over the
20 per seed).

- arm A, identity available: gallery = all 20 people's MR1 rows carrying their own label;
  probe = each person's MR2 row.
- arm B, identity unavailable: person-level 5-fold; each fold's gallery is the other 16
  people, the 4 held-out people are the probes; predictions pooled over folds.
- arm D, deranged: gallery as arm A, each person's gallery label replaced by another
  person's, no fixed point.

Grid, fixed before the first cell: mask in {none (raw), threshold (voxels below 0.25 x the
99.5th percentile zeroed), t88 (the release's t88_masked_gfc volume)}; gallery in {one MR1
scan, all four}; probe in {mpr-1, mpr-2, mpr-3, mpr-4, mean of four}; space fit in
{gallery rows only, all rows}. The t88 arm has one volume per session, so it collapses to
gallery one, probe one. 42 cells.

## 4. Decision rule

A row reproduces when the faithful cell (t88, one gallery scan, gallery-only space, which is
the input the write-up names as masked brain-only) lands within 0.03 of the published value
for that readout, and both controls land inside their published ranges. A near miss is
reported as a near miss with its difference; it is not rounded into a reproduction. A row
that lands outside is marked not reproduced with the original, the rerun and the difference.

## 5. What would falsify it

A cell where 1-NN is 1.000 and MLP is 1.000 while centroid sits at 0.700 and logistic at
0.758 would confirm the protocol and reproduce the pattern. Any cell where 1-NN stays below
1.000 at every mask falsifies the reading at the input the tree ships. Both are readable off
the grid; neither needs an inference beyond the table.

## 6. Declared values

| value | declared | file |
| --- | --- | --- |
| subjects | 20 | outputs/identity_grid.json |
| cells_completed | 42 | outputs/identity_grid.json |
| faithful_cell.arms.A.1nn.mean | 1.000 | outputs/identity_grid.json |
| faithful_cell.arms.A.mlp.mean | 1.000 | outputs/identity_grid.json |
| faithful_cell.arms.A.centroid.mean | 1.000 | outputs/identity_grid.json |
| faithful_cell.arms.A.logistic.mean | 1.000 | outputs/identity_grid.json |
| faithful_cell.arms.B.1nn.mean | 0.452 | outputs/identity_grid.json |
| faithful_cell.arms.B.centroid.mean | 0.416 | outputs/identity_grid.json |
| faithful_cell.arms.B.logistic.mean | 0.388 | outputs/identity_grid.json |
| faithful_cell.arms.B.mlp.mean | 0.418 | outputs/identity_grid.json |
| faithful_cell.arms.D.1nn.mean | 0.492 | outputs/identity_grid.json |
| best_A_1nn_cell.arms.A.1nn.mean | 1.000 | outputs/identity_grid.json |

## Notes

The published pattern is reproduced in part and only in part, and the split is informative.

1-NN and MLP at 1.000 reproduce exactly, and they reproduce on one input only: the release's
own skull-stripped, atlas-registered `t88_masked_gfc` volume, which is the "masked brain-only
features" the write-up names. On the raw volume, or on the raw volume with a threshold mask,
cross-session 1-NN tops out at 0.778, so the row's 1.000 is a property of the registered
input rather than of any masking rule applied to the raw grid.

Nearest centroid and logistic come out at 1.000, not 0.700 and 0.758. With identity at
20 of 20, every readout fitted on these 20 people's gallery rows recovers it, so the
published 0.700 and 0.758 are below what fitting on the 20 gives. That points at the fourth
undocumented choice: the learned readouts were fitted somewhere other than the 20 people's
own gallery rows. The most likely somewhere is the 205-panel feature array, which is not in
this tree and cannot be rebuilt without the twelve OASIS-1 discs. This probe does not settle
that; it says the arm-A learned readouts are not reproducible from a fit on the 20.

The withheld control comes out below its published range, 0.388 to 0.452 against 0.460 to
0.482, and below chance for the learned readouts. The deranged control sits at 0.492 for all
four readouts, 0.002 under the published floor of 0.494. Both are chance-level and both are
slightly lower than published, in the direction a smaller effective denominator would push.

No cell of the 42 has 1-NN and MLP at 1.000 while centroid and logistic stay at 0.700 and
0.758, so the four arm-A values are not jointly reproducible under any combination of the
three choices this probe sweeps.
