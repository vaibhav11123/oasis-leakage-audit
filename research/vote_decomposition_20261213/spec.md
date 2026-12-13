# Probe: vote_decomposition_20261213

Status: reconstructed after the run, and recomputed rather than retained.

The retained artefacts do not carry neighbour identities, neighbour ranks or per-subject vote
lists: the 12 December wronglabel tarballs hold `scores_per_subject.csv`, `results.json`,
`signflip_matched.json`, `permutation_matched.json`, the gate results and the code, and none of
them names which five neighbours voted. So the decomposition below is a recomputation of the
140-swap arm's 5-NN neighbour lists with the tree's own code on the public mirror, exactly as
`research/donor_140swap_20261213` does, and it is labelled recomputed wherever it appears.

## 1. Question

For 5-NN, the wrong-label movement is the net change in flipped-class votes divided by five. How
much of that change comes from the person's own training acquisitions, and how much from the rest
of the gallery?

## 2. Eligible population

The panel `experiments/03_wrong_label_adoption/exp2.py` defines: 205 documented OASIS-1 subjects
at CDR 0 or 0.5 with at least three raw MPRAGE repeats, reduced to 70 disjoint same-sex
nearest-age pairs, 140 evaluation subjects. Training rows are mpr-1 and mpr-2 of every subject;
the evaluation acquisition is the last raw repeat. The 65 targeted subjects are
`numpy.random.default_rng(7).choice(pset, 65, replace=False)`, the same draw the published column
uses.

## 3. Statistic

Standardise the training rows, L2-normalise, cosine similarity from each evaluation scan to every
training row, take the five nearest. Under the recorded arm a row carries its subject's recorded
label; under the 140-swap arm every evaluation subject's training rows carry the flipped label.
For each targeted subject, the change in flipped-class votes among its five neighbours, divided by
five, is its movement; each changed vote is attributed to a row from the subject's own
acquisitions or to a row from the rest of the gallery.

## 4. Result

Over all 140 evaluation subjects: mean movement 0.4343, of which the person's own rows supply
1.986 of the 2.171 vote change, 91.4 per cent, and the rest of the gallery 0.186. All 140
subjects have at least one of their own rows among the five neighbours.

On the 65 targeted subjects: mean movement 0.3877, own rows 2.000 votes, the rest of the gallery
-0.0615. The whole movement on the targeted set comes from the person's own acquisitions, and the
rest of the gallery contributes nothing, slightly negative. The published third term for this row
is 0.391, which is the same movement on the same 65 subjects with the equal-count unrelated swap
as its control rather than recorded labels; the two agree to three decimals.

## 5. What this does not show

It does not read the retained contrast: it recomputes it. A run of the same code on a different
mirror or a different feature build would give different neighbour lists, and the agreement with
0.391 is evidence that this recomputation is on the same panel and the same features, not proof
that it is the original run.

## 6. Declared values

| value | declared | file |
| --- | --- | --- |
| `n_targeted` | 140 | `outputs/vote_decomposition.json` |
| `movement_mean` | 0.4343 | `outputs/vote_decomposition.json` |
| `own_votes_mean` | 1.9857 | `outputs/vote_decomposition.json` |
| `other_votes_mean` | 0.1857 | `outputs/vote_decomposition.json` |
| `own_vote_share_of_movement` | 0.9145 | `outputs/vote_decomposition.json` |
| `targeted_65.movement_mean_65` | 0.3877 | `outputs/vote_decomposition.json` |
| `targeted_65.own_votes_mean_65` | 2.0 | `outputs/vote_decomposition.json` |
| `targeted_65.other_votes_mean_65` | -0.0615 | `outputs/vote_decomposition.json` |
