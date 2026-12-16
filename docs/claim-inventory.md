> **Status: historical / maintainer notes.** Not the FAU 3-page argument; see [docs/submission.pdf](submission.pdf) and the root [README](../README.md).

# Claim inventory, 15 December 2026

Every quantitative result in the three-page submission, traced to its claim row, its run, the
artifact behind it, and what kind of evidence that artifact is. The classes are the ones the
reviewer asked for:

- **FRESH RUN** - the model or measurement was fitted or computed from the named inputs in a run
  whose outputs are retained.
- **SCORE REPLAY** - the number is recalculated from retained predictions or scores.
- **AGGREGATE CHECK** - the number is checked against a saved summary only, with no per-subject or
  per-slice scores to recompute it from.
- **BLOCKED** - the exact missing input, configuration or dependency is named.

The document is `docs/submission.md`. Row ids are rows of `claims/claim_table.csv`.

## The two split arms and the four cells (Tables 1 and 2, the lead, McNemar)

| result as written | rows | class | source |
| --- | --- | --- | --- |
| 0.859 / 0.606 and 0.755 / 0.277 at subject level, with intervals | L01, L02, L03, L04 | AGGREGATE CHECK | `runs/delivered/table1_four_cells.csv`, the delivered aggregate |
| 0.846 / 0.645 and 0.746 / 0.306 at image level, with intervals | L05, L06, L07, L08 | AGGREGATE CHECK | the same file |
| 36 against 0 at p = 2.9e-11 | L09 | AGGREGATE CHECK | the same file |
| +10.4 and +32.9 points of inflation | L10, L11 | AGGREGATE CHECK | the same file |

The three holder-only prediction exports that would let these be replayed
(`predictions/subject_predictions.csv`, `subject_from_slices.csv`, `slice_predictions.csv`, hashes in
`REPRODUCE.md`) are **BLOCKED**: not present on this box and not publicly obtainable. A fresh linear
baseline under both split policies is the route that does not need them, and it is the one the
reviewer's Prompt 3 asks for if the exports cannot be recovered.

## The nearest-neighbour count and the split replay

| result as written | rows | class | source |
| --- | --- | --- | --- |
| 0.9565 same-person nearest neighbour, 0.9918 at five | N03, N04 | BLOCKED | the embedding dump the gallery was built on is not in the tree; a rebuild from the verified export is possible and is not done yet |
| 347/347 versus 0/347 subject overlap | N89 | FRESH RUN | `research/split_replay_20261213/outputs/split_replay.json`, regenerated from the export |

## The unseen-patient benchmark (Table 4)

| result as written | rows | class | source |
| --- | --- | --- | --- |
| always non-demented, 76.66% / 25.00% | C15 | AGGREGATE CHECK | `research/cnn_instr_20261213/artifacts/baseline.json`; the row is arithmetic on the class supports, so the aggregate is sufficient |
| patient-grouped linear, 75.50% / 27.70% | L03, L04 | AGGREGATE CHECK | as above |
| documented CNN, 77.23% / 29.57% | N74 | FRESH RUN, re-scored | `research/pooled_oof_20261213`: five outer folds fitted on a T4 kernel, per-fold out-of-fold arrays retained, confusion counts recomputed from them here |
| recalls 0.9925 / 0 / 0.1905 / 0 | N74 | SCORE REPLAY | the same retained fold arrays |
| supports 266 / 58 / 21 / 2 | N73 | AGGREGATE CHECK | `research/pooled_oof_20261213/outputs/historical_results_archive.json`; the supports also recompute from the fold arrays |

## The exposure curve

| result as written | rows | class | source |
| --- | --- | --- | --- |
| panel 347 patients, gallery 16,775 to 17,019 rows, 13 evaluation slices | W01, W02 | FRESH RUN | `research/exposure_curve_20261215`, spec pre-registered, verifier checks 69 values |
| 0.7522 / 0.2731 at zero, 0.7752 / 0.2907 at four, 0.8646 / 0.5476 at eight | W03, W04, W05 | FRESH RUN | the same run's `curve.csv` |
| +11.2 points [7.8, 14.4] and +27.5 points [11.4, 43.1] | W06 | FRESH RUN | the same run's paired patient intervals |

