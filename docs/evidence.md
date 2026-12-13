# Evidence: what this repository can and cannot verify

The claim index. Each headline claim has a row in `claims/claim_table.csv` with its cohort,
scoring unit, source and the precise scope of what stands behind it. This page adds the one
thing a table of 253 rows cannot say at a glance: which of those numbers a reader can check
here, and which they can only read.

Line numbers are as of the reviewed snapshot `d7a3772`; paths are relative to the repository
root. The claim table's `provenance` column carries the machine-readable version of the same
distinction, and `scripts/check_provenance.py` fails the build when a named path stops resolving.

## The three kinds of evidence

| kind | what it means | how to check it | where it is |
| --- | --- | --- | --- |
| verified end to end | a file in this tree carries the number, and a script regenerates or reads it | open the row's path, run the named script | L01 to L11, P01 to P18, C03, C04, M-rows that resolve, the Dallas rows, the vote trace |
| quoted from a run that is not here | the number is the delivered run's, and its outputs were never shipped | read the row, then stop: no route exists in this tree | the wrong-label movement rows, the identity rows, the CNN's slice-random cells, the research-map rows |
| declared and never run | the design names an intervention that no run and no script performed | look for the absent row and the absent script | the border edit, the brain mask |

Read the first row as the part of the submission a reviewer can audit, and the second as the
part they can only read. That is the honest shape of the material, and it matches the shape of
the assignment: the split audit is hers, and it is the part that verifies.

<a id="cnn-reconstruction"></a>

## The reconstruction, and where its trail stops

The from-scratch CNN's slice-random cells (C01, C02, C05) are permanently quoted. Its per-slice
predictions were not retained, so the accuracy cancellation of minus 0.3 points and the 28.2
points of balanced-accuracy inflation cannot be regenerated here, and the rows say so rather
than leaving the question open.

What can be checked is what 51 reconstructions of the arm's unrecorded choices produced. The
source file is `experiments/16_cnn_reconstruction_sweep/results/all_combinations.csv`: 51 rows
over 27 distinct settings on fold population, seed, epochs, capacity and aggregation, 21 run
once and 6 at five seeds. Accuracy inflation is positive in all 51 rows, from +3.2 to +48.7
points, and two settings reach or exceed the published balanced-accuracy inflation (C08, C09,
C11). The earlier run's minus 0.3 is drawn beside the sweep as a reference, not as a result.

What the sweep cannot do is settle the arm: it rebuilds the choices, not the run. The missing
artefacts are the arm's own code, its torch seed, and the manifest that says which naive folds
it used (C13). A reconstruction is not a reproduction, and the sweep's own README says so before
it says anything else.

## Where the tree's re-runs differ, and both stay visible

The tree holds outputs from experiment 14's re-runs, and they are not the delivered runs' numbers.
For the wrong-label movement rows the comparison is clean as far as it goes:
`experiments/03_wrong_label_adoption/verify_movement_rows.py` prints 26 comparisons, the 5 the
tree's file holds all agree to 0.0005 (the two-scan column of N38), and the other 21 print as
unchecked because the delivered run's outputs are not here. An earlier version of that script
bound the file's two keys to the wrong arms and reported 21 disagreements, which is where the
"five places deep" story in this section came from; the binding was wrong and the numbers never
disagreed.

For the identity rows the quantities differ rather than the values: the tree's summary holds
25-seed means (1-NN 0.732 observed and 0.516 withheld, nearest centroid 0.852 and 0.128, a
deranged arm near 0.512, a one-sided 95 percent lower bound of 0.861), while the rows carry the
single-panel values, 1.000, 1.000, 0.700, 0.758 and chance at 0.500. The rerun in
`research/cross_session_identity_20261213` holds the rows' own quantities rather than those means,
and the claim table records its per-row verdict.

Neither set is reconciled and neither is discarded. The rows keep the delivered run's numbers
and stay quoted, because that run's outputs are not here; the re-runs' numbers stay visible as
what they produced. A page or figure that reads either must say which run it is showing.

## What carries the weight

The split audit verifies: the four cells, the McNemar counts, the inflations, the position
curve and its intervals. The wrong-label experiment's robust claim is adoption, 1.000 against
0.000 at 1-NN, which is definitional in the design and which both runs agree on; its magnitudes
are quoted. The task 3 sheet has one measured intervention, the intensity control, and two rows drawn
as declared and not run. The transfer fall it measures is robust; its AUROC cost is an observed
0.011 whose interval admits a loss of 0.055, so preservation is open, and the interior number
stays provisional until the mask's own provenance is traced.

## Two axes, not one

What backs a number and what was done to check it are different questions, and collapsing them
hides which check was actually run.

The first axis is the one the provenance column records: a path in this tree, a run package in
`provenance/archives.txt`, a run whose outputs are not here and is therefore quoted, or
`unsupported`. The second axis is three distinct checks:

| check | the question it answers | how it is established |
| --- | --- | --- |
| figure assertion | does the drawing match the claim row | the figure script asserts the value it draws, so a changed table fails the build rather than redrawing quietly |
| clean rerun | does the command regenerate the number | the row's `source_kind` is `regenerated`, from a run in this tree |
| independent reconstruction | does a rebuild from the written description reach the same answer | a second implementation, not the delivered code, declared row by row in `docs/evidence-checks.json` |

A row with an assertion and no rerun is a weaker claim than one with both, and the strongest of
the three is the reconstruction, which catches an implementation mistake rather than a stale
number. The identity rows carry it, with its scope stated: `experiments/06_identity_205_and_audit/audit/`
rebuilt the identity protocol from the written pipeline description without reading the original
implementation, and lands on 204 of 205 with the same single error, subject 0330 retrieving 0345.
That reconstructs the protocol and the 205-panel result, not the 20-person cross-session rows, whose
design is declared in `research/cross_session_identity_20261213/spec.md` and was run there on
2026-12-13. `experiments/14_table2_and_identity/identity_oasis/` is not the
basis for that mark: it holds 25-seed means of different quantities and disagrees with these rows,
which is why family E stays open. The PDF appendix
prints all three marks for every row it carries, computed at build time, so a row that loses a
check loses its mark in the document rather than keeping a word it no longer earns.

## Evidence

| what | where |
| --- | --- |
| the claim table, 253 rows | `claims/claim_table.csv` |
| the provenance check and its forms | `scripts/check_provenance.py`, `docs/spec-provenance.md` |
| the sweep's own table | `experiments/16_cnn_reconstruction_sweep/results/all_combinations.csv` |
| the sweep's limits | `experiments/16_cnn_reconstruction_sweep/README.md`, C13 |
| the wrong-label comparison, reproducible | `experiments/03_wrong_label_adoption/verify_movement_rows.py` |
| the identity re-run's summary | `experiments/14_table2_and_identity/identity_oasis/out/identity_2afc_summary.json` |
| the one result traced to a command | `experiments/01_four_cells/fig4_trace.py`, `docs/figures/fig4_trace.png` |
