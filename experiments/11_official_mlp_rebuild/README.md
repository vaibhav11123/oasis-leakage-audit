# 11 Official-release MLP rebuild: the one run whose code was never delivered

**Produces:** the official-release cells the record cites in the CNN-arm section. Published
there: slice-random accuracy 0.937 and balanced accuracy 0.924, recalls 0.967 and 0.881;
patient-grouped accuracy 0.607 and balanced 0.549, recalls 0.733 and 0.364; 33 accuracy points
and 38 balanced-accuracy points of leak. This directory is a rebuild of that run, not the run.
It prints its own numbers beside the published ones and they are not the same numbers:
slice-random 0.9951 [0.9854, 1.0000] and 0.9929 [0.9766, 1.0000], grouped 0.6488 [0.5805,
0.7122] and 0.5820 [0.5166, 0.6485], leak 34.6 and 41.1 points, McNemar 71 against 0 on paired
subject correctness, exact p = 8.5e-22. All eight cells land on the same side as the published
values and every one is higher; the two leak gaps are 1.6 and 3.1 points wider. One recipe,
one run, nothing tuned to the published numbers.

**Read this before quoting a number from here.** These are the rebuild's cells, not the
record's. Where the record states 0.937 and 0.607, a sentence sourced to this directory has to
say so and give 0.9951 and 0.6488 beside it. The record's cells stay as published.

**Naming.** The sample unit is the raw acquisition: the documented feature construction emits
one 32x32x16 volume per acquisition, and results are aggregated to the subject by averaging
acquisition probabilities and cutting at 0.5. "Slice-random" is the inherited name for folds
dealt per sample row. This is an acquisition-level result, not a per-slice one.

**Run:** `python3 train_mlp.py --feat data/feat.dat --cohort data/cohort.json --out out` is the
model stage. `bash regenerate.sh RUN_DIR` is the whole chain from an empty directory: fetch the
twelve release discs, build the workbook-derived panel, build the feature array, train. Stage
names `fetch`, `clinical`, `features`, `train` restart from a partial run.

**Not shipped, and why:** the twelve OASIS-1 discs, the release workbook, the derived cohort and
panel, and `feat.dat` (32x32x16 uint8 per acquisition). The data use agreement permits
redistribution only under the same terms, which a public repository cannot satisfy. `out/inputs.sha256`
carries the hash of every one of them, so a rebuild can be checked against this one without the bytes
changing hands. `fetch.sh` downloads the discs from
the release and `regenerate.sh` rebuilds everything downstream.

**What is shipped:** the model stage, the chain, the run's metrics and manifest, and
`README_RUN.md`, the run's own account, shipped unedited.

**Kept out of the repository, and why:** the run's four prediction files. They pair a subject
identifier with the CDR label and with the model's prediction, which is what the release's data
use agreement permits redistribution only under the same terms, which a per-subject prediction file does not satisfy, and it is the same rule that keeps the volumes out. They
stay in the run tree. Their hashes are recorded here so a rebuild can be compared with this run
without the rows changing hands: predictions_subjects_patient_grouped.csv sha256
25ce7ea9d9bb189a6d7747678e35b57f21334341d8ec1513f170b8242d6ff056,
predictions_subjects_slice_random.csv a58bb4a87464df1ed2589cf4e84b386a02e431841981567621257cda6106041e,
predictions_samples_patient_grouped.csv 7b8c72ff794758c104b9bc470342caf65b4a76144b9e77ec80891aefbcbd51d1,
predictions_samples_slice_random.csv 7a2b1583fbd97c4397a2cfe67448e704210684abfe1829a955608e12ae9133ee.
