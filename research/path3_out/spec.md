# Probe: path3_out

Status: reconstructed after the run. Run date 2026-12-13. The delivered README states plainly
that its evaluation keys, score direction, flip counts and paired contrast, and the
restriction to the direction-matched subset, were written after the run produced its numbers.
This spec carries that statement; it does not convert it into a pre-registration.

## 1. Question

How far does corrupting a person's own record move a deterministic readout, measured against
an unrelated-person corruption of the same size, and can a label permutation be computed
from the retained scores to test that contrast?

## 2. Eligible population

The same panel as `research/gate_wronglabel_20261213`: 205 documented OASIS-1 subjects at
CDR 0 or 0.5 with at least three raw MPRAGE repeats, 70 disjoint same-sex nearest-age pairs,
65 targeted drawn by seed 7, 65 unpaired CDR 0 controls. Gallery is every subject's first two
acquisitions, 410 rows; the query is each subject's frozen last repeat.

Two subsets are named in the results and they are not interchangeable:

- direction matched: the 33 targeted CDR 0 subjects, whose own corruption flips 0 to 1, the
  direction the CDR 0 unrelated pool can match
- direction not matched: the 32 targeted CDR 0.5 subjects, whose own corruption flips 1 to 0,
  a direction no available subject can match, because all 70 impaired subjects sit inside
  the pairs

## 3. Statistic

The readout is the 5-nearest-neighbour vote fraction for the changed class, cosine on
features standardised on the gallery. Deterministic: no seed, no fitting.

Effect is the mean over a subset of `v_own - v_unrelated`, where `v` is that vote fraction,
with a 2,000-draw pair bootstrap at seed 11. Intervals are recomputed from
`delivered/scores_per_subject.csv` by `delivered/recompute_from_scores.py`, which is the
canonical source.

The sign-flip test is per subject on the 33 matched paired effects, 20,000 draws at seed 11,
plus an exact enumeration over all 2^33 sign assignments.

## 4. Decision rule

Written after the run. The headline is the matched effect of 0.200; the test that stands
behind it is the one-sided sign-flip, which is valid for a paired design. No permutation p
is reported, because no label permutation is computable from the retained scores, and the
four reference distributions that were computed are named as reference distributions.

## 5. What would falsify it

- the matched 0.200 failing the sign-flip test
- the unmatched 32 contributing nothing, which would make the all-65 figure and the matched
  figure describe the same population. They do not: the 32 carry 0.289 of the 0.391.
- a reference distribution that keeps the observed structure and puts the observation at its
  centre. Scheme A keeps it and puts the null at 0.003; schemes B, C and D admit subjects
  whose corruption runs the other way, and each lands somewhere else.

## 6. Declared values

| value | declared | file |
| --- | --- | --- |
| effect_all65.mean | 0.391 | delivered/results.json |
| effect_all65.ci[0] | 0.318 | delivered/results.json |
| effect_all65.ci[1] | 0.468 | delivered/results.json |
| effect_direction_matched.mean | 0.200 | delivered/results.json |
| effect_direction_matched.ci[0] | 0.105 | delivered/results.json |
| effect_direction_matched.ci[1] | 0.297 | delivered/results.json |
| effect_not_matched.mean | 0.5875 | delivered/results.json |
| effect_not_matched.ci[0] | 0.506 | delivered/results.json |
| effect_not_matched.ci[1] | 0.670 | delivered/results.json |
| n_matched | 33 | delivered/results.json |
| n_not_matched | 32 | delivered/results.json |
| mean_v.recorded | 0.314 | delivered/results.json |
| mean_v.own | 0.689 | delivered/results.json |
| mean_v.unrelated | 0.298 | delivered/results.json |
| vote_fraction | 0.689 | delivered/results.json |
| vote_fraction_140swap | 0.702 | delivered/results.json |
| fivenn_majority | 49 | delivered/results.json |
| fournn_favour | 40 | delivered/results.json |
| fournn_tie | 25 | delivered/results.json |
| own_vs_recorded.mean | 0.375 | delivered/results.json |
| corrections.before.effect_direction_matched[0] | 0.1027 | delivered/results.json |
| corrections.before.effect_direction_matched[1] | 0.2941 | delivered/results.json |
| effect_direction_matched.mean | 0.200 | delivered/recomputed.json |
| effect_direction_matched.ci[0] | 0.105 | delivered/recomputed.json |
| effect_direction_matched.ci[1] | 0.297 | delivered/recomputed.json |
| effect_all65.ci[1] | 0.468 | delivered/recomputed.json |
| n | 33 | delivered/signflip_matched.json |
| observed | 0.200 | delivered/signflip_matched.json |
| p_one_sided | 0.0002 | delivered/signflip_matched.json |
| draws | 20000 | delivered/signflip_matched.json |
| observed | 0.200 | delivered/permutation_reference.json |
| seed | 20261213 | delivered/permutation_reference.json |
| schemes[0].null_mean | 0.003 | delivered/permutation_reference.json |
| schemes[1].null_mean | 0.196 | delivered/permutation_reference.json |
| schemes[2].null_mean | 0.391 | delivered/permutation_reference.json |
| schemes[3].p_one_sided | 0.470 | delivered/permutation_reference.json |
| withdrawn.status | withdrawn | delivered/permutation_reference.json |

`verify.py` also checks, outside the table, that the intervals in `results.json` are the ones
in `recomputed.json`, which is what the correction block claims.

## Notes

What the run can claim: corrupting a CDR 0 target's own record moves this readout by 0.200
against a direction-matched unrelated comparator, with the restriction to the matched 33
stated.

What it cannot claim:

- that 0.200 is a pre-registered confirmation
- that the readout, the direction convention, the flip counts or the subset were not chosen
  because they produced this number
- any permutation p. The 0.033 permutation p and the 0.066 own-record component that an
  earlier draft carried are withdrawn, and `delivered/permutation_reference.json` keeps them
  under `withdrawn` so the trail survives without them being quotable.

The per-subject score file is withheld from this repository, because it carries OASIS-1 subject
ids with per-subject decisions. The archive holds it at the sha256 recorded under `withheld` in
`config.json`, and `run.py --archive` recomputes from it and lands on `delivered/recomputed.json`
exactly. Nothing in the values above depends on publishing those rows.

One thing a re-run does not reproduce as delivered: `delivered/path3.py` seeds a fresh
generator inside each `effect()` call, while `recompute_from_scores.py` shares one stream
across its three subsets. The two therefore draw different resamples of the same estimator,
and `results.json` carries the pre-correction intervals under `corrections.before`, which is
what a fresh `path3.py` run writes. The values in the table above are the corrected ones and
come from `recompute_from_scores.py`. A re-run that fails `verify.py` on those two intervals
has reproduced the code, not broken the record.
