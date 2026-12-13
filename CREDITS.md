# Credits: every external thing this repository uses, and how to cite it

This repository is an audit built on other people's data, tools and published work. This file
lists each one, the citation to use, the identifier a reader needs to reach the original, and
the terms that come with it. It is written so that a reader can follow any of it to the source
without reading our code.

If you use anything below, cite the original, not this repository. The one exception is our own
code and claim table: `CITATION.cff` says how to cite those.

Checked against the sources on 13 December 2026. Where a term could not be established from the
source, this file says so instead of filling the gap.

## 1. Datasets

### OASIS-1, the cross-sectional release (the twelve discs, the clinical workbook, the reliability workbook)

Marcus DS, Wang TH, Parker J, Csernansky JG, Morris JC, Buckner RL. Open Access Series of Imaging
Studies (OASIS): cross-sectional MRI data in young, middle aged, nondemented, and demented older
adults. *Journal of Cognitive Neuroscience* 2007;19(9):1498-1507. doi:10.1162/jocn.2007.19.9.1498

- **What it is.** 416 subjects aged 18 to 96, 3 or 4 T1-weighted MPRAGE acquisitions per subject
  in a single session, plus a 20-subject test-retest reliability set. The imaging data ship as
  Analyze 7.5 `.img`/`.hdr` pairs on twelve compressed discs; the clinical and reliability tables
  are separate workbooks.
