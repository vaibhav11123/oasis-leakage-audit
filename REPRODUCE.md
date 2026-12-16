# Reproducing this work

Run these commands from the repository root. Use an approved checkout and keep all inputs and
subject-level outputs out of Git. Set the data root once per shell. Both `make` and the scripts
called below read it; the default is `~/oasis-audit-data`.

```sh
export OASIS_AUDIT_DATA_ROOT="$HOME/oasis-audit-data"
mkdir -p "$OASIS_AUDIT_DATA_ROOT/predictions" "$OASIS_AUDIT_DATA_ROOT/oasis_release"
```

## 1. Set up a fresh environment

Use Python 3.10.x. The pinned crossover run used **3.10.22** with NumPy **2.2.6**, SciPy
**1.15.3**, scikit-learn **1.7.2**, and Pillow **12.3.0**. The default requirements pin those
four package versions. They do not lock every transitive dependency. The verification below
was also tested on Python 3.10.12. Install `make`, `curl`, `sha256sum` (GNU coreutils), and
`wkhtmltopdf` for the public-only run. `wkhtmltopdf` is a system dependency, not a pip package.

```sh
python3 -V
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

No default verification command needs PyTorch. Install it separately only for experiments
that import it, including the two CNN notebook commands in step 12. Choose the CPU or GPU
build appropriate to your platform using the [PyTorch installer](https://pytorch.org/get-started/locally/).
The notebook work used a Kaggle base kernel with Python 3.13.18; that is a separate route
from the pinned crossover environment, not a guarantee of matching numbers across versions.

## 2. Get and verify only the inputs your steps need

Paths below are relative to `$OASIS_AUDIT_DATA_ROOT`. A hash authenticates the input bytes
against this record. If an input is missing, skip the affected step. Do not substitute newer or convenient files and call that
a reproduction. See [dataset access and licences](docs/data-availability.md) for the release
workbooks, discs and external cohorts, and [prediction schemas](docs/imported/data-inputs.md).

| Input path | Where to get it | Digest of the recorded input |
| --- | --- | --- |
| `imagesoasis.zip` | [Kaggle OASIS JPEG export](https://www.kaggle.com/datasets/ninadaithal/imagesoasis), 1,322,017,985 bytes. Use the dataset download. | SHA-256 `441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0` |
| `predictions/subject_predictions.csv` | Holder-only original subject-level prediction export. Ask the study contact or data holder for an authorized way to run against it. No public download; contains restricted rows. | SHA-256 `3c31134d9af95edd3c9074a5c4cce914c799d61225462cb1c122d5ecf9709f8a` |
| `predictions/subject_from_slices.csv` | Holder-only recorded subject aggregation. `make slices` can build a new aggregate from an authorized slice export; verify before substituting it for the recorded bytes. | SHA-256 `c8dc9a35d0540c0f070a763b93588b7605da3f4ce79228eb33f081d3c6735c3b` |
| `predictions/slice_predictions.csv` | Holder-only delivered linear-arm per-slice scores. Ask the study contact or data holder for an authorized run. The source JPEG archive is not a substitute. | SHA-256 `777f0d56f43276530f59df58e5cc8072229541bd426201a0bf3176afe1513586` |
| `feat258_compact.npz` | Derived from the verified Kaggle JPEG tree with `scripts/build_feat258.py`, below. Contains pixels, mean, standard deviation and acquisition keys; keep it local. | Original and verified rebuild: SHA-256 `24bdf5b28e7e253e601ea0795ae805add0b10002d286da4fd482c3a719f3c1df`, 15,734,713 bytes. |
| `feat258_labels.npz` | Derived from the same JPEG tree with `scripts/build_feat258_labels.py`, after the feature build. Validates all row keys against the compact NPZ. Keep it local. | Verified rebuild: SHA-256 `f0edd3412418952a56287fef40ee342a257f9a594198c0ef04d25ecc7787e249`, 12,450 bytes. The retained original has identical arrays but a different container digest; see below. |
| `oasis_release/oasis_cross-sectional.csv` | Public [clinical CSV mirror](https://raw.githubusercontent.com/jddunn/dementia-progression-analysis/master/oasis_cross-sectional.csv), not the release workbook. `make clinical-mirror` downloads and verifies it locally. | SHA-256 `2091ee6b8edc0fe2b6d507794cc0e90f0a0b318da497f58a1d357f54a8a9720d`; MD5 `ecd859abdf68c60cf1ab704966bdda6c` |
| `kaggle/Data/` | Four class folders from the verified `imagesoasis.zip`, or the same Kaggle dataset mounted in a notebook. Set `OASIS_AUDIT_IMAGES` to the directory containing those folders (step 12). | Verify the ZIP hash above. The directory has no separate recorded content hash. |

For the Kaggle archive:

```sh
curl -fL -o "$OASIS_AUDIT_DATA_ROOT/imagesoasis.zip" \
  https://www.kaggle.com/api/v1/datasets/download/ninadaithal/imagesoasis
