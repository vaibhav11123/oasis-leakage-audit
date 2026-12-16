# Dallas cohort arm, re-run: claim rows D01-D21

Re-run of `experiments/07_dallas` from the tree at commit
`d9397544a515126e15b3af8cc39891de7461e95f`, against OpenNeuro **ds004856 v1.3.0**
(Park et al., *Sci Data* 12, 846 (2025), doi 10.1038/s41597-025-04847-7; dataset DOI
10.18112/openneuro.ds004856.v1.3.0). CC0, public, plain HTTPS, no account, no credential.
Run on 2026-12-12, IST.

## Headline

**All nineteen non-regenerated rows reproduce exactly.** Every point estimate this run
produced is identical to the published one at the precision the claim table quotes, and
identical to four decimals where the underlying JSON carries four. Not one row moved
inside its interval, because none moved at all.

A second, independent execution from an **empty data root**, driven only by
`regenerate.sh` and the shipped code, reproduced **all 31 recorded outputs bit-for-bit**
(`outputs.sha256`, 31 of 31 OK, 0 failed) and all **660 input volumes hash-for-hash**
(`inputs/inputs_sha256.txt`, identical to the run's). The arm is deterministic from
public data. This is the answer the row status needs: the numbers are not a quotation of
a run nobody can reach, they are what the shipped protocol produces.

## Row by row

Published value is from `claim_table.csv`. "This run" is from `outputs/` here.

| row | published | this run | verdict | backed by |
|---|---|---|---|---|
| D01 | 162 people, 60-89, MMSE 26-30, gap 3.86 y (2.51-5.07), 58 M / 104 F | 162, 60-89, 26-30, 3.862 y (2.51-5.07), 58 M / 104 F | reproduces | `inputs/participants.tsv`, `outputs/manifest.csv` |
| D02 | 49/162 = 0.3025, CP [0.2329, 0.3795] | 49/162 = 0.3025, [0.233, 0.379] | reproduces | `outputs/e1e2_summary.json`, `outputs/rank1_w1w2.csv` |
| D03 | same 0.434, different 0.168 | 0.4336, 0.1679 | reproduces | `outputs/e5_summary.json` |
| D04 | 29/88 = 0.3295, [0.2330, 0.4379] | 29/88 = 0.3295, [0.233, 0.438] | reproduces | `outputs/e1e2_summary.json`, `outputs/rank1_w1w3.csv` |
| D05 | rho 0.015 p 0.85; 0.076 p 0.48 | 0.015 / 0.854; 0.076 / 0.479 | reproduces | `outputs/e5_summary.json` |
| D06 | A 0.566-0.629, B 0.487-0.500, D 0.490-0.503 | A 0.566-0.629, B 0.487-0.500, D 0.490-0.503 | reproduces | `outputs/e3_w1w2.json`, `outputs/shuffled_w1w2.csv` |
| D07 | 1-NN 32, 5-NN 17, centroid 32, logreg 52, MLP 51 | 32, 17, 32, 52, 51 | reproduces | `outputs/readouts_w1w2.json`, `predictions/preds_w1w2.npy` |
| D08 | whole-head arm, 4 mm blocks, 100,672 dims | 44x52x44 = 100,672 | reproduces | `outputs/prep_meta.json`, `code/extract1.py`, `code/extract2.py` |
| D09 | 10/162 = 0.0617, [0.030, 0.111] | 10/162 = 0.0617, [0.030, 0.111] | reproduces | `outputs/T2_arm2_2P.json` |
| D10 | 9/162 = 0.0556, [0.026, 0.103] | 9/162 = 0.0556, [0.026, 0.103] | reproduces | `outputs/T2_arm2_2S.json` |
| D11 | A 0.513-0.518, B 0.486-0.491, D 0.484-0.503 | identical | reproduces | `outputs/T2_arm2_2P.json`, `outputs/T2_arm2_2S.json` |
| D12 | three limits declared before the run | declarations as shipped | nothing to recompute | `code/SPEC_T2.md` |
| D13 | scope of the claim | not a measurement | not a row this run can move | paper section 5 |
| D14 | 35/86 = 0.4070, [0.302, 0.518] | 35/86 = 0.4070, [0.302, 0.518] | reproduces | `outputs/T2_arm1.json` |
| D15 | 1-NN 9, centroid 9, logreg 10, MLP 7, 5-NN 5 | 9, 9, 10, 7, 5 | reproduces | `outputs/T2_arm2_2P.json` |
| D16 | 1-NN 35, centroid 35, logreg 35, MLP 34, 5-NN 10 | 35, 35, 35, 34, 10 | reproduces | `outputs/T2_arm1.json` |
| D17 | A 0.623-0.690, B 0.479-0.499, D 0.494-0.507 | identical | reproduces | `outputs/T2_arm1.json` |
| D18 | T2 8 y 0.407, T1 4 y 0.407, T1 8 y 0.337 | 35/86, 35/86, 29/86 = 0.4070, 0.4070, 0.3372 | reproduces | `outputs/matched86.json` |
| D19 | scanner and coil across three epochs (citation) | not re-verified against the publication in this run | outside the code | Park et al. 2025 |
| D20 | 85 components T2 arm, 120 T1 arm | 85 and 120 | reproduces | `outputs/prep_t2_meta.json` |
| D21 | 0.34 to 0.41 across the two eight-year arms | 0.3372 and 0.4070 | reproduces | `outputs/T2_arm1.json`, `outputs/matched86.json` |

Nineteen rows are the ones that were not regenerated before: D02-D12, D14-D18, D20, D21
(the eighteen marked `quoted`) plus D01, which is marked `cohort` and is recomputed by
this run. D13 is a scope statement and D19 a citation, so they are not rows a rerun can
settle; D19 was not re-read from the publication here.

## Two independent agreements that make the rest believable

- PCA explained variance 0.9337, which the run's own `commands.log` records as 0.9337.
- The T1 transform replay in `prep_t2.py` reports max |Z_rebuilt - Z_frozen| = 2.384e-06,
  which README_T2.md records as 2.38e-06. That replay is an internal check written by the
  original run; landing on the same sixth decimal means the feature space is the same
  feature space, not a similar one.

## Files

    README_RUN.md          this file
    commands.log           the commands, in order, with times and pass counts
    seeds.md               seeds and hyperparameters, as shipped
    outputs.sha256         checksums of the 31 deterministic outputs
    regenerate.sh          end-to-end rebuild from an empty data root
    code/                  experiments/07_dallas/code as shipped, plus two added scripts (below),
                           plus SPEC.md, SPEC_T2.md, README_dallas.md, README_T2.md, STATE_T2.md
    src/oasis_audit/       paths.py, the one file the scripts' path shim imports
    inputs/                participants.tsv, keys.tsv, inputs_sha256.txt (660 volumes),
                           manifest.csv (412 T1 rows), manifest_t2.csv (248 T2 rows),
                           need.txt, need_t2.txt
    outputs/               every JSON and CSV the experiments write, plus Z.npy, the two
                           templates and the two prep metadata files
    predictions/           per-subject predictions, which is what makes the rows regenerated
                           rather than quoted: preds_w1w2.npy, preds_w1w3.npy (5 readouts x N),
                           preds_arm1.npy, preds_arm2_2P.npy, preds_arm2_2S.npy, and the
                           gallery/query score matrices arm1_G/Q, arm2_G/Q_2P/Q_2S
    logs/                  stdout of every stage

Per-subject predictions are 162x5 int arrays and 120-float score matrices: 4.5 MB for the
whole run folder. That is small enough to ship and it is the point, because a rate with no
per-person predictions cannot be checked.

## How to regenerate

    ./regenerate.sh /path/to/empty/root

Needs python3 with numpy 2.2.6, scipy 1.15.3, scikit-learn 1.7.2, nibabel 5.4.2 and curl.
It downloads 660 volumes (5.0 GB), runs the frozen chain, runs every experiment, then
checks its outputs against `outputs.sha256`. On this box: 90 s download, 6.5 min T1
resample, 5.5 min T1 refine, 4.5 min T2 resample, 3.5 min T2 refine, 2.5 min experiments.

The script is stage-guarded, so re-invoking it after an interruption continues. **Do not
kill it mid-refine:** `extract2.py` and `extract2_t2.py` buffer their `reg_qc` lines and a
SIGTERM between saving a volume and flushing that line loses the line, which the QC gate
then reads as NCC 0.0 and excludes the volume. This run hit exactly that while testing the
script under a 110-second driver: 41 volumes lost their QC line and the T1 cohort came out
at 147 instead of 162. The fix is the one the original run used (STATE_T2.md records the
same event): delete the feature files whose QC line is missing and re-run that stage. The
delivered test was completed that way and then matched on every output.

## Deviations from the tree, and why

1. **Repeated resumable passes.** The tree's `regenerate.sh` calls `extract1.py` and
   `extract2.py` once each, but both carry a hard 95-second self-limit and are written to
   resume; `commands.log` in the original records five passes. This run ran four passes for
   T1 and three for T2. Same code, same order, no parameter touched.
2. **`code/mkmanifest_t2.py` and `code/mklist_t2.py` are added.** The tree ships
   `mkmanifest.py` and `mklist.py`, which handle T1w only, and ships no generator for
   `manifest_t2.csv` or the T2 download list, although `prep_t2.py` and `extract1_t2.py`
   consume both. The two added scripts differ from the shipped ones only in the modality
   suffix and the directory they read. Their headers say so.
3. **`code/dl.sh`** is added so the download loop is one auditable command. It writes to a
   `.part` file and renames, so an interrupted download cannot leave a truncated volume
   that later passes as complete.
4. **`src/oasis_audit/paths.py`** is copied in because every script's path shim imports it;
   `regenerate.sh` puts `src/` on `PYTHONPATH`.
5. **T2 volumes live in `nii/`, not `nii_t2/`.** `extract1_t2.py` globs `nii/*T2w.nii.gz`, so
   they must. The T1 stages run before the T2 download so that `extract1.py`, which globs
   `nii/*.nii.gz`, never pulls T2 volumes into the T1 blocks or the T1 template.

Nothing was tuned. No threshold, seed, component count, fold or hyperparameter was
changed, and the run was executed once against the published values, not iterated toward
them.

## One discrepancy, recorded rather than smoothed

T2 registration NCC in this run runs 0.741 to 0.944, median 0.900. README_T2.md quotes
0.741 to 0.987, median 0.900. Same minimum, same median, same zero exclusions, same
nonzero-fraction range (0.452-0.573). One or a few volumes landed in a different Powell
local optimum on this box. It changes no QC decision and no claim row, but it is a real
difference between this run and the published one and it belongs in the open.

Also noted while reading the code, no effect on any row: SPEC.md says the person-level
bootstrap draws 5000 resamples; `exp_e3.py` and `exp_t2.py` as shipped draw 2000. No claim
row quotes a bootstrap interval from those arms (they quote Clopper-Pearson), so the
disagreement does not reach D01-D21.

## Disk and data handling

660 volumes, 5.0 GB; the data root peaked at 5.1 GB. The raw volumes are deleted once the
manifests, blocks, features and this tar exist. Nothing is redistributed here: the tar
carries derived per-subject predictions, not images. ds004856 is CC0, so there is no
licence obstacle, but the tar still ships no voxels.
