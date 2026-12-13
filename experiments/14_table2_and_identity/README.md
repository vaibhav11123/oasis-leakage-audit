# 14 Table 2 and the identity work, checked against the public mirror

**Paper:** section 3 and Table 2, section 5 and the identity paragraph.
**Claim rows:** T01-T04, I01-I05.

Two delivered packages, kept apart because they are two different kinds of result:

| folder | what it is | verdict |
| --- | --- | --- |
| `table2_oasis/` | Table 2 re-run from the Hugging Face mirror's own volumes, `exp2.py` and `feat.py` copied unmodified from `03_wrong_label_adoption` | regeneration |
| `identity_oasis/` | the delivered 06 identity protocol on the panel array, plus a reconstruction of I01-I05 and a 40-cell sweep of the four undocumented choices | regeneration for 06, reconstruction for I01-I05 |

The distinction is the point of the directory. A regeneration lands on the published
numbers because it runs the same code on the same data. A reconstruction lands wherever
a declared reading of an undocumented design puts it, and a mismatch there cannot tell a
wrong published number from a different task. Nothing in this directory blurs the two.

## Table 2, from the mirror

Ten of the twelve cells are adoption shares, and all ten reproduce to three decimals:

| row | quantity | published | regenerated |
| --- | --- | --- | --- |
| T01 | 1-NN adoption, targeted / untouched | 1.000 / 0.000 | 1.0000 / 0.0000 |
| T02 | centroid / 5-NN / logistic / MLP adoption, targeted | 0.738 / 0.754 / 0.800 / 0.985 | 0.7385 / 0.7538 / 0.8000 / 0.9846 |
| T03 | MLP / centroid / logistic / 5-NN adoption, untouched | 0.040 / 0.200 / 0.213 / 0.227 | 0.0400 / 0.2000 / 0.2133 / 0.2267 |

The two remaining cells are the MLP's control-adjusted movement: published
+0.935 [+0.903, +0.962], regenerated +0.954 [+0.927, +0.979]. Each point estimate sits
inside the other's interval, so the row moves by 0.019 within noise rather than
contradicting. T04 stays `quoted` in the claim table for that reason and the row says so.

The regeneration test was run once from a fresh empty directory: the 796 volumes were
downloaded again, the feature arrays rebuilt, and `results_final.json` came back identical
to 1e-12 on every float in both the main run and its positive control, with
`scores_per_subject.csv` and the 796 arrays byte-identical.

## The 06 protocol, and I01-I05

`identity_oasis/experiment.py` is the delivered 06 protocol, unmodified, and it lands on
the documented values cell for cell: probe mpr-2 on the pooled 205 gives 204/205 for 1-NN,
nearest centroid, multinomial logistic and the MLP, 32/205 for 5-NN and 204/205 for
distance-weighted 5-NN; the single failure is subject 0330 matching 0345 with its own
identity ranked 110th; the deranged control is 0/205 at seeds 2000-2004. That run is not a
claim row. It is the identity result the tree delivers, and it is checkable.

I01-I05 are the other case. The original code was never delivered and the record does not
describe its design, so `identity_2afc.py` implements a reading declared before the run and
`identity_sweep.py` walks the four choices the record leaves open. Under that reading:
1-NN 0.732 [0.50, 0.85], MLP 0.688 [0.45, 0.85], nearest centroid 0.852 [0.70, 0.95],
logistic 0.852 [0.70, 0.95], chance 0.500 by construction. The deranged control sits at
chance (0.476-0.512); the withheld control does not (1-NN 0.516, centroid 0.128, logistic
0.334, MLP 0.068).

The sweep is the honest part, and its numbers are these, read off
`out/identity_sweep.csv` rather than off any prose: 40 cells, five probe choices against
two gallery sizes against two mask settings against two ways of fitting the learned
readouts, five seeds per cell. **No cell reaches the published pattern.** The maximum over
the grid is 1-NN 0.88, MLP 0.84, nearest centroid 0.91 and logistic 0.91; the minimum is
1-NN 0.70 and MLP 0.61; no cell has 1-NN and MLP both at 1.000. So the row is uncheckable
from the record rather than contradicted.

What the sweep shows about the four choices:

- **The probe acquisition** is the largest lever on 1-NN, which runs 0.70 to 0.88 across
  the five probe settings.
- **The gallery size** matters: one scan per person gives 1-NN 0.86 to 0.88, four scans
  give 0.70 to 0.85.
