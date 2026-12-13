# Data availability

No data is in this repository. This page names every dataset the runs used, with its
licence, its size, how to obtain it, whether it needs an account, and the sha256 of the
bytes the runs actually read where one was recorded.

Everything lands under one root, `OASIS_AUDIT_DATA_ROOT` (default `~/oasis-audit-data`).
The layout is in `README.md`.

## Summary

| dataset | licence | size | how to obtain | account needed | sha256 of the bytes used |
| --- | --- | --- | --- | --- | --- |
| OASIS-1 cross-sectional release, twelve discs | OASIS-1 data use agreement: non-commercial, no redistribution, request-based | about 16.5 GB compressed, about 27 GB of raw acquisitions, about 50 GB fully extracted | `download.nrg.wustl.edu/data/oasis_cross-sectional_disc1..12.tar.gz`, after the request at sites.wustl.edu/oasisbrains | **yes: an OASIS account** | all twelve recorded, below |
| OASIS-1 clinical workbook | same agreement | 436 rows, 416 subjects | the OASIS-1 page | **yes: an OASIS account** | `e603a8fd45e10acd83371291784bcc2d7d4f183e58fc5fae724b3f62753c54d9` |
| OASIS-1 reliability workbook (the 20 MR2 subjects) | same agreement | 20 subjects, two sessions | the OASIS-1 page | **yes: an OASIS account** | `a6c8d71025046dbc03f4c3463a5268475c35538ed86d4dbc94f91b1ab6f78a3d` |
| OASIS-1 facts sheet (PDF) | same agreement | not recorded | the OASIS-1 page | **yes: an OASIS account** | `6c792f2db944e7610557fb5bb5689dc2430d0d5c9550ba597adaf9e7a01a4d2d` |
| Kaggle OASIS-1 2D slice export | Kaggle page says Apache-2.0; the underlying images remain under the OASIS-1 agreement, which the Kaggle label does not override | 1,322,017,985 bytes as a zip; 86,437 JPEG slices, 1,417 acquisitions of 61 slices, 347 subjects | `kaggle.com/datasets/ninadaithal/imagesoasis` | **no: the download endpoint serves the archive with no credential at all** (checked 2026-12-13, see below) | `441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0` for the archive |
| Hugging Face processed volumes (`ProbioticFarmer/oasis-1-lab-processed`) | the dataset card's tag is `license: other`, which names no terms; the content is OASIS-1, so the OASIS-1 agreement still governs it | 876 raw volumes, 4.4 GB; the derived features are 31 MB of `.npy` at 16x32x32 float16 | `huggingface.co/datasets/ProbioticFarmer/oasis-1-lab-processed`; volumes at `sessions/<SID>/raw/<SID>_mpr-K_anon.nii.gz`, session metadata at `metadata/sessions.parquet` | **no: public and ungated, verified** | `968d85744a634a2f3e77fa7d37a83469800a65a3980e33c71000179866d944ff` (the session manifest); per-volume hashes not recorded |
| OpenNeuro ds004856 (Dallas Lifespan Brain Study) | CC0 | 242.6 GB in the bucket, 967 T1w volumes; the run used 412 T1w (2.9 GB) and 248 T2w (2.34 GB) | `https://s3.amazonaws.com/openneuro.org/ds004856/`, DOI `10.18112/openneuro.ds004856.v1.3.0` | **no** | per volume in the run's two manifests, which are not shipped; see below |
| OpenNeuro ds004712 (ON-Harmony) | CC0 | 165 T1w volumes, 1.5 GB | `https://s3.amazonaws.com/openneuro.org/ds004712/`, DOI `10.18112/openneuro.ds004712.v2.0.1` | **no** | all 165 in `experiments/08_onharmony/inputs_sha256.txt`, shipped |
| OASIS-1 clinical CSV, public mirror | the mirror repository's own licence; the content is the OASIS-1 clinical table, so the OASIS-1 agreement still applies to it | 436 rows, 416 subjects | `https://github.com/jddunn/dementia-progression-analysis/blob/master/oasis_cross-sectional.csv` | no | `2091ee6b8edc0fe2b6d507794cc0e90f0a0b318da497f58a1d357f54a8a9720d` for the mirror (MD5 `ecd859abdf68c60cf1ab704966bdda6c`) |

