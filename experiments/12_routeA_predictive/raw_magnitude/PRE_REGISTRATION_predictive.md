# Pre-registration: cross-person prediction of movement magnitude

Written before any number from this test was computed. Timestamp: 2026-12-12 07:10 IST.

## The question

Everything so far is a correlation inside one panel of 162 people. This asks whether the
relation predicts a person the fit has never seen: fit `m_i` on `s_i` in one half of the
panel, then predict `m_i` for the other half.

## Design, fixed now

- Unit: the person. The split is by **pair**, not by person at random and never by scan.
  Both members of a matched pair go to the same half, which keeps the 81/81 class balance
  in both halves (40 pairs / 80 people against 41 pairs / 82 people). A pair split is a
  person split; it just does not let the class balance drift between halves.
- Both directions are run: half 1 fits and half 2 predicts, then half 2 fits and half 1
  predicts.
- Nothing from the held-out half enters the fit. That includes the standardisation: the
  per-feature mean and sd are computed on the training half's 2 x 80 (or 2 x 82) rows
  only, and the held-out people's features are standardised with those training
  statistics. The two logistic fits (recorded labels, and A flipped) are on the training
  half only. The held-out people's `s_i` and `m_i` are then computed in that space.
- The relation is the same linear one the published probe reports: `m = a + b s`, fitted
  by least squares on the training half's people.
- Baselines: the training half's mean `m` (the constant baseline the parent named), and,
  reported alongside, the mean of the training half predicted from a fit that uses `s`
  (that is the model itself, so the two baselines differ only by the slope term).
- Bootstrap: 2,000 subject-level resamples of the held-out people, recomputing the
  out-of-sample metrics from the fixed predictions. Reported as a 95 percent interval.
- Also reported, for context and not as a pass criterion: the same metrics averaged over
  20 alternative pair-level splits, to show how much the answer depends on which half.

## Metrics

- out-of-sample R squared against the training-mean baseline: `1 - SSE_model / SSE_mean`,
  where `SSE_mean` sums over held-out people against the training half's mean. This is the
  number the thresholds below refer to.
- out-of-sample MAE, model and baseline, and their difference.

## Thresholds, fixed before the run

- **Predicts magnitude (pass)**: out-of-sample R squared at least 0.05 in **both**
  directions, with the lower bound of the 95 percent subject bootstrap above 0 in both,
  and out-of-sample MAE below the training-mean baseline's MAE in both.
- **Fails to predict (fail)**: out-of-sample R squared at or below 0 in either direction,
  i.e. no better than predicting the training half's mean.
- **Weak / inconclusive**: anything in between, or a pass in one direction only.

Why 0.05: the in-sample relation is r = -0.443 interior (r squared 0.196) and -0.343 full
frame (0.117). With 80 to 82 people in the training half and one predictor, retaining a
quarter of the in-sample signal is the least that could be called prediction rather than
noise; anything at or below zero is a failure by construction.

## Applied to

Six combinations: export and RAW-rebuilt features, brain interior and full frame, with the
RAW arm at both intensity rules (per-acquisition scaling and native). The `s_i`
construction is the published one, unchanged: `d(E,A) - d(E,B)` in the arm-00 standardised
space. No different construction is needed for this test, because `s_i` is already a
per-person quantity and the question is whether the relation between two per-person
quantities transfers to new people.
