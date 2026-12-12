# Figures

## The four README visuals, committed here

`fig1_split_and_cells`, `fig2_sweep_accuracy`, `fig3_wrong_label` and `fig4_trace` are in this
directory as `.png` and `.svg`, and the interactive they introduce is
`docs/interactive/vote_trace.html` with its data in `vote_trace.json` beside it. The root
README shows them. `fig_pos_curve` and `fig_pos_drift` are here as `.png` for
`docs/pages/task2-slice-position.md`; their script, `fig_pos.py`, is the write-up agent's and is
not in this tree either.

Their drawing scripts are not in this tree. They are the write-up agent's, they run against its
layout, and nothing here reproduces the images; what each one draws is stated on its own canvas
and its footer names the claim rows and files the numbers were read from, so a reader can check
every value against `claim_table.csv` even though the drawing cannot be repeated from this
repository. That is the trade this directory makes, and it is the opposite of the rule below,
which is why both are written down: a figure that is committed can drift from the code that drew
it, so the four here are checked against the table by hand rather than regenerated.

One path inside `fig2_sweep_accuracy`'s footer is the write-up agent's and not this tree's: it
names `experiments/02_accuracy_cancellation/sweep/all_combinations.csv`, and in this repository
the sweep's table is `experiments/16_cnn_reconstruction_sweep/results/all_combinations.csv`. The
rows and the 51-row count are the same file's contents; only the path differs.

Two companion panels the write-up agent's README block links to, `fig2_sweep_paired.png` and
`fig2_sweep_balanced.png`, and the still `vote_trace_k1.png`, were not delivered with the rest
and are not in this directory. The README says nothing about them until they arrive, rather than
linking to files that do not exist.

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
