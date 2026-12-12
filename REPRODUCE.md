# Reproducing this work

A numbered sequence for a fresh machine. Each step gives the command, what it should print, how
long it takes, and what to do when it does not match. Steps 1 to 4 and 6 to 9 have been executed
end to end from a clean clone on 13 December 2026; the timings are from that run on one CPU.

Run everything from the repository root.

## 1. Environment

```
python3 -V
```
Should print `Python 3.10.x`. Anything else: stop, the numbers are not guaranteed.

```
pip install -r requirements.txt
```
Installs `numpy==2.2.6`, `pandas==2.3.3`, `matplotlib==3.10.9`. Two minutes on a cold cache.
If pip resolves different versions: stop and pin them, because bootstrap intervals move in the
third decimal between library versions.

The experiments under `experiments/` need two more packages, only if you run them:
`pip install scikit-learn nibabel`.

Every experiment script reads its inputs from `OASIS_AUDIT_DATA_ROOT` (default
`~/oasis-audit-data`) and holds no absolute path. Run any of the four entrypoints with
`--print-paths` to see every file it would open before it opens one. The documents also need `wkhtmltopdf` (system package) for
step 10.

## 2. Fetch the data

```
curl -sSL -o data/imagesoasis.zip \
  "https://www.kaggle.com/api/v1/datasets/download/ninadaithal/imagesoasis"
sha256sum data/imagesoasis.zip
```
Should print `441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0` and the file is
1,322,017,985 bytes. Eight seconds on a datacentre link; on a home connection it is a 1.3 GB
download, so allow minutes. If the hash differs: stop. Every count downstream is asserted
against this file.

Access terms: this is the Kaggle repackaging of OASIS-1, public and free to download, but the
underlying release is under a data use agreement: non-commercial, no redistribution,
request-based. The repository therefore ships no images, no subject identifiers, no per-subject
predictions and no clinical table, and nothing below re-exports them.

## 3. Build the manifest and the splits

```
make manifest
```
Should print one JSON line: `{"slices": 86437, "subjects": 347, "class_slices": [67222, 13725,
5002, 488], "class_subjects": [266, 58, 21, 2], "series": 1417}`, then `slices per series: {61:
1417}`. Under a second. If it exits non-zero it names the count that disagrees: stop, you have a
different file.

```
make splits
```
Should print `patient-grouped: max subjects shared between a fold and its training set = 0` and
`slice-random:    max subjects shared between a fold and its training set = 347`. Under a second.
The zero is the whole point of the audit; if it is not zero, stop.

## 4. The one input that is not shipped

Steps 6 to 9 need the per-slice and per-subject predictions, which are not in this repository
because they are rows per person with a diagnosis on them. Put three files in `data/predictions/`:

| file | one row per | required columns |
| --- | --- | --- |
| `subject_predictions.csv` | subject, model, split | `subject_id, model, split, fold, y_true, y_pred, p_non_demented … p_moderate` |
| `subject_from_slices.csv` | subject, model, split | same |
| `slice_predictions.csv` | slice, model, split | `split, model, subject_id, y_true, y_pred, p_* , slice_key` |

`docs/imported/data-inputs.md` states the constraints the loader enforces. Without these files, steps 6 to 9
cannot run and will say so; steps 1 to 3, 5 and 10 still run.

## 5. Self-test

```
make test
```
Should print `all checks passed` after six `PASS` lines. A tenth of a second. If it fails: stop,
the metrics module itself is broken and every number downstream is suspect.

## 6. Table 1 and the McNemar

```
make table
```
Should end with `McNemar linear-16x16: 36 vs 0, p=2.91e-11, n=347` and
`wrote results/table1_four_cells.csv`. Twenty-three seconds, most of it the 2,000-draw bootstrap
per cell. It also writes `runs/provenance/table1_four_cells.json` and `table1_mcnemar.json`.

Check the four subject-level cells in `results/table1_four_cells.csv`:

| cell | accuracy | balanced accuracy |
| --- | --- | --- |
| linear, slice-random | 0.859 | 0.606 |
| linear, patient-grouped | 0.755 | 0.277 |
| CNN, slice-random | 0.772 | 0.567 |
| CNN, patient-grouped | 0.775 | 0.285 |

If a cell differs by more than 0.005: stop. A difference in the third decimal is the bootstrap
seed and is expected; anything larger is a different input.

Note the CNN slice-random row: it regenerates only if your `subject_from_slices.csv` carries it.
The delivered predictions do not, and the record says so, which is why that cell is quoted rather
than regenerated.

