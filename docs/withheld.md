# Claims held back, and why

Anything listed here is either contested, unverified, or withdrawn. None of it
appears in the write-up, and none of it is a row of its own in `claim_table.csv`;
none of it should be quoted until the row that settles it lands.

One section is the exception to that rule and says so in its own heading: the runs whose
code was never delivered do have rows, and the section lists them to say why each is
`quoted` rather than to hold them back.

## Resolved, and still not in the claim table

- **The donor arm.** Resolved, and it was a reporting problem rather than a failed
  control: its balanced accuracy is 0.500 because the arm collapses onto one class,
  not because the effect is null. The quantity the arm exists to measure, movement
  toward the wrong label, runs 0.33 to 0.46. It is not a claim row because the
  per-readout estimates with intervals have not been handed over.
- **The matched-pair effect sizes.** Resolved as a disagreement about cohorts, not
  about arithmetic: three different cohorts were being reported as one. They now
  appear as three cohorts. No single claim row, because a row would imply one cohort.

The rule applied throughout: when two computations of the same quantity disagree,
neither is reported. Marking one provisional would still put a number in front of a
reader.

## Withdrawn after measurement

- **A numeric ceiling on AUC.** Three bounds were computed from kappa and printed as
  AUC ceilings. The formula bounds agreement, not AUC; on this data the two scales
  differ by about 0.13, and one version came out at 0.631 against a 0.767
  constant-predictor baseline. Withdrawn.
- **Balanced accuracy as the stable parameter across model class** (0.455 vs 0.394).
  On four readouts of the same embeddings the spread is 0.936 against 0.911, so
  neither is stable. What survives is the ordering `lambda_AUC >= lambda_acc` in
  eleven of twelve configurations. The write-up does not claim stability.
- **The official-release image arm.** Its slice tree was built by scanning RAW,
  PROCESSED and FSL_SEG together, so processed derivatives were counted as repeat
  acquisitions. Every image number from that arm is removed rather than caveated.

## Measured, but not a claim about the world

- **The metadata channel.** A single "is MMSE blank" indicator scores AUC 1.000 on
  all 436 clinical rows. That is arithmetic, not measurement: blank CDR, MMSE and
  education are the same rows by data-entry construction. Kept out of the claim
  table because it is a warning about dataset construction, not a result.
- **The label-reliability triple.** The stage-specific kappa values were cited
  secondhand from a later paper's introduction, where a box-level statistic had been
  rewritten as a severity figure. The corrected set (Rockwood 2000) is cited in the
  write-up only where it carries an argument.

## Done, and still not restated here

- **The restricted-cohort leakage rerun** is done, on the 22,672-slice quarter sample,
  and the paper says so in those words. Its numbers are not in the delivered exports, so
  this page does not restate them: the paper's sentence and, if the table carries one, its
  row are the reference. An earlier version of this page called the rerun open and
  expected the accuracy-side magnitude to rise under the restriction. Both are gone. The
  rerun is not open, and the magnitude hypothesis failed its own pre-registered test
  (paper section 4), so the restriction is owed no magnitude prediction in either
  direction.

## Code not delivered, and therefore not in this repository

*Added for this tree. These runs produced numbers that are in the paper and in
`claim_table.csv`, marked `quoted`. Their code was never delivered, and no
reimplementation is included, because a reimplementation is not the code that ran: it
would produce numbers with no provenance of their own and could be mistaken for the
original. The runs are named here so that a reader who wants to check them knows exactly
which run to ask for.*

- **The CNN arm's slice-random cells** (run `cnn_cancellation_2026-12-12`): accuracy
  0.772 [0.729, 0.816] and balanced accuracy 0.567 [0.515, 0.793], the McNemar of 49
  against 50 at p = 1.0, and the minus 0.3 and 28.2 point inflations that follow
  (claim rows C01, C02, C05, C06, C07). The arm was run earlier and its per-slice
  predictions were not retained. Its patient-grouped cells (C03, C04) do regenerate,
  from the delivered subject-score export.
- **F10, and only F10, of the magnitude test** (paper section 4): the row that records the
  first version of the run refitting the logistic inside the held-out half before it was
  fixed. The run package in `experiments/12_routeA_predictive/` does not record that first
  version: it holds the leak-free run, the pre-registration and the fold assignments, and
  nothing in it documents the refit. So F10 stays `quoted` and unbacked, and the paper
  states it in its own voice rather than citing a file for it. F01 to F09 are backed by
  that package and are `regenerated`; three of the package's files cannot ship (the
  162-person panel table with a diagnosis on every row, the frozen feature array, and the
  per-person held-out predictions), so the package itself is held outside the repository
  and the run's README says what a reader has to restore to re-run it.
