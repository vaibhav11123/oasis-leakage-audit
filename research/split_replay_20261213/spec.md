# split_replay_20261213

**Question.** Does the repository's own split, built from the hash-verified Kaggle export at seed
20261212 by `scripts/make_splits.py`, reproduce the counts and the realised overlap the documents
state, on this box, from the export alone?

**Eligible population.** The 86,437 slices of the Kaggle `ninadaithal/imagesoasis` export, 1,417
series of 61 slices, 347 subjects in four CDR classes: 266 non-demented, 58 very mild, 21 mild, 2
moderate.

**Statistic.** The slice and subject counts, the five fold sizes under each split, the number of
subjects a fold shares with its own training set, and the sha256 of the manifest and of both fold
files.

**Decision rule.** The replay reproduces if the manifest holds 86,437 slices over 347 subjects and
1,417 series, the patient-grouped split shares zero subjects between a fold and its training set,
the slice-random split shares all 347, and both fold files are written at seed 20261212.

**What would falsify it.** Any other slice or subject count, a non-zero overlap under grouping, or
an overlap below 347 under the image-level split.

## Declared values

| value | declared | file |
| --- | --- | --- |
| `subjects` | 347 | `outputs/split_replay.json` |
| `slices` | 86437 | `outputs/split_replay.json` |
| `series` | 1417 | `outputs/split_replay.json` |
| `patient_grouped_max_subjects_shared_with_training` | 0 | `outputs/split_replay.json` |
| `slice_random_max_subjects_shared_with_training` | 347 | `outputs/split_replay.json` |
| `patient_grouped_subjects_per_fold.0` | 72 | `outputs/split_replay.json` |
| `patient_grouped_subjects_per_fold.1` | 70 | `outputs/split_replay.json` |
| `patient_grouped_subjects_per_fold.2` | 69 | `outputs/split_replay.json` |
| `patient_grouped_subjects_per_fold.3` | 68 | `outputs/split_replay.json` |
| `patient_grouped_subjects_per_fold.4` | 68 | `outputs/split_replay.json` |
| `slice_random_fold_sizes.0` | 17309 | `outputs/split_replay.json` |
| `slice_random_fold_sizes.1` | 17490 | `outputs/split_replay.json` |
| `slice_random_fold_sizes.2` | 17128 | `outputs/split_replay.json` |
| `slice_random_fold_sizes.3` | 17191 | `outputs/split_replay.json` |
| `slice_random_fold_sizes.4` | 17319 | `outputs/split_replay.json` |

## Notes

**What this is.** The replay of the split step alone, on this box, from the export whose sha256 is
`441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0`. It runs the repository's own
`scripts/manifest_from_zip.py` and `scripts/make_splits.py` unmodified, at the documented seed. No
model is trained and no image is decoded: the manifest is read from the zip's listing.

**What it establishes.** The splits are a reproducible artefact of the export and a seed, not
something that existed only inside a run whose files were lost. The two overlaps it prints are the
object of the audit: zero under grouping, every subject under the image-level split.

**What it cannot establish.** That any published cell was produced from these fold files. The fold
files are not shipped, because they carry a row per slice with its subject; this probe ships the
counts and the hashes, so a reader who has the export can rebuild the files and compare.

**Why it is here.** The register listed the replay as a run whose artefact did not exist. A replay
that reproduces the splits exactly is a result, not a non-event, so it now has a folder.