## 7. Slice aggregation

```
make slices
```
Should print `slice rows 172874  subject rows 694` and the two per-partition subject counts, both
347. Under a second. It rewrites `data/predictions/slice_predictions.csv` in canonical form and
writes `runs/provenance/slice_aggregation.json`.

## 8. Slice position, task 2

```
make position
```
Should print the eight-band table, then `difference range +0.050 (position 160) to +0.141
(position 118)`, `positions whose difference interval excludes zero: 61 of 61`, and the single
position accuracy ranges, 0.775 to 0.882 image-level and 0.709 to 0.770 grouped. Five seconds. It
writes `results/slice_position.csv`, `results/slice_position_bands.csv`,
`results/fig2_slice_position.png` and `runs/provenance/slice_position.json`.

If the range or the 61 of 61 differs: stop, you are not reading the same slice file.

## 9. The checks

```
make check
```
Three checks, in order. Expected output:

- coverage on the record: `179 rows; 0 distinct numeric tokens with no row`
- coverage on the three-page version: the same line
- census guard: `writeup.md: quotes N42 (54 path, 69 archive, 55 unverified, 1 unsupported)` and
  the same for `writeup-short.md`, then `both write-ups quote the census row`
- provenance: `179 rows; provenance forms: archive 69, path 54, unsupported 1, unverified 55`,
  then **six known problems**, listed in the next section, then `6 provenance problems` and a
  non-zero exit.

Run this after steps 6 to 8, not before: the provenance check verifies the records those steps
write. On a clean clone before them it reports 33 problems instead of 6.

## 10. The two documents

```
cd docs && python3 build.py writeup.md && \
  wkhtmltopdf --enable-local-file-access -q -s A4 -T 16 -B 16 -L 20 -R 20 \
    writeup.html writeup.pdf && \
  python3 build.py writeup-short.md && \
  wkhtmltopdf --enable-local-file-access -q -s A4 -T 16 -B 16 -L 20 -R 20 \
    writeup-short.html writeup-short.pdf && cd ..
```
Should leave `docs/writeup.pdf` at 9 pages and `docs/writeup-short.pdf` at 3. Ten seconds. The
page margins come from the wkhtmltopdf flags, not from the stylesheet; changing them changes the
page counts. If a page count differs: the markdown changed, and the census sentence in both
documents must still quote the table's census row or step 9 fails.

## 11. The reconstructions (optional)

Three results in the record came from code that was never delivered. `experiments/21_reconstructions/` holds
a script for each, written after the fact. Each prints the record's number and its own side by side, and none
of them is the code that ran. They need one public download beyond the export:

```
mkdir -p /tmp/oasis-audit-data/predictions /tmp/oasis-audit-data/oasis_release
cp data/predictions/slice_predictions.csv /tmp/oasis-audit-data/predictions/
curl -sSL -o /tmp/oasis-audit-data/oasis_release/oasis_cross-sectional.csv \
  https://raw.githubusercontent.com/jddunn/dementia-progression-analysis/master/oasis_cross-sectional.csv
md5sum /tmp/oasis-audit-data/oasis_release/oasis_cross-sectional.csv
# ecd859abdf68c60cf1ab704966bdda6c, 436 data rows

export OASIS_AUDIT_DATA_ROOT=/tmp/oasis-audit-data
python3 experiments/21_reconstructions/recon_age_signal.py
python3 experiments/21_reconstructions/recon_metadata_channel.py
python3 experiments/21_reconstructions/recon_aggregation.py
```

What each prints. The age script: 0.8390 on the full export and 0.4963 on the assessed cohort aged 60 and
over, exact with AUC ties counted as zero, and 0.8445 and 0.5134 with ties counted as half. The record does not
say which convention it used, and only one of them reproduces it. The metadata script: AUC 1.0000 with a
201 / 0 / 0 / 235 contingency, which is arithmetic rather than measurement and is labelled that way in the
record. The aggregation script: 0.7435 to 0.7637 grouped against the record's 0.744 to 0.764, after it
reproduces the linear arm's four cells exactly. It also prints what the record does not state: the same five
rules move slice-random balanced accuracy from 0.5979 to 0.7306, 13.3 points.

Three more in the same directory, `recon_identity.py`, `recon_neardup.py` and `recon_gallery.py`, read a
258-feature dump instead, `feat258_compact.npz` and `feat258_labels.npz`, which is not shipped. Each exits
with "missing input" naming the file it wanted, so on a clean clone those three rows stay
needs_gated_input in `RESULTS_TO_CODE.md` rather than reconstruction.

