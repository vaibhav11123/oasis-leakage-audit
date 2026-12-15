# The wrong label: the design, the arms, and what moved

The experiment asks a question a leakage audit can answer and a benchmark cannot: if the label
attached to a person's own training scans is wrong, does the model's decision on that person's
never-trained-on scan follow the wrong label, or does it stay with the image?

This page is the experiment's record: the panel, the five arms and what each one controls for,
the quantities by their own names, the results, the vote replay, and the crossover. The short
methods page the figures link to is `docs/pages/mechanism.md`, which carries the readout table
and the canvases; this page carries the design and the limits.

Line numbers are as of the reviewed snapshot `d7a3772`, and the paths are relative to the
repository root.

## The panel

205 subjects at CDR 0 or 0.5, out of the 235 whose CDR is documented, with at least three raw
MPRAGE repeats: 135 at CDR 0 and 70 at CDR 0.5. Pairing is same sex, nearest age, greedy over
the minority class sorted by age, disjoint, and asserted in code, which gives 70 pairs. 65 of
those pairs are targeted and 75 subjects are left untouched, so 140 held-out evaluation scans
carry the result (N14).

Training uses each subject's first two repeats, `mpr-1` and `mpr-2`. The evaluation scan is the
last raw repeat: never trained on, never used to fit any transform, and the same image in every
arm, which is what lets the figure hold it still while the label moves.

The panel definition as delivered is `experiments/03_wrong_label_adoption/panel_definition.md`.
It says "205 documented subjects" where the cohort is 205 subjects built from 235 with a
documented CDR, and the delivered figure's subtitle carries the same phrase. That slip is
recorded in `CHANGES.md`; the delivered documents keep their words and this page uses the
cohort the code builds.

<a id="experimental-arms"></a>

## Experimental arms

Five arms, one design, and only the labels attached to the training acquisitions change:

| arm | what changes in training | what it is for |
| --- | --- | --- |
| correct | nothing: both training scans carry the recorded label | the baseline every other arm is subtracted from |
| 65-swap | the labels are exchanged within 65 of the 70 pairs | the person-specific effect, on people whose label is now wrong |
| 140-swap | the labels are exchanged within all 70 pairs, 140 labels | the same effect with the whole ring swapped; no magnitude-matched control of its own |
| unrelated-swap | 65 unrelated control subjects' labels are flipped, the same count of label changes, no targeted subject touched | the control: generic label noise at the same dose |
| donor | the person is replaced by matched training-only controls | whether the effect needs the person's own images at all |

```mermaid
flowchart TD
  T[training acquisitions mpr-1 and mpr-2] --> W{which labels they carry}
  W -->|recorded| R[correct]
  W -->|exchanged within 65 pairs| S[65-swap]
  W -->|exchanged within all 70 pairs| F[140-swap]
  W -->|65 unrelated controls flipped| U[unrelated-swap, the control]
  W -->|person replaced by matched training-only controls| D[donor]
  R --> E[frozen third repeat, never trained on]
  S --> E
  F --> E
  U --> E
  D --> E
  E --> RD[five readouts: 1-NN, 5-NN, nearest centroid, logistic, MLP]
  RD --> Q[adoption and movement, one observation per subject]
```

Two properties of that table decide how a number may be read. The 140-swap arm has no control of
its own, because the only control arm is the 65-flip unrelated swap: its control-adjusted
quantity is therefore not magnitude-matched, 140 flips against 65, and must be labelled as such
wherever it appears. And the donor arm is not a label manipulation at all: it removes the person,
so its numbers answer a different question and are reported separately (N26, N37).

The construction record is `experiments/03_wrong_label_adoption/run_spec.json`; the five arms and
five readouts are fitted by `exp2.py`, with the fits averaged over seeds 0, 1 and 2, the targeted
set drawn as `default_rng(7).choice(pset, 65)`, and the paired bootstrap on `default_rng(11)`,
2,000 draws over the 70 pairs.

## The three conditions, named

Every quantity on this page is measured on the same frozen evaluation acquisition: each subject's
last raw repeat, which no arm trains on. Only the labels attached to the training acquisitions
change, in three conditions:

- **recorded**: both training acquisitions carry the subject's recorded label. This is the baseline
  every contrast is subtracted against.
- **own-person corruption**: the targeted subject's own training acquisitions carry the imposed
  class. The 65-swap arm applies it to the 65 targeted subjects; the 140-swap arm applies it to all
  140.
- **unrelated corruption**: other subjects' training acquisitions carry the imposed class and the
  subject being scored is left alone. The unrelated-swap arm applies it to 65 unpaired controls at
  the same count of label changes, and it is the control for own-person corruption.