The official-release arm (claim rows O01-O05) used to be listed here. It is not any more:
`experiments/11_official_mlp_rebuild/` holds a rebuild of that run, made once from the
public release on 2026-12-12. Read its README before quoting the numbers, because the
rebuild is not a reproduction of the published arm: it lands above the published value in
all eight cells with the same sign, and the published naive cells fall below the rebuilt
intervals. The published figures still stand as what that run reported; what exists now is
an independent rebuild that agrees on direction and disagrees on level.
The matched-exposure control (claim rows E01-E04) is in the same position as these three
and is covered in `experiments/09_exposure_control/`, whose code was reconstructed from an
archived transcript rather than delivered. Those four rows are `regenerated` all the same,
because the shipped outputs reproduce them on the same zip across 30 fits; what is
reconstructed there is the code, not the numbers.

## The wrong-label transfer rows, and the 0.019 miss

The rerun against the public mirror (`archive:table2_oasis_2026-12-12`) settles half of this
group and the split is worth stating plainly, because it is a discrepancy and not a bookkeeping
gap.

Every adoption cell reproduces to three decimals: 0.9846, 0.7385, 0.8000 and 0.7538 on the
targeted side, 0.0400, 0.2000, 0.2133 and 0.2267 on the untouched. The MLP's control-adjusted
movement does not: the published value is +0.935 [+0.901, +0.963] and the rerun's corresponding
cell, `positive_control/mlp/diff`, is +0.954 [+0.927, +0.979], which is 0.019 higher with
overlapping intervals. The other three movements, +0.417, +0.406 and +0.391, have no counterpart
in that package at all: it reports one movement row, the MLP's. So N16 is settled on adoption and
not on movement, N17 to N19 are settled on adoption and neither confirmed nor contradicted on
movement, and N38 reproduces two cells (5-NN 0.375 and nearest centroid 0.441) with the rest
having no column in the file. N39 has no counterpart anywhere in it.

N20 is the other kind of gap: the pre-registration that fixes the ten-point threshold was never
saved, so the threshold is stated in the paper and in the table with no document behind it in
this repository or in any archive held here.

## Why the Kaggle JPEG export cannot stand in for the OASIS-1 release

The question comes up whenever a row needs the discs and the discs need a data use request: the
slice export is already here, so could the volumes be rebuilt from it? For the 205-panel identity
arm the answer is no, and the reason is a cohort rather than a quality bar.

The 205-panel run needs two acquisitions of the same person from the release, gallery from mpr-1
and probe from mpr-2, on a panel of 205 people across four CDR classes re-counted from the
release workbook. The Kaggle export pins one series per subject, 347 subjects by 61 slices, and
its only repeats are 19 subjects carrying an MR2 second acquisition, all of them Non Demented.
Nineteen people in one class is not a lower-quality version of 205 people across four; it is a
different cohort, and a rate computed on it would be a count on different people wearing the same
row number. That distinction is worth keeping because "we could rebuild it from the JPEGs" is the
shortcut someone will propose again.

Two of the sixteen OASIS-1 rows are blocked by something other than data, and both are recorded
here rather than left to be found. N26 and N37, the donor arm, fail on code first: no delivered
package carries the donor assignment, the donor scores or the donor-arm code, so the release
volumes would not be enough to run them. N02, N03, N04 and N30 read an embedding dump whose
extractor the record never names, so rebuilding the dump from the export would be a new
measurement in a different feature space rather than a reproduction of those rows.

## What regenerates, per arm

This is the list the paper's production note points at. One line per arm, in the order the
paper's construction record gives them.

- **Linear 16x16, Kaggle export.** All four cells and both inflation figures regenerate from
  the delivered slice export, through `experiments/01_four_cells/make_main_table.py` (claim
  rows L01-L08, L10, L11).
- **From-scratch CNN, same export.** The two grouped cells regenerate from the delivery
  (C03, C04). The two slice-random cells cannot: their per-slice predictions were not
  retained, so they are quoted from the earlier run and no sensitivity figure is drawn from
  that arm (C01, C02, C05, C06, C07). This arm is under reconstruction. Its architecture and
  input pipeline are recorded, and are not in question: 64x64 input, three convolutional
  blocks, every fourth slice, no pretraining. Four choices are not recorded, and they are the
  four under sweep: the naive fold population, the full 86,437-slice manifest against the
  22,672-slice sample; the initialisation seed; the slice-to-subject aggregation rule, mean
  softmax against majority vote against mean logits; and the training budget, since three
  epochs is recorded nowhere and the published arm behaves like a near-majority predictor.
  That distinction is the point of the construction record: what is fixed is written down,
  what is not is named rather than assumed. The sweep has since run and ships in
  `experiments/16_cnn_reconstruction_sweep/`, and its 51 constructions are claim rows
  C08-C12, `regenerated` against `results/all_combinations.csv` there. It did not reproduce
  the pair: every construction gives a positive accuracy gap, +3.2 to +48.7 points, none
  reaches the earlier run's -0.3 with +28.2, and the paper says so in its own voice. What
  remains quoted is the earlier arm's own four cells and its McNemar.
