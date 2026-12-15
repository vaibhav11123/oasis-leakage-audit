# Aggregate verification package

Four 4x4 confusion matrices, one per split policy and scoring unit, and paired correctness counts, all
aggregate. No subject identifiers, no per-slice predictions, no probabilities. It needs Python 3 and
nothing else: no packages, no data, no access to the study's repository.

| file | what it is |
| --- | --- |
| `aggregate.json` | the four matrices, the paired counts, the class order, and the expected values the check asserts |
| `check.py` | recomputes accuracy and balanced accuracy from each matrix, and the exact McNemar test from each pair of counts |
| `MANIFEST.sha256` | SHA-256 of every file here |

## Run it

    python3 check.py

It prints each cell with its accuracy, balanced accuracy and item count, then each scoring unit's paired
counts and McNemar p-value, and exits non-zero if anything disagrees with the expected values recorded in
`aggregate.json`. To check a copy somewhere else: `python3 check.py --file /path/to/aggregate.json`.

## What the numbers are

Built from the retained predictions of the converged linear run (`linear_converged_20261215`) by
`build.py` in this directory: per-slice probabilities, argmax for the slice-level cell, and the mean
probability per subject for the patient-level cell, which is the readout the report quotes.

| cell | accuracy | balanced accuracy | items |
| --- | --- | --- | --- |
| slice-random split, patient level | 0.8300 | 0.5279 | 347 |
| slice-random split, slice level | 0.8329 | 0.5417 | 86,437 |
| patient-grouped split, patient level | 0.7666 | 0.2736 | 347 |
| patient-grouped split, slice level | 0.7546 | 0.2997 | 86,437 |

Paired correctness, slice-random against patient-grouped, both correct / slice-random only /
patient-grouped only / neither: 266 / 22 / 0 / 59 at patient level, McNemar p = 4.8e-07; and
64,888 / 7,105 / 337 / 14,107 at slice level, where the exact p-value underflows double precision and
prints as 0, meaning smaller than about 1e-300.

Balanced accuracy is the mean of per-class recalls over the classes present in the matrix. The McNemar
test is exact and two-sided: twice the smaller tail of a binomial with n = b + c at p = 0.5, capped at 1.