Own and unrelated name the corruption, not the arm file. The 140-swap arm's flips are still
own-person corruption for the people it flips, and the 65-swap reading on the 75 untouched subjects
is spillover from other people's corruption, which is why the glossary keeps those two quantities
apart and why neither is the control-adjusted column.

## The quantities, by their own names

The delivered `definitions.md` opens with a glossary because three times in one night a value was
carried under another quantity's name. The names are load-bearing, so they are spelled out here
with the arm each is taken from:

- **person-specific movement, 65-swap**: mean over the 65 targeted subjects of
  `sign_i * (p_i(65-swap) - p_i(correct))`, where `sign_i` is +1 for a control subject and -1 for
  an impaired one and `p_i` is the readout's P(impaired) on the frozen scan.
- **signed movement toward the imposed label**: `s_i * (p_i(own) - p_i(recorded))`, with `p_i` the
  readout's score for class 1 on the frozen scan, `s_i` = +1 for an upward flip (a CDR 0 subject
  given the impaired label) and -1 for a downward flip (a CDR 0.5 subject given the control label).
  The sign is not a free choice: it makes both directions count as movement toward the imposed class,
  and the synthetic test in `experiments/03_wrong_label_adoption/test_signed.py` fails if the two
  baselines are swapped or the sign is dropped.
- **control**: the same expression under the unrelated-swap arm, on the same 65 subjects.
- **control-adjusted movement**: person-specific movement minus the control, that is
  `s_i * (p_i(own) - p_i(unrelated))`, the difference of the two signed movements above. This is
  Table 2's third column, and the number the ten-point threshold was fixed against.
- **untouched control-adjusted movement**: the same estimator applied to the 75 untouched
  subjects, `p_i(65-swap) - p_i(unrelated-swap)`, which is Table 2's fifth column. It is not the
  spillover term and not the own-swap term; both of those exist in the same run and neither is a
  claim row.

A positive value means the score moved toward the label the subject was given in that arm, when
that label is the wrong one. Units are probability points on P(impaired), range -1 to +1, and the
unit of observation is one subject, that is one held-out scan, for one readout.

## What moved

| readout | adoption, 65 targeted | adoption, 75 untouched | control-adjusted movement, targeted | untouched | difference in differences |
| --- | --- | --- | --- | --- | --- |
| 1-NN | 1.000 | 0.000 | +1.000 [+1.000, +1.000] | 0.000 | 1.000 |
| MLP | 0.985 | 0.040 | +0.935 [+0.901, +0.963] | +0.009 | 0.926 |
| logistic | 0.800 | 0.213 | +0.406 [+0.324, +0.486] | -0.085 | 0.491 |
| 5-NN | 0.754 | 0.227 | +0.391 [+0.323, +0.464] | +0.027 | 0.364 |
| nearest centroid | 0.738 | 0.200 | +0.417 [+0.303, +0.523] | -0.066 | 0.483 |

Every readout adopts, from 0.738 at nearest centroid to 1.000 at 1-NN, and the untouched group
stays near zero: 0.000 to 0.227 in adoption, and between -0.085 and +0.027 in movement (T01, T02,
T03, N15 to N19, N32, N33). The effect is not a property of one model class, and it weakens as the
readout stops being a lookup.

**The re-run comparison, corrected.** Every movement number in the table above comes from the
delivered wrong-label run, whose outputs are not in this tree. The wrong-label outputs that are
here belong to the Table 2 re-run in `experiments/14_table2_and_identity/`, and they carry one
column of one row: `experiments/03_wrong_label_adoption/verify_movement_rows.py` prints 26
comparisons against that file, and the 5 it can read all agree to 0.0005, the two-scan column of
N38 at 1-NN 1.000, 5-NN 0.375, nearest centroid 0.441, logistic 0.448 and MLP 0.956. The other
21 it cannot read, because the 140-swap column, T04, N33 and N39 come from the delivered run.
An earlier version of that script bound the file's two keys to the wrong arms and reported 21
disagreements; the disagreements were the binding, not the numbers. The fourth case in
`docs/ai-use.md` records it.

So the sharp claim this page can make on evidence a reader can reach is adoption, not
magnitude. Adoption at 1-NN is 1.000 against 0.000, which is definitional in the design and
which both runs agree on, and every learned readout adopts far more on the targeted subjects
than on the untouched ones. The magnitudes are reported above because the delivered run
reported them, and they are quoted, not recomputed; a reader who needs to check a magnitude
has to go to that run, and no route to it exists in this tree.

The threshold was fixed before the run at ten points (N20). The MLP's +0.935 with an interval of
+0.901 to +0.963 clears it; the three learned readouts at +0.391 to +0.417 clear it too, and are
the honest size of the effect away from the lookup end.