- **How to get it.** https://sites.wustl.edu/oasisbrains/home/oasis-1/ lists the twelve disc
  archives and the three clinical documents. Access is by request: register with NITRC and the
  OASIS team reviews the application (https://www.oasis-brains.org/). Our runs read the discs and
  the two workbooks after that request; no byte of them is in this repository.
- **Terms (OASIS data use agreement, as published on the OASIS site and in the release's own
  `IMAGING_DATA_USAGE_AGREEMENT`).** Data are provided for non-commercial, academic research.
  Users must not attempt to re-identify any individual. Publications and presentations that
  benefit from the data must carry an acknowledgement and the grant numbers, and must cite the
  paper above. Redistribution of the original data is permitted only under the same terms.
- **The acknowledgement the agreement asks for:**

  > Data were provided [in part] by OASIS. Principal Investigators: D. Marcus, R. Buckner,
  > J. Csernansky, J. Morris. Grant numbers: P50 AG05681, P01 AG03991, P01 AG026276,
  > R01 AG021910, P20 MH071616, U24 RR021382.

  This repository now carries that acknowledgement in `README.md` and in the write-up, because
  the agreement requires it of the work, not only of the data.

### The Kaggle 2D slice export, "OASIS Alzheimer's Detection"

Aithal N. OASIS Alzheimer's Detection [dataset]. Kaggle; 2023 (page accessed 13 December 2026).
https://www.kaggle.com/datasets/ninadaithal/imagesoasis

- **What it is.** A 2D JPEG derivative of OASIS-1: the release's `.img`/`.hdr` volumes were
  converted to NIfTI with FSL, sliced along the stored axis, and the slices from index 100 to 160
  written as `Data/<class>/OAS1_dddd_MRd_mpr-d_ddd.jpg`. Its own description says the images were
  taken from the OASIS release at https://sites.wustl.edu/oasisbrains/. It is an unofficial
  derivative upload, not an OASIS release: the counts in its description (about 80,000 images,
  461 patients) do not match what the archive contains (86,437 slices, 347 subjects), and this
  audit quotes only what it counted in the archive.
- **Licence as stated on the page:** Apache 2.0. **What actually governs the images:** the
  OASIS-1 data use agreement, because the content is OASIS-1 data. The Apache-2.0 label does not
  override it, and we do not rely on it: the export's licence covers the uploader's packaging, not
  the images inside it.
- **The identifier to cite for the data itself is OASIS-1 above.** This page is where the bytes
  came from; Marcus et al. 2007 is what the bytes are.
- **Archive hash.** sha256 `441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0`,
  as recorded in `RESULTS_TO_CODE.md` and `CHANGES.md`. A reader who downloads the export can
  check it before running anything.

### AFIDs: the protocol, and the OASIS annotation release

Protocol: Lau JC, Parrent AG, Demarco J, Gupta G, Kai J, Stanley OW, Kuehn T, Park PJ, Ferko K,
Khan AR, Peters TM. A framework for evaluating correspondence between brain images using
anatomical fiducials. *Human Brain Mapping* 2019;40(14):4163-4179. doi:10.1002/hbm.24693

Data descriptor: Taha A, et al. Magnetic resonance imaging datasets with anatomical fiducials for
quality control and registration. *bioRxiv* 2022.11.21.516173 (2022).
doi:10.1101/2022.11.21.516173

Release: Lau JC, Parrent AG, Demarco J, Gupta G, Kai J, Stanley OW, Kuehn T, Park PJ, Ferko K,
Khan AR. Open Access Series of Imaging Studies (AFIDs-OASIS), version 1.0.1 [computer software].
Zenodo; 14 February 2023. doi:10.5281/zenodo.7641090

- **What it is.** Thirty-two anatomical landmarks placed on 30 OASIS-1 subjects, with
  ground-truth annotations and several independent raters per subject, released as `.fcsv`
  point files in a BIDS-like layout. The "super dataset" of every AFIDs release is
  https://github.com/afids/afids-data; the OASIS arm is https://github.com/afids/AFIDs-OASIS.
- **What this repository used.** The ground-truth and rater annotation files, fetched from
  `afids/AFIDs-OASIS` at HEAD `85b1aad` on 13 December 2026. They are **not redistributed
  here**: `research/anatomy_afids_20261213/afids_release/SHA256SUMS` is their per-file
  manifest, and `make check` verifies them in place when present and otherwise clones the
  public release into a temporary directory and checks all 138 hashes, reporting a skip rather
  than a failure when there is no network.
- **Terms.** The Zenodo record is licensed "Other (Open)" and states that downloading the imaging
  data means agreeing to the OASIS data use terms, with the release's own
  `IMAGING_DATA_USAGE_AGREEMENT.md` and `DERIVATIVES_DATA_USE_AGREEMENT.txt` in the archive. The
  imaging data behind the annotations is OASIS-1 and stays under the OASIS-1 agreement above.
  The annotation files are derivatives of OASIS-1 data, and the release's derivatives agreement is
  the term that governs them.
- **What the derivatives agreement says, read on 13 December 2026.** The release's
  `DERIVATIVES_DATA_USE_AGREEMENT.txt` is the Creative Commons Attribution 4.0 International
  licence, so redistribution of the annotation files with attribution is permitted. This
  repository still does not redistribute them: the files are fetched and hash-checked at verify
  time instead, which keeps the tree free of OASIS derivatives and costs a reader one clone.

### The lab-processed mirror the NIfTI volumes and the FAST segmentations came from

`ProbioticFarmer/oasis-1-lab-processed` [dataset]. Hugging Face; last modified 3 November 2026,
commit `9cffa6673dc982ccd2d741379de40e28952da5ed`, accessed 13 December 2026.
https://huggingface.co/datasets/ProbioticFarmer/oasis-1-lab-processed

- **What it is.** "OASIS-1 Cross-Sectional Brain MRI (Full WashU Lab-Processed + Raw + FSL FAST +
  DARTEL VBM)": one directory per session, `sessions/<SID>/raw/<SID>_mpr-K_anon.nii.gz` for the
  raw acquisitions, plus the Washington University processing chain (motion-corrected average
  `subj_111`, atlas-registered `t88_111`, and `fsl_seg/` FAST tissue segmentations), with a
  Parquet manifest at `metadata/sessions.parquet`.
- **Why it matters to this audit.** The twelve OASIS-1 discs hold Analyze pairs; the wrong-label
  pipeline reads NIfTI volumes. This mirror is the route that supplies them, and it is also where
  the FSL FAST labels on `docs/pages/border-shell.md` come from.
- **There is no publication to cite.** The uploader is a Hugging Face account, not a named lab,
  and the card names no paper. Cite the repository id with the commit and the access date, and
  cite Marcus et al. 2007 for the data itself, which is OASIS-1.
- **Terms.** The card's licence field is `other` with `license_name: oasis-dua` and a link to
  `data_usage_agreement.txt`, which is the OASIS data use agreement (non-commercial academic use,
  acknowledgement, no re-identification, redistribution only under the same terms). Earlier
  versions of `docs/data-availability.md` said the tag named no terms; that was wrong and is
  corrected here and there.
- **Access, verified rather than assumed.** The Hugging Face API returns `private: false`,
  `gated: false`, `disabled: false` for this repository, so no account and no token are needed.
  The session manifest `metadata/sessions.parquet` downloads to
  sha256 `968d85744a634a2f3e77fa7d37a83469800a65a3980e33c71000179866d944ff`. Per-volume hashes
  were not recorded by the run that used them.