printf '%s  %s\n' 441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0 \
  "$OASIS_AUDIT_DATA_ROOT/imagesoasis.zip" | sha256sum -c -
```

If the hash differs, stop this branch of the workflow. Do not use the unverified archive.
Steps 5, 9 and 10 do not depend on it. The metadata check uses only the clinical mirror.

## 3. Build the manifest and splits (Kaggle archive)

```sh
make manifest
make splits
```

The manifest writes `images.csv` under the data root; the split step reads that same file and
writes under `splits/`. Expect 86,437 slices, 347 subjects and 1,417 series of 61 slices. The
five-fold audit should print maximum train/test subject overlap 0 grouped and 347 image-random.
This five-fold check is not the starter notebook's 70/15/15 split.

## 4. Place the prediction exports (holder-only)

Put the three verified exports in `$OASIS_AUDIT_DATA_ROOT/predictions/`, as in step 2.
If they are unavailable, skip steps 6–8. There is no substitute for the original CNN
slice-random scores in the delivered exports.

## 5. Run the metric self-test (no data)

```sh
make test
```

Expect nine PASS lines and `all checks passed`.

## 6. Table 1 and McNemar (prediction exports)

```sh
make table
make figure
```

Outputs go under `$OASIS_AUDIT_DATA_ROOT/results/`. The recorded linear arm reports 36 vs 0
for paired McNemar with the delivered subject data. Do not expect the quoted CNN slice-random
cells unless the missing original scores have been recovered and verified.

## 7. Slice aggregation (per-slice predictions)

```sh
make slices
```

Reads the recorded `predictions/slice_predictions.csv`. Writes new files under `derived/`,
including `derived/predictions/subject_from_slices.csv`, the canonical slice export, and
`derived/slice_aggregation.json`. It does not overwrite the recorded prediction inputs.

## 8. Slice position (per-slice predictions)

```sh
make position
```

Reads the recorded slice predictions and writes aggregate tables and figures under `results/`
and its run record under `runs/provenance/`, both under the data root.

## 9. Check the checkout (no gated data)

```sh
make check
```

`make check` passes in a fresh checkout. Three probes cannot verify there: two of them check
per-subject or per-slice arrays that stay in the private data root, and the third is a run whose
outputs never shipped, so its config carries a run date with no output beside it. A clone prints
those three under `NOT HERE` with the reason on each line, and `make check` with the data root
present runs them and fails on any mismatch.

This passes before any gated input is supplied. It checks coverage and provenance for 267
claims, the census in both write-ups, 35 result-map rows, run specs and the checksum manifest.
The checksum line reflects the current manifest.
A structural check does not rerun a model or verify that a quoted outcome can be regenerated.

## 10. Build both PDFs (no data)

```sh
make paper
```

The PDFs and intermediary files land under ignored `docs/build/`. The checked-in PDFs are not
modified. The verified renderer produced 9 pages for the record and 3 for the submission copy;
other renderer or font versions may affect the pagination.

## 11. Run the standalone reconstructions (input needs vary)

```sh
make metadata-check
python3 experiments/21_reconstructions/recon_age_signal.py
python3 experiments/21_reconstructions/recon_aggregation.py
python3 experiments/21_reconstructions/recon_identity.py
python3 experiments/21_reconstructions/recon_neardup.py
python3 experiments/21_reconstructions/recon_gallery.py
```

`make metadata-check` can run from an empty data root. It verifies the public mirror and prints
AUC 1.000 for the missingness arithmetic check; this is not independent predictive signal.
The age reconstruction also needs the slice export, and aggregation needs that export alone.
Identity, near-duplication and gallery need the two aligned 258-feature artifacts in step 2.
The [results map](RESULTS_TO_CODE.md) distinguishes numbers these scripts measure from quoted
historical comparisons.

### Build the two derived feature inputs

Use the extracted image tree from step 12 or its Kaggle mount. Point `OASIS_AUDIT_IMAGES`
at the directory containing the four class folders. For exact-byte comparison use the pinned
Python 3.10.22 / NumPy 2.2.6 / Pillow 12.3.0 profile from step 1.

```sh
export OASIS_AUDIT_IMAGES="$OASIS_AUDIT_DATA_ROOT/kaggle/Data"
python3 scripts/build_feat258.py
printf '%s  %s\n' 24bdf5b28e7e253e601ea0795ae805add0b10002d286da4fd482c3a719f3c1df \
  "$OASIS_AUDIT_DATA_ROOT/feat258_compact.npz" | sha256sum -c -