- **MLP-3D, official release.** Every rebuilt cell regenerates from the run archive in
  `experiments/11_official_mlp_rebuild/` (O06-O13); the published cells stay quoted
  (O01-O05). The archive is held outside this repository because its per-subject predictions
  cannot be redistributed, and that directory's README says what a reader has to restore.
- **Wrong-label transfer, Route A.** Not in the delivered files. The per-readout estimates
  and their intervals are quoted from the run, which is why the donor arm has no row here.
- **Identity and OASIS.** Two different things, and they are no longer in the same
  position. The delivered 06 protocol regenerates cell for cell: `14_table2_and_identity`
  runs `experiment.py` unmodified on the panel array and lands on the documented values,
  204/205 for four readouts and 32/205 for 5-NN. The twenty-person cross-session rows were a
  reconstruction, and are now partly checked: the rerun in
  `research/cross_session_identity_20261213` runs the protocol the rows describe, a shuffled
  binary label over the twenty test-retest subjects with gallery MR1 against probe MR2, and
  reproduces 1-NN and the MLP at 1.000 and chance at 0.500, while the nearest centroid and the
  logistic come back at 1.000 where the rows say 0.700 and 0.758. Those two published values
  sit below what a fit on these twenty produces, which points at the readouts having been fitted
  on the wider 205-panel array and applied to the twenty, and that variant is not in this tree.
  So the four rows that did not reproduce are not evidence against the published numbers; they
  are evidence that the fitting population is unexplained. The withheld-person control lands
  below its published range, 0.388 to 0.452 against 0.460 to 0.482, and the deranged control at
  0.492 against 0.494 to 0.512. The older 40-cell sweep measured a two-alternative
  own-versus-competitor task rather than this one, so its ceiling is not evidence against these
  rows either.
- **Dallas.** Regenerated. The re-run in `13_dallas_rerun` reproduces all eighteen rows that
  were quoted (D02-D12, D14-D18, D20, D21) from the CC0 release, and re-verifies from an
  empty data root: all 660 volumes hash for hash and all 31 outputs bit for bit. D01 stays
  `cohort`, D13 `scope` and D19 `citation`, none of which a rerun settles.
- **Smoothing, Route A.** The run ships in `15_routeA_smoothing/` with its log, its
  pre-registration and an aggregate redaction of its JSON. Four of its fourteen files stay
  out: the per-person fold table `out/folds_smoothing.csv`, the 162-person panel with a
  diagnosis on every row, the parsed CDR column and the OASIS workbook. The delivered
  `out/smoothing.json` also stays out, because it carries per-person held-out scores and
  their labels; what ships in its place is `out/smoothing_aggregate.json`, the same file with
  those three per-person keys removed and nothing else touched, with both hashes recorded in
  the directory's README so a reader can see it is a redaction and reproduce it from the
  delivered file.
- **Magnitude test.** Regenerates from the routeA package held outside this repository:
  `out/predictive.json` and `out/folds.csv` ship in `experiments/12_routeA_predictive/`,
  and `out/predictions_oos.csv` does not, because it carries the label on every row. F10 has
  no backing anywhere in that package and the row says so.

Two arms are newer than this list and belong in it, in the order the paper now takes them:

- **The 51-construction reconstruction sweep, Kaggle export.** Regenerates in this repository:
  `experiments/16_cnn_reconstruction_sweep/` ships the run's code, `regenerate.sh`, the thirteen
  aggregate tables including `results/all_combinations.csv`, and the run's own record of having
  been executed end to end from an empty directory against the verified export. Claim rows
  C08-C12 are `regenerated` against that file. The per-fit arrays and the per-slice predictions
  the scoring reads are held in the run archive and hashed there, so `REFIT=0` re-scoring needs
  the archive and the shipped tables are what the rows cite.
- **ON-Harmony cross-scanner, OpenNeuro ds004712.** Regenerates in this repository:
  `experiments/17_onharmony_cross_scanner/` ships `results.json`, `pair_sim.json`, the manifest,
  the input hashes, the run's log and all seven scripts. Claim rows H01-H08 are H01 the cohort
  definition and H02-H08 `regenerated` against those files. The two per-query prediction files
  are held in the run archive and hashed, on the same line as every other arm: summaries ship,
  match predictions and ranks do not.
