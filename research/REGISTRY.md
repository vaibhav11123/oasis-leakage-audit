# Registry

One row per probe. This is the file that answers "where did this number come from" without
reading a conversation: the folder, the date, the question it answered, the verdict, the
archive its files arrived in, and the claim rows its outputs back.

`make check` reads this table. A probe folder with no row here fails, a row with no folder
fails, and a claim id that is not a row of `claims/claim_table.csv` fails. A probe that has
not run yet belongs here too, with `not run` as its verdict and `none` for the archive.

| probe | date | question | verdict | archive sha256 | claim rows |
| --- | --- | --- | --- | --- | --- |
| `cnn_rerun_20261213` | 2026-12-13 | Do the six claim rows that quote the from-scratch CNN arm (C01, C02, C05, C06, C07, N10) reproduce on a fresh run of the documented rebuild recipe? | No, none of them. Slice-random 0.8588 / 0.4892 against 0.772 / 0.567, patient-grouped 0.6311 / 0.3272, McNemar 105 vs 26 at p = 1.9e-12 against 49 vs 50 at p = 1.0, inflation +22.77 / +16.20 points against -0.3 / +28.2, and per-class recall 0.9887 / 0.3966 / 0.5714 / 0.0000 against 0.808 / 0.603 / 0.857 / 0.000. The rerun also differs from the tree's own rebuild (0.8703 / 0.5140, grouped 0.6744 / 0.3312, 84 vs 16) on the same recipe, so the disagreement is not the quoted run alone; the same fit repeated twice more is byte-identical to the shipped one (max absolute difference 0.0, three runs, same per-slice probability hash), so the box is deterministic and the disagreement is between machines rather than noise. | none | C01, C02, C05, C06, C07, N10 |
| `gate_wronglabel_20261213` | 2026-12-13 | At a fixed identity accuracy, how far does a wrong-label corruption move each readout, and what predicts that movement? | Identity accuracy is the wrong axis. Pull runs from 0.651 to 1.000 among readouts that all sit at identity 1.000, and one model family moves from 0.507 to 0.161 by temperature alone at a fixed 0.786. What orders the movement is the share of the readout's decision that rests on the person's own records: 1 of 1, 2 of 2, 2 of 3 and 2 of 5 predict 1.000, 1.000, 0.667 and 0.400 against measured 1.000, 1.000, 0.651 and 0.391. Adoption has to travel beside every movement number. | ef636aed9739a74e5eb170b6fb001aaf6a006e8f2ec311d74b7df4ec560522c1 | N15, N16, N17, N18, N19, T01, T02, T03, T04 |
| `interventions_20261213` | 2026-12-13 | Do a per-slice bounding-box crop or a threshold-derived head mask remove the wrong-label transfer? | No. The head mask stays within 0.03 of baseline on every readout and the crop within 0.06, so neither intervention removes the transfer. The baseline column reproduces the delivered Table 2 cells to three decimals through a second code path, which is the reconstruction check for those four rows. | ef636aed9739a74e5eb170b6fb001aaf6a006e8f2ec311d74b7df4ec560522c1 | N16, N17, N18, N19 |
| `path3_out` | 2026-12-13 | How far does corrupting a person's own record move a deterministic 5-NN vote against a direction-matched unrelated comparator, and is a label permutation available from the retained scores? | 0.200 [0.105, 0.297] on the 33 direction-matched subjects, sign-flip p 0.0002 over 20,000 draws and 2.161e-4 enumerated exactly over 2^33. The all-65 figure of 0.391 is 0.191 higher because the unmatched 32 contribute 0.289 of it: a difference between two populations, not an inflation of one. No label permutation is computable from the retained scores, and the withdrawn 0.033 does not reproduce under any scheme. On N19: the row's quoted interval [+0.323, +0.464] reproduces from neither folder. This probe gives [0.318, 0.468] and the gate sweep gives [0.315, 0.440], while the point estimate 0.391 is identical in both, so the interval is bootstrap draws rather than a different quantity. | 04cb6590302dae569a768054ec1a3266ce9d721c78b5bb60ccbbc92c4b2e4b3e | N19 |
| `oasis_starter_notebook_20261212` | 2026-12-13 | Does the starter notebook that came with the assignment make an image-level split, and is it 70/15/15 at its own seed? | Yes, and that is the bug the audit is about. The cell is a stratified train_test_split over images at SEED 0 with test_size 0.15 and a second split of the remainder at 0.15/0.85, quoted verbatim and pinned by sha256. Executed at its own seed on the export's 86,437 rows it returns 60,507 / 12,965 / 12,965, which is 70.00 / 15.00 / 15.00. The notebook itself is Dr Bhat's attachment and is not redistributed; the probe carries its sha256 and the email's identifying details instead. | none | N01 |
| `border_auroc_20261213` | 2026-12-13 | Do the border, mask and widened-panel rows reproduce from the 28-row delivery, and does the AUROC end of the blur tradeoff support a preservation claim? | Yes for seven border rows and for V05 and V06, which reproduce to every digit and now name the delivery. No for N51 and N52, whose intervals match to three decimals while their point estimates differ by 0.0021 and 0.0026, so both stay unverified. The AUROC tolerance is not certified on either representation: the lower bounds are minus 0.0550 and minus 0.0636 against a 0.045 bar, and a preservation claim needs the lower bound. At sigma 4 the cost is a real loss on both, so the transfer fall is what holds across the blur grid and the AUROC cost is not. | none | V05, V06, N45, N46, N47, N48, N49, N50, N53 |
| `cross_session_identity_20261213` | 2026-12-13 | Do I01-I05, N35 and N36 reproduce under the protocol the tree's prose says they describe, a shuffled binary label over the 20 OASIS-1 test-retest subjects with a withheld arm and a deranged arm? | Half. 1-NN 1.000 and MLP 1.000 reproduce exactly, on the release's skull-stripped atlas-registered t88_masked_gfc volume and on no other input; nearest centroid and logistic come out at 1.000 where the rows say 0.700 and 0.758, which points at the learned readouts being fitted somewhere other than the 20 people's own gallery rows; the withheld control lands at 0.388-0.452 against 0.460-0.482 and the deranged control at 0.492 against 0.494-0.512. No cell of the 42 has the four arm-A values jointly. The probe also shows the tree's own 2AFC reconstruction and its 40-cell sweep were run on a different protocol, so their 'no cell reaches the published pattern' verdict does not apply to these rows. | none | I01, I02, I03, I04, I05, N35, N36 |
| `anatomy_afids_20261213` | 2026-12-13 | Which of the anatomy page's numbers do the four files the AFIDs run delivered actually carry, and do they reproduce? | Seven of the eighteen rows reproduce in full from the delivery and now name it: P23, P26, P28, P31, P33, P36 and P38. Two defects came out with them. P28's 58 and 26 per cent are displacement from zero, which is what the figure's box says, and not from the cohort mean, which is what the sentence says; centred on the mean they are 56.27 and 21.71. P37's 20 subjects without a complete series reproduces but its 'none of them annotated' is contradicted: five of the 27 annotated subjects are among them, which is why P33 says 22 of the 27. The other eleven rows need artefacts the delivery does not hold, named one by one in the probe's spec. | none | P23, P26, P28, P31, P33, P36, P38 |
| `oasis_export_maxima_20261213` | 2026-12-13 | Does D22's per-slice intensity measurement reproduce from the Kaggle export, on the audited subject's 183 JPEGs? | Yes, to every number the row states. On OAS1_0354 the per-slice maxima over the three packed volumes run 221 to 255, with 13, 11 and 12 of 61 slices pinned at 255 in mpr-1, mpr-2 and mpr-3, which is the row's 11 to 13. The export also holds a fourth series for this subject (244 JPEGs in all); it does not move the range or the band, so the row does not depend on which three volumes were packed. The export was fetched anonymously: no account, no cookie. The row names no subject, so the probe also checks that its numbers are not generic: none of 40 sampled subjects reproduces them, their minima running 223 to 248 and their pinned counts 5 to 49. | none | D22 |
| `donor_140swap_20261213` | 2026-12-13 | Do the four rows whose run outputs were never kept, N26 and N37 (the donor arm) and N38 and N39 (the 140-swap column), reproduce from the repository's own code on the public mirror? | Yes, all four at the precision they are written. Donor balanced accuracy 0.500 on four readouts and 0.507 on 5-NN, movement toward the donor class 0.334 to 0.464, donor wrong-label movement against the unrelated control 0.169 to 0.462, and the 140-swap column 0.388, 0.455, 0.397 and 0.952 person-specific and 0.403, 0.431, 0.355 and 0.931 control-adjusted. The re-run's results_final.json is bit-identical to the tree's copy, so the protocol is the one that produced the table. One defect came out: exp2.py's stored diff field subtracts a control averaged over 140 while definitions.md puts it on the 65, which is why the tree's diff differs from the published N39 column; with the control on the 65 the published column reproduces exactly. | none | N26, N37, N38, N39 |
| `smoothing_crossover_20261213` | 2026-12-13 | Do the six smoothing rows of the crossover run reproduce from the repository's own smoothing arms on the public OASIS-1 JPEG export? | Yes, all six, at the precision each row writes. V01 0.946 to 0.411; V02 0.830 against 0.834; V03 minus 0.064 and minus 0.066 with both intervals clear of zero; V04 and N25 0.336 and 0.446 with AUROC minus 0.02 and minus 0.00 and upper bounds plus 0.026 and plus 0.060; N41 0.777 and 0.758. The code was in the tree, so nothing was reconstructed: the four scripts of `experiments/04_smoothing_tolerance` ran unmodified on the verified Kaggle archive. The sigma-4 AUROC cost is larger than the sigma-6 cost on both representations, which is why V03 reports a loss and V04 a bounded absence. | none | V01, V02, V03, V04, N25, N41 |
| `splithalf_movement_20261213` | 2026-12-13 | Is a person's wrong-label movement a property of the person, or of the fit that produced it? | The person, on every readout that is not degenerate. Refitting on two disjoint training halves of the same people and scoring the same held-out volume under each, movement correlates across people at 0.749 [0.658, 0.823] for 5-NN, 0.834 [0.745, 0.899] for nearest centroid, 0.834 [0.762, 0.887] for logistic and 0.773 [0.576, 0.876] for the MLP, on 140 people and 70 pairs, with the two correct arms agreeing at 0.844 to 0.979 and a pair-preserving permutation at -0.035 to 0.025. 1-NN is degenerate, its movement 1.000 for every person under fit A. The test was fixed before it ran as a test of section 4's fit-level account and that account fails it; the fitted-on against never-seen contrast beside it, 0.40 to 0.45 against 0.05 to 0.25, is a different axis and survives. | none | N55, N56, N57, N58, N59, N60 |

