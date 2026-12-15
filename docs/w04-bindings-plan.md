# W04: the four endpoint groups, paths verified, bindings not yet wired

State at 2026-12-15: `scripts/check_source_identity.py` binds seven claims (L01-L04, C01, C03, C04).
The four groups below are the remaining work. Every path in this note has been resolved against the
shipped artefact and its value printed, so none of them is a guess; what is missing is the binding
entries and one mutation fixture per group in the harness.

## Routed attribution, `research/window_removal_20261215/outputs/routed.json`

| path | value |
| --- | --- |
| `paired.gradient.true_class_score.mean` | -0.0026385098332247273 |
| `paired.gradient.true_class_score.ci` | [-0.005643, 0.000355] |
| `paired.occlusion.balanced_accuracy.mean` | 0.0 |
| `random.true_class_score_change` | -0.0018877473282015716 |

Bind each paired entry to its own `true_class_score` or `balanced_accuracy` block including `mean` and
`ci`. Bind the random comparator separately, under `random`, never as another `paired` entry: the two
live in different objects and carry different meanings.

## Border, `research/border_auroc_20261213/outputs/auroc_border_summary.json`

| path | value |
| --- | --- |
| `arms.original.own_class_swap` | -0.1943 |
| `arms.original.blackout_change` | -0.0282 |
| `arms.class_weighted.own_class_swap` | -0.2992 |

Claim N51 carries both models in one estimate string ("minus 0.299 (class-weighted); minus 0.1943
(original)"), so the binding needs a per-claim extractor that picks the number beside a named model
rather than the first number in the cell. The separate `swap` section of the same file holds different
point estimates, so a scalar match anywhere in the file is exactly the failure this check exists to
catch: bind `arms.<model>.<field>`, never `swap`.

## Wrong-label replay, `research/path3_out/delivered/recomputed.json`

| path | value |
| --- | --- |
| `effect_direction_matched.mean` | 0.2 |
| `effect_direction_matched.ci` | [0.10496, 0.29697] |
| `effect_direction_matched.n` | 33 |
| `effect_all65.mean` | 0.39077 |

Bind the 33-person result to `effect_direction_matched.{mean,ci,n}`. If the pooled result is carried,
bind it separately to `effect_all65.{mean,ci,n}`, never as the same row's evidence.

## Exposure, `research/exposure_curve_20261215/outputs/curve_pooled.json`

The artefact holds a `doses` list, so a binding needs a selector, not a fixed index: select the row by
`dose`, then bind the metric, its delta, its interval and `n_patients`. At dose eight:
`delta_balanced_accuracy` = 0.27450090744101635, `delta_balanced_ci` = [0.113896, 0.430626],
`n_patients` = 347. The sham needs its own artefact and its own binding:
`research/exposure_curve_20261215/outputs/sham.json`, `contrasts.same_minus_unrelated.accuracy_points`
= 10.951008645533133, with its own interval.

## What is left

1. Extend `resolve()` for a list selector (`dose`) and add a per-claim number extractor for composite
   estimate strings.
2. Add the binding entries above, keyed to their claim rows.
3. Add one mutation per group to the harness: the same number from the wrong arm (border), from the
   wrong dose (exposure), from the pooled instead of the matched population (wrong-label), and from
   `paired.occlusion` instead of `paired.gradient` (routed). Each must fail with its own diagnostic.
