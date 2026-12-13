# Registry

One row per probe. This is the file that answers "where did this number come from" without
reading a conversation: the folder, the date, the question it answered, the verdict, the
archive its files arrived in, and the claim rows its outputs back.

`make check` reads this table. A probe folder with no row here fails, a row with no folder
fails, and a claim id that is not a row of `claims/claim_table.csv` fails. A probe that has
not run yet belongs here too, with `not run` as its verdict and `none` for the archive.

| probe | date | question | verdict | archive sha256 | claim rows |
| --- | --- | --- | --- | --- | --- |
| `gate_wronglabel_20261213` | 2026-12-13 | At a fixed identity accuracy, how far does a wrong-label corruption move each readout, and what predicts that movement? | Identity accuracy is the wrong axis. Pull runs from 0.651 to 1.000 among readouts that all sit at identity 1.000, and one model family moves from 0.507 to 0.161 by temperature alone at a fixed 0.786. What orders the movement is the share of the readout's decision that rests on the person's own records: 1 of 1, 2 of 2, 2 of 3 and 2 of 5 predict 1.000, 1.000, 0.667 and 0.400 against measured 1.000, 1.000, 0.651 and 0.391. Adoption has to travel beside every movement number. | ef636aed9739a74e5eb170b6fb001aaf6a006e8f2ec311d74b7df4ec560522c1 | N15, N16, N17, N18, N19, T01, T02, T03, T04 |
| `interventions_20261213` | 2026-12-13 | Do a per-slice bounding-box crop or a threshold-derived head mask remove the wrong-label transfer? | No. The head mask stays within 0.03 of baseline on every readout and the crop within 0.06, so neither intervention removes the transfer. The baseline column reproduces the delivered Table 2 cells to three decimals through a second code path, which is the reconstruction check for those four rows. | ef636aed9739a74e5eb170b6fb001aaf6a006e8f2ec311d74b7df4ec560522c1 | N16, N17, N18, N19 |
| `path3_out` | 2026-12-13 | How far does corrupting a person's own record move a deterministic 5-NN vote against a direction-matched unrelated comparator, and is a label permutation available from the retained scores? | 0.200 [0.105, 0.297] on the 33 direction-matched subjects, sign-flip p 0.0002 over 20,000 draws and 2.161e-4 enumerated exactly over 2^33. The all-65 figure of 0.391 is 0.191 higher because the unmatched 32 contribute 0.289 of it: a difference between two populations, not an inflation of one. No label permutation is computable from the retained scores, and the withdrawn 0.033 does not reproduce under any scheme. On N19: the row's quoted interval [+0.323, +0.464] reproduces from neither folder. This probe gives [0.318, 0.468] and the gate sweep gives [0.315, 0.440], while the point estimate 0.391 is identical in both, so the interval is bootstrap draws rather than a different quantity. | 04cb6590302dae569a768054ec1a3266ce9d721c78b5bb60ccbbc92c4b2e4b3e | N19 |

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