## The archives

The two 13 December probe folders arrived in one delivery, and the path3_out folder arrived in
its own corrected archive. Both are named here so the sha256 in the table above can be checked
against a file:

| archive | sha256 | what it holds |
| --- | --- | --- |
| `oasis_wronglabel_20261213.tar.gz` | `ef636aed9739a74e5eb170b6fb001aaf6a006e8f2ec311d74b7df4ec560522c1` | `gate_wronglabel_20261213/` and `interventions_20261213/`, and a `path3_out/` that this repository does not migrate because the corrected archive below supersedes it |
| `oasis_path3_out_20261213.tar.gz` | `04cb6590302dae569a768054ec1a3266ce9d721c78b5bb60ccbbc92c4b2e4b3e` | `path3_out/`, ten files, flat |

Every file of both deliveries is pinned by sha256 in the `config.json` of the probe that holds
it, so a migrated file cannot be edited in place without failing `make check`.

## Rows this registry does not have yet

`path3_out` produces four numbers that no claim row carries: 0.200, 0.5875, 0.689 and 0.702.
The gate sweep produces four more with no row: 0.651, 0.861, 0.507 and 0.161. They are
recorded here and in each probe's spec, which is where a reader will find them, and the claim
table does not pretend to carry them.

## The anatomy delivery

