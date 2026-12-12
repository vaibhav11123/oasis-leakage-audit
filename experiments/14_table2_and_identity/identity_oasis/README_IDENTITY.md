# Identity: the delivered 06 protocol regenerated, and I01-I05 as a reconstruction

Two different things live here, and they must not be confused.

## 1. The delivered 06 protocol: regenerated

`experiments/06_identity_205_and_audit/scripts/experiment.py`, unmodified, on the
validated 205-panel feature array (sha256 `95b2ac16...4aa9a`). Gallery = mpr-1,
probes = mpr-2/3/4, six readouts, one result per person.

Reproduced exactly, against `README_identity-205.md`:

- probe mpr-2, pooled 205: 1-NN 204/205, nearest centroid 204/205, multinomial
  logistic 204/205, MLP 204/205 (0.9951, Clopper-Pearson 0.9731-0.9999), 5-NN 32/205,
  distance-weighted 5-NN 204/205;
- the single failure is subject 0330, CDR 0, age 80, whose mpr-2 matched subject 0345
  with its own identity ranked 110th of 205;
- the deranged control is 0 of 205 for 1-NN, centroid and logistic at all five seeds
  2000-2004;
- CDR 0 (135 people) and CDR 0.5 (70 people) subsets as the README states.

This run is not a claim row. It is the checkable identity result the tree delivers, and
it lands on the documented values cell for cell.

## 2. I01-I05: a reconstruction, not a regeneration

`identity_cross_session_2026-12-12`'s code was never delivered and the tree does not
describe its design. What the rows fix: 20 held-out people, labels destroyed, 25 seeds,
four readouts, chance 0.500, two controls. Chance 0.500 rules out a 20-person rank-1
gallery (that would be 0.05), so the task was a two-alternative decision per person; the
0.861 lower bound in I01 is the one-sided Clopper-Pearson bound for 20 of 20, which fixes
the trial count at 20.

`identity_2afc.py` therefore implements a declared reading, fixed before the run:

- 20 reliability subjects (`is_test_retest_rescan`), ages 19-34, CDR blank, four raw
  acquisitions in each of MR1 and MR2;
- features: the validated 32x32x16 chain, applied to NIfTI with `feat_nifti.py`;
- gallery: all four MR1 acquisitions of each person. Probe: the MR2 mpr-1 acquisition;
- trial: own identity against one competitor, competitors from a disjoint pairing of the
  20 drawn by the seed; 20 trials per seed, chance 0.500; 25 seeds, 0-24;
- readouts: 1-NN, nearest centroid, multinomial logistic (C=1, max_iter 2000), MLP
  (256 hidden, alpha 1e-3, max_iter 800), the 06 hyperparameters;
- space: per-row mean normalisation + log1p, then z-score and PCA fitted on gallery rows
  only, with components capped at min(120, rows-1) = 79 by the 80 gallery rows;
- controls: *withheld* = each person's gallery rows replaced by a matched stranger's four
  acquisitions from the 205 panel (same sex, nearest age, label kept); *deranged* = the
  gallery labels permuted among the 20 with no fixed point, images unchanged.

### Verdicts

| row | readout | published | reconstruction, mean over 25 seeds [min, max] | verdict |
| --- | --- | --- | --- | --- |
| I01 | 1-NN | 1.000 | 0.732 [0.50, 0.85] | reconstruction, below |
| I02 | MLP | 1.000 | 0.688 [0.45, 0.85] | reconstruction, below |
| I03 | nearest centroid | 0.700 | 0.852 [0.70, 0.95] | reconstruction, above |
| I04 | logistic | 0.758 | 0.852 [0.70, 0.95] | reconstruction, above |
| I05 | chance | 0.500 | 0.500 by construction | reconstruction, matches |

Controls: deranged sits at chance, 0.476-0.512 across the four readouts, against the
published 0.494-0.512. Withheld does not: 1-NN 0.516 but centroid 0.128, logistic 0.334
and MLP 0.068, i.e. below chance rather than at it, against a published 0.460-0.482.

Reading, with the caveat that belongs in the same sentence: the ordering the published
row reports (MLP at 1.000, best) does not survive this design, and the two-alternative
task with a single MR2 probe is harder here than the published numbers. Because the
design is a reconstruction, a mismatch cannot distinguish a wrong published number from
a different task; what it does show is that 1.000 for 1-NN and MLP is not what the
obvious reading of the row produces. The places where the reading could move the
number, all undocumented: which MR2 acquisition is the probe, whether the gallery is one
scan per person or four, what "masked brain-only" masks, and how the learned readouts
were fitted for people held out of training.

## Container check

The disc-derived array and the mirror volume agree exactly: the validated chain applied
to `OAS1_0001_MR1_mpr-1_anon.nii.gz` reproduces row 0, acquisition 0 of the disc-built
`feat.dat` with a maximum absolute difference of 0 (out/container_check.txt). That is
why the mirror supplies the 20 reliability subjects' volumes without re-downloading 27 GB
of discs; the chain, not the container, is what was validated.

## Inputs

| item | value |
| --- | --- |
| mirror | `https://huggingface.co/datasets/ProbioticFarmer/oasis-1-lab-processed` (public, ungated) |
| manifest | `metadata/sessions.parquet` sha256 `968d8574...d944ff`; 40 reliability sessions, 160 volumes |
| reliability volumes | 160 files; sha256 of the sorted per-file list in out/inputs.sha256 |
| panel features | `feat.dat` sha256 `95b2ac16a3e701c0ea93d8d4ae2534fff64f050996bc3f3d19a47f92cfb4aa9a` |

Per-subject arrays and per-person prediction files stay in this folder and out of any
package.

## Regeneration test, 2026-12-12

Run once from a fresh empty directory (`regenerate.sh /downloads/runs/regen_identity`),
which re-ran the delivered 06 protocol, re-downloaded the 160 reliability volumes,
rebuilt their features and re-ran the reconstruction. Result: `out/results.csv` (the 06
protocol), `out/identity_2afc_summary.json` and `out/identity_2afc_rows.csv` all
byte-identical to this folder. The test was interrupted twice by machine pauses; the
volume download and the feature pass both resume from what is on disk.

## Sweep of the four undocumented choices

Grid declared before the first fit: probe in {MR2 mpr-1, mpr-2, mpr-3, mpr-4, mean of the four},
gallery in {one MR1 scan, all four}, mask in {none, brain-only at 25 percent of the volume's
99.5th percentile}, learned-readout fit in {20-class on the 20 people's gallery, same/different
pair classifier trained on the 205-panel subjects}. Five seeds (0-4) per cell, every cell reported,
in `out/identity_sweep.csv` with `identity_sweep.py` as the code.

**No cell reaches the published pattern.** Maximum over the 40 cells: 1-NN 0.88, MLP 0.84,
nearest centroid 0.91, logistic 0.91. Minimum: 1-NN 0.70, MLP 0.61. No cell has 1-NN and MLP
both at 1.000, so the published pair is not reachable under any combination of the four choices.

The pattern of the sweep: one gallery scan per person beats four (0.88 against 0.70-0.82 for 1-NN,
because with four scans the nearest scan of the competitor class can be closer than the own class
mean); the brain mask moves nothing by more than about 0.02; the probe acquisition choice moves
1-NN between 0.70 and 0.88; and the same/different pair formulation collapses logistic to exactly
0.50 in every cell, a degenerate readout rather than a chance result.
