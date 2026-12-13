# Probe: interventions_20261213

Status: reconstructed after the run. Run date 2026-12-13. The delivered folder carries no
pre-registration; `config.json` `spec_note` says what that costs.

## 1. Question

Do the two declared interventions, a per-slice bounding-box crop and a threshold-derived head
mask, remove the wrong-label transfer?

## 2. Eligible population

The same panel, pairs, targeted set and five arms as `research/gate_wronglabel_20261213`: 205
documented OASIS-1 subjects at CDR 0 or 0.5 with at least three raw MPRAGE repeats, 70
disjoint same-sex nearest-age pairs, 65 targeted by seed 7, 65 unpaired CDR 0 controls, first
two repeats for training and the frozen last repeat for evaluation.

Each mode differs only in the feature array. The mask is a per-slice threshold at 0.25 of
that slice's 99.5th percentile; the bbox variant is a per-slice bounding-box crop. Neither is
a skull-stripped brain mask and neither is an edit of a border strip.

## 3. Statistic

Per readout and per mode: control-adjusted pull in probability points, and hard adoption on
the 65 targeted, both as the gate sweep defines them. Intervals are 1,000 pair-bootstrap
resamples at seed 11, and the run is a single seed (0), so the intervals are not seed-aware.

## 4. Decision rule

Written after the run. The delivered README reads the three columns against the baseline
column, and the baseline column is also the reconstruction check: it has to reproduce the
delivered Table 2 cells before a variant column means anything.

## 5. What would falsify it

- a variant that puts pull at or near zero on every readout, or adoption at chance
- a variant that moves pull out of the baseline interval on a readout, which would be a
  removal of the transfer rather than a small shift
- the baseline column failing to reproduce the delivered values, which would make the two
  variant columns unreadable

## 6. Declared values

| value | declared | file |
| --- | --- | --- |
| 1nn.diff | 1.0 | delivered/results_variant_baseline.json |
| 5nn.diff | 0.391 | delivered/results_variant_baseline.json |
| 5nn.adopt_t | 0.754 | delivered/results_variant_baseline.json |
| centroid.diff | 0.417 | delivered/results_variant_baseline.json |
| logistic.diff | 0.406 | delivered/results_variant_baseline.json |
| mlp.diff | 0.935 | delivered/results_variant_baseline.json |
| mlp.adopt_t | 0.985 | delivered/results_variant_baseline.json |
| 5nn.diff | 0.363 | delivered/results_variant_bbox.json |
| 5nn.ci[0] | 0.307 | delivered/results_variant_bbox.json |
| 5nn.ci[1] | 0.445 | delivered/results_variant_bbox.json |
| centroid.diff | 0.419 | delivered/results_variant_bbox.json |
| logistic.diff | 0.358 | delivered/results_variant_bbox.json |
| mlp.diff | 0.918 | delivered/results_variant_bbox.json |
| 5nn.diff | 0.409 | delivered/results_variant_masked.json |
| 5nn.ci[0] | 0.335 | delivered/results_variant_masked.json |
| 5nn.ci[1] | 0.471 | delivered/results_variant_masked.json |
| centroid.diff | 0.386 | delivered/results_variant_masked.json |
| logistic.diff | 0.367 | delivered/results_variant_masked.json |
| mlp.diff | 0.908 | delivered/results_variant_masked.json |

`verify.py` also checks, outside the table, that the baseline column agrees with the gate
sweep's own cells to 1e-4 when that probe is present, which is the third decimal they are
reported at. The two were produced by different
code paths, so the agreement is the independent reconstruction the delivered README claims.

## Notes

What this run can claim: on this panel and these arms, neither variant removes the transfer.
The head mask sits within 0.03 of baseline on every readout, and the bbox crop within 0.06.

What it cannot claim:

- that the mask is a brain mask. It is a threshold on each slice, and a skull-stripped
  comparison is a different run.
- that the intervals are seed-aware. `variant.py` runs seeds (0,) only, so a re-seed would
  move them and nothing here measures by how much.
- that the feature arrays are recoverable from the archive. They are not delivered: 796
  volumes at 16x32x32 float16 per mode, about 26 MB each, rebuilt by `feat_v.py` against the
  staged volumes whose hashes sit in the gate probe.
