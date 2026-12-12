# 18 MR-ART: the frozen identity readout on real head motion

**Paper:** none yet. This arm is the first to run under the MR-ART pre-registration in
`docs/pre-registration/pre-registration-mr-art-2026-12-12.md`, and it reports the motion endpoint
only. The framing swap in that document has not run: its execution addendum does not exist, and
choosing the donor assignment, the transform, the tolerance and the precision target after seeing
these motion numbers is exactly what the pre-registration is written to prevent.

OpenNeuro ds004173 v1.0.2 (MR-ART), CC0, no account: 148 adults, one Siemens Prisma 3 T, a
3D MPRAGE at 1 mm isotropic, three acquisitions per person in one session, still (STAND), low
motion (HM1) and high motion (HM2), defaced. The release carries 436 T1w volumes, not 444:
8 participants are missing one of the two motion scans, so the panel with all three is 140 before
any quality gate. This run found 148 with STAND, 141 with HM1 and 147 with HM2, which is the same
arithmetic from the manifest rather than from the paper.

## The licence, stated rather than assumed

CC0 rests on the dataset card's declaration: `dataset_description.json` carries
`"License": "CC0"`, and there is no `LICENSE` object in the release bucket, so a reader who goes
looking for a licence file will not find one. That is the kind of thing a reviewer checks, so it
is written here rather than left to be discovered.

## What runs, and what is the frozen code

The pipeline is the frozen ON-Harmony one, called rather than copied:

1. `experiments/17_onharmony_cross_scanner/scripts/extract.py`, unmodified, through
   `OASIS_AUDIT_DATA_ROOT` pointed at a data root of this arm's own.
2. The same folder's `register3_resumable.py`, with **exactly one line changed** and nothing else:
   its template reference set is selected by scanning for an ON-Harmony scanner code
   (`ses-OXF1PRI001`), which does not exist in MR-ART, so the frozen file cannot build a template
   there at all. The selector becomes the STAND acquisitions. `driver.py patch` writes the patched
   copy into `build/`, prints the unified diff, and refuses to run unless the diff is exactly that
   one line in each direction. The objective, the grids, the normalisation, the optimiser, the
   thresholds and the resumable atomic write are the frozen script's own, byte for byte.
3. The matching functions `pca_feats`, `knn_rank` and `boot_mean` are copied from the same
   folder's `analysis.py`, and `driver.py check-copy` compares the copied text against the frozen
   file and fails if the two have drifted. They are identical today.

Nothing in `experiments/17_onharmony_cross_scanner/` was edited. That was the condition on which
this arm is worth anything: the same protocol, on a different dataset.

## The gallery, and the one place the protocol admits two readings

Lock 1 of the pre-registration says the gallery is built from STAND acquisitions of other
participants and that "the evaluated person's own STAND scan is their reference and never enters
the gallery as a distractor". Read as a leave-the-person-out gallery, no correct answer exists in
it, and the frozen readout cannot score it: its rank-1 is closed-set and `knn_rank` raises when the
true label is absent. So the gallery here is the STAND acquisition of every panel member, the
person's own included as the target, everyone else's as distractors, held fixed across all three
conditions. That reading is the only one the frozen readout can score, and it is the one the
numbers below use.

Its consequence is stated with the numbers rather than left for a reader to notice: with the
person's own STAND in the gallery, the STAND query is scored against itself, so the STAND rate is
1.000 by construction. The paired four-count table therefore degenerates, every motion failure
being a `stand_only` case. The informative quantity is the absolute motion rate against chance,
1/148 = 0.0068, not the paired drop.

## Results

148 participants, gallery of 148 STAND acquisitions, PCA 120 fitted on the gallery rows, 1-NN
primary. Chance 0.0068.

| condition | n | rank-1 | 5-NN | nearest centroid |
| --- | ---: | ---: | ---: | ---: |
| STAND | 148 | 1.000 | 1.000 | 1.000 |
| HM1, low motion | 141 | 0.1418 | 0.1418 | 0.1418 |
| HM2, high motion | 147 | 0.1156 | 0.1156 | 0.1156 |

Person-paired against STAND, resampling people, 10,000 draws, seed 7:

| comparison | n | STAND | motion | both | STAND only | motion only | neither | drop, points [95%] |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| STAND against HM1 | 141 | 1.000 | 0.1418 | 20 | 121 | 0 | 0 | 85.8 [80.1, 91.5] |
| STAND against HM2 | 147 | 1.000 | 0.1156 | 17 | 130 | 0 | 0 | 88.4 [83.0, 93.2] |

The graded reading the decision rule asks for holds in direction: HM2 is worse than HM1. Both
motion rates stay far above chance, at 21 and 17 times it, so the readout is damaged by real
motion rather than destroyed by it. What the drop measures is distance from a ceiling that is
1.000 by construction, which is why it is not quoted on its own.

## What is held, and why

`results.json` ships: it carries the panel counts, the per-condition rates and the paired
statistics, which are the numbers in the tables above. `predictions.csv`, one row per person per
condition with whether the match was right, is held in the run archive and hashed in
`HELD_IN_RUN_ARCHIVE.sha256`: it is a per-subject prediction file, and the rule this repository
applies to every dataset says those do not ship. `build/register3_mrart.py` is the patched
registration that ran, kept so the diff can be checked against the frozen file.

No images and no derived arrays are in this directory. The volumes are public under CC0 and
`driver.py prepare` fetches them.

## Regenerate

    export MRART_DATA_ROOT=/downloads/mrart-root        # where the pipeline reads and writes
    export MRART_ROOT=/downloads/mrart                  # the release, img/ and json/ per subject
    python3 driver.py prepare      # data root, then extract.py on all 436 volumes, ~80 s
    python3 driver.py register     # the patched frozen registration, ~1 s per volume
    python3 driver.py score        # results.json and predictions.csv
    python3 driver.py check-copy   # the copied functions against the frozen analysis.py

`register` is resumable and honours `REG3_BUDGET` seconds per call, which is how it ran: four
budgeted chunks rather than one long process.

## What this arm does not say

Nothing here licenses a claim about who is susceptible, and it is not pooled with the cue-swap
panel. The framing swap is a separate endpoint in the same pre-registration and has not run. The
absence of a repeated still acquisition means this panel cannot measure the pipeline's own repeat
variability, which is why the framing arm's equivalence band has to come from a within-panel sham
round trip rather than from a number imported from here.
