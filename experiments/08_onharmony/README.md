# 08 ON-Harmony: does the match travel with the person across scanners

**Paper:** none. ON-Harmony is not in the paper and has no row in `claim_table.csv`.
It is part of the same night's work and is included because it ran, with its own
README as the record.

`README_onharmony.md` is the run's own account: 20 participants, 165 T1w sessions, 8
scanner codes at 5 sites and 3 vendors, OpenNeuro ds004712 (CC0, no account). Its
headline: cross-scanner 1-NN identification 0.529 [0.429, 0.629] against chance 0.050;
same-scanner reference 0.689 on the nine people with repeats; the paired drop +0.189
[0.011, 0.352]; shuffled-label control 0.044 and derangement 0.033.

## Scripts

| script | what it produces |
| --- | --- |
| `scripts/extract.py` | defaced whole-head T1w to a fixed 4 mm grid (48x48x42) in a moment-normalised frame |
| `scripts/register3.py` | 6-parameter rigid registration of every volume to a study-specific mean template |
| `scripts/analysis.py` | the identity arms: 1-NN primary, 5-NN, nearest centroid, logistic and MLP leave-one-scanner-out; Clopper-Pearson and bootstrap intervals; the shuffled-label and derangement controls |
| `scripts/sens.py` | the pre-declared sensitivity analysis: drop volumes with registration NCC below 0.25 or rotation above 30 degrees |
| `scripts/montage2.py` | the registration check montage |
| `regenerate.sh` | the whole run from the public dataset |

## Seeds

25 shuffled-label seeds per ordered scanner pair, recorded individually; PCA
`random_state` 0; MLP `random_state` per seed; bootstrap 10,000 draws with seed 7. At
n=20 the PCA rank is 19, so the cross-scanner arm uses 19 components, declared in the
run's README.

## Inputs

ds004712 T1w images and sidecars, 165 volumes, 1.5 GB, downloaded by `regenerate.sh`
from s3.amazonaws.com/openneuro.org (CC0, no account). `manifest_sessions.csv` is kept
because it is the scanner table the results are read against. No images or derived
arrays are shipped.

## Verified from a fresh clone, 2026-12-12

This is the one experiment in the repository that runs end to end without asking anyone
for access, so it is the one the smoke test uses. From a fresh `git clone` of this
repository, with `OASIS_AUDIT_DATA_ROOT` pointing at an empty directory:

| stage | wall clock | result |
| --- | --- | --- |
| download 165 T1w volumes and sidecars (1.5 GB, public S3) | 34 s | 165 of 165 |
| `scripts/extract.py` | 32 s | 165 feature files |
| `scripts/register3.py` | 163 s | 165 of 165 registered, template from 20 reference volumes |
| `scripts/analysis.py` | 35 s | `results.json`, `predictions.csv`, `predictions_repeats.csv` |

The numbers that came out match this run's own README to the digit: the paired
cross-scanner arm at 0.500 [0.381, 0.607], the drop at +0.189 [0.011, 0.352], the
shuffled-label control at 0.044 and the derangement at 0.033 against chance 0.050, and
the discriminative readouts at 0.90 / 0.92 logistic and 0.90 / 0.90 MLP against chance
0.10. That is a reproduction of the run's published table from the public dataset, not a
new result.

## Running it

    OASIS_AUDIT_DATA_ROOT=/path/to/root bash experiments/08_onharmony/regenerate.sh

That downloads the volumes, then runs `extract.py`, `register3.py` and `analysis.py` and
writes `results.json`, `predictions.csv` and `predictions_repeats.csv` under the data
root. The delivered driver changed directory before resolving its own location, so a
relative invocation failed before downloading anything; the two lines are swapped here and
`CHANGES.md` section 10 records it. This is the one experiment in the repository that a
reader can run end to end without asking anyone for access, which is why it is the one the
smoke test uses.
