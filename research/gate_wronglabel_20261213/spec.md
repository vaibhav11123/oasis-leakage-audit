# Probe: gate_wronglabel_20261213

Status: reconstructed after the run. Run date 2026-12-13, 05:45 to 06:10 IST. The delivered
folder carries no pre-registration; `config.json` `spec_note` says what that costs.

The folder answers two questions and they are different results: a reproduction of the
repository's own `exp2.py` against the mirror's volumes, and a new sweep of eleven readouts
plus a temperature family over the same five arms.

## 1. Question

(a) Does the repository's own `exp2.py`, run unmodified against the mirror's volumes, land
on the delivered Table 2 panel?

(b) At a fixed identity accuracy, how far does a wrong-label corruption move each readout,
and what predicts that movement?

## 2. Eligible population

205 documented OASIS-1 subjects at CDR 0 or 0.5 with at least three raw MPRAGE repeats,
reduced to 70 disjoint same-sex nearest-age pairs, greedy over the minority class sorted by
age. 65 of the 140 paired subjects are targeted, drawn by `np.random.default_rng(7)` choice
of 65 without replacement; the remaining 65 CDR 0 subjects are the unpaired controls and
supply the unrelated-swap arm. Training is each subject's first two raw repeats, evaluation
is the frozen last repeat: 615 staged volumes.

Identity accuracy is measured over the 140 paired subjects. Adoption and pull are measured
over the 65 targeted.

## 3. Statistic

- identity use: correct-arm accuracy over the 140 paired subjects at p > 0.5
- adoption: share of the 65 targeted whose 65-swap decision is the wrong label
- pull: mean over the 65 targeted of sign x (p_65swap - p_correct) minus the same quantity
  under the unrelated swap, in probability points
- interval: 2,000 pair-bootstrap resamples, seed 11; the arms average the seeds 0, 1 and 2

Readouts: 1-, 2-, 3- and 5-NN, distance-weighted 3-NN, nearest centroid, logistic, MLP at
widths 4, 8, 16 and 64 (400 Adam steps, learning rate 1e-2, L2 1e-3, 64 principal
components), and logistic at temperatures 0.5, 1, 2 and 4.

## 4. Decision rule

Written after the run, from the delivered README's verdict. The sweep is read against one
rule: if pull were a function of identity accuracy alone, every readout at identity 1.000
would carry the same pull, and a temperature change at fixed identity accuracy would leave
pull unchanged.

## 5. What would falsify it

Any one of these would have made the verdict no:

- pull constant across the readouts that share an identity accuracy, at 1.000 or at 0.786
- a temperature change at fixed identity accuracy leaving pull unchanged
- the share of the readout's decision resting on the person's own records failing to order
  the measured pull: 1 of 1, 2 of 2, 2 of 3 and 2 of 5 predict 1.000, 1.000, 0.667 and
  0.400 against measured 1.000, 1.000, 0.651 and 0.391
- the reproduction landing on a different panel from the delivered Table 2 arms

## 6. Declared values

From `delivered/gate_results.json`. A value is compared at the precision written here.

| value | declared | file |
| --- | --- | --- |
| 1nn.identity_use | 1.000 | delivered/gate_results.json |
| 1nn.pull | 1.000 | delivered/gate_results.json |
| 3nn.pull | 0.651 | delivered/gate_results.json |
| w3nn.pull | 0.861 | delivered/gate_results.json |
| 5nn.identity_use | 0.764 | delivered/gate_results.json |
| 5nn.adoption_65 | 0.754 | delivered/gate_results.json |
| 5nn.pull | 0.391 | delivered/gate_results.json |
| 5nn.pull_ci[0] | 0.315 | delivered/gate_results.json |
| 5nn.pull_ci[1] | 0.440 | delivered/gate_results.json |
| centroid.adoption_65 | 0.738 | delivered/gate_results.json |
| centroid.pull | 0.417 | delivered/gate_results.json |
| logistic.adoption_65 | 0.800 | delivered/gate_results.json |
| logistic.pull | 0.406 | delivered/gate_results.json |
| ["logitT0.5"].pull | 0.507 | delivered/gate_results.json |
| ["logitT4.0"].pull | 0.161 | delivered/gate_results.json |
| mlp4.pull | 0.833 | delivered/gate_results.json |
| mlp8.pull | 0.908 | delivered/gate_results.json |
| mlp16.pull | 0.934 | delivered/gate_results.json |
| mlp64.adoption_65 | 0.985 | delivered/gate_results.json |
| mlp64.pull | 0.935 | delivered/gate_results.json |

`verify.py` also checks, outside the table, that the rerun wrote a byte-identical sweep and
a byte-identical per-subject score file, and that `output_rerun.txt` equals `output.txt`.

## Notes

What this run can claim: on this panel and these arms, identity accuracy does not order how
far a readout moves, and the concentration of the fit on the person does.

What it cannot claim:

- that the readout list, the arms or the temperature grid were fixed in advance. They were
  not, and the delivered README does not claim they were.
- that the sweep's MLP-64 arm is the same quantity as the `exp2.py` reproduction. The sweep
  gives 0.935 and `exp2.py` gives 0.954 on the same panel; N16 in the claim table already
  records the 0.019 gap, and it is a difference between two implementations, not a re-seed.
- anything about the CNN row in the delivered table. It is not rebuilt: `cnn.py` needs torch
  and is recorded in the experiment README as not being in the paper.

Known defect in the delivery, recorded rather than repaired: `delivered/checksums.sha256`
does not verify. `code/fetch_meta.py` was edited at 05:52, after the manifest was written at
05:47, and nine files added afterwards are not listed at all (`rerun_out/` with its four
files, the three `results_variant_*.json`, `rerun_out.txt` and `reproduction/output_rerun.txt`).
No delivered value is affected, and `config.json` pins every delivered file, listed or not.
The manifest also lists `scores_per_subject.csv`, which this repository withholds, so it
verifies against the archive and not against this tree.

One delivered file was corrected rather than left as delivered. `code/verify.py` printed the
`d3m` field (0.956, movement on the targeted set) under the label "MLP pull", where the pull is
the `diff` field (0.954). The label was fixed on 13 December 2026; the comparison the script
makes was not touched, it still compares all 15 readouts and exits non-zero on a mismatch, and
the original sha256 is recorded under `delivered_edits` in `config.json`.
