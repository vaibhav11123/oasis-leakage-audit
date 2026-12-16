> **Status: historical / maintainer notes.** Not the FAU 3-page argument; see [docs/submission.pdf](submission.pdf) and the root [README](../README.md).

# The work, in one document

A brief for someone arriving cold: what was asked, what was found, what is here, and where to go
next. Every number below is a row of `claims/claim_table.csv` or a file named beside it, and every
run named here has a row in `docs/RUNS.md`. Nothing in this file is a new measurement.

## 1. The question, and the answer

The task was to audit an OASIS-1 slice-classification benchmark for leakage and evaluation
failure, on the Kaggle 2D export: 86,437 slices from 347 people in 1,417 series of 61, four CDR
classes (N42, L01-L04). The question the audit ends up asking is what changes when a model has
already seen the same person, and whether that effect can be made visible in a single prediction
rather than only in an aggregate.

The answer has four parts. A slice-random split leaks people across the fold, and grouping by
person costs the linear arm 10.4 points of accuracy and 32.9 of balanced accuracy (L10, L11). A
deliberately wrong training label follows the person onto a scan the model never saw, at a
per-readout rate that runs from 1.000 for a parameter-free rule to 0.391 for 5-NN (T01-T04). The
published accuracy cancellation of −0.3 points does not reproduce anywhere this project can run,
and on her own notebook configuration it gives an inflation rather than a cancellation (C01-C07,
N09-N11, N72, N77). And the mechanism first offered for the wrong-label effect, that it belongs to
the fit, fails its own test: movement is a property of the person, correlating 0.749 across two
disjoint fits for 5-NN (N55-N60).

Next: `docs/writeup-short.pdf` for the twelve-page form, `docs/writeup.md` for the long one.

## 2. What the repository is

Five things, and they answer different questions.

| path | what it is |
| --- | --- |
| `claims/claim_table.csv` | 292 rows, one per number the documents assert: cohort, denominator, estimate, interval, the run behind it, and where its artefact lives. 179 name a path in this tree, 72 an archive that ships with it, 5 a published source, 35 no artefact, 1 nothing at all (N42) |
| `claims/declared_limits.csv` | the 20 rows that name a file which does not carry their headline number, each with the reason it cannot; the build fails on any other such row |
| `docs/` | the three documents, their markdown, the build script, and the note on AI use; `docs/RUNS.md` is the register of runs, `docs/HANDOVER.md` is the state of the tree |
| `research/` | 31 probes. Each has a spec written before its run, a config with the pinned hashes, a `run.py` that regenerates the output, a `verify.py` that `make check` runs, and a README. `research/REGISTRY.md` is the one-row-per-probe table |
| `experiments/` | 22 directories of the delivered code, one per experiment, each with a `run_spec.json` carrying its construction record: input, split rule, seed, model, training budget, artefact |
| `runs/` | the provenance records, the path-normalisation log, the seeds, the delivered Table 1 aggregate, and the repository's own checksums |
| `scripts/` | the checks the build runs and the small tools that regenerate tables; `scripts/check_*.py` is the enforcement |
| `patches/` | the claim-row patches as delivered, and the merged record of what each one changed |
| `provenance/`, `results/`, `src/` | the archive list, the reconstruction sweep's aggregate tables, and the one file that sets the data root |

`make check` is the gate: it fails on a claim row whose provenance does not resolve, a document
that quotes a stale census, a probe without a registry row, a run without a register row, a
reference that points at nothing or at a file git does not track, an AI-use count that disagrees
with the note, and a checksum mismatch. `make test` is arithmetic on hand-computed rows.

Next: `README.md` for the map with one line per directory, `REPRODUCE.md` for the commands.

## 3. The lines of work, with their status

Grouped by the document section each serves, because that is how the work actually ran. The counts
are the claim table's own `where` column; the statuses are its provenance column, plus the rerun
campaign's two lists.

