# Probe: vote_trace_20261213

Status: reconstructed after the run, and recomputed rather than retained. The retained artefacts carry
per-subject scores and cumulative vote counts but no neighbour identities or ranks, so all arms
are recomputed on one held neighbour list with the tree's own code.

## 1. Question

The retained Path 3 arm totals fix both wrong-label contrasts arithmetically: own arm 224
changed-class votes, recorded arm 102, unrelated arm 97, over 65 targets times five neighbours.
Which arm is the 224, do both contrasts reproduce, and if they do not, at which step in the
reconstruction does the difference first appear?

## 2. Eligible population

The panel `experiments/03_wrong_label_adoption/exp2.py` defines: 205 documented OASIS-1 subjects
at CDR 0 or 0.5 with at least three raw MPRAGE repeats, reduced to 70 disjoint same-sex
nearest-age pairs, 140 evaluation subjects, with 65 documented controls left over. Training rows
are mpr-1 and mpr-2 of every documented subject; the evaluation acquisition is the last raw
repeat. The 65 targets are `numpy.random.default_rng(7).choice(pset, 65, replace=False)`.

## 3. Design

One similarity matrix, one neighbour list, held fixed across arms, because 5-NN membership does
not depend on labels. Per target the ordered top six gallery rows are recorded with full-precision
similarities and self-neighbour flags, so a rank-five cutoff tie can be inspected. Four label
assignments over the same 325 slots: recorded labels; all 140 evaluation subjects flipped; only
the 65 targets flipped; all 65 leftover controls flipped, which is the equal-count unrelated arm.

Tie rule, fixed before scoring: similarity descending, ties broken by ascending gallery row index.

## 4. Result

| arm | changed-class votes | own-row votes | gallery votes | retained |
| --- | --- | --- | --- | --- |
| recorded | 102 | 0 | 102 | 102 |
| unrelated, 65 controls flipped | 97 | 0 | 97 | 97 |
| 65 targets flipped | 224 | 130 | 94 | 224 |
| 140 evaluation subjects flipped | 228 | 130 | 98 | not reported |

So the retained 224 is the 65-target swap. With that arm identity the contrasts are

| contrast | 65 swap | 140 swap |
| --- | --- | --- |
| own minus recorded | 0.37538 | 0.38769 |
| own minus unrelated | 0.39077 | 0.40308 |

which are the four figures section 3 already reports, 0.375, 0.391, 0.388 and 0.403.

Ties: no target has a tie at the fifth neighbour at 1e-12, and replacing the fifth neighbour with
the sixth wherever one existed changes no contrast. The first-difference order therefore stops at
the last step, arm labels: manifests, feature hashes, standardisation and top-five membership are
identical, because one held list reproduces 102 and 97 exactly under their own labels and 224
exactly once the arm is right.

## 5. What this does not show

It does not read the retained neighbour lists, which do not exist. It reproduces the retained
totals exactly, which is stronger evidence than an approximate match but is still a reproduction
of a contrast rather than a re-reading of it.

## 6. Declared values

| value | declared | file |
| --- | --- | --- |
| `arm_totals_changed_class_votes.recorded` | 102 | `outputs/vote_trace.json` |
| `arm_totals_changed_class_votes.unrelated` | 97 | `outputs/vote_trace.json` |
| `arm_totals_changed_class_votes.own65` | 224 | `outputs/vote_trace.json` |
| `arm_totals_changed_class_votes.own` | 228 | `outputs/vote_trace.json` |
| `arm_totals_self.own65` | 130 | `outputs/vote_trace.json` |
| `arm_totals_gallery.own65` | 94 | `outputs/vote_trace.json` |
| `contrast_own_minus_recorded` | 0.38769 | `outputs/vote_trace.json` |
| `contrast_own_minus_unrelated` | 0.40308 | `outputs/vote_trace.json` |
| `tie_at_cutoff_targets` | 0 | `outputs/vote_trace.json` |