python3 scripts/build_feat258_labels.py
printf '%s  %s\n' f0edd3412418952a56287fef40ee342a257f9a594198c0ef04d25ecc7787e249 \
  "$OASIS_AUDIT_DATA_ROOT/feat258_labels.npz" | sha256sum -c -
```

The committed builders from `ab1b6a2` were measured on Kaggle with the mounted dataset, Python
3.10.22, NumPy 2.2.6, Pillow 12.3.0, four decode threads and no GPU. The verification run took
**94.63 s wall clock** for features and **2.06 s** for labels. The feature script reported 93.8 s
internally, including 92.0 s decoding. A separate rerun took 95.88 s wall clock; the historical
script printed 96.2 s. The compact NPZ matched in both reruns. The dense matrix was 86,437 × 258
float32 (no NaNs), with 347 subjects and 1,417 acquisition series. The label builder validated
all 86,437 row keys against the compact file.

| Artifact | Retained original, hashed in place before the rerun | Verified rebuild |
| --- | --- | --- |
| `feat258_compact.npz` | SHA-256 `24bdf5b28e7e253e601ea0795ae805add0b10002d286da4fd482c3a719f3c1df`; MD5 `076644496e974f697b6dc8ad02240151` | Same bytes and digests. |
| `feat258_labels.npz` | SHA-256 `82a4d1cbaaf023a6d96b0a155496eccad4748805899c25c4f451e1a3642c98`; MD5 `77f4e39e7b9084d05d20ed33f1c3075d` | SHA-256 `f0edd3412418952a56287fef40ee342a257f9a594198c0ef04d25ecc7787e249`; MD5 `0625db4ddafc4a001ac208e22c39c288`. |
| `feat258.npy` | Original container digest not recorded here. | SHA-256 `79eafc158e10887509c1895f04a57bc168d5dc8e12813a33be6180fbd5cd20d8`. |

The current label builder does not reproduce the historical **container** hash: the original ZIP
put `row_subject` third; the builder writes it fifth. Both are 12,450 bytes and the five member
arrays are identical. The following MD5 values agree across original and rebuilt arrays. Strings
are joined with newlines and UTF-8 encoded before hashing.

| Label array | MD5 of its contents |
| --- | --- |
| `labels` (86,437 uint8 values, raw bytes) | `adecad55020613dfcf8e1eb098ef0384` |
| `row_subject` (86,437 strings) | `31709ac3a4fafb3a5ebbc647cd8bc431` |
| `subject` (347 strings) | `34c921257257f7162097034b51baea46` |
| `subject_class` (347 strings) | `7f6eb309c6bbf1cc4a3611a186e0393b` |

`class_names` matched in the same order: Mild Dementia, Moderate Dementia, Non Demented,
Very mild Dementia. This verifies the derived inputs, not a new run of the three downstream
reconstructions. No NPZs or subject-level arrays are included in the repository.

The linear metric battery is separate and needs only the recorded prediction export:

```sh
python3 scripts/battery_delivered.py
```

## 12. Run the seven notebook reconstructions (Kaggle image tree)

The following expects an extracted Kaggle archive; in Kaggle, set `OASIS_AUDIT_IMAGES` instead
to the mounted directory containing the four class folders. After checking the archive hash,
use `unzip` to extract it locally. Keep `OASIS_AUDIT_DATA_ROOT` exported as above. The clinical
baseline and restricted cohort also need `make clinical-mirror`; the CNN and release-extension
scripts need optional PyTorch. Run only the commands for which those inputs are available.

```sh
mkdir -p "$OASIS_AUDIT_DATA_ROOT/kaggle" "$OASIS_AUDIT_DATA_ROOT/results/notebook"
unzip -q "$OASIS_AUDIT_DATA_ROOT/imagesoasis.zip" -d "$OASIS_AUDIT_DATA_ROOT/kaggle"
export OASIS_AUDIT_IMAGES="$OASIS_AUDIT_DATA_ROOT/kaggle/Data"
make clinical-mirror
python3 experiments/21_reconstructions/notebook/nb_attribution_mass.py --out "$OASIS_AUDIT_DATA_ROOT/results/notebook/attribution_mass.json"
python3 experiments/21_reconstructions/notebook/nb_clinical_only_baseline.py --out "$OASIS_AUDIT_DATA_ROOT/results/notebook/clinical_only_baseline.json"
python3 experiments/21_reconstructions/notebook/nb_cnn_slice_random.py --out "$OASIS_AUDIT_DATA_ROOT/results/notebook/cnn_slice_random.json"
python3 experiments/21_reconstructions/notebook/nb_five_recipes.py --out "$OASIS_AUDIT_DATA_ROOT/results/notebook/five_recipes.json"
python3 experiments/21_reconstructions/notebook/nb_official_release_extension.py --out "$OASIS_AUDIT_DATA_ROOT/results/notebook/official_release_extension.json"
python3 experiments/21_reconstructions/notebook/nb_restricted_cohort.py --out "$OASIS_AUDIT_DATA_ROOT/results/notebook/restricted_cohort.json"
python3 experiments/21_reconstructions/notebook/nb_shortcut_probe.py --out "$OASIS_AUDIT_DATA_ROOT/results/notebook/shortcut_probe.json"
```

Use the [checked-in aggregate outputs](experiments/21_reconstructions/out/) as comparators.
These are Kaggle-export reconstructions, not the original runs. The optional release-extension
script does not recreate the withdrawn pretrained volume-random arm.

## One command with no gated data

```sh
make all
```

With the dependencies from step 1 and network access to the public mirror (or a verified local
copy), this runs the tests and checks, renders both PDFs, verifies the mirror and runs the
metadata arithmetic check. It finishes by reporting which work it did not run and why.
It does not fetch gated data, download the large Kaggle archive, install PyTorch or launch training.

## The primary linear cells, replayed from the authorised bundle

The bundle is not in this repository: it holds per-slice probabilities keyed to OASIS subject ids and
travels with the authorised inputs. With it in hand, one command replays every cell and says what
matched:

```sh
python3 research/linear_converged_20261215/replay.py --bundle /path/to/state1000_and_score_inputs.tgz
```

It checks the bundle's sha256 (`8c7d080b…`) before running, fits nothing, and writes
`research/linear_converged_20261215/results/replay_receipt.json` with the commands, the environment,
the compared objects and the number of differences. Run from a fresh clone of this repository it
returns zero differences against `results/cells.json` and `results/bootstrap.json`.

This is a score **Replay**: it loads retained probabilities, fits nothing, and compares cells.
A cold **refit** (prepare features and folds from the verified export, run the ten fits, score)
was run separately; its receipt is
`research/linear_converged_20261215/results/refit_receipt.json` (`probs_identical_to_bundle:
true`, `all_converged: true`, zero differences on `cells.json` / `bootstrap.json` /
`coverage.json`). **Inspect** opens that receipt and the committed cells; **Replay** needs the
authorised bundle above; **Recompute** of the four headline cells with no gated data is the
empty-directory aggregate checker under `research/linear_converged_20261215/aggregate/`.