### The OASIS-1 clinical table, public mirror

`oasis_cross-sectional.csv` in jddunn/dementia-progression-analysis, GitHub:
https://github.com/jddunn/dementia-progression-analysis/blob/master/oasis_cross-sectional.csv
(accessed 13 December 2026).

- **What it is.** A copy of the OASIS-1 clinical table, used by the matched-pair test because it
  needs no account. The content is OASIS-1's, so the OASIS-1 agreement above governs it; the
  mirror repository's own licence covers its packaging only. Cite Marcus et al. 2007 for the
  table. sha256 of the copy used:
  `2091ee6b8edc0fe2b6d507794cc0e90f0a0b318da497f58a1d357f54a8a9720d`.

### OpenNeuro ds004856, the Dallas Lifespan Brain Study

Park DC, Hennessee JP, Smith ET, Chan MY, Chen X, Dakanali M, Farrell ME, Liu P, Lu H, Rofsky N,
Sun X, Tamminga C, Moore W, Kennedy KM, Rodrigue K, Wig GS. The Dallas Lifespan Brain Study: a
comprehensive adult lifespan data set of brain and cognitive aging. *Scientific Data*
2025;12:846. doi:10.1038/s41597-025-04847-7

Dataset: doi:10.18112/openneuro.ds004856.v1.3.0 (the version this run downloaded; the paper's own
data statement names v1.2.0). CC0, no account.

### OpenNeuro ds004712, ON-Harmony

Warrington S, Torchi A, Mougin O, Campbell J, Ntata A, Craig M, Assimopoulos S, Alfaro-Almagro F,
Miller KL, Jenkinson M, Morgan PS, Sotiropoulos SN. A multi-site, multi-modal travelling-heads
resource for brain MRI harmonisation. *Scientific Data* 2025;12:609.
doi:10.1038/s41597-025-04822-2

Dataset: doi:10.18112/openneuro.ds004712.v2.0.1. CC0, no account.

### The starter notebook

The notebook that arrived with the assignment, authored by Dr Bhat and quoted at its split
function. It is not redistributed here: `research/oasis_starter_notebook_20261212/` carries its
sha256 and the email that delivered it instead.

### Registered but not accessed

MIRIAD and ADNI are named on the replication page and are not used by any number here; see
`docs/data-availability.md`. Neither has been accessed, so neither has a licence recorded.

## 2. Software

| tool | version used | citation | where it is used |
| --- | --- | --- | --- |
| FSL | not recorded by the release that produced the labels | Jenkinson M, Beckmann CF, Behrens TEJ, Woolrich MW, Smith SM. FSL. *NeuroImage* 2012;62(2):782-790. doi:10.1016/j.neuroimage.2011.09.015 | the tissue labels on `docs/pages/border-shell.md` and claim row N53 |
| FAST | not recorded by the release that produced the labels | Zhang Y, Brady M, Smith S. Segmentation of brain MR images through a hidden Markov random field model and the expectation-maximization algorithm. *IEEE Transactions on Medical Imaging* 2001;20(1):45-57. doi:10.1109/42.906424 | the same labels: grey matter, white matter and CSF per voxel |
| numpy 2.2.6 | pinned in `requirements.txt` | Harris CR, et al. Array programming with NumPy. *Nature* 2020;585:357-362. doi:10.1038/s41586-020-2649-2 | everywhere |
| scipy 1.15.3 | pinned | Virtanen P, et al. SciPy 1.0: fundamental algorithms for scientific computing in Python. *Nature Methods* 2020;17:261-272. doi:10.1038/s41592-019-0686-2 | tests, bootstrap |
| scikit-learn 1.7.2 | pinned | Pedregosa F, et al. Scikit-learn: machine learning in Python. *Journal of Machine Learning Research* 2011;12:2825-2830 | splits, PCA, MLP, logistic |
| pandas 2.3.3 | pinned | McKinney W. Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference* 2010:56-61. doi:10.25080/Majora-92bf1922-00a | tables |
| matplotlib 3.10.9 | pinned | Hunter JD. Matplotlib: a 2D graphics environment. *Computing in Science & Engineering* 2007;9(3):90-95. doi:10.1109/MCSE.2007.55 | every figure |
| nibabel 5.4.2 | pinned | Nibabel: access to neuroimaging file formats. RRID:SCR_002498. https://nipy.org/nibabel/ | reading NIfTI volumes |
| openpyxl 3.1.5 | pinned | openpyxl: a Python library to read/write Excel files. https://openpyxl.readthedocs.io/ | reading the clinical workbook |
| Pillow 12.3.0 | pinned | Pillow: the friendly PIL fork. https://python-pillow.org/ | reading the JPEG slices |
| PyTorch | **not pinned and not recorded** | Paszke A, et al. PyTorch: an imperative style, high-performance deep learning library. *NeurIPS* 2019. arXiv:1912.01703 | two CNN scripts only, `03_wrong_label_adoption/cnn.py` and the sweep |

