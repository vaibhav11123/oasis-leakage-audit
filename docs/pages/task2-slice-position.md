# Task 2: slice position, and the check that needs the images

This page asks whether the position of a slice in the stack carries the leak. The short
answer is that position moves accuracy about nine points, that the split moves it 10.4 and
balanced accuracy 32.9 on the same data, and that position is therefore real and second
order, not the leak.

Two canvases carry it. Both draw schematics, never a scan.

## The linked strip and the curve

`docs/figures/fig_pos_curve.png`. Left, the 16 sampled positions of one series as a
schematic strip: JPEG indices 100 to 160, every fourth slice of the 61-slice span, with one
position outlined. Right, accuracy at each of those positions under both splits.

| | accuracy, patient-grouped | accuracy, slice-random |
| --- | --- | --- |
| lowest position | 0.625 (index 104) | 0.740 (index 100) |
| highest position | 0.716 (index 132) | 0.805 (index 132) |
| spread | 9.1 points | 6.4 points |

Every position holds 1,417 slices from 347 subjects, so the comparison is like for like
along the whole curve. The two curves share their shape: the position effect is not an
artefact of one split.

Set against the split's own movement on the same export, from `claim_table.csv` L10 and
L11: 10.4 points of accuracy and 32.9 points of balanced accuracy. A reader who wants to
know which of these two effects to worry about has the answer on one canvas.

## The same index in two people

`docs/figures/fig_pos_drift.png`. The export puts every series on the same 16-position
grid, so an index is a grid slot, not a registered anatomical position. Whether index 132
lands on the same anatomy in two people is a question about the images, and the answer
would need a real side-by-side of two scans. That is withheld under the data-availability
rule, and both stacks on the canvas are schematic, drawn to no subject's anatomy.

The canvas says what the committed files can and cannot settle, rather than drawing a
comparison the repository is not allowed to ship.

## Where the numbers come from

`results/position_curve.csv` is the aggregate table the canvases read: 32 rows, one per
position and split, with slices, subjects, accuracy, balanced accuracy and mean
confidence. It carries no subject identifier and no per-slice label, which is what makes
it publishable in a repository that ships no data of any kind.

It is written by `experiments/16_cnn_reconstruction_sweep/code/position_table.py` from
`predictions/run1_slice_predictions.csv.gz`, the 45,344-row per-slice export that stays in
the run archive and is named in `HELD_IN_RUN_ARCHIVE.sha256`. The table is the only part
of that file that leaves the archive.

    python3 experiments/16_cnn_reconstruction_sweep/code/position_table.py \
        --slices <archive>/predictions/run1_slice_predictions.csv.gz \
        --out results/position_curve.csv

## Evidence

| what | where |
| --- | --- |
| the position curve, both splits | `results/position_curve.csv` |
| what the split moves | `claim_table.csv` L10, L11 |
| the per-slice export the table is aggregated from | `experiments/16_cnn_reconstruction_sweep/HELD_IN_RUN_ARCHIVE.sha256` |
| why no scan is shown | `docs/data-availability.md` |

## Regenerating the canvases

    python3 experiments/16_cnn_reconstruction_sweep/code/fig_pos.py --root .

The script asserts that `results/position_curve.csv` exists, that both splits carry the
same 16 positions, that every position has the same slice count, and that the position
step is 4 across a 61-slice span. A drifting table fails the build rather than changing a
picture quietly. That script is the write-up agent's and is not in this repository, so the
assertions cannot be read or run here; what can be run is `code/position_table.py`, which
reproduces this table from the archive's per-slice export, and it carries no assertions of
its own.