## The probe bullets

| result as written | rows | class | source |
| --- | --- | --- | --- |
| starter notebook split 70/15/15 | N01 | FRESH RUN | `research/oasis_starter_notebook_20261212/outputs/split.json` |
| wrong-label adoption +0.935 [0.901, 0.963] | N16 | SCORE REPLAY | `research/gate_wronglabel_20261213`, recomputed from the archived scores |
| 5-NN adoption 0.754, control-adjusted +0.391 | N19 | SCORE REPLAY | the same probe and the Path 3 replay |
| crop and mask leave 0.2827 [0.255, 0.319] | N45 | SCORE REPLAY | `research/border_auroc_20261213`, recomputed from the 28-row delivery |
| direction-matched 0.200 [0.105, 0.297] on 33 subjects | N43 | SCORE REPLAY | `research/path3_out`, replayed from the retained scores |
| border blackout 0.028 against a swap of 0.1943 | N52, N51 | SCORE REPLAY | `research/border_auroc_20261213` |
| export maxima 221 to 255, 11 to 13 of 61 pinned | D22 | FRESH RUN | `research/oasis_export_maxima_20261213`, recomputed from the verified export |
| 1-NN cross-session identity 1.000, 20 of 20 | I01 | FRESH RUN | `research/cross_session_identity_20261213` |
| AFIDs raters 0.32 mm and 0.72 to 0.76 mm | P23 | SCORE REPLAY | `research/anatomy_afids_20261213`, recomputed from the delivered landmark file |
| smoothing 0.946 to 0.411 | V01 | SCORE REPLAY | `research/smoothing_crossover_20261213`, the tree's own code on the verified export |
| split-half correlation 0.773 [0.576, 0.876] | N55 | FRESH RUN | `research/splithalf_movement_20261213` |
| ON-Harmony margin +12.84 [5.64, 19.81] | N76 | BLOCKED | the per-query table is in the strategy agent's `/downloads/prereg/scanner/onharmony/`, not in this tree |

## Table 3 and the two controls

| result as written | rows | class | source |
| --- | --- | --- | --- |
| five readouts: adoption 1.000 to 0.738, movement +1.000 to +0.391 | T01, T02, T03, T04, N15, N17, N18, N22 | SCORE REPLAY | the Table 2 re-run on the mirror's own volumes, recomputed from the archived scores |
| donor balanced accuracy 0.500 and 0.507, movement 0.334 to 0.464 | N26, N39 | FRESH RUN | `research/donor_140swap_20261213`, rerun on the public mirror |
| direction-matched 0.200 [0.105, 0.297] against 0.391 pooled | N43, N19 | SCORE REPLAY | as above |
| blackout 0.028, swap 0.1943, class-weighted refit 0.299 | N52, N51, N46 | SCORE REPLAY | `research/border_auroc_20261213` |

## What came out of the draft

The archived CNN run's near-zero gap and the sentence that counted 51 tested reconstructions are
removed from the submission, together with the "nothing depends on it" paragraph and the
"what would change my mind" item that rested on the cancellation. The private research record keeps
them: `research/cnn_rerun_20261213`, `research/cnn_arm_rerun_20261214` and
`experiments/16_cnn_reconstruction_sweep` hold the fits, the sweep and the aggregate. A
documented replacement run is Prompt 2, and the submission gets its table back when that run has
outputs.

The linear-arm sweep sentence survives in "What is reproducible", without the cancellation clause
it used to carry.

## What is not in this inventory

Numbers that are not results: the export's own counts (86,437 slices, 347 subjects, 1,417 series of
61), the two pinned revisions, and the dates. They are carried by rows P01 to P17 and by the pin
itself.
