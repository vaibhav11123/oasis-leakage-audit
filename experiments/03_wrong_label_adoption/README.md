# 03 A deliberately wrong label on a scan the model never saw

**Paper:** section 3 and Table 2. **Claim rows:** T01-T04, N14-N22, N26, N32, N33,
N37, N38, N39.

The design is the contribution and it is written down in two documents delivered with
the code: `panel_definition.md` (205 subjects at CDR 0 or 0.5 to 70 pairs, 65 targeted, 75
untouched) and `definitions.md` (every movement quantity, on the targeted and the untouched group, named so
that a value cannot be carried under another one's label).

## Scripts

| script | what it produces | paper name |
| --- | --- | --- |
| `exp2.py` | the five arms (correct, 140-swap, 65-swap, unrelated-swap, donor) x five readouts (1-NN, 5-NN, nearest centroid, logistic, MLP), with the paired bootstrap; writes `results_final.json`, `scores_per_subject.csv`, `split_manifest.csv`, `label_swaps.csv` | Table 2 (T01-T04, N15-N19), the untouched movement (N32), the difference in differences (N33), the donor arm (N26) |
| `exp.py` | the first implementation of the same arms, run before `exp2.py` and writing the same `scores_per_subject.csv`; kept because it ran | the design's first pass |
| `exp3.py` | five alternative pairings and five alternative targeted sets, one seed each | the pairing sensitivity, not a claim row |
| `sex.py`, `sex5.py`, `sex67.py` | the same design with sex as the label instead of CDR: a readout control on the same images | not in the paper |
| `leak.py`, `leak2.py` | slice-random against patient-grouped accuracy on this panel's features: the identity-assisted number `definitions.md` warns not to read as unseen-person accuracy | not a claim row |
| `cnn.py` | a small torch CNN as a sixth readout on the same arms | not in the paper |
| `variant.py` | representation variants (sparse, bbox, masked) of the same design | not a claim row |
| `mlp_seeds.py` | the MLP readout over five seeds | the seed range behind the MLP row |
| `feat.py`, `feat_v.py` | feature extraction from the release volumes, 16x16x32, and its variants | the input to all of the above |
| `fig_inputs.py` | writes the two result files `fig.py` reads, by re-aggregating saved predictions; fits nothing and adds no number | the input to the figure |
| `fig.py` | the wrong-label figure and its series CSV | the figure behind Table 2 |
| `figure_wrong_label_transfer.png` | the figure as it stands, drawn from the corrected definition; its subtitle still reads "205 documented subjects" and cannot be redrawn in this checkout, see CHANGES.md | the figure behind Table 2 |
| `export.py` | the five per-subject CSVs the later agents worked from; written to the export directory, not shipped | the export |
| `definitions.md`, `panel_definition.md` | the quantities and the panel, as delivered | the paper's definitions |

## Seeds, folds and hyperparameters

Targeted set: `numpy.random.default_rng(7).choice(pset, 65)`. Readout fits averaged
over seeds 0, 1 and 2. MLP: 64 principal components, 400 Adam epochs, learning rate
1e-2, L2 1e-3, as written in `exp2.py`. Bootstrap for the paired contrasts:
`default_rng(11)`, 2,000 draws over the 70 pairs. Permutation tests in the 05 scripts
use seed 5 with 2,000 draws. Pairing: same sex, nearest age, greedy over the minority
class sorted by age, disjoint, asserted in code. Training acquisitions mpr-1 and
mpr-2; the evaluation acquisition is the last raw repeat and is never trained on.

## Inputs

`$OASIS_AUDIT_DATA_ROOT/wrong_label/sessions.parquet` (one row per session: subject,
CDR, age, sex, raw MPRAGE paths, count) and the per-acquisition feature arrays under
`wrong_label/feat/`. Both are built from the OASIS-1 release, which needs an account;
neither is shipped. `feat.py` builds the arrays from `wrong_label/vol/*.nii.gz`.

## The figure

`figure_wrong_label_transfer.png` is the figure as it stands, drawn from the corrected
definition. The chain is complete and runs in this order: `feat.py` builds the feature
arrays, `exp2.py` fits the five arms and writes `scores_per_subject.csv` and
`label_swaps.csv`, `fig_inputs.py` re-aggregates those two files into
`results_paired.json` and `results_paired_targ.json`, and `fig.py` draws the figure from
them. Nothing in that chain fits a model twice.

The definition changed after an earlier version of the figure. Both the person-specific
term and the control are now measured on the targeted 65 subjects; the earlier version
took the control over all 140 evaluation subjects. Point estimates are unchanged. The
intervals moved for four of the five readouts, 5-NN, nearest centroid, logistic and MLP;
1-NN's movement is 1.000 for every targeted subject, so its interval is [1.000, 1.000]
under either definition and could not move. The earlier version of the figure should not
be presented anywhere, and it is not in this repository.
