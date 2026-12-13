# Probe: donor_140swap_20261213

Status: reconstructed after the run. Run date 2026-12-13.

The design is not this probe's. The panel, the five arms, the seeds and the readouts are
`experiments/03_wrong_label_adoption/exp2.py` and `panel_definition.md`, and the values this
probe tests are the published values already in `claims/claim_table.csv` rows N26, N37, N38
and N39. The spec file itself was written after `exp2.py` had been re-run, because the
numbers it checks existed before the run. It cannot claim that its four targets were
registered against a not-yet-run experiment; they were published first and are quoted here
unchanged.

## 1. Question

Do the four rows whose outputs were never kept, N26 and N37 (the donor arm's balanced
accuracies and movement) and N38 and N39 (the 140-swap column), reproduce from the
repository's own code on the public mirror, at the precision the rows are written?

## 2. Eligible population

The same panel the 65-swap column uses, and the same one `panel_definition.md` states: 205
documented OASIS-1 subjects at CDR 0 or 0.5 with at least three raw MPRAGE repeats, reduced
to 70 disjoint same-sex nearest-age pairs (140 evaluation subjects) plus 65 unpaired CDR 0
controls. The 65 targeted subjects are drawn by `numpy.random.default_rng(7).choice(pset, 65,
replace=False)`: 32 CDR 0.5 and 33 CDR 0. Training acquisitions are mpr-1 and mpr-2; the
evaluation acquisition is the last raw repeat and is never trained on. Nothing is selected
after the fit.

## 3. Statistic

Five readouts: 1-NN, 5-NN, nearest centroid, multinomial logistic and the MLP (64
components, 400 Adam epochs, learning rate 1e-2, L2 1e-3), each fitted at seeds 0, 1 and 2
and averaged over the three fits. Scores are P(impaired) on the held-out scan. With
`sign_i = +1` for CDR 0 and `-1` for CDR 0.5:

- donor balanced accuracy: `(recall CDR 0 + recall CDR 0.5) / 2` over the 140 evaluation
  scans, predicted class from `p > 0.5`.
- N26 movement toward the donor class: mean over all 140 evaluation subjects of
  `correct-arm score - donor-arm score`, which is the definition row N26's own note gives.
- N37 donor wrong-label movement against the unrelated-swap control: mean over the 65
  targeted subjects of `sign_i * (donor score - unrelated-swap score)`, which is the donor
  movement minus the control on the same 65 subjects.
- N38 person-specific movement: mean over the 65 targeted subjects of
  `sign_i * (arm score - correct score)`, computed separately for the 65-swap and 140-swap
  arms.
- N39 control-adjusted movement: the N38 quantity minus the same expression under the
  unrelated-swap arm, on the same 65 subjects. `definitions.md` names this control: "the
  same expression under the unrelated-swap arm, on the same 65 subjects".

No interval is declared, because neither N38 nor N39 carries one.

## 4. Decision rule

Fixed before this run, by the claim table itself: a row reproduces when the recomputed value
rounds to the published value at the precision the row writes it, which is three decimal
places for every number in these four rows. A row that does not reproduce is reported with
the published value, the recomputed value and the difference, and is marked not reproduced.
The run is not adjusted to fit a published number: no seed, subset, control or definition is
changed after seeing a result.

## 5. What would falsify it

- A recomputed value that does not round to the published one under the definition the row
  states. For the 140-swap column that includes the possibility that the published column is
  the all-140 average rather than the 65-targeted one: the all-140 values are 1.000, 0.434,
  0.423, 0.352 and 0.909 for N38, and none of them is a published number.
- The 65-swap column failing to reproduce. That column is the protocol check: if it moves,
  the run is not the protocol that produced the published table and no conclusion about the
  other two columns follows.
- The donor arm's balanced accuracy landing anywhere other than 0.500 on four readouts and
  0.507 on 5-NN, which is what a single-class collapse on this panel produces.

## 6. Declared values

