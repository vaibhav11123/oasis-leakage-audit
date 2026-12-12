# Identity across acquisitions on the 205-person documented OASIS-1 panel

Run folder. Built 2026-12-12. Regenerates from an empty directory; tested once end to end and the outputs below are that test's outputs.

## The result

Gallery = one raw individual acquisition per person (mpr-1). Probe = a different raw acquisition of the same person (mpr-2 primary; mpr-3, mpr-4 repeated). Readout trained on the gallery identities, asked to name the probe's person.

- All 205 people, 205-class gallery, chance 1/205 = 0.0049: 1-NN 204/205 (99.5%, Clopper-Pearson 97.3-100.0), nearest centroid 204/205, multinomial logistic 204/205, MLP 204/205.
- CDR 0, 135 people, chance 1/135: 134/135 (99.3%, 95.9-100.0) on the same four readouts.
- CDR 0.5, 70 people, chance 1/70: 70/70 (100%, 94.9-100.0) on the same four readouts.
- Deranged control, probe features permuted across people, five seeds recorded individually: 0 hits out of 205 in every seed and every readout.

Denominators are people, not slices. The single failure is named in out/misses.csv.

## The sentence this supports, and the sentence it does not

Supports: identity survives a different acquisition of the same person within a scanning session, at every level of documented impairment, in a 205-person panel whose median age is 73.

Does not support: identity survives a later visit in impaired people. All 205 panel members have exactly one session, so the only second acquisition available for each is a repeat minutes later. The 20 subjects in the release who were rescanned on a later visit are a different group: ages 19 to 34, CDR blank, and zero overlap with these 205. No analysis of OASIS-1 can make the between-visit statement for impaired people, because the only repeat visits in the release belong to young controls.

## Design, as data rather than prose

- data/panel.csv, one row per person: subject, subject_id, cdr, age, sex, mmse, number of raw acquisitions, which acquisition is the gallery (mpr-1), the gallery file name, and which acquisitions are probes.
- data/cohort.json: the same panel plus the documented-subject counts, the exclusion count, and the acquisition-count distribution of the release.
- Gallery and probe are raw individual acquisitions (RAW/*_mpr-[1-4]_anon.img). The lab-processed average volume (mpr_n4 / masked_gfc) is never extracted by scripts/fetch.sh and never read by scripts/experiment.py.

## The one deviation from the earlier arm

The earlier within-session arm z-scored the 120 PCA components over the whole matrix, which included the probe rows. Here the component mean and sd are fitted on the gallery rows only, so no probe pixel touches any fitted statistic (per-voxel mean and sd and the PCA basis are also fitted on gallery rows only). The reason it cannot inflate identity: every statistic applied to a probe is a function of gallery data alone. Everything else is the earlier chain unchanged, 99.5th percentile normalisation, 8x8x8 block mean to 32x32x16, mean normalisation, log1p, PCA to 120 components, and the same five readouts.

## Readouts and seeds

1-NN, 5-NN (uniform), 5-NN (distance weighted), nearest centroid (Euclidean class means), multinomial logistic (C=1.0, max_iter 2000), MLP (256 hidden, alpha 1e-3, max_iter 800, random_state 1000). PCA random_state 0. Derangement seeds 2000, 2001, 2002, 2003, 2004, each recorded as its own row in out/controls_deranged.csv. No seed averaging is used anywhere: every number in out/results.csv is a count of people.

Note on 5-NN uniform: with one gallery image per class the five nearest neighbours are five different people, so the vote is a five-way tie broken by label order. Its ceiling is about 20 percent and it lands near it. That row is in the file for completeness and must not be read as a failure of identity. The distance-weighted 5-NN is the informative five-neighbour readout.

## The single failure

Subject 0330, CDR 0, age 80: its mpr-2 matched the gallery image of subject 0345 and its own identity ranked 110th of 205. The rank distribution is bimodal, not graded: 204 people at rank 1, one person at rank 110, nothing in between (out/ranks.csv, median rank 1). A 99.5 percent that hid this would invite the reader to assume the failure was mild.

## Files

- out/results.csv, every cell of the table, all three probes, all three gallery definitions, all six readouts, with counts, Clopper-Pearson bounds and the chance level per gallery.
- out/per_person.csv, one row per person for probe mpr-2: nearest gallery identity, correct flag, rank of the true identity.
- out/ranks.csv, rank of the true identity for all three probes.
- out/misses.csv, every miss on every probe with what it actually matched.
- out/controls_deranged.csv, the deranged control, one row per seed and readout.
- out/env.txt, interpreter and library versions, seeds.
- out/inputs.sha256, sha256 of the clinical workbook and of each downloaded disc, recorded before each tarball was deleted, plus the feature array hash.
- out/regeneration_test.log, the log of the test run that produced these files from an empty directory.
- data/clinical.xlsx, the OASIS-1 clinical workbook as published.
- data/feat.dat, the 205 x 4 x 16384 uint8 feature array (hash in out/inputs.sha256).

## How to run

    bash run.sh RUN_DIR            # everything: fetch, clinical, features, experiment
    bash run.sh RUN_DIR experiment # experiment only, from data/feat.dat
    bash run.sh RUN_DIR features   # features only, from RUN_DIR/raw and RUN_DIR/data/cohort.json

A run directory that already has data/feat.dat skips straight to the experiment; one that has nothing gets the shipped data/feat.dat and data/cohort.json copied in first, so the experiment stage alone reproduces out/results.csv without any download. Fetch downloads the 12 OASIS-1 discs from download.nrg.wustl.edu (about 16.5 GB), extracts only the raw individual acquisitions (about 27 GB on disk, peak about 28.4 GB because one tarball is present while it is extracted), and records each tarball's sha256 before deleting it. Features are computed in chunks of 70 people with completion markers, because a single pass does not fit a 2 minute command window; a chunk that is interrupted leaves no marker and is recomputed.

## Regeneration test, 2026-12-12

From an empty directory: fetch, clinical, features, experiment. Result: data/feat.dat sha256 95b2ac16a3e701c0ea93d8d4ae2534fff64f050996bc3f3d19a47f92cfb4aa9a, identical to the array this folder ships; out/results.csv and out/per_person.csv identical byte for byte to the versions in this folder. The first test attempt failed and the failure is worth recording: the feature stage was not resumable, a timed-out run left a half-filled array, and the experiment then ran on it and produced a plausible but wrong table (186 people instead of 205). The stage is now chunked with completion markers, and the experiment reads nothing but a completed array.