Two arithmetic checks sit beside the table rather than under it. The adoption difference and the
movement contrast agree to a point: 0.985 minus 0.040 is 0.945 against a movement of 0.935 (N22).
And swapping the whole ring instead of 65 labels changes almost nothing, which is what makes the
65-swap arm's size a property of the design rather than of how many labels moved: person-specific
movement 0.956 against 0.952 at the MLP, 0.448 against 0.397 at logistic, and control-adjusted
0.935 against 0.931 at the MLP (N38, N39).

The donor arm is the limit on the story and it is reported as its own result. Replacing the person
with matched training-only controls collapses the readout onto one class, balanced accuracy 0.500
for four readouts and 0.507 for 5-NN, and the score then moves toward the donor class by 0.334 to
0.464, or 0.169 to 0.462 against the unrelated-swap control (N26, N37). So an arm without the
person's own images produces a movement in the same direction; what it does not produce is a
working classifier.

## Adoption is not movement

The two columns are different measurements and the repository keeps them apart on purpose.
Adoption is a count: the share of subjects whose predicted class is the one the arm attached.
Movement is a signed, per-subject probability change on the frozen scan, which is why it can be
small while adoption is complete, and why 1-NN's movement interval is exactly [1.000, 1.000]: for
that readout every targeted subject moved the whole way.

A reader who quotes one as the other will overstate the result in one direction or the other.
The definitions page says this in its own words, and it is the reason `claim_table.csv` carries
adoption and movement as separate rows rather than one "effect" row.

## The vote, neighbour by neighbour

The 1-NN result is a lookup, so the interesting question is what happens when the decision becomes
a vote. The trace is computed on the same frozen scans, over the 65 targeted subjects, with the
neighbour space recorded in `docs/interactive/vote_trace.json`: 16x32x32 features, standardised on
the training rows, rows L2-normalised, cosine similarity.

| k | wrong-label majority | tied | share adopting |
| --- | --- | --- | --- |
| 1 | 65 | 0 | 1.000 |
| 2 | 65 | 0 | 1.000 |
| 3 | 65 | 0 | 1.000 |
| 4 | 39 | 26 | 0.600 |
| 5 | 49 | 0 | 0.754 |

At k=1 and k=2 the vote is unanimous, and at k=3 the split is 33 against 32 with the wrong label
winning every subject. At k=4 the vote dilutes: 26 of the 65 become ties with no strict majority,
and the share adopting falls to 0.600. At k=5 ten of those 26 ties gain a third wrong vote and the
share rises to 0.754, still below the unanimous start. `docs/interactive/vote_trace.html` is the
same numbers as an interactive, aggregate over the 65 subjects, with no per-subject row, and the
static figure `docs/figures/fig_neighbour_replay.png` is the 4 to 5 view for a reader who never
clicks.

Worked by hand at k=5, so the rule is visible without the code. Take one targeted subject under
own-person corruption whose five nearest gallery rows carry the imposed class in three slots and the
recorded class in two. Three of five is a strict majority, so the readout's decision is the imposed
class and that subject counts as adopting. Take a second subject whose neighbours split two and two,
with the fifth at equal similarity to both classes and so unassigned: two of four is not a majority,
and that subject does not adopt, which is the tie rule the k=4 row above is made of. For an argmax
readout the same subject adopts only when the imposed class has the strictly largest score, and a tie
between the two classes does not adopt whatever the remaining class scores. Adoption is a count of
decisions over people; it is never converted into a probability-point quantity or added to one.

<a id="acquisition-crossover"></a>

## The acquisition crossover

Two different things carry this name in the repository, and they must not be read as one.

The **2x2 interaction run** is the design the paper asks for: both acquisitions of a person against
the two of a partner, cells 00, 10, 01 and 11, and the interaction S11 - S10 - S01 + S00, which
separates a cue travelling with the person from one travelling with the acquisition. It is
`experiments/04_smoothing_tolerance/crossover.py`, unmodified, on the real JPEG tree at res 12:
three representations against five readouts, fifteen rows. The interaction is exactly zero in
twelve of the fifteen, and the three that are not are all MLP, at +0.043 once and -0.034 twice,
with every interval spanning zero. At 1-NN in the full representation the 11 arm is already at
1.000, so there is nothing for an interaction to add there; that is a fact about the ceiling and
the canvas says it on the row. The run is unpinned against the repository's own environment
(python 3.13.18 and its numpy, scipy and scikit-learn against the pinned 3.10, 2.2.6, 1.15.3 and
1.7.2), the bytes are a rebuild from the notebook's own cat of the session file, and a pinned
rerun has since landed in `experiments/20_crossover_mechanism/` that agrees on every field except
the three MLP rows, largest difference 0.0172. The unpinned rows are what the canvas draws and the
canvas carries the caveat.