| line of work | rows | status |
| --- | --- | --- |
| 1, the assigned audit: the split, the four cells, the count that needs no model | 30 | 24 carry a path in the tree, 6 name no artefact |
| 2, the accuracy cancellation | 27 | 16 archive, 11 path; C01-C07 and N09-N11 all failed to reproduce |
| 3, the wrong label on an unseen scan | 25 | 12 path, 9 archive, 4 quoted |
| 4, the explanation that failed, and what replaced it | 33 | 15 path, 12 archive, 5 no artefact, 1 unsupported (N24) |
| 4-5, the split-half and vote-decomposition work | 4 | 4 path |
| 5, the limits and the anatomy arm | 45 | 27 archive, 13 path, 4 no artefact, 1 quoted |
| 6, the construction record | 9 | 8 archive, 1 path |
| 7, slice position, the confounds, the external cohorts | 66 | 48 path, 18 no artefact |
| the census row itself | 1 | path |

Two campaign lists sit across those groups. **Fourteen rows came back and reproduced**: the donor
arm N26, N37-N39, the smoothing arms V01-V04, N25 and N41, the per-slice maxima D22, and the
identity readouts I01, I02 and I05. **Ten came back different**: the identity rows I03, I04, N35
and N36, and the CNN rows C01, C02, C05, C06, C07 and N10.

Three more statuses exist and are recorded rather than implied. **Superseded**: the slice-level
pass of the mask control, kept as `research/mask_control_sealed_20261213/results/sealed_out_slice_level_superseded.json`
and never quoted. **Stated limit**: the 20 rows in `claims/declared_limits.csv`. **No artefact**:
the 43 rows that name nothing a reviewer can open, itemised in `docs/writeup.md` section 10.

Next: `research/REGISTRY.md` for one line per probe, `docs/RUNS.md` for one line per run.

## 4. The four things that changed the documents

Each of these replaced something the documents already said.

**The CNN arm does not reproduce.** The six rows that quote it (C01, C02, C05, C06, C07, N10) give
slice-random 0.772 accuracy and 0.567 balanced; ten fresh fits on the documented recipe give
0.8588 and 0.4892, patient-grouped 0.6311 and 0.3272 (N90), McNemar 105 against 26 where the rows say
49 against 50. The box was measured deterministic first, so this is a difference between machines
rather than noise. `research/cnn_rerun_20261213`.

**Identity is not the axis the panel was ordered on.** Nearest centroid and logistic come back at
1.000 where I03 and I04 say 0.700 and 0.758, which points at the learned readouts being fitted
somewhere other than the twenty people's own gallery rows. `research/cross_session_identity_20261213`.

**The mechanism offered for the wrong-label effect fails.** Movement is a property of the person,
not of the fit: refitting on two disjoint halves of the same people correlates movement across
people at 0.749 for 5-NN, 0.834 for nearest centroid, 0.834 for logistic and 0.773 for the MLP, with
a pair-preserving permutation at −0.035 to 0.025. Section 4's fit-level account is replaced by that.
`research/splithalf_movement_20261213`, rows N55-N60.

**The published accuracy cancellation does not survive.** Published −0.3 points; our rebuild of the
documented recipe gives +22.8, and her notebook's own configuration gives a grouped arm that reads
0.8302 in the console reconstruction, 0.8679 in Version 1's log and 0.8491 in Version 2's, so an
inflation between 13.21 and 16.98 points across three readings and not a cancellation. The last two
are committed runs of the same kernel with the same code, settings, inputs and accelerator, so the
grouped arm is not reproducible run to run at about four points. `research/pooled_oof_20261213`,
rows C01-C07, N09-N11, N72, N77, N86.

Next: `docs/writeup.md` sections 2, 3 and 4, which carry each of these in full.

## 5. How to reproduce a single number

Every probe's `run.py` is the command, and every probe's `config.json` pins its inputs by sha256.
The shortest routes, one per kind of work:

