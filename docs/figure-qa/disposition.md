# Figure disposition (Appendix A inventory — factory_28)

Generated: `2026-12-16T05:48:56.449114+00:00`  
HEAD note: `128907d`  
Runner: `docs/figure-qa/factory_28.py`

Disposition codes: **SHIP** · **LINK** · **REDESIGNED** · **RETAIN** · **BLOCK** · **VERIFIED**

## Counts

| Disposition | n |
| --- | ---: |
| LINK | 1 |
| REDESIGNED | 3 |
| RETAIN | 4 |
| SHIP | 4 |
| VERIFIED | 16 |

Prompt inventory rows: **4** (execute / resume / visual QA / final review).

## Per-ID table

| ID | Batch | Stem | Disposition | State | Generator |
| --- | --- | --- | --- | --- | --- |
| R14 | pilot | `fig_page1_two_by_two` | SHIP | verified | `experiments/01_four_cells/fig_page1.py` |
| R9 | pilot | `fig_task3_frozen_four` | SHIP | verified | `docs/figures/fig_task3_frozen_four.py` |
| R1 | pilot | `fig_split_grid` | SHIP | verified | `experiments/01_four_cells/fig_split_grid.py` |
| R2 | core | `fig_model_walk` | VERIFIED | verified | `experiments/01_four_cells/fig_model_walk.py` |
| R3 | core | `fig_evidence_trace` | VERIFIED | verified | `experiments/01_four_cells/fig_evidence_trace.py` |
| R8 | core | `fig_task2_position` | VERIFIED | verified | `experiments/01_four_cells/fig_task2_position.py` |
| R10 | core | `fig_exposure_curve` | REDESIGNED | verified | `research/exposure_curve_20261215/fig.py` |
| R11 | core | `fig_exposure_sham` | LINK | verified | `docs/figures/fig_exposure_sham.py` |
| R12 | core | `fig_task2_fold_window` | SHIP | verified | `docs/figures/fig_task2_fold_window.py` |
| X11 | core | `fig_task2_removal` | VERIFIED | verified | `experiments/01_four_cells/fig_task2_removal.py` |
| R4 | mechanism | `fig_frozen_scan` | VERIFIED | verified | `experiments/03_wrong_label_adoption/fig_frozen_scan.py` |
| R5 | mechanism | `fig_acquisition_crossover` | VERIFIED | verified | `experiments/03_wrong_label_adoption/fig_acquisition_crossover.py` |
| R6 | mechanism | `fig_neighbour_replay` | VERIFIED | verified | `experiments/03_wrong_label_adoption/fig_neighbour_replay.py` |
| R7a | mechanism | `vote_trace_k1` | RETAIN | retained | `—` |
| R7b | mechanism | `vote_trace_k5` | RETAIN | retained | `—` |
| X03 | mechanism | `fig3_wrong_label` | VERIFIED | verified | `experiments/03_wrong_label_adoption/fig3_wrong_label.py` |
| X06 | mechanism | `fig_mech_crossover` | VERIFIED | verified | `experiments/03_wrong_label_adoption/fig_mech.py` |
| X07 | mechanism | `fig_mech_readout` | VERIFIED | verified | `experiments/03_wrong_label_adoption/fig_mech.py` |
| X12 | mechanism | `figure_wrong_label_transfer` | RETAIN | retained | `experiments/03_wrong_label_adoption/fig.py` |
| R13 | supplement | `fig_shortcut_sheet` | VERIFIED | verified | `experiments/04_smoothing_tolerance/fig_shortcuts.py` |
| X01 | supplement | `fig1_split_and_cells` | VERIFIED | verified | `experiments/02_accuracy_cancellation/fig1_split_and_cells.py` |
| X02 | supplement | `fig2_sweep_accuracy` | VERIFIED | verified | `experiments/02_accuracy_cancellation/fig2_sweep.py` |
| X04 | supplement | `fig4_trace` | VERIFIED | verified | `experiments/01_four_cells/fig4_trace.py` |
| X05 | supplement | `fig_linear_slice_position` | VERIFIED | verified | `scripts/plot_linear_slice_position.py` |
| X08 | supplement | `fig_pos_curve` | REDESIGNED | verified | `experiments/16_cnn_reconstruction_sweep/code/fig_pos.py` |
| X09 | supplement | `fig_pos_drift` | REDESIGNED | verified | `experiments/16_cnn_reconstruction_sweep/code/fig_pos.py` |
| X10 | supplement | `fig_shortcut_baselines` | VERIFIED | verified | `experiments/04_smoothing_tolerance/fig_shortcuts.py` |
| X13 | supplement | `fig_mapping_spread` | RETAIN | retained | `—` |

## Prompt inventory

| ID | Title | Status |
| --- | --- | --- |
| P_EXECUTE | Appendix A paste-into-Cursor execute prompt | executed |
| P_RESUME | Appendix A resume-from-manifest prompt | executed |
| P_VISUAL_QA | Appendix A §4 visual acceptance protocol | executed |
| P_FINAL_REVIEW | Appendix A optional final review prompt | executed |

## Close-out notes (this pass)

- `fig_pos_curve` / `fig_pos_drift` (X08/X09): regenerated from `experiments/16_cnn_reconstruction_sweep/results/position_curve.csv` via `code/fig_pos.py` under print B&W. Earlier “script missing” disposition was wrong.
- `fig_exposure_curve` (R10): regenerated from `research/exposure_curve_20261215/fig.py` (not the sham). Dual series use linestyle + marker + hatch, not hue alone.
- `fig_exposure_sham` (R11): remains the 3pp LINK companion.
- Interactive vote_trace stills (R7a/R7b) and delivered anatomy/transfer PNGs (X12/X13): RETAIN with stated reason.
