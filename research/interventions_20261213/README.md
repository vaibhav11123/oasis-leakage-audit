# interventions_20261213

Delivered 13 December 2026 as `interventions_20261213/` inside
`oasis_wronglabel_20261213.tar.gz`, in the same archive as
`research/gate_wronglabel_20261213/`. `delivered/` is the folder exactly as delivered,
unedited, and `config.json` pins all six files.

## What it holds

| path | what it is |
| --- | --- |
| `delivered/results_variant_baseline.json` | the baseline arm set: control-adjusted pull, interval, adoption on the targeted and untouched, donor and correct accuracy, for five readouts |
| `delivered/results_variant_bbox.json` | the same for the per-slice bounding-box crop |
| `delivered/results_variant_masked.json` | the same for the threshold-derived head mask |
| `delivered/variant.py` | the run: it takes the mode and re-executes the delivered `exp2.py` up to the arm call with the feature directory swapped |
| `delivered/feat_v.py` | the feature builder for the two variants |

## Provenance

The same staged volumes and sessions manifest as the gate probe. The feature arrays are not
in the archive: 796 volumes at 16x32x32 float16 per mode, about 26 MB each, rebuilt with
`feat_v.py bbox 2000` and `feat_v.py masked 2000` against those volumes.

## Regenerate

```sh
make probe-verify NAME=interventions_20261213   # the delivered values, no data needed
OASIS_AUDIT_DATA_ROOT=/path/to/root python3 research/interventions_20261213/run.py
```

`run.py` builds the two feature sets and runs the three modes. It needs the staged volumes
and no network.

## Claim rows

N16, N17, N18, N19. The baseline column reproduces the delivered cells exactly: 5-NN at
0.391 pull and 0.754 adoption, nearest centroid at 0.417 and 0.738, logistic at 0.406 and
0.800, MLP at 0.935 and 0.985. That is the independent reconstruction of those four rows by a
second code path, which is why they are named here.

The two variant columns back no claim row: nothing in the claim table carries 0.363, 0.419,
0.358, 0.918, 0.409, 0.386, 0.367 or 0.908.

## The intervals are 1,000-draw

`variant.py` draws 1,000 pair-bootstrap resamples, not the 2,000 the gate sweep and path3_out
use, and it runs one seed. The delivered README does not say either of those things. Both are
recorded in `config.json`, and the intervals here should not be compared with a 2,000-draw
interval as though the difference were a finding.

## What it cannot claim

That the interventions were tested as a skull-stripped mask. They were not. The mask is a
threshold at a quarter of each slice's 99.5th percentile, and the delivered README says so in
the row rather than in a footnote. The intervals are 1,000-draw and single-seed.
