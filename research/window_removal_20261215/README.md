# window_removal_20261215

Does the middle of the stored slice axis carry the reconstructed CNN's decision, when the window is
chosen on training-side data and every compared window removes the same number of positions?

## Which scorer is current

`outputs/routed.json` is the result. It comes from the fold-routed scorer in `routed.py`, which the
`windows` stage of `run.py` now calls, which `verify.py` checks as current, and which
`test_routing.py` exercises directly rather than through a copy of its own routing.

`outputs/windows.json` is the historical whole-panel result, kept unchanged as the record of the
defect ticket 04 names: each fold's window removed from every patient, the five results averaged, and
the interval taken from the first. `run.py --stage windows-historical` still reproduces it.

## Design

All 61 stored indices, 100 to 160, for all 86,437 slices of the verified export. The five
patient-grouped checkpoints retained by `research/cnn_arm_rerun_20261214`, frozen, each scoring the
slices of the patients it holds out. A window width of 17 positions, fixed before selection because
it matches the span of the earlier 120 to 136 window, so the deletion budget is matched by
construction.

Selection reads only training-side slices: per fold, 4,000 of that fold's training slices drawn at
a fixed seed, and the top 17 contiguous positions by mean gradient-times-input mass and by mean
occlusion drop. The held-out slices are not opened until the windows are fixed. Two hundred
contiguous random windows of the same width are drawn per fold, 1,000 in all.

## Result

| window | accuracy | balanced accuracy | true-class score | score change against none |
| --- | --- | --- | --- | --- |
| none | 0.6715 | 0.3302 | 0.6290 | - |
| gradient-selected | 0.6646 | 0.3165 | 0.6252 | -0.0059 [-0.0086, -0.0032] |
| occlusion-selected | 0.6669 | 0.3213 | 0.6252 | -0.0049 [-0.0075, -0.0022] |
| 1,000 random windows | 0.6695 | 0.3215 | 0.6273 | -0.0017, 2.5th to 97.5th -0.0061 to +0.0095 |

The selected windows sit in the middle of the axis and cost more score than the average random
window, with both intervals clear of zero. The middle is load-bearing for the score on the full
axis. Balanced accuracy does not move detectably under any window.

What that does not establish, as spec.md states in full: the gradient window's -0.0059 sits inside
the random distribution's lower tail rather than below it, one of the 200 fold-averaged random draws
costs more at -0.0060, and the occlusion window's -0.0049 sits just inside the 2.5th percentile. So
neither selected window is distinguished from the most costly random one, and nothing here says the
middle is uniquely important.

The earlier five-position windows do not carry over: at five of sixty-one positions their score
changes are +0.0027, +0.0034 and -0.0006. A five-slice edit is small on this axis; the
seventeen-position window is the one that moves the score.

## Stages

    python3 research/window_removal_20261215/run.py --stage prep|forward|attribute|windows --work DIR

`prep` decodes 86,437 slices to 64x64, `forward` scores each slice under its fold's frozen model,
`attribute` computes the two attributions on training-side slices, `windows` selects, removes and
scores. Everything patient- or slice-keyed stays in the private data root; only the aggregates in
`outputs/` are committed.

| file | what it is |
| --- | --- |
| `spec.md` | the design, the decision rule and the result |
| `config.json` | inputs, width, seeds, sample size and the command |
| `run.py` | the four stages |
| `verify.py` | the declared values, the budgets and the window arithmetic |
| `outputs/windows.json` | the selected windows, every condition and the paired changes |
| `outputs/positions.json` | mean attribution per stored position per fold |
| `outputs/removal.csv` | the conditions as one table |
