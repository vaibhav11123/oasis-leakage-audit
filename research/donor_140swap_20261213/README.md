# donor_140swap_20261213

The four claim rows whose run outputs were never kept, recomputed from the repository's own
code on the public mirror. All four reproduce at the precision they are written.

| row | what it carries | verdict |
| --- | --- | --- |
| N26 | donor-arm balanced accuracy and movement toward the donor class | reproduced |
| N37 | donor wrong-label movement against the unrelated-swap control | reproduced |
| N38 | 65-swap against 140-swap, person-specific movement | reproduced |
| N39 | 65-swap against 140-swap, control-adjusted movement | reproduced |

## What ran

`run.py` stages nothing of its own. It checks the inputs against the hashes the Table 2
re-run pinned, runs `experiments/03_wrong_label_adoption/exp2.py` unmodified, checks that
the `results_final.json` it writes is bit-identical to the copy in
`experiments/14_table2_and_identity`, and computes the four rows from
`scores_per_subject.csv` and `label_swaps.csv`. The only code this probe adds is the two
statistics the tree never computed: the donor arm's balanced accuracy, and the 140-swap
movement restricted to the 65 targeted subjects.

Inputs, from `https://huggingface.co/datasets/ProbioticFarmer/oasis-1-lab-processed`
(public and ungated, checked through the dataset API):

| item | sha256 |
| --- | --- |
| `sessions.parquet` | `968d85744a634a2f3e77fa7d37a83469800a65a3980e33c71000179866d944ff` |
| 796 raw volumes, hash of the sorted per-file list | `86c8406e5c130a19b13e221da545312a4a34864ac8b1d23bd383b7ba0cfcf5f5` |
| 796 feature arrays, hash of the sorted per-file list | `5ce7e6f34d9539514eba8cd99da0c7b268d1111404204bd06a0455557ae02bd3` |

The feature hash matching the re-run's pin is what says the 16x32x32 arrays here are the
ones the published table was computed from, not merely arrays built the same way.

## Results

Per readout, at the precision the rows write.

| row | 1-NN | 5-NN | nearest centroid | logistic | MLP |
| --- | --- | --- | --- | --- | --- |
| N26 donor balanced accuracy | 0.500 | 0.507 | 0.500 | 0.500 | 0.500 |
| N26 movement toward the donor class | 0.357 | 0.334 | 0.384 | 0.394 | 0.464 |
| N37 donor vs unrelated control | 0.462 | 0.175 | 0.208 | 0.169 | 0.454 |
| N38 65-swap | 1.000 | 0.375 | 0.441 | 0.448 | 0.956 |
| N38 140-swap | 1.000 | 0.388 | 0.455 | 0.397 | 0.952 |
| N39 65-swap, control-adjusted | 1.000 | 0.391 | 0.417 | 0.406 | 0.935 |
| N39 140-swap, control-adjusted | 1.000 | 0.403 | 0.431 | 0.355 | 0.931 |

The published rows carry the ranges 0.334 to 0.464 (N26) and 0.169 to 0.462 (N37); those
are the minimum and maximum over the five readouts above.

## The control's denominator

The 140-swap column exists in two versions and they are not interchangeable. `exp2.py`
stores `d23`, the person-specific 140-swap movement averaged over all 140 evaluation
subjects, and stores `diff` as `d3m` (65 targeted) minus a control averaged over all 140.
Neither is the published column. `definitions.md` puts the control on the same 65 subjects
as the arm, and with that control the published N39 column comes back exactly:

| readout | published N39, 65-swap | control on the 65 | control on the 140 (exp2.py's `diff`) |
| --- | --- | --- | --- |
| 1-NN | 1.000 | 1.000 | 1.000 |
| 5-NN | 0.391 | 0.391 | 0.378 |
| nearest centroid | 0.417 | 0.417 | 0.392 |
| logistic | 0.406 | 0.406 | 0.391 |
| MLP | 0.935 | 0.935 | 0.954 |

Row N39's note reads the gap between its published numbers and the re-run's `diff` as a
run difference within noise. It is not a run difference; it is the control's denominator.
`outputs/results.json` keeps both variants, under `arms.*.control_adjusted_65` and
`naive_diff_control_over_140`, so the two cannot be carried under one name again. This probe
does not edit the claim table; the rows it bears on are in `patches/claim_rows.json`.

## What this cannot claim

- That the delivered run's code was used. The delivered run's outputs were never kept and
  its code was never delivered. What ran is the tree's `exp2.py`, and it reproduces the
  delivered re-run bit for bit, which is the strongest statement the tree supports.
- That the donor assignment is the rule the delivered run used. `exp2.py` assigns each
  targeted subject the nearest-age same-sex unpaired CDR 0 control; that assignment
  reproduces the row's balanced accuracies and movement range to three decimals, which is
  evidence about the rule, not a record of it.
- Intervals for N38 or N39. Neither row carries one and none is computed here.
- That N26's movement is a wrong-label quantity. It averages a raw score difference over all
  140 subjects and mixes the two classes; row N26's note says so, and N37 is the donor
  number that may be called wrong-label movement.

## Regenerating

```sh
export OASIS_AUDIT_DATA_ROOT=~/oasis-audit-data
# stage sessions.parquet under $OASIS_AUDIT_DATA_ROOT/wrong_label/ and the 796 volumes
# under wrong_label/vol/ (the two hashes above), then:
python3 research/donor_140swap_20261213/run.py
python3 research/donor_140swap_20261213/verify.py
```

`run.py` builds the feature arrays if they are not staged, checks their hash, and runs
`exp2.py`. On one core the whole thing takes about 40 seconds once the inputs are on disk;
staging the 796 volumes took 89 seconds and building the 796 feature arrays 82 seconds.
