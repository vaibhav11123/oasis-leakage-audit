# splithalf_movement_20261213

Does a person's wrong-label movement survive a change in which of their own scans the fit
was trained on? It does, on every readout that is not degenerate.

| readout | r, fit A against fit B | interval | Spearman |
| --- | --- | --- | --- |
| 5-NN | 0.749 | 0.658 to 0.823 | 0.727 |
| nearest centroid | 0.834 | 0.745 to 0.899 | 0.839 |
| logistic | 0.834 | 0.762 to 0.887 | 0.816 |
| MLP | 0.773 | 0.576 to 0.876 | 0.801 |
| 1-NN | degenerate, movement 1.000 under fit A | - | - |

## What ran

`run.py` copies `experiments/03_wrong_label_adoption/exp2.py`'s panel block and its
`fitpred()` line for line, because importing that file runs its five arms. It then fits four
models: correct and swapped labels, each on mpr-1 only and on mpr-2 only, scoring every fit
on the same held-out third acquisition. The only code this probe adds is the split itself and
the correlation with its bootstrap.

    OASIS_AUDIT_DATA_ROOT=/path/to/oasis-audit-data python3 run.py

Five seconds on one CPU. Output: `outputs/splithalf_movement.json`.

## What it changes

Section 4 said the movement is fit-dependent rather than a person-level quantity. This probe
is the test of that sentence, fixed before it ran, and the sentence fails it: the movement
reproduces when the fit never sees the other half of the person's scans. What survives is the
contrast beside it, 0.40 to 0.45 for people in the fit against 0.05 to 0.25 for people it
never saw, so the corrected form is that the movement is a person property and is visible
only where the person was in the fit.
