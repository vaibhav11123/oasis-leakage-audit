# 21 · Reconstructions of results whose code was never delivered

Each script here was written after the fact for a result in `docs/writeup.md` whose
original code was never delivered. None of them is the code that ran. Each one
prints the document's number and its own number side by side, and where they differ
the script says so: a disagreement is a result and is never tuned away.

They are collected in one directory rather than filed under the experiment that owns
the number, because what they have in common is provenance, not method: a reader
looking for "the code behind this row" should find all of it in one place, labelled
the same way.

| script | result it reconstructs, from `RESULTS_TO_CODE.md` | inputs |
| --- | --- | --- |
| `recon_metadata_channel.py` | The metadata channel: missingness is the label — AUC 1.000 for a single MMSE-blank indicator on 436 rows | the public-mirror clinical table only |
| `recon_aggregation.py` | The toolbox: aggregation rules 0.744 to 0.764 | the delivered per-slice export only |
| `recon_age_signal.py` | The age signal lives entirely in the young controls — AUC 0.839 full export, 0.496 on the assessed cohort aged 60+ | the delivered per-slice export and the public-mirror clinical table |
| `recon_identity.py` | The identity experiment: a shuffled label still predicts the person — 1-NN 1.000, MLP 1.000, logistic 0.758, centroid 0.700 against chance 0.500 | the 258-feature dump and its label table |
| `recon_neardup.py` | The mechanism, corrected: near-duplication — per-subject agreement between two series of the same person, and the redundancy count | the 258-feature dump |
| `recon_gallery.py` | the count behind the opening 95.65 percent: same-person nearest neighbours in the 21,167-slice gallery, with and without the query's own index and its neighbours | the 258-feature dump |
| `position_curve_61.py` | the 61-position accuracy table section 7 quotes, `results/slice_position.csv`, 17 columns, sha256 `8c24678a9152d53616a2aa51d8f2709918d8b23b9f5af07dbf32fe22f1725e36`. A writer rather than a comparison print: run on the export it writes that table, and its `paired_difference` is the mean per-subject difference of subject-level correctness, not the difference of the slice-level columns | the delivered per-slice export only, sha256 `777f0d56f43276530f59df58e5cc8072229541bd426201a0bf3176afe1513586` |

Every input is read from `OASIS_AUDIT_DATA_ROOT`, or passed explicitly with `--slices` and
`--clinical`. These scripts accept the environment variable directly; the shared repository helper is `src/oasis_audit/paths.py`.

    export OASIS_AUDIT_DATA_ROOT=/path/to/oasis-audit-data
    python3 experiments/21_reconstructions/recon_metadata_channel.py
    python3 experiments/21_reconstructions/recon_aggregation.py
    python3 experiments/21_reconstructions/recon_age_signal.py

Seven further rows are reconstructions run in a Kaggle notebook on the public export. Their scripts
are in `notebook/`, with the shared module `notebook_common.py` beside them, and their outputs are in
`out/`, one JSON per row: `cnn_slice_random.json`, `five_recipes.json`, `restricted_cohort.json`,
`shortcut_probe.json`, `attribution_mass.json`, `clinical_only_baseline.json`,
`official_release_extension.json`. Each reads the Kaggle export rather than the OASIS release, so each
is the arm's design and not the document's number, and `RESULTS_TO_CODE.md` says per row where the
reconstruction agrees with the document and where it does not.

Those seven take two environment variables: `OASIS_AUDIT_DATA_ROOT`, and `OASIS_AUDIT_IMAGES` pointing at
the Kaggle JPEG tree. `notebook_common.py` looks for the images under `OASIS_AUDIT_IMAGES` first and then
under `<root>/kaggle/Data`.

The three feature-based scripts need locally derived `feat258_compact.npz` and
`feat258_labels.npz`. The committed builders ran in 94.63 s and 2.06 s wall clock in the
pinned Kaggle kernel. The compact NPZ reproduced the original container exactly; the label
arrays matched exactly but ZIP member order changed the label container digest. See
[REPRODUCE.md](../../REPRODUCE.md#build-the-two-derived-feature-inputs) for the commands and all
reference digests. The derived files are not shipped, and this builder check does not rerun
the three downstream experiments.

## What each one found

- **The metadata channel.** 201 of the 436 rows carry no MMSE, no CDR and no
  education, and they are the same 201 rows. The indicator and the target are the
  same data-entry act, so 1.000 is what this table must give. `docs/withheld.md`
  keeps it out of the claim table as arithmetic rather than measurement, and this
  script repeats that in its own output rather than promoting it.
- **The aggregation sensitivity.** Five rules a practitioner might equally have
  chosen, applied to the same delivered scores on the same folds, move
  patient-grouped accuracy from 0.7435 to 0.7637, which is the document's 0.744 to
  0.764. The rule the audit used sits inside that range. The same five rules move
  slice-random balanced accuracy by 13.3 points, which is wider than the
  28.2-point inflation the paper is about and is not stated anywhere in it.
- **The age signal.** Reproduces exactly, 0.839 and 0.496, under the audit's
  first-pass convention of counting AUC ties as zero. Counting ties as half instead
  gives 0.8445 and 0.5134. The document does not say which convention it used; the
  one that reproduces it is the one `experiments/01_four_cells/metrics.py` describes.

## Conventions

- Balanced accuracy averages per-class recall over the classes present in `y_true`,
  as in `experiments/01_four_cells/metrics.py`. `recon_aggregation.py` checks itself
  by reproducing the linear arm's four Table 1 cells exactly before it reports
  anything about the other rules.
- AUC tie handling is stated at every call site, because on integer-valued columns
  such as age it is worth up to 0.02.
- The clinical table is the **public mirror**, md5 `ecd859abdf68c60cf1ab704966bdda6c`,
  never the OASIS-1 release workbook. The scripts print the hash they read.
- The per-slice export is the **linear arm's**, sha256
  `777f0d56f43276530f59df58e5cc8072229541bd426201a0bf3176afe1513586`. No CNN
  per-slice predictions exist anywhere, so no number in this directory is a CNN
  number.

The clinical-only output keeps cohort size and aggregate scores only.