- **The brain mask** moves almost nothing in the one-scan cells, at most 0.02, and a great
  deal in the four-scan cells: up to 0.12 for 1-NN and 0.23 for the MLP, where it is the
  largest single lever. Read the mask as a lever that depends on the gallery, not as a
  small one.
- **The same/different pair formulation** collapses logistic to exactly 0.500 in all
  twenty of its cells. That is a degenerate readout, not a chance result, and it is not
  evidence in either direction.

The I03 and I04 claim-row notes used to say the brain-only mask "moves nothing beyond
about 0.02 either way". The shipped CSV contradicted that for the four-scan cells, where
the same comparison runs to 0.12 and 0.23, and I01's four-scan range read 0.70 to 0.82
where the CSV has 0.70 to 0.85. Both were corrected in the table rather than smoothed
over here, so the notes and this directory now state the same numbers; `CHANGES.md` entry
37 records the correction and the direction it went.

## The N32 check

`table2_oasis/n32_check.py` is the one-command answer to the contradiction entry 34 of
`CHANGES.md` records. It execs `exp2.py` unmodified and prints, for the main run and its
positive control, the untouched-group movement under the unrelated-swap arm, in one
command: `python3 n32_check.py`.

Read its output against `definitions.md`'s four untouched-group names, because the script
predates them. The quantity it prints is the **unrelated-arm** term, the control that is
subtracted from spillover, not the fifth column and not spillover. The fifth column is
spillover minus this term, which is what `wrong_label/out/n32_definitions.json` tabulates
for all four candidates side by side: centroid +0.0042 spillover, +0.0703 unrelated arm,
+0.3964 own-swap, -0.0661 control-adjusted against a published -0.066.

## Inputs and regeneration

Both folders' `regenerate.sh` take an empty directory and rebuild from the public mirror
(`ProbioticFarmer/oasis-1-lab-processed`, public and ungated). `identity_oasis` also needs
the panel array that `11_official_mlp_rebuild` builds, under the one data root:

    export OASIS_AUDIT_DATA_ROOT=~/oasis-audit-data
    bash table2_oasis/regenerate.sh   "$OASIS_AUDIT_DATA_ROOT/table2"
    bash identity_oasis/regenerate.sh "$OASIS_AUDIT_DATA_ROOT/identity"

with the panel at `$OASIS_AUDIT_DATA_ROOT/official_mlp`. Hashes for both runs are in each
folder's `out/inputs.sha256` and `manifest.json`; the panel array's own sha256 is
`95b2ac16a3e701c0ea93d8d4ae2534fff64f050996bc3f3d19a47f92cfb4aa9a`.

## What is not here

Nothing per-person ships from this directory, and none was delivered in it. The run
folders behind both packages also hold `scores_per_subject.csv`, `label_swaps.csv`,
`split_manifest.csv`, the 796 panel feature arrays and the 160 reliability feature arrays;
none of those is in this tree, and `checksums.sha256` in each folder names only what
shipped. `docs/withheld.md` carries the same statement.

## Path normalisation

The packages arrived with absolute run paths. They were edited only where a path is set,
the same class of edit as everywhere else in this tree, and `CHANGES.md` entry 36 lists
every substitution: `feat.py` and `exp2.py` in `table2_oasis/regenerate.sh`, the run and
panel directories in `n32_check.py`, `identity_2afc.py`, `identity_sweep.py` and
`identity_oasis/regenerate.sh`. No expression, seed, threshold, hyperparameter or number
was touched.

## These numbers are not the delivered run's

This directory's Table 2 re-run does not reproduce the delivered wrong-label run's movement
rows. `experiments/03_wrong_label_adoption/verify_movement_rows.py` checks 26 values against
`table2_oasis/wrong_label/out/results_final.json` and 21 disagree beyond 5e-4: control-adjusted
movement at nearest centroid is 0.342 here against 0.417 in the claim table, logistic 0.289
against 0.406, 5-NN 0.203 against 0.391, and the difference in differences disagrees at four of
five readouts. Two agree, the MLP's control-adjusted movement at +0.935 and the 1-NN 140-swap
value at 1.000.

Neither set is discarded. The claim rows keep the delivered run's numbers and stay quoted,
because that run's outputs are not in this tree; the numbers here stay visible as what this
re-run produced. A figure or a page that reads this directory must say which run it is showing.