| to reproduce | run | with |
| --- | --- | --- |
| Table 1's four cells | `make reproduce` | the three prediction exports, named with digests in `REPRODUCE.md`; not shipped |
| the split itself, and the two overlaps | `OASIS_ZIP=<imagesoasis.zip> python3 research/split_replay_20261213/run.py` | the Kaggle export, sha256 `441c77909d9d` |
| the smoothing arms V01-V04 | `python3 research/smoothing_crossover_20261213/run.py` | the verified Kaggle archive |
| the donor arm and the 140-swap column | `python3 research/donor_140swap_20261213/run.py` | the public mirror plus the 258-feature chain |
| the pooled out-of-fold number | `python3 research/pooled_oof_20261213/run.py` | the documented recipe on the export |
| the mask-only control | `python3 research/mask_control_sealed_20261213/run.py` | the 258-feature dump, sha256 `24bdf5b28e7e`; not shipped, and the script stops without it |
| the retrieval rates | `python3 research/retrieval_1616_20261213/run2.py` | his own script, unmodified, on the export |

Each of those ends at an `outputs/` file whose declared values `make check` re-checks on every
build, so a reproduction that drifts fails the gate rather than quietly disagreeing.

Next: `REPRODUCE.md`, then the probe folder for whichever number you want.

## 6. What is not known, stated as limits

**Seven rows assert a number their named file does not carry.** N07 and N09, the per-class recalls,
came from the delivered predictions; P02, P03, P06 and P07, the slice-position extremes, from the
per-slice predictions; N23, the rule statistics, from the magnitude run. None of those three
artefacts was retained, and each row says so in `claims/declared_limits.csv`.

**The mask-only control returned mixed.** Own minus donor excludes zero in both fills, +0.00372
[+0.00138, +0.00642] under zero fill and +0.23653 [+0.19700, +0.27710] under blur, and neither
own-mask effect clears the random-mask floor, 1.2719 and 0.7785 against own-mask effects of 0.7559
and 0.6277. So the mask carries some information but not more than an arbitrary mask of the same
area does, and the heatmaps carry no attribution claim (N81-N83).

**Her notebook's grouped arm is not reproducible run to run.** Three readings: 0.8302 with recalls
0.0, undefined, 0.9512 and 0.5556 from the console reconstruction, 0.8679 with 0.3333, undefined,
0.9756 and 0.5556 from Version 1's own log, and 0.8491 with 0.3333, undefined, 0.9756 and 0.4444
from Version 2's, so an inflation between 13.21 and 16.98 points with 15.09 between them. The
image-level arm and every split size are identical across the three, so the spread sits in the
grouped arm, about four points, and it is a property of the arm rather than of the execution: the
box was measured deterministic first (N72, N77, N86).

**The documents exceed her page ask.** She asked for 2 to 3 pages and got a 3-page submission,
which is the one written to that limit; the long copy runs 22 pages and the short copy 14, both of
which are repository documents rather than the submission.

**One experiment's code is a reconstruction.** `experiments/09_exposure_control` was rebuilt from an
archived transcript and has not been re-run against its reported numbers, because the inputs are
not in the archive.

Next: `docs/withheld.md` for what is deliberately absent, `claims/declared_limits.csv` for the row-by-row reasons.

## 7. Reading orders

**Ten minutes.** `README.md` first two screens, then `docs/submission.pdf`, three pages. If one
number should be checked, take L10: 10.4 points, whose row names the file and whose artefact is
shipped.

**An hour.** `docs/writeup-short.pdf` (12 pages), then `docs/RUNS.md` for what was actually run,
then two probe folders end to end: `research/cnn_rerun_20261213` for a reproduction that failed and
`research/splithalf_movement_20261213` for a mechanism that was overturned. Then
`claims/claim_table.csv` for any row that caught your eye, and `docs/HANDOVER.md` for the state of
the tree and what is left to decide.
