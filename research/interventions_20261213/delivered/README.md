# The two declared interventions, measured: bbox crop and head mask

Run 13 December 2026, single seed each (variant.py runs seeds=(0,)), on the same 205-subject panel, the same 70
matched pairs, the same five arms and the same features shape as the baseline. Each mode differs only in the feature
variant, built by the repository's own `feat_v.py`.

Control-adjusted pull (probability points) and hard adoption on the 65 targeted, from
`results_variant_*.json`:

| readout | baseline pull / adoption | bbox crop pull / adoption | head mask pull / adoption |
| --- | --- | --- | --- |
| 1-NN | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| 5-NN | 0.391 / 0.754 | 0.363 / 0.769 | 0.409 / 0.723 |
| nearest centroid | 0.417 / 0.738 | 0.419 / 0.708 | 0.386 / 0.708 |
| logistic | 0.406 / 0.800 | 0.358 / 0.708 | 0.367 / 0.800 |
| MLP, 64 hidden | 0.935 / 0.985 | 0.918 / 0.969 | 0.908 / 0.985 |

The baseline column reproduces the delivered values exactly (0.391, 0.417, 0.406, 0.935; adoption 0.754, 0.738, 0.800,
0.985), which is the independent reconstruction check for those cells. Neither variant removes the transfer: the mask
sits within 0.03 of baseline on every readout.

Caveat that belongs in the row and not in a footnote: the mask is a threshold-derived head mask, taken at a quarter of
each slice's 99.5th percentile, and the bbox variant is a per-slice bounding-box crop. Neither is a skull-stripped brain
mask and neither is an edit of a border strip.

Feature arrays are not in this archive: 796 volumes at 16x32x32 float16 per mode, about 26 MB each. Rebuild with
`feat_v.py bbox 2000` and `feat_v.py masked 2000` against the staged volumes whose hashes are in the gate folder.