`anatomy_afids_20261213` arrived as four attached files rather than a tarball, so its row above
has `none` for an archive and the four files are pinned individually, in the probe's
`config.json` and here:

| file | sha256 | rows |
| --- | --- | --- |
| `afids_overlap.csv` | `609bce8ec5d2d9ce812d34c41ff87607a1bffba3d9a73bb1c71e106b265d160d` | 30 |
| `afids_landmark_spread.csv` | `3ddbf91c308622f2f8af2c1644a84dd2a0a6f296ce9e926a6bf661053fe5fb0b` | 32 |
| `head_placement_shift.csv` | `94d718dce579f375715bd3077463987cdd5e7b29cf4381c640f2d6fe724f5ef3` | 327 |
| `fig_mapping_spread.png` | `4c4e5feb0fac889e8e51615a928b2fa0c7c01cb82f9e4396faf9345d5f8f124b` | figure |

The seven claim rows that now name the delivery point at the file that carries each number,
not at the folder, so a reader who wants 14.4 opens `head_placement_shift.csv` and a reader
who wants the landmark SDs opens `afids_landmark_spread.csv`.

## Anatomy rows this registry does not carry

Eleven rows from the same run stay `unverified`, and the registry does not pretend otherwise:
P20, P21, P29, P34 and P35 need the gated native OASIS-1 volumes; P22 needs the per-pair
rater disagreement over 85 pairs; P24 and P25 need the 138 released annotation files; P27
needs the three-dimensional AC-PC distance; P32's standard error reproduces but its second
clause needs the mean head centre; P37 is contradicted by the delivery. Each row's provenance
carries its own sentence.