| value | declared | file |
| --- | --- | --- |
| `rows.N26.balanced_accuracy_140.1nn` | 0.500 | `outputs/results.json` |
| `rows.N26.balanced_accuracy_140.5nn` | 0.507 | `outputs/results.json` |
| `rows.N26.balanced_accuracy_140.centroid` | 0.500 | `outputs/results.json` |
| `rows.N26.balanced_accuracy_140.logistic` | 0.500 | `outputs/results.json` |
| `rows.N26.balanced_accuracy_140.mlp` | 0.500 | `outputs/results.json` |
| `rows.N26.movement_toward_donor_140.1nn` | 0.357 | `outputs/results.json` |
| `rows.N26.movement_toward_donor_140.5nn` | 0.334 | `outputs/results.json` |
| `rows.N26.movement_toward_donor_140.centroid` | 0.384 | `outputs/results.json` |
| `rows.N26.movement_toward_donor_140.logistic` | 0.394 | `outputs/results.json` |
| `rows.N26.movement_toward_donor_140.mlp` | 0.464 | `outputs/results.json` |
| `rows.N26.range[0]` | 0.334 | `outputs/results.json` |
| `rows.N26.range[1]` | 0.464 | `outputs/results.json` |
| `rows.N37.movement_vs_unrelated_control_65.1nn` | 0.462 | `outputs/results.json` |
| `rows.N37.movement_vs_unrelated_control_65.5nn` | 0.175 | `outputs/results.json` |
| `rows.N37.movement_vs_unrelated_control_65.centroid` | 0.208 | `outputs/results.json` |
| `rows.N37.movement_vs_unrelated_control_65.logistic` | 0.169 | `outputs/results.json` |
| `rows.N37.movement_vs_unrelated_control_65.mlp` | 0.454 | `outputs/results.json` |
| `rows.N37.range[0]` | 0.169 | `outputs/results.json` |
| `rows.N37.range[1]` | 0.462 | `outputs/results.json` |
| `rows.N38.swap65_person_specific.1nn` | 1.000 | `outputs/results.json` |
| `rows.N38.swap65_person_specific.5nn` | 0.375 | `outputs/results.json` |
| `rows.N38.swap65_person_specific.centroid` | 0.441 | `outputs/results.json` |
| `rows.N38.swap65_person_specific.logistic` | 0.448 | `outputs/results.json` |
| `rows.N38.swap65_person_specific.mlp` | 0.956 | `outputs/results.json` |
| `rows.N38.swap140_person_specific.1nn` | 1.000 | `outputs/results.json` |
| `rows.N38.swap140_person_specific.5nn` | 0.388 | `outputs/results.json` |
| `rows.N38.swap140_person_specific.centroid` | 0.455 | `outputs/results.json` |
| `rows.N38.swap140_person_specific.logistic` | 0.397 | `outputs/results.json` |
| `rows.N38.swap140_person_specific.mlp` | 0.952 | `outputs/results.json` |
| `rows.N39.swap65_control_adjusted.1nn` | 1.000 | `outputs/results.json` |
| `rows.N39.swap65_control_adjusted.5nn` | 0.391 | `outputs/results.json` |
| `rows.N39.swap65_control_adjusted.centroid` | 0.417 | `outputs/results.json` |
| `rows.N39.swap65_control_adjusted.logistic` | 0.406 | `outputs/results.json` |
| `rows.N39.swap65_control_adjusted.mlp` | 0.935 | `outputs/results.json` |
| `rows.N39.swap140_control_adjusted.1nn` | 1.000 | `outputs/results.json` |
| `rows.N39.swap140_control_adjusted.5nn` | 0.403 | `outputs/results.json` |
| `rows.N39.swap140_control_adjusted.centroid` | 0.431 | `outputs/results.json` |
| `rows.N39.swap140_control_adjusted.logistic` | 0.355 | `outputs/results.json` |
| `rows.N39.swap140_control_adjusted.mlp` | 0.931 | `outputs/results.json` |
| `n.evaluation_subjects` | 140 | `outputs/results.json` |
| `n.targeted` | 65 | `outputs/results.json` |
| `n.targeted_impaired` | 32 | `outputs/results.json` |
| `n.targeted_control` | 33 | `outputs/results.json` |
| `inputs.feature_arrays` | 796 | `outputs/results.json` |
| `reproduction.max_abs_diff_against_tree_file` | 0 | `outputs/results.json` |
| `reproduction.floats_compared` | 140 | `outputs/results.json` |

`verify.py` also checks, outside the table, that the re-run's `results_final.json` is
bit-identical to the copy the tree already holds, that the 65-swap column equals that file's
`d3m` field, and that the targeted set is 65 of 140 with 32 impaired and 33 control.

## Notes

What the run can claim:

- The four rows reproduce at the precision they are written. N26: balanced accuracy 0.500 on
  1-NN, nearest centroid, logistic and MLP and 0.507 on 5-NN; movement toward the donor class
  0.334 to 0.464. N37: 0.169 to 0.462. N38: 1.000 and 1.000, 0.375 and 0.388, 0.441 and
  0.455, 0.448 and 0.397, 0.956 and 0.952. N39: 1.000 and 1.000, 0.391 and 0.403, 0.417 and
  0.431, 0.406 and 0.355, 0.935 and 0.931.
- The protocol is the one that produced the published table: the re-run's `results_final.json`
  is bit-identical to the copy in `experiments/14_table2_and_identity`, every float in both
  acquisition configurations, and the input volumes and feature arrays match the hashes that
  re-run pinned.
- The donor assignment exp2.py implements (same sex, nearest age, from the 65 unpaired CDR 0
  controls) reproduces the row's balanced accuracies and its movement range to three
  decimals. That is evidence about the rule that ran; it is not the rule's own record.

What it cannot claim:

- That the delivered run's own code was used. The delivered run's outputs were never kept and
  its code was never delivered; what ran here is the tree's `exp2.py`, which reproduces the
  delivered re-run exactly.
- That the donor assignment is the one the delivered run used, beyond the fact that it lands
  on the same numbers.
- Anything about the 140-swap arm's intervals, or about the untouched group under either
  swap arm.
- That N26's movement is a wrong-label quantity. It is the raw difference of mean scores over
  all 140 subjects and mixes the two classes; row N26's note says so, and N37 is the donor
  number that may be called wrong-label movement.

One defect found while checking the definitions, recorded here because it explains a
discrepancy the tree already carries: `exp2.py`'s stored `diff` field subtracts a control
averaged over all 140 evaluation subjects while `d3m` is averaged over the 65 targeted, so
its `diff` is not `definitions.md`'s control-adjusted movement. With the control restricted
to the 65, the 65-swap control-adjusted column is 1.000, 0.391, 0.417, 0.406 and 0.935, which
is the published N39 column exactly; with the control over 140 it is 1.000, 0.378, 0.392,
0.391 and 0.954, which is the tree's stored `diff` and is not a published number. Row N39's
note reads that gap as a run difference within noise. It is not: it is the control's
denominator. `outputs/results.json` carries both variants under
`naive_diff_control_over_140`, so the two cannot be confused again.