Two honest gaps in that table. The FAST labels were not computed here: they are the segmentations
that ship inside the lab-processed mirror, produced by the Washington University processing chain,
so the FSL version behind them is not recorded anywhere we can reach, and this repository cannot
say which one it was. PyTorch appears in no pinned requirement and no run recorded its version,
which is why the CNN arm's cells are quoted rather than regenerated.

The figures' brain silhouette is traced from a CC0 icon: "Red Silhouette - Brain", Wikimedia
Commons, author ben (Openclipart), uploaded by Kevin Payravi, CC0 1.0, retrieved 13 December 2026.
`experiments/03_wrong_label_adoption/assets/brain_tile.json` carries the source, the licence and
the derivation step by step.

## 3. Published work whose framing or numbers this audit uses

| work | how this repository uses it |
| --- | --- |
| Marcus et al. 2007 (OASIS-1) | the dataset itself, every section |
| Aithal, Kaggle (the 2D export) | the slice tree every OASIS number is computed on |
| Yagis E, Atnafu SW, García Seco de Herrera A, Marzi C, Scheda R, Giannelli M, Tessa C, Citi L, Diciotti S. Effect of data leakage in brain MRI classification using 2D convolutional neural networks. *Scientific Reports* 2021;11:22544. doi:10.1038/s41598-021-01681-w | prior art for slice-level inflation; claim row X05 |
| Santhoshkumar and Lanitha. Patient-level and duplicate-image data leakage inflate reported accuracy in OASIS and KAAD MRI benchmarks. *Scientific Reports* 2026. doi:10.1038/s41598-026-77108-1 | prior art on this export, including its released split manifests; claim row X04 |
| Young VM, Gates S, Garcia LY, Salardini A. Data leakage in deep learning for Alzheimer's disease diagnosis: a scoping review of methodological rigor and performance inflation. *Diagnostics* 2025;15(18):2348. doi:10.3390/diagnostics15182348 | the split-quality survey the framing leans on; claim row X06 |
| Knolle MA, Menten MJ, Lux L, Roschewitz M, Stanley EAM, Kaissis G, Rueckert D, Glocker B. Memorisation bias in medical AI. arXiv:2609.17223 (2026) | the published direction of the training-exposure effect; claim row X08 |
| Matos J, et al. Collapsibility of performance metrics in clinical predictive AI. arXiv:2608.30568 (2026) | non-collapsibility of metrics across subpopulations, section 3 |
| Lau et al. 2019, Taha et al. 2022, the AFIDs-OASIS release | the landmarks the anatomy page is measured on |
| Park et al. 2025 | the second cohort, section 5 and the identity paragraph |
| Warrington et al. 2025 | the cross-scanner cohort, section 5 |

One provenance note on the prior-art audit. Claim row N29 counts fifteen published results on
this benchmark, reconciled one at a time against their primary sources: seven survive as
estimates of subject-level performance, six do not, and two cannot be audited because their
papers do not state the split. Five of the papers it covers are the ones cited in the table above
(Yagis; Santhoshkumar and Lanitha; Young; Knolle; Matos). The audit's own table was not delivered
into this repository and no script was written for it, so the count summarises a record that is
not here.

## 4. What this repository does not ship, and why

No images, no subject-level or slice-level predictions, no clinical table, no derived feature
arrays, and no copy of any dataset above. The OASIS-1 agreement covers per-subject rows with a
diagnosis on them, which is exactly what a predictions file is. `docs/data-availability.md` lists
each dataset, what it costs to get, and which hash of the bytes used was recorded.

Code and text in this repository are MIT (`LICENSE`). That licence covers our code and prose only;
it does not extend to any dataset or annotation above, and it cannot, because we do not own them.
