# vote_decomposition_20261213

For 5-NN, where the wrong-label movement comes from. The person's own training rows, almost
entirely.

| set | movement | own-row votes | rest-of-gallery votes |
| --- | --- | --- | --- |
| all 140 evaluation subjects | 0.4343 | 1.9857 | 0.1857 |
| the 65 targeted | 0.3877 | 2.0000 | -0.0615 |

On the targeted set the whole movement is the person's own acquisitions: two of five votes change,
and the rest of the gallery contributes nothing, slightly negative. The published third term for
this row is 0.391, the same movement on the same subjects with the equal-count unrelated swap as
its control rather than recorded labels, and the two agree to three decimals.

## Recomputed, not retained

The 12 December wronglabel tarballs carry per-subject scores and cumulative vote counts but no
neighbour identities or ranks, so the neighbour lists are recomputed here with the tree's own
code, exactly as `research/donor_140swap_20261213` does. That is why this is a recomputation of
the contrast rather than a re-reading of it, and the probe says so wherever the number appears.

    OASIS_AUDIT_DATA_ROOT=/path/to/oasis-audit-data python3 run.py

Under a second on one CPU. Output: `outputs/vote_decomposition.json`.
