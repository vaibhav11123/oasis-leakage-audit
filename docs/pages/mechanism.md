# Mechanism: which readout adopts, and where the vote dilutes

Two questions, two canvases. Does the wrong label travel to every kind of readout or only
to the ones that memorise? And when a decision is a vote over neighbours rather than a
single nearest one, at what k does the wrong label stop winning?

A third panel, the three-acquisition crossover, was drawn as a scope statement while it had
no numbers. It has them now: the run is in and the panel carries the result, with its two
limits stated on the canvas.

## Adoption by readout

`docs/figures/fig_mech_readout.png`, left. Wrong-label adoption on the 65 targeted subjects,
with the difference in differences against the 75 untouched ones inside each bar.

| readout | adoption, targeted | difference in differences |
| --- | --- | --- |
| 1-NN | 1.000 | 1.000 |
| MLP | 0.985 | 0.926 |
| nearest centroid | 0.738 | 0.483 |
| logistic | 0.800 | 0.491 |
| 5-NN | 0.754 | 0.364 |

Every readout adopts, from 0.738 at nearest centroid to 1.000 at 1-NN, and the untouched
arm stays near zero: 0.040 at the MLP, and between minus 0.085 and plus 0.027 across the
five. The effect is not a property of one model class. It weakens as the readout stops
being a lookup, which is what the ordering says.

## The vote trace

`docs/figures/fig_mech_readout.png`, right, from the interactive's own data file.

| k | subjects with a wrong-label majority | tied | share adopting |
| --- | --- | --- | --- |
| 1 | 65 | 0 | 1.000 |
| 2 | 65 | 0 | 1.000 |
| 3 | 65 | 0 | 1.000 |
| 4 | 39 | 26 | 0.600 |
| 5 | 49 | 0 | 0.754 |

At k=1 and k=2 the vote is unanimous, and at k=3 the split is 33 against 32 with the wrong
label winning every subject. At k=4 the vote dilutes: 26 of the 65 become ties, no strict
majority, and the share adopting falls to 0.600. At k=5, 10 of those 26 ties gain a third
wrong vote and the share rises to 0.754, still below the unanimous start.

The interactive is what makes that legible: a reader adds neighbours one at a time and
watches the tie appear at k=4 and partly resolve at k=5. `docs/interactive/vote_trace.html`
is the same numbers, aggregate over the 65 targeted subjects, with no per-subject row.

## The crossover

`docs/figures/fig_mech_crossover.png`. The design asks for the two-by-two: both
acquisitions of a person against the two of a partner, cells 00, 10, 01 and 11, and the
interaction S11 − S10 − S01 + S00 that separates a cue travelling with the person from one
travelling with the acquisition.

The run is `experiments/04_smoothing_tolerance/crossover.py`, unmodified, on the real JPEG
tree at res 12: three representations, full, interior and aligned, against five readouts,
fifteen rows. The canvas draws every row rather than a summary of them, because the answer
is in the rows: the interaction is exactly zero in twelve of the fifteen, and the three that
are not are all MLP, at +0.043 once and -0.034 twice, with every interval spanning zero.

At 1-NN in the full representation the 11 arm is already at 1.000. That is the reason there
is nothing for an interaction to add there, and it is a fact about the ceiling rather than
about the mechanism, so the canvas says it on the row.

The unrelated-swap control behaves the way a control should, except at one readout: its
excess over the 00 baseline is exactly 0.000 at 1-NN in every representation, at most 0.034
at 5-NN, logistic and MLP, and 0.060 to 0.112 at centroid, the one readout where the control
itself moves. That is worth knowing before anyone reads a centroid arm as signal.

Two limits belong with the result, and they are on the canvas rather than in this prose. The
run used the Kaggle default image, python 3.13.18 with numpy 2.1.3, scipy 1.16.3 and
scikit-learn 1.6.1, against the repository's pinned 3.10, 2.2.6, 1.15.3 and 1.7.2, though
the scripts are byte-identical to the GitHub blobs. And the bytes these rows were computed
from are a rebuild from the notebook's own cat of the session file, not the bytes as written
to disk.

A pinned rerun has since landed, in `experiments/20_crossover_mechanism/`:
`crossover_pinned_v2.jsonl` is the file to quote. It agrees with the unpinned file on every
field except the three MLP rows, whose largest difference is 0.0172, and `RUN_pinned_v2.md`
records that comparison row by row. The canvas still draws the unpinned rows, so the
environment caveat above stays on its face.

## Evidence

| what | where |
| --- | --- |
| adoption by readout, targeted | `claim_table.csv` N15-N19 |
| movement in the untouched arm | `claim_table.csv` N32 |
| the difference in differences | `claim_table.csv` N33 |
| the vote trace, k = 1 to 5 | `docs/interactive/vote_trace.json` |
| the crossover script | `experiments/04_smoothing_tolerance/crossover.py` |
| the crossover run's rows | `experiments/20_crossover_mechanism/crossover_unpinned_kaggle.jsonl` |
| the pinned run, the file to quote | `experiments/20_crossover_mechanism/crossover_pinned_v2.jsonl` |
| the script that draws both canvases | `experiments/03_wrong_label_adoption/fig_mech.py` |

## Regenerating the canvases

    python3 experiments/03_wrong_label_adoption/fig_mech.py --root .

The script reads the claim rows, the trace file and the crossover run, and asserts the
values it expects, so a
changed estimate fails the build rather than redrawing a bar quietly.
