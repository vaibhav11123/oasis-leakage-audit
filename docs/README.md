# Technical index

This page inventories every experiment directory and research probe in the tree so the
root [README](../README.md) can stay a door. Status meanings: **tour** = cited on the
FAU 3-pager route; **Additional** = linked as further why/how; **shelf** = retained and
reachable, not a first-click; **Cut** = present for provenance only.

The FAU argument lives in [submission.pdf](submission.pdf). Historical maintainer notes
(pipeline, WORK, HANDOVER, claim-inventory, claim-check) carry a banner and are not
primary reading.

## Tour (primary route)

| surface | role |
| --- | --- |
| [submission.pdf](submission.pdf) | 3-page report |
| [pages/task3-shortcuts.md](pages/task3-shortcuts.md) | Task 3 frozen four-arm border (RF01–RF04) |
| [pages/task2-slice-position.md](pages/task2-slice-position.md) | Task 2 position + fold-routed removal + anatomy |
| [evaluation.md](evaluation.md) / [check-split.md](check-split.md) | Task 1 split and scoring units |
| [pages/exposure.md](pages/exposure.md) | Exposure curve + matched sham (ES01–ES02) |
| [ai-use.md](ai-use.md) | Six AI-wrong cases |
| [../REPRODUCE.md](../REPRODUCE.md) | Inspect / Recompute / Replay |
| [claims.md](claims.md) | Full claim ledger |
| [figures/README.md](figures/README.md) | Figure inventory |

## Experiments (22)

| dir | status | link |
| --- | --- | --- |
| `01_four_cells` | Tour | [`01_four_cells`](../experiments/01_four_cells/) |
| `02_accuracy_cancellation` | shelf | [`02_accuracy_cancellation`](../experiments/02_accuracy_cancellation/) |
| `03_wrong_label_adoption` | Additional | [`03_wrong_label_adoption`](../experiments/03_wrong_label_adoption/) |
| `04_identity` | shelf | [`04_identity`](../experiments/04_identity/) |
| `04_smoothing_tolerance` | shelf | [`04_smoothing_tolerance`](../experiments/04_smoothing_tolerance/) |
| `05_magnitude` | shelf | [`05_magnitude`](../experiments/05_magnitude/) |
| `06_identity_205_and_audit` | shelf | [`06_identity_205_and_audit`](../experiments/06_identity_205_and_audit/) |
| `07_dallas` | shelf | [`07_dallas`](../experiments/07_dallas/) |
| `08_onharmony` | shelf | [`08_onharmony`](../experiments/08_onharmony/) |
| `09_exposure_control` | shelf | [`09_exposure_control`](../experiments/09_exposure_control/) |
| `10_age_matched_pair_test` | shelf | [`10_age_matched_pair_test`](../experiments/10_age_matched_pair_test/) |
| `11_official_mlp_rebuild` | shelf | [`11_official_mlp_rebuild`](../experiments/11_official_mlp_rebuild/) |
| `12_routeA_predictive` | shelf | [`12_routeA_predictive`](../experiments/12_routeA_predictive/) |
| `13_dallas_rerun` | shelf | [`13_dallas_rerun`](../experiments/13_dallas_rerun/) |
| `14_table2_and_identity` | shelf | [`14_table2_and_identity`](../experiments/14_table2_and_identity/) |
| `15_routeA_smoothing` | shelf | [`15_routeA_smoothing`](../experiments/15_routeA_smoothing/) |
| `16_cnn_reconstruction_sweep` | Additional | [`16_cnn_reconstruction_sweep`](../experiments/16_cnn_reconstruction_sweep/) |
| `17_onharmony_cross_scanner` | shelf | [`17_onharmony_cross_scanner`](../experiments/17_onharmony_cross_scanner/) |
| `18_mrart` | shelf | [`18_mrart`](../experiments/18_mrart/) |
| `19_onharmony_vendor_recut` | shelf | [`19_onharmony_vendor_recut`](../experiments/19_onharmony_vendor_recut/) |
| `20_crossover_mechanism` | Additional | [`20_crossover_mechanism`](../experiments/20_crossover_mechanism/) |
| `21_reconstructions` | shelf | [`21_reconstructions`](../experiments/21_reconstructions/) |

## Research probes (31 with `spec.md`)

