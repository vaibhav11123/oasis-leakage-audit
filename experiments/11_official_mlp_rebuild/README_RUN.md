# official_mlp_2026-12-12, rebuilt from the public OASIS-1 release

Rebuild of the one run in the paper whose code was never delivered
(`docs/withheld.md`, claim rows O01-O05). Recipe fixed from what the repository
documents; run once; nothing tuned to the published numbers.

## Result

Acquisition-level MLP, 205 documented subjects, binary (CDR 0 against CDR 0.5),
793 acquisitions (178 subjects with four, 27 with three), aggregated to the
subject by averaging acquisition probabilities and cutting at 0.5. Five folds,
seed 20261212, both splits from `make_splits.py`'s rules.

| cell | published | rebuilt | difference |
| --- | --- | --- | --- |
| accuracy, slice-random | 0.937 | **0.9951** [0.9854, 1.0000] | +0.058 |
| balanced accuracy, slice-random | 0.924 | **0.9929** [0.9766, 1.0000] | +0.069 |
| accuracy, patient-grouped | 0.607 | **0.6488** [0.5805, 0.7122] | +0.042 |
| balanced accuracy, patient-grouped | 0.549 | **0.5820** [0.5166, 0.6485] | +0.033 |
| recall control, slice-random | 0.967 | 1.0000 | +0.033 |
| recall impaired, slice-random | 0.881 | 0.9857 | +0.105 |
| recall control, patient-grouped | 0.733 | 0.7926 | +0.060 |
| recall impaired, patient-grouped | 0.364 | 0.3714 | +0.007 |
| accuracy cost of the naive split | 33 points | **34.6 points** | +1.6 |
| balanced-accuracy cost | 38 points | **41.1 points** | +3.1 |

McNemar on paired subject-level correctness between the two splits: **71 against 0**,
exact binomial p = 8.5e-22. Every subject the grouped split gets right the naive
split also gets right, and the leak adds 71 subjects while losing none. The
published arm reported no McNemar.

Class priors: 0.659 control / 0.341 impaired at subject level; 0.741 / 0.259 at
acquisition level. Sample-level accuracy 0.9912 (naive) and 0.6469 (grouped).

Reading of the difference: the direction and the size replicate. All eight cells
land on the same side as the published values, every one of them is higher, and
the two leakage gaps are 1.6 and 3.1 points larger than published. The published
grouped cells sit inside the rebuilt 95% intervals; the published naive cells sit
below the rebuilt naive intervals, so the naive half of the gap is larger here
than in the original run, not merely noisier. Nothing was adjusted to close the
difference: one recipe, one run.

Naming, since it decides how the number may be quoted: this is an
acquisition-level result aggregated to the subject, not a per-2D-slice one. The
claim table's model column says `mlp-3d`, and the only feature construction the
repository documents for this panel emits one 32x32x16 volume per raw
acquisition, so the sample unit is an acquisition and "slice-random" is the
inherited name for folds dealt per sample row. See the run's message trail.

## Recipe, as run

- **Panel.** Release workbook (sha256 e603a8fd...c54d9), CDR 0 or 0.5 with at
  least three raw MPRAGE repeats: 205 subjects, 135 CDR 0 and 70 CDR 0.5.
  `clinical.py` unmodified from `experiments/06_identity_205_and_audit/scripts/`.
- **Features.** `features.py` from the same directory, unmodified: Analyze 7.5
  header, 99.5th percentile of positive voxels, clip, 8x8x8 block mean, uint8
  32x32x16 per raw acquisition. Output hash
  `95b2ac16a3e701c0ea93d8d4ae2534fff64f050996bc3f3d19a47f92cfb4aa9a`, identical
  to the array hash recorded in `README_identity-205.md` for the same chain, which
  is an independent check that the feature build matches the repository's own.
- **Prep.** Per row: divide by its own mean, `log1p`. Per fold, fitted on training
  rows only: z-score, then PCA to 120 components (`random_state=0`), then
  standardise the components.
- **Readout.** `MLPClassifier(hidden_layer_sizes=(256,), alpha=1e-3,
  max_iter=800, random_state=1000)`, the MLP readout documented in
  `experiments/06_identity_205_and_audit/scripts/experiment.py`.
- **Splits.** `experiments/01_four_cells/make_splits.py` rules exactly: 5 folds,
  seed 20261212; patient-grouped assigns subjects stratified by class as `i % 5`;
  slice-random draws a fold per sample. Realised overlap on this 205-subject panel: 127 of
  those 205 subjects shared between a fold and its training set under the naive split, 0 under
  grouping. On the 347-subject Kaggle export the same script gives 347 of 347.
- **Metrics.** `experiments/01_four_cells/metrics.py` conventions: balanced
  accuracy is the mean of per-class recall over present classes; McNemar exact on
  paired subject-level correctness; intervals resample subjects, 2000 draws, seed
  20261212.

## Files

| file | what it is |
| --- | --- |
| `train_mlp.py` | the whole model stage, one script, no hidden steps |
| `regenerate.sh` | full chain from an empty directory: fetch, clinical, features, train |
| `fetch.sh`, `clinical.py`, `features.py` | copied unmodified from `experiments/06_identity_205_and_audit/` |
| `out/metrics.json` | the two cells, intervals, recalls, priors, McNemar |
| `out/manifest.json` | panel composition, split sizes and realised overlap, recipe, results |
| `out/predictions_subjects_*.csv` | one row per subject per split: probability, prediction |
| `out/predictions_samples_*.csv` | one row per acquisition per split: fold, probability, prediction |
| `out/inputs.sha256` | every input hash: twelve discs, workbook, cohort, feature array |
| `out/checksums.sha256` | hash of every file in this run folder |
| `out/env.txt` | interpreter, library versions, seeds |

## Not in this folder

`data/clinical.xlsx` and `data/cohort.json` are the release workbook and the
per-subject panel table derived from it. They stay out of the tar under the
OASIS-1 data use agreement, under which redistribution is permitted only under the same terms, and a
public repository cannot satisfy those; both are regenerated by
`regenerate.sh` from the workbook URL recorded in `docs/data-availability.md`,
whose hash is in `out/inputs.sha256`. The raw acquisitions (27 GB) are deleted
after the feature array is hashed, as `fetch.sh` intends.
