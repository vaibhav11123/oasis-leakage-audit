# 06 Identity on the 205-panel at CDR 0 and 0.5, and the independence audit

**Paper:** section 5, "The first identity numbers are measured on the easiest 20 people
in the cohort". **Claim rows:** I01-I05, N27, N35, N36.

## Two things live here

1. **The 205-panel identity run** (`README_identity-205.md`, `run.sh`, `scripts/`,
   `out/`). Gallery is one raw acquisition per person (mpr-1), probe is a different
   acquisition of the same person (mpr-2 primary, mpr-3 and mpr-4 repeated), 205-class
   gallery, chance 1/205. 1-NN, nearest centroid, logistic and MLP each recover 204 of
   205; the single failure is subject 0330, whose probe matched 0345 and whose own
   identity ranked 110th. The deranged control scores 0 of 205 at every one of five
   seeds. Its own README is the authority on what the run does and does not support;
   the sentence it refuses to support is worth keeping: no OASIS-1 analysis can make a
   between-visit claim for impaired people, because the only repeat visits in the
   release belong to young controls.
2. **The independence audit** (`audit/`). Written from the written pipeline description
   and the release, without reading the original implementation, and delivered as
   `README_audit.md` says. `audit3_labels.py` re-counts the panel from the release's own
   workbook (205, split 135 and 70); `audit1_measure.py` measures repeat-acquisition
   identity per subject, header against header; `audit1_features_nz.py` is the same
   measurement under the alternative percentile reading; `audit2_retrieval.py` does the
   1-NN retrieval, reports the single error, and sweeps component counts and distance
   variants; `audit1_summary.py` prints the repeat correlations and the between-subject
   floor; `audit_lib.py` holds the hand-written Analyze 7.5 header parser.

## What the paper quotes, and from where

I01-I05 are the 20-person reliability subset: all aged 19 to 34, all non-demented, 25
seeds, 1-NN and MLP at 1.000, logistic 0.758, nearest centroid 0.700, chance 0.500,
with the two controls (person withheld from training, 0.460 to 0.482; person present
under a deranged label, 0.494 to 0.512). That run's code was not delivered. The
205-panel run in this directory is a different cohort and a different number, and it is
not a claim row. The paper says so in the same paragraph, and `claim_table.csv` marks
the caveat on every row that carries it.

## Seeds

Identity-205: derangement seeds 2000 to 2004, recorded one row per seed; MLP
`random_state` 1000; PCA `random_state` 0; no seed averaging anywhere, every number is
a count of people. Audit: none, because SVD, percentiles, block means and 1-NN are
deterministic, and there is one fixed gallery (mpr-1) / probe (mpr-2) split.

## The two checksum manifests in `out/`

`out/inputs.sha256` and `out/checksums.sha256` were delivered inside the run folder and
name files that are not shipped (`data/feat.dat`, `data/clinical.xlsx`,
`out/results.csv` and the rest). They are kept because they are provenance. Running
`sha256sum -c` against the code alone will report those files as missing: that means
an unshipped derived input, not a corrupt file. `make check` verifies
`runs/checksums.sha256`, which covers shipped files only.

## Running it

    bash run.sh RUN_DIR            # fetch, clinical, features, experiment
    bash run.sh RUN_DIR experiment # from a completed data/feat.dat

The fetch stage downloads the twelve OASIS-1 discs, about 16.5 GB, from
download.nrg.wustl.edu, which needs an OASIS account. `audit/` needs the same discs
extracted plus the release workbooks.