The mirror is not the release workbook. The scripts check the md5 and print it, and they read the export's
sha256 before using it.

## Expected outputs, one line per experiment

| experiment | directory | the number it should land on |
| --- | --- | --- |
| four cells | `scripts/make_main_table.py` | 0.859 / 0.606 and 0.755 / 0.277 linear; 0.772 / 0.567 and 0.775 / 0.285 CNN; McNemar 36 vs 0 |
| splits | `scripts/make_splits.py` | grouped overlap 0 of 347 subjects, slice-random 347 of 347 |
| slice position | `scripts/slice_position.py` | peak 0.877 at position 121; gap +0.050 to +0.141; 61 of 61 intervals exclude zero |
| identity | `experiments/04_identity` | 1-NN 1.000, MLP 1.000, logistic 0.758, centroid 0.700 against chance 0.500; controls 0.46 to 0.48 and 0.49 to 0.51 |
| exposure control | `experiments/09_exposure_control` | 30 fits; accuracy +0.0041 [-0.017, +0.026]; balanced accuracy +0.0560 [+0.030, +0.088]; 25 of 30 fits collapse to Non Demented |
| magnitude, predictive test | `experiments/05_magnitude` | the pre-registration's thresholds, fixed before the run; see `PRE_REGISTRATION_predictive.md` |
| wrong-label adoption | `experiments/03_wrong_label_adoption` | cannot be regenerated: the run code `exp2.py` is not in the delivered package |
| official-release MLP | `experiments/11_official_mlp_rebuild` | the record's 0.937 accuracy and 0.924 balanced under the naive split against 0.607 and 0.549 grouped. The rebuild prints its own cells, 0.9951 and 0.9929 against 0.6488 and 0.5820, leak 34.6 and 41.1 points; it is a rebuild of a run whose code was never delivered, so quote both or quote the record |
| age signal (reconstruction) | `experiments/21_reconstructions/recon_age_signal.py` | 0.8390 on the full export and 0.4963 on the assessed cohort aged 60+, with AUC ties counted as zero; 0.8445 and 0.5134 with ties as half |
| metadata channel (reconstruction) | `experiments/21_reconstructions/recon_metadata_channel.py` | AUC 1.0000, contingency 201 / 0 / 0 / 235; arithmetic, not measurement |
| aggregation rules (reconstruction) | `experiments/21_reconstructions/recon_aggregation.py` | 0.7435 to 0.7637 grouped against the record's 0.744 to 0.764, after reproducing the linear arm's four cells exactly; slice-random balanced 0.5979 to 0.7306 |

## Known gaps, stated so a reader does not discover them

1. **The CNN arm's configuration is unsourced.** No code, run record or log for
   `cnn_cancellation_2026-12-12` exists in this repository or in the delivered packages, and the
   description that circulated traces back to the claim table's own note. Its two slice-random
   cells are quoted, not regenerated, and cannot be. The record says this where the cells appear
   and the claim rows say it in their provenance field.
2. **The embedding dump is rebuilt from a specification, not recovered.** It lands six subjects
   off the archive on grouped accuracy. Anything measured on that instrument, including the mask
   probe, is provisional and is labelled that way.
3. **Five claim rows point at files that live in the run tree, not here**:
   `experiments/05_magnitude/held_out_graded.py` (rows S01, S02, N23), `experiments/05_magnitude/rule.py`
   (N23) and `experiments/03_wrong_label_adoption/run_spec.json` (two rows). This is why step 9
   ends with five problems and a non-zero exit. They are listed rather than removed, because a row
   that points nowhere should be visible, not tidied away.
4. **The three-page version carries fewer results than the record by design.** It is the
   submission copy; the record is the source of truth for every number.

## What a stranger cannot run

- **Anything measured on the official OASIS-1 release** (the 205-subject MLP arm, the identity
  experiment, the magnitude test, the restricted cohort). The release needs a data use request to
  OASIS; the Kaggle repackaging above does not contain it. The code ships, the data does not.
- **The CNN arm's slice-random cells**, for the reason in gap 1.
- **The strategy agent's probe experiments** (head position, border, masking, the clinical baseline,
  the Rizvi reproduction): their code is not in this repository.
  The results are quoted in the record with that provenance and marked as such.
- **The Doc's blood-cell benchmark validation**: published work, not ours to run.
