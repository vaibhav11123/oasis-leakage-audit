# 07 Dallas Lifespan Brain Study: a rate on the existence proof

**Paper:** section 5, "A second cohort puts a rate on that existence proof" and the T1
against T2 paragraphs. **Claim rows:** D01-D21.

The run's own documents are beside this file and are the authority on what it did:
`README_dallas.md` (T1 protocol, results, post-hoc controls), `SPEC.md` (frozen
protocol, hashed before any number), `README_T2.md`, `SPEC_T2.md`, `STATE_T2.md`, and
`commands.log` (the command sequence with times).

## Scripts

| script | what it produces | paper name |
| --- | --- | --- |
| `code/extract1.py` | world-grid resample, head mask, block mean to 44x52x44 | the frozen preprocessing |
| `code/extract2.py` | cohort template from wave-1 blocks, 12-parameter affine refinement | the alignment that stands in for atlas registration |
| `code/mkmanifest.py` | per-volume sha256, size and QC metrics | the manifest behind the QC gate |
| `code/prep.py` | QC gate, per-voxel standardisation and PCA(120) fitted on wave-1 rows only | the feature space |
| `code/exp_e1e2.py` | rank-1 recovery and the five identity readouts, wave 1 to 2 and wave 1 to 3 | D02, D03, D04, D07 |
| `code/exp_e3.py` | shuffled-label control, 25 seeds, arms A, B and D | D06 |
| `code/exp_e5.py` | age bands and the interval correlation | D05 |
| `code/posthoc.py` | intensity-histogram-only control and the PC-count sensitivity | the post-hoc section of `README_dallas.md` |
| `code/matched.py` | the T1 arms restricted to the same 86 people as the T2 arm | D18 |
| `code/extract1_t2.py`, `extract2_t2.py`, `prep_t2.py`, `exp_t2.py` | the T2 arms: T1 gallery against T2 query at the same visit, and T2 against T2 over eight years | D09-D17, D20 |
| `regenerate.sh` | the whole run from an empty directory | the run's own end-to-end script |

## Seeds and hyperparameters

25 shuffled-label seeds, 1000 to 1024, in both `exp_e3.py` and the T2 arms; PCA
`random_state` 0; MLP `random_state` 0, hidden 256, alpha 1e-3, max_iter 800;
logistic C=1.0, max_iter 2000; person-level bootstrap 5,000 resamples with seed 7.
Clopper-Pearson intervals for every rate. The T2 arm runs 85 PCA components because an
86-row gallery cannot supply 120, declared in `SPEC_T2.md` before the run.

## What is not shipped

`inputs/` (participants.tsv, the 29,008-line bucket inventory keys.tsv, the two
per-volume manifests), `predictions/` (per-person identity predictions and the wave-1
template) and `results/` (per-person ranks, per-seed control rows, aggregate JSON).
`checksums.sha256` names 55 files from the run folder and is kept as provenance; run
against the code alone it reports the unshipped ones as missing, which is expected.
`regenerate.sh` stops with a message if `inputs/keys.tsv` is absent rather than
downloading a listing it cannot verify.

## Getting the data

ds004856 is CC0, no account: https://s3.amazonaws.com/openneuro.org/ds004856/ ,
DOI 10.18112/openneuro.ds004856.v1.3.0. The run used 412 T1w volumes (2.9 GB) and 248
T2w volumes (2.34 GB). Sizes and hashes per volume are in the run's manifests, which
are not shipped; `docs/data-availability.md` records the dataset-level facts.
