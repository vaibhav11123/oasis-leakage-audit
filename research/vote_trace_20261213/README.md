# vote_trace_20261213

One three-arm 5-NN run with the neighbour list held fixed, to check both wrong-label contrasts
against the retained Path 3 arm totals.

| arm | changed-class votes | own-row | gallery | retained |
| --- | --- | --- | --- | --- |
| recorded | 102 | 0 | 102 | 102 |
| unrelated, 65 controls flipped | 97 | 0 | 97 | 97 |
| 65 targets flipped | 224 | 130 | 94 | 224 |
| 140 subjects flipped | 228 | 130 | 98 | not reported |

The retained 224 is the 65-target swap. With that arm identity both contrasts reproduce exactly:
own minus recorded 0.37538 on the 65 swap and 0.38769 on the 140 swap, own minus unrelated
0.39077 and 0.40308, which are the four figures section 3 reports. No target has a tie at the
fifth neighbour, so the reconstruction agrees at every step including arm labels.

    OASIS_AUDIT_DATA_ROOT=/path/to/oasis-audit-data python3 run.py [--trace ~/vote_trace_private.json]

The per-target trace names subjects, so it is written outside the repository. Under a second on
one CPU. Aggregate output: `outputs/vote_trace.json`.
