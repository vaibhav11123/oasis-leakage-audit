# Figures

No figure file is committed. Every figure is an output of a script, and a figure that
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