The **three-acquisition drawing** is `docs/figures/fig_acquisition_crossover.png`. It shows the
readout's own rule: with two training scans carrying conflicting labels, the answer follows
whichever is nearer the held-out scan. It is a statement about how the readout behaves, not a
measurement of this cohort, because the delivered run holds no per-acquisition distances for the
frozen-scan subjects. Where the crossover falls for these 205 people is not measured anywhere in
this repository, and the figure says so on its face rather than in a footnote.

## The replay, and what the archived scores cannot do

The 33-subject directional figure is a replay of retained scores, not a fresh fit. `run.py --out` in
`research/path3_out/` re-runs the delivered readout against the retained per-block features and
reproduces `scores_per_subject.csv` byte for byte, at sha256
`21cf5a8358a5290453c59fd66d9ceb330a83aad914aa2bcd8a098d92bb0c569a`, which is the hash the delivery
recorded for that withheld file. The two recomputations it writes come back identical to the
delivered copies: `recomputed.json` at
`d99b849285c3d404e50beaf3977564e3b767a64e7e3522171314fea4ddd8a48e` and
`permutation_reference.json` at
`18c3b3d66250856518b7cb7d47a2e052553ff7918fab692525440df1f9429d90`, both the hashes in the
delivered `checksums.sha256`. The replay and the delivered copy agree on the file, not only on the
number.

What a replay cannot do is produce a corruption assignment the run never made. The three archived
arms carry one assignment each, recorded, own and unrelated, on the fixed targeted set drawn at seed
7. A two-direction follow-up would need disjoint same-direction donor pools in both CDR groups, with
eligible counts, the train and score split and the arm contrasts fixed before the outcomes were
opened, and per-target replay kept in the private data path. Nothing in the archived scores can be
regrouped into that design, because the people it needs were never assigned to those conditions.

## What this does not show

- **Nothing about unseen people in a new cohort.** The panel is 205 subjects at CDR 0 or 0.5 from
  one release; the 65 targeted subjects are the unit of every interval.
- **Nothing about a magnitude-matched 140-swap.** That arm has no control of its own.
- **Nothing about a working classifier from the donor arm.** It collapses to one class by
  construction.
- **No per-acquisition distances** for the frozen-scan crossover, so the drawing stays a rule.
- **No re-run of the delivered panel's own figure** with a corrected subtitle: the delivered
  figure cannot be redrawn in this checkout, and `CHANGES.md` records the phrase that is wrong in
  it rather than editing a delivered document.

## Evidence

| what | where |
| --- | --- |
| the panel, the pairs, the targeted and untouched counts | `claim_table.csv` N14, and `panel_definition.md` |
| the arm definitions and the quantity names | `definitions.md` |
| adoption, targeted and untouched, per readout | `claim_table.csv` T01-T03, N15-N19 |
| control-adjusted movement, with intervals | `claim_table.csv` T04, N15-N19 |
| the untouched arm and the difference in differences | `claim_table.csv` N32, N33 |
| the threshold fixed before the run | `claim_table.csv` N20 |
| the 65-swap against the 140-swap | `claim_table.csv` N38, N39 |
| the donor arm | `claim_table.csv` N26, N37 |
| the vote trace | `docs/interactive/vote_trace.json`, `make_vote_trace.py` |
| the 2x2 interaction rows | `experiments/20_crossover_mechanism/crossover_unpinned_kaggle.jsonl`, and the pinned `crossover_pinned_v2.jsonl` |
| the scripts that fit the arms | `experiments/03_wrong_label_adoption/exp2.py`, `fig_inputs.py`, `fig.py` |

## 0.2032 and 0.200 are a coincidence, not a corroboration

Two numbers in this repository are almost the same and have nothing to do with each other.
The experiment 14 rerun's one-scan configuration (train on mpr-1, evaluate on mpr-2) reports
0.2032 for 5-NN. The delivered path-three archive reports 0.200 for the 33 direction-matched
CDR 0 targets under the two-scan configuration. They agree to three thousandths and share no
quantity: one is a whole-arm movement under a different acquisition configuration, the other
is a restricted subset of a different arm's signed effect. A reader who notices the
resemblance should not read it as one run confirming the other, and nothing in this tree
computes either from the other.

The same caution applies to the intervals. The claim table's N19 interval reproduces from
neither delivered folder, the gate folder giving [+0.315, +0.440] and path3 [+0.318, +0.468]
for the identical point estimate 0.391; both are recorded there rather than one being chosen.
