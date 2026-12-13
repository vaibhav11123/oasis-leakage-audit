# Models: how one person becomes one prediction

Two questions a reviewer asks of any leakage result. How do 86,437 slice scores become 347
predictions, and what is each readout actually doing to the input. This page answers both, and
then says where the answers stop being checkable here.

Line numbers are as of the reviewed snapshot `d7a3772`; paths are relative to the repository root.

## Aggregation: 86,437 scores, 347 predictions

Every arm in this repository aggregates the same way, and the rule is a choice rather than a
law, so it lives in one place with its provenance: `experiments/01_four_cells/aggregate_slices.py`,
the block at lines 81 to 86.

1. Each slice carries four class probabilities from its readout.
2. The probabilities are averaged within the subject, class by class.
3. The class with the highest mean is the person's prediction.

86,437 slices over 347 subjects, 61 slices to a series, give 347 rows on the left of that
arithmetic and one row per person on the right. The script writes both: the slice rows it was
given, canonicalised, and the subject rows with `n_slices` beside them, so the number of slices
behind a person is visible in the file rather than implied.

The same shape recurs in every arm, with the unit renamed:

| arm | the unit that is averaged | the rule | where |
| --- | --- | --- | --- |
| four cells, linear | slices within a subject | mean of the per-slice softmax, then argmax | `aggregate_slices.py:81-86` |
| four cells, CNN | slices within a subject | mean slice probability, argmax (recorded; the arm's code is not here) | construction record, section 6 |
| official-release MLP | acquisitions within a subject | mean acquisition probability, argmax at 0.5 | `experiments/11_official_mlp_rebuild/` |
| wrong-label transfer | acquisitions within a subject | the readout's P(impaired) per acquisition, then one score per subject | `experiments/03_wrong_label_adoption/exp2.py` |
| identity | acquisitions within a subject | accuracy over a shuffled binary label, gallery MR1 against probe MR2, with a person-withheld arm and a deranged-label arm both at chance | `research/cross_session_identity_20261213`; see below |

Why it matters for a leakage claim: averaging is what turns a memorised slice into a person-level
answer. A person whose own training slices are in the fold gets a mean that includes those
slices, which is the whole mechanism the audit prices. `docs/evaluation.md` works the arithmetic
through on three illustrative slices.

## The five readouts, on one chain

The wrong-label experiment scores five readouts from a single feature chain, so the comparison
between them is a comparison of decision rules and nothing else. All five live in
`experiments/03_wrong_label_adoption/exp2.py`, function `fitpred` at line 34.

The chain, once, for all five:

- standardise each feature across the training rows, then L2-normalise each row (the normalised
  rows are what the neighbour rules use);
- an SVD of the centred standardised matrix, keeping 64 components, scaled by the singular values
  over the square root of the row count (this is the space the parametric readouts work in).

Then the decision step, one rule each:

| readout | what it does | where |
| --- | --- | --- |
| 1-NN | cosine similarity in the normalised space; the label of the single nearest training row | `fitpred`, the `1nn` branch |
| 5-NN | the same similarity, averaged over the five nearest rows | `fitpred`, the `5nn` branch |
| nearest centroid | squared distance to each class centroid in the projected space, passed through a sigmoid scaled by the median absolute distance difference | `fitpred`, the `centroid` branch |
| logistic | L2-regularised logistic regression (1e-3) fitted by L-BFGS on the projected space | `fitpred`, the `logistic` branch |
| MLP | one tanh hidden layer of 64 units, 400 Adam epochs at learning rate 1e-2 with L2 1e-3, fitted from a seed | `fitpred`, the `mlp` branch |

Nothing here is scikit-learn: the five rules are written out, which is why their hyperparameters
are visible in one function instead of in five constructors. Fits are averaged over seeds 0, 1
and 2, and the seed range behind the MLP row is reported separately in
`experiments/03_wrong_label_adoption/mlp_seeds.py`.

## The linear arm and the historical CNN

The four-cell table's two models are not built here. The linear arm reads a 16 by 16 export, and
the table starts from its exported predictions; the from-scratch CNN produced its own, and they
were not retained.

The CNN's entry is therefore the place the limits live, and they are worth reading beside it:

- its architecture, input pipeline, seed, training budget and aggregation are asserted in notes
  and in the construction record, but no code, run record or log stands behind any of them (C01);
- its torch seed, widths, epoch count and the manifest saying which naive folds it used were never
  recorded, nor whether its cells came from the same fits as its McNemar (C13);
- its slice-random cells are permanently quoted, and its grouped cells regenerate from the
  delivered subject scores (C03, C04);
- the 51 reconstructions in `experiments/16_cnn_reconstruction_sweep/` rebuild its choices, not
  the run, and their own README says so before anything else.

The identity readouts are the fifth entry a reader may look for: 1-NN, nearest centroid, logistic
and an MLP-256, each scored as accuracy on a shuffled binary label over the twenty test-retest
subjects, gallery MR1 against probe MR2, with a person-withheld arm and a deranged-label arm that
both sit at chance. Rank-1 recovery and median rank belong to the Dallas cohort, not to this arm:
chance is 0.500 here, and a twenty-class rank-1 gallery cannot produce that with both controls at
chance. The published numbers are quoted from a run whose outputs are not here; the rerun in
`research/cross_session_identity_20261213` runs the protocol above and is recorded row by row in
the claim table, and `docs/evidence.md` sets the two side by side.

## What on this page is checkable

The aggregation rule, the feature chain and the five decision rules are code in this tree, at the
line numbers above, and `make test` exercises the arithmetic. The model that produced the
headline four cells is not here in either arm, and the CNN's configuration is a recorded gap
rather than a missing file. So a reader can check how a person-level prediction is formed, and
cannot check the fit that produced the numbers it is formed from.