## Registered and pending, not shipped

Two cohorts appear on the replication page's list of six and are not in the table above,
because neither has been accessed and no byte of either is in this repository. They are
recorded here so that the register is complete and so that a reader does not mistake their
absence for an oversight.

| dataset | what it is | access route | status | data held |
| --- | --- | --- | --- | --- |
| MIRIAD (Minimal Interval Resonance Imaging in Alzheimer's Disease) | longitudinal MRI cohort, the third-party cohort the replication page names | registration through the UCL site | registered, awaiting the site administrator's enablement: registration submitted 12 December 2026 at 06:29, email verified, and the data use agreement accepted with its five terms | **none**: no data access yet |
| ADNI (Alzheimer's Disease Neuroimaging Initiative) | longitudinal cohort, the sixth name on that list | the ADNI application and data use agreement | **not filed**: this one needs the account holder to apply, and nothing has been submitted | **none**: no data access yet |

A reader should conclude from these two rows that no data from either cohort has been accessed
and that no number in the paper depends on either of them yet: they are named because the
replication plan names them, not because anything here rests on them.

Neither is a shipped dataset and neither has a licence recorded here, because no licence
has been granted: an application that is pending is not a permission, and writing the terms
of one as though it were would be the same error as quoting a number with no row behind it.
When either is granted, the row moves into the table above with its licence, size and the
sha256 of the bytes actually used.

**One of these needs an account.** The OASIS-1 release does: the discs and the two
workbooks require a data-use request to OASIS. The Hugging Face processed volumes do not,
which was checked rather than assumed: `GET huggingface.co/api/datasets/ProbioticFarmer/oasis-1-lab-processed`
returns `private: false`, `gated: false`, `disabled: false`, so the files download over
plain HTTPS with no token.

The Kaggle export does not need an account either, and this page said it did until
2026-12-13. `GET https://www.kaggle.com/api/v1/datasets/download/ninadaithal/imagesoasis`
with no cookie, no token and no browser user-agent returned 200 and a signed storage
redirect, and the bytes are 1,322,017,985 with sha256
`441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0`, which is the hash this
repository already pinned for the archive. The dataset page itself sits behind a bot
check; the download endpoint does not, which is the route a reader needs. The licence
position above is unchanged by that: the Apache-2.0 label is still the Kaggle page's and
the OASIS-1 agreement still governs the images. An earlier version of this page said otherwise on the strength
of the brief it was written from; that was wrong and is corrected here.

## OASIS-1: the twelve discs

sha256 as recorded by the 205-panel identity run in
`experiments/06_identity_205_and_audit/out/inputs.sha256`, before each tarball was
deleted. That file hashed four discs twice; the duplicate lines agree.

| disc | sha256 |
| --- | --- |
| disc1 | `dba4e59335b9df889ad9dade2a560af6cf87e2000012c70b438b585ca7d95073` |
| disc2 | `6b65979d07b76e906eb2d81ee84d834844061461396f1c9fc7d284a9c03bed5b` |
| disc3 | `7a9eba83b4a155262a938a47330d99c907e070ee845d0ad664cb9d66db62375f` |
| disc4 | `466b1a873a2f4a3d98f3901c7d06a459d65f674b2a996de9919baebeaa965ba7` |
| disc5 | `78d77f200bd55dda1756b6b2313c787ab0c4e9a065768f5bd15811a6d9d5b9b3` |
| disc6 | `ff4403850c3119e94559e2b4c803b9c69a7dcf31fccef2168c0d35f480adc08e` |
| disc7 | `cc2635f0864d57c417a115f7ec4d8c00b94f2b00a10bba43b49e2f9f67086cee` |
| disc8 | `394e38f15dd14f721385d5a5ee694ed47ed0447e7727bd49885780b0d7c2a67b` |
| disc9 | `a31876e00322e5e9a9bede9053c49626fed56aa9a72f97aa3b370f4d1e5d20a7` |
| disc10 | `24bece6af5b7076c3da8a4dceff18ab3cafaa13d07fc5ce6ae419b42bf25edc6` |
| disc11 | `3e3023b7a229fcc04b830acb7ffd0a2625c15ed3183b2623f429c0e95122b12e` |
| disc12 | `b0189de4bd922148a7a7956d8d3056278f0420f523a264d7a5cf799640cacacd` |

The three documents the audit read, with the URLs its manifest records and the sha256 it
took:

| file | URL | sha256 |
| --- | --- | --- |
| clinical workbook | `https://sites.wustl.edu/oasisbrains/files/2024/04/oasis_cross-sectional-5708aa0a98d82080.xlsx` | `e603a8fd45e10acd83371291784bcc2d7d4f183e58fc5fae724b3f62753c54d9` |
| reliability workbook | `https://sites.wustl.edu/oasisbrains/files/2024/04/oasis_cross-sectional-reliability-063c8642b909ee76.xlsx` | `a6c8d71025046dbc03f4c3463a5268475c35538ed86d4dbc94f91b1ab6f78a3d` |
| facts sheet | `https://sites.wustl.edu/oasisbrains/files/2024/03/oasis_cross-sectional_facts-bcc7a002dfb104f4.pdf` | `6c792f2db944e7610557fb5bb5689dc2430d0d5c9550ba597adaf9e7a01a4d2d` |

Citation, as the release requires: Marcus et al. 2007, *Journal of Cognitive
Neuroscience* 19(9):1498-1508, doi 10.1162/jocn.2007.19.9.1498.

## The Kaggle 2D slice export

Public, no OASIS request: a Kaggle account is enough to download it. It is a
redistribution of OASIS-1 slices, so the OASIS-1 agreement still governs what you may do
with the images, and `docs/input-schema.md` says the same. The archive is 1,322,017,985
bytes as a zip, as recorded in `experiments/09_exposure_control/FROZEN.md`. Layout
`Data/<class folder>/OAS1_dddd_MRn_mpr-k_ddd.jpg`, 61 slices per acquisition, class from
the folder name: 266 / 58 / 21 / 2 subjects at slice level 67,222 / 13,725 / 5,002 / 488.

No sha256 of the archive was recorded by any run. What was recorded is the hash of the
two derived exports the pipeline reads, so a reader who obtains the export can check that
their processing produced the same bytes:

| derived file | sha256 | where recorded |
| --- | --- | --- |
| `oasis_subject_scores_kaggle-9d892b4f.csv` | `9b694455409a35e0cf01625566fb8cc00a37d4c6d56c2270d3c2ac4c698f2f39` | `runs/provenance/predictions_adapter.json` |
| `oasis_slice_predictions_kaggle-4505ee3e.csv` | `d28bc2e18c8763c566f826ab5e04933e7ec5ae23712d0164325c1006b72d847d` | `runs/provenance/slice_aggregation.json` |
| the fold file `oasis_folds_347-4b8e2c19-8e8ca973.csv` | `f181585506f3e48415e50449981bb4e3b959c194187daa5a6f2a9dd885e005c3` | `runs/provenance/predictions_adapter.json` |

Those three are derived from the export and are not shipped either. They are listed
because they are what the published numbers were computed from, and a reader who
re-derives them can compare hashes rather than trust a table.

## OpenNeuro ds004856, the Dallas Lifespan Brain Study

CC0, so no account and no request. The bucket holds 242.6 GB and 967 T1w volumes; the
run downloaded 412 T1w volumes (2.9 GB) for the 162 people and 248 T2w volumes (2.34 GB)
for the two T2 arms. The 29,008-key bucket inventory the run used (`keys.tsv`) is a
listing of that public bucket and is not shipped; it can be regenerated from the S3
listing.

Per-volume sha256 and QC metrics are in the run's `inputs/manifest.csv` and
`inputs/manifest_t2.csv`, which are not shipped because they are per-participant tables.
`experiments/07_dallas/checksums.sha256` names 55 files from the run folder, including
those two, so it records what was there without shipping it.

Citation: Park et al., *Scientific Data* 12, 846 (2025), doi 10.1038/s41597-025-04847-7;
dataset DOI 10.18112/openneuro.ds004856.v1.3.0.

## OpenNeuro ds004712, ON-Harmony

CC0, no account. 165 T1w volumes, 1.5 GB, downloaded from the public bucket. Every
volume's sha256 is shipped in `experiments/08_onharmony/inputs_sha256.txt`, 330 lines
covering the images and their sidecars, so the exact bytes this run read are checkable
here without the data.

Citation: Warrington et al., *Scientific Data* 2025; dataset DOI
10.18112/openneuro.ds004712.v2.0.1.

## The clinical CSV mirror

The pair test reads the OASIS-1 clinical table. The copy used was the public mirror
`https://github.com/jddunn/dementia-progression-analysis/blob/master/oasis_cross-sectional.csv`,
because it needs no account; its 436 rows and its 416-subject / 100-impaired counts were
checked against the release description before use. No sha256 was recorded. If you want
the authoritative bytes, take the workbook from the OASIS-1 page instead, whose hash is
above, and export the CSV yourself.

## The Hugging Face processed volumes

Repository `ProbioticFarmer/oasis-1-lab-processed`. Layout: one directory per session,
`sessions/<SID>/raw/<SID>_mpr-K_anon.nii.gz`, with session metadata at
`metadata/sessions.parquet`. 876 raw volumes, 4.4 GB. The derived feature files the
pipeline works from are 31 MB of `.npy` at 16x32x32 float16, and they are regenerable
with `experiments/03_wrong_label_adoption/feat.py`.

This dataset is needed because **the release the audit uses is not the one this pipeline
reads**. The audit's own arms (06, and the audit itself) read the raw individual
acquisitions out of the twelve OASIS-1 discs, which are Analyze `.img`/`.hdr` pairs. The
wrong-label pipeline behind Table 2 reads NIfTI volumes: `feat.py` globs
`$OASIS_AUDIT_DATA_ROOT/wrong_label/vol/*.nii.gz`, and those volumes are not in the discs.
A reader who obtains the discs alone cannot rebuild the 16x32x32 features or Table 2. This
mirror is the route that has been taken: the re-run behind T01 to T03 in the claim table
reproduces all five readouts from these volumes with `feat.py` and `exp2.py` unmodified.

Access, licence and hashes, checked rather than claimed:

- **Access.** Public and ungated. The API returns `private: false`, `gated: false`,
  `disabled: false`, so no account and no token are needed.
- **Licence.** The card's tag is `license: other`, which names no terms. The content is
  OASIS-1, so the OASIS-1 agreement governs it whatever the mirror says.
- **The session manifest.** `metadata/sessions.parquet` downloads to
  `968d85744a634a2f3e77fa7d37a83469800a65a3980e33c71000179866d944ff`, and the datasets
  server reports that config as 436 rows and 29 columns, including `cdr`, `age`, `sex`,
  `n_raw_mprage_scans`, `raw_mprage_paths` and `is_test_retest_rescan`. The audit's
  205-panel subset is 205 of those sessions, 796 raw volumes.
- **The volumes are the release's volumes.** The identity work's validated chain, run on
  one of these volumes, reproduces the disc-built feature array exactly: maximum absolute
  difference 0. That is the check behind the sentence, and it is why the two pipelines can
  be compared at all.

Per-volume hashes were not recorded by the run that used them. If you need to pin the
bytes, hash what you download and compare against a re-run of `feat.py`.

## What is not recorded, and why

- **The Kaggle archive's sha256.** No run hashed the archive; the runs hashed the
  exports they made from it, which are listed above. A reader can hash their own copy
  and compare against the exports rather than against the archive.
- **The Hugging Face processed volumes' licence terms and per-volume hashes.** The access
  status, the session manifest's sha256 and the fact that the volumes match the release are
  now verified and recorded above. The licence is the one thing that stays open: the card
  says `license: other` and names no terms, so the OASIS-1 agreement is the only licence
  this page can point at. Per-volume hashes were never written down.
- **The mirror CSV's sha256**, as above.
- **File sizes for the workbooks and the facts sheet.** Only their row and subject
  counts were recorded.

## Datasets a reader cannot get without an account

1. **The OASIS-1 release**: the twelve discs and the two workbooks need a data-use
   request to OASIS. Without them, experiments 06 and the audit cannot run, and 10 cannot
   run either.
2. **The Hugging Face processed volumes**, `ProbioticFarmer/oasis-1-lab-processed`: the
   source of the NIfTI volumes the wrong-label pipeline reads, which are not in the
   discs. The brief says an account is needed; the terms are unrecorded here.

Everything else on this page is public: the Kaggle export needs only a free Kaggle
account, ds004856 and ds004712 are CC0, and the mirror CSV is a public file.
