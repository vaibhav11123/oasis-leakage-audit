# Figures

## The README visuals, committed here

The root README shows nine visuals, and every one is committed here:
`fig_split_grid`, `fig_model_walk`, `fig_task2_position`, `fig_task3_frozen_four`,
`fig_frozen_scan`, `fig_acquisition_crossover`, `fig_neighbour_replay`,
`fig_exposure_curve` and `fig_evidence_trace`. `fig1_split_and_cells`, `fig2_sweep_accuracy`,
`fig3_wrong_label` and `fig4_trace` are also here, and three of them,
`fig1_split_and_cells`, `fig2_sweep_accuracy` and `fig3_wrong_label`, are shown in no
document: they are kept because their scripts and their rows are cited, not because a reader
meets them. `fig4_trace` is named in `docs/evidence.md`. The interactive the wrong-label visual
introduces is `docs/interactive/vote_trace.html` with its data in `vote_trace.json` beside it.
`fig_pos_curve` and `fig_pos_drift` are here as `.png` for
`docs/pages/task2-slice-position.md`; their script, `fig_pos.py`, is the write-up agent's and is
not in this tree either. `fig_shortcut_sheet` remains in this directory for the shortcut pages;
it is no longer embedded in the root README.

Their drawing scripts ship with them, one per directory, and `style.py` beside each because
every script puts its own directory on `sys.path` before importing it. The copies of `style.py`
are byte-identical; they are five copies of one module, not five modules.

| visual | script | reads |
| --- | --- | --- |
| `fig1_split_and_cells` | `experiments/02_accuracy_cancellation/fig1_split_and_cells.py` | `claims/claim_table.csv` rows L01-L04, L10, L11, C01-C07, N06 |
| `fig2_sweep_accuracy` | `experiments/02_accuracy_cancellation/fig2_sweep.py` | `experiments/16_cnn_reconstruction_sweep/results/all_combinations.csv` |
| `fig_leak_cells`, `fig_leak_row`, `fig_leak_undocumented` | `experiments/02_accuracy_cancellation/fig_leak.py` | `claims/claim_table.csv`, the sweep's table and folds report |
| `fig3_wrong_label` | `experiments/03_wrong_label_adoption/fig3_wrong_label.py` | `claims/claim_table.csv` rows N14-N20, N32, N33 |
| `fig_mech` | `experiments/03_wrong_label_adoption/fig_mech.py` | the mechanism page's rows |
| `fig_provenance` | `experiments/03_wrong_label_adoption/fig_provenance.py` | `runs/provenance/`, `docs/data-availability.md`, `docs/input-schema.md`, `panel_definition.md` |
| `vote_trace` (interactive) | `experiments/03_wrong_label_adoption/make_vote_trace.py` | `docs/interactive/vote_trace.json` |
| `fig_shortcut_sheet`, `fig_shortcut_baselines` | `experiments/04_smoothing_tolerance/fig_shortcuts.py` | `claims/claim_table.csv` rows V05, V06, N23, N24 |
| `fig_model_walk` | `experiments/01_four_cells/fig_model_walk.py` | `docs/models.md`, `aggregate_slices.py:81-86`, `exp2.py:34`, `claims/claim_table.csv` rows C01, C13 |
| `fig_pos_curve`, `fig_pos_drift` | `experiments/16_cnn_reconstruction_sweep/code/fig_pos.py` | `results/position_curve.csv` |
| `fig_task3_frozen_four` | `docs/figures/fig_task3_frozen_four.py` | `research/border_refit_20261215/outputs/scores.json` (RF01–RF04) |
| `fig_task2_fold_window` | `docs/figures/fig_task2_fold_window.py` | `research/window_removal_20261215/outputs/routed.json` (R01–R03) |
| `fig_exposure_sham` | `docs/figures/fig_exposure_sham.py` | `research/exposure_curve_20261215/outputs/sham.json` (ES01–ES02) |

`fig_pos.py` and `fig_shortcuts.py` were each run here. `fig_shortcuts.py` was rewritten in
the shared figure language (`experiments/03_wrong_label_adoption/figstyle.py`) so the two
shortcut canvases read with the same type scale, baseline step and absence devices as the rest
of the repository: dashed amber for a declared-but-unrun intervention, a red cross where a
reader would otherwise fill a space with an assumption. The delivered `fig_shortcut_baselines`
numbers are unchanged (0.725 and 0.707, N23 and N24); the drawing is new, and both canvases now
write PNG and PDF rather than SVG. `fig1_split_and_cells` and `fig2_sweep_accuracy` were also
redrawn here on 2026-12-13, to bring the two canvases back in line with the tree: the first
printed L01's interval cell whole, prose note and all, which overruns its panel, and the second
named a sweep table this repository does not have. Neither redraw moved a number, and the first
came out byte-identical to the delivered PNG. The rest were placed as delivered and checked
against the table rather than regenerated, and each canvas states on its face which rows it drew
from.

`fig2_sweep_accuracy`'s footer names the sweep's table where this repository keeps it,
`experiments/16_cnn_reconstruction_sweep/results/all_combinations.csv`, which is committed. The
delivered canvas named `experiments/02_accuracy_cancellation/sweep/all_combinations.csv`, which
is not in the tree.

`fig2_sweep_paired.png` and `fig2_sweep_balanced.png` are not in this tree: `fig2_sweep.py`
draws them beside `fig2_sweep_accuracy` when it is run, and no document links them, so the
canvas's footer no longer points at them. The two interactive stills the root README links,
`docs/interactive/vote_trace_k1.png` and `vote_trace_k5.png`, are committed.

## The paper's own figures, not committed

No other figure file is committed. Every one of those is an output of a script, and a figure that
is checked in can drift from the code that drew it.

| figure | script | writes |
| --- | --- | --- |
| Figure 1, inflation by metric per model, with paired intervals | `experiments/01_four_cells/make_main_figure.py` | `results/fig1_inflation_by_metric.png` and `.pdf` |
| the wrong-label figure behind Table 2 | `experiments/03_wrong_label_adoption/fig.py`, fed by `fig_inputs.py` | `wrong_label/wrong_label_transfer.png` and `figure_series.csv` under the data root; the committed copy is `experiments/03_wrong_label_adoption/figure_wrong_label_transfer.png` |
| the registration montage for ON-Harmony | `experiments/08_onharmony/scripts/montage2.py` | `reg2_check.png` under the data root |

Figure 1 is drawn from the prediction exports and cannot be drawn without them; it
names the CNN's missing slice-random row on its own canvas rather than leaving a
blank. The wrong-label figure needs `results_paired_targ.json` and
`results_paired.json`, which no delivered script writes (see `CHANGES.md`, section 9).

| `fig_linear_slice_position` | `scripts/plot_linear_slice_position.py` | `results/slice_position.csv`; slice accuracy above, corrected paired subject gap below |