| dir | status | link |
| --- | --- | --- |
| `anatomy_afids_20261213` | Additional | [`anatomy_afids_20261213`](../research/anatomy_afids_20261213/) |
| `border_auroc_20261213` | shelf | [`border_auroc_20261213`](../research/border_auroc_20261213/) |
| `border_refit_20261215` | Tour | [`border_refit_20261215`](../research/border_refit_20261215/) |
| `cnn_arm_rerun_20261214` | Additional | [`cnn_arm_rerun_20261214`](../research/cnn_arm_rerun_20261214/) |
| `cnn_fresh_20261215` | shelf | [`cnn_fresh_20261215`](../research/cnn_fresh_20261215/) |
| `cnn_instr_20261213` | shelf | [`cnn_instr_20261213`](../research/cnn_instr_20261213/) |
| `cnn_refit_20261215` | Additional | [`cnn_refit_20261215`](../research/cnn_refit_20261215/) |
| `cnn_rerun_20261213` | shelf | [`cnn_rerun_20261213`](../research/cnn_rerun_20261213/) |
| `cnn_saliency_20261213` | shelf | [`cnn_saliency_20261213`](../research/cnn_saliency_20261213/) |
| `cross_session_identity_20261213` | shelf | [`cross_session_identity_20261213`](../research/cross_session_identity_20261213/) |
| `donor_140swap_20261213` | Additional | [`donor_140swap_20261213`](../research/donor_140swap_20261213/) |
| `exposure_curve_20261215` | Tour | [`exposure_curve_20261215`](../research/exposure_curve_20261215/) |
| `gate_wronglabel_20261213` | shelf | [`gate_wronglabel_20261213`](../research/gate_wronglabel_20261213/) |
| `gpu_cnn_instr_20261213` | shelf | [`gpu_cnn_instr_20261213`](../research/gpu_cnn_instr_20261213/) |
| `interventions_20261213` | shelf | [`interventions_20261213`](../research/interventions_20261213/) |
| `linear_arm_rerun_20261214` | shelf | [`linear_arm_rerun_20261214`](../research/linear_arm_rerun_20261214/) |
| `linear_converged_20261215` | Tour | [`linear_converged_20261215`](../research/linear_converged_20261215/) |
| `linear_settings_sweep_20261214` | shelf | [`linear_settings_sweep_20261214`](../research/linear_settings_sweep_20261214/) |
| `mask_control_sealed_20261213` | shelf | [`mask_control_sealed_20261213`](../research/mask_control_sealed_20261213/) |
| `n69_resample_20261215` | shelf | [`n69_resample_20261215`](../research/n69_resample_20261215/) |
| `oasis_export_maxima_20261213` | shelf | [`oasis_export_maxima_20261213`](../research/oasis_export_maxima_20261213/) |
| `oasis_starter_notebook_20261212` | shelf | [`oasis_starter_notebook_20261212`](../research/oasis_starter_notebook_20261212/) |
| `path3_out` | shelf | [`path3_out`](../research/path3_out/) |
| `pooled_oof_20261213` | shelf | [`pooled_oof_20261213`](../research/pooled_oof_20261213/) |
| `retrieval_1616_20261213` | shelf | [`retrieval_1616_20261213`](../research/retrieval_1616_20261213/) |
| `smoothing_crossover_20261213` | shelf | [`smoothing_crossover_20261213`](../research/smoothing_crossover_20261213/) |
| `split_replay_20261213` | shelf | [`split_replay_20261213`](../research/split_replay_20261213/) |
| `splithalf_movement_20261213` | shelf | [`splithalf_movement_20261213`](../research/splithalf_movement_20261213/) |
| `vote_decomposition_20261213` | Additional | [`vote_decomposition_20261213`](../research/vote_decomposition_20261213/) |
| `vote_trace_20261213` | Additional | [`vote_trace_20261213`](../research/vote_trace_20261213/) |
| `window_removal_20261215` | Tour | [`window_removal_20261215`](../research/window_removal_20261215/) |

Registry: [research/REGISTRY.md](../research/REGISTRY.md). Runs: [RUNS.md](RUNS.md).

## Historical / demoted (bannered)

| doc | note |
| --- | --- |
| [pipeline.md](pipeline.md) | historical pipeline notes; not the 3-pager |
| [claim-inventory.md](claim-inventory.md) | dated inventory |
| [claim-check.md](claim-check.md) | early export check |
| [WORK.md](WORK.md) | cold-reader brief archive |
| [HANDOVER.md](HANDOVER.md) | maintainer handover |

## Declared limits and MIXED

Seven claim rows assert numbers their named files do not carry (`declared_limits.csv`).
Mask-only control returned MIXED (N81–N83): no heatmap attribution claim.
`experiments/09_exposure_control` code is a reconstruction and has not been re-run against
its reported numbers.
