# 13 The Dallas cohort, re-run

**Paper:** section 5, the second cohort. **Claim rows:** D01-D21.

One run, `dallas_rerun_2026-12-12`, made from this tree at commit `d939754` against OpenNeuro
ds004856 v1.3.0 (Park et al., *Sci Data* 12, 846 (2025)): CC0, public, plain HTTPS, no
account, no credential. `README_RUN.md` is the run's own account and comes first.

## What it settles

All nineteen rows that were not regenerated before reproduce exactly: D01 to D12, D14 to D18,
D20 and D21. Not one moved inside its interval, because none moved at all. D13 is a scope
statement and D19 a citation, so neither is a row a rerun can settle, and D19 was not re-read
from the publication in this run.

## The regeneration check is the part worth trusting

From an empty data root, `regenerate.sh` and the shipped code re-downloaded all 660 volumes
and reproduced all 31 recorded outputs bit for bit: `regeneration_check.txt` reads 31 OK and
0 failed, and `inputs/inputs_sha256_regen.txt` matches `inputs/inputs_sha256.txt` line for
line. A stranger with the public bytes gets these numbers, which is what makes the row status
mean something rather than a quotation of a run nobody can reach.

Seventeen of the 31 outputs ship here. The other fourteen are withheld (below), so a reader
re-verifying inside this repository covers seventeen of them; the rest need the package.

## A hazard in the shipped code, written down where the next person will hit it

`code/extract2.py` writes its QC log line through a buffered stream. If a run is terminated
before that buffer flushes, the line never reaches the log, the QC gate reads NCC 0.0 for that
volume, treats it as a failed registration and excludes it, and the cohort silently shrinks
from 162 people to 147 with no error raised anywhere.

How to catch it before it costs a cohort: check `inputs/manifest.csv` for any `reg_ncc0` of
exactly 0.0 sitting next to a nonzero `bytes`. A volume that downloaded fine and registered
badly enough to score exactly zero is far more likely to be the missing log line than a real
registration failure. How to recover: re-run the extraction for that volume rather than
resuming from a manifest that has already recorded the exclusion, because the manifest is
what the downstream steps read.

The run shipped here did not hit the hazard, and the check is a number rather than an
assurance: in `inputs/manifest.csv` the T1 registration NCC runs 0.588 to 0.915 with no zero,
and in `inputs/manifest_t2.csv` the second pass runs 0.741 to 0.944 with no zero. Both
manifests carry the 162-person panel.

## The T2 difference, stated rather than smoothed

T2 registration NCC runs 0.741 to 0.944 here against 0.741 to 0.987 published. The minimum
is identical at 0.741, the shipped manifest puts the median at 0.900, and one or two volumes
land in a different optimum rather than failing. No QC decision changed and no row moved. It
is recorded because a range that comes out narrower in a rerun is the kind of difference a
reader should see rather than discover.

## What is not here

Fourteen files are withheld, and `checksums.sha256` ships unmodified so all 89 files in the
package are named even where they are absent. That makes it provenance rather than a
checkable manifest, the same treatment as `06/out`, `07`, `11` and `12`.

- `predictions/*.npy`, nine per-subject prediction arrays: one row or one score per person.
- `outputs/Z.npy`, `outputs/template.npy`, `outputs/template_t2.npy`: derived arrays.
- `<root>/outputs/rank1_w1w2.csv` (under the data root, not in this tree), `<root>/outputs/rank1_w1w3.csv` (under the data root, not in this tree): per-participant ranks with the
  correctness flag.

The rule is the one this repository applies to every dataset: no per-subject predictions and
no derived arrays, whether or not the source data is redistributable. ds004856 is CC0, so
this is a house rule rather than a licence term, and `regenerate.sh` rebuilds all fourteen
from the public bytes in one pass.

## Running it

    bash experiments/13_dallas_rerun/regenerate.sh /path/to/workdir

It fetches ds004856 over plain HTTPS, verifies the 660 volumes against
`inputs/inputs_sha256.txt`, rebuilds the features and the arms, and compares the outputs
against `outputs.sha256`. No account, no credential, no restricted input.
