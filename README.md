# OASIS-1 slice leakage: an audit, a cancellation, and a wrong label

**What changes when a model has already seen the same person, and can we make that effect
visible in a single prediction?**

The Kaggle OASIS-1 2D export: 86,437 slices from 347 people, 1,417 series of 61, four classes.
Everything below is measured on that export or says plainly that it is not.

Every dataset, tool and published paper this repository uses is cited in
[CREDITS.md](CREDITS.md), with the identifier a reader needs and the terms it carries.

[Read the report](docs/submission.pdf) · [The twelve-page copy](docs/writeup-short.pdf) · [Inspect the experiments](#the-experiments) ·
[Reproduce a result](REPRODUCE.md#one-command-with-no-gated-data) ·
[Working in this repository, if you are an agent](AGENTS.md)

![Who crosses the split, and what it does to the score](docs/figures/fig_split_grid.png)

Under a slice-random split the same people appear on both sides of the fold; grouped, none do.
The score follows: the linear model's accuracy falls 6.34 points when people are grouped, its
balanced accuracy 25.43. How far that answer can be verified: [trace this
result](#how-far-that-answer-can-be-verified).
How it was measured: [the split and the scoring units](docs/check-split.md) · Trace the result:
[claim rows L01-L11](docs/claims.md#l01)

## 1 · What changes when you split by person?

The split decides what the model can see before any number is computed. Slices dealt to folds
one at a time put a person's own slices on both sides: 347 of the 347 people have a slice in
their own fold's training set under the slice-random split, and none does under the grouped
one. That is every subject in the panel, not most of them. The realised overlap is printed by `make_splits.py` and recorded in
[the run spec](experiments/01_four_cells/run_spec.json).

The score follows. The linear arm's accuracy falls from 0.830 to 0.767 when people are grouped,
6.34 points, and its balanced accuracy from 0.528 to 0.274, 25.43 points. The scoring unit
matters far less than the split: scoring every slice instead of every person moves accuracy by
under two points in both splits, 0.833 against 0.830 and 0.755 against 0.767, and balanced
accuracy by one to three points, without changing which split looks better. That is why the
figure puts the unit on the rows and the split on the columns.

The from-scratch CNN, fitted twice from the verified export, moves the same way and further:
0.8703 to 0.6744 accuracy, 19.59 points, and 0.5140 to 0.3312 balanced accuracy, 18.28 points
(claim rows C01 to C07). The published pair this repository started from, −0.3 accuracy and
+28.2 balanced accuracy, is the earlier run's number and is kept as history in
[section 4](#4--what-reproduced-and-where-the-trail-stops), which shows what 51 reconstructions
of its unrecorded choices produced instead.

How a slice score becomes a person's prediction is the other half of the arithmetic: 86,437
slice scores average within the subject, class by class, and the argmax becomes one row, while
the wrong-label experiment's five readouts share one feature chain and differ only in the
decision rule. The figure below draws the second of those chains.

![How one person becomes one prediction](docs/figures/fig_model_walk.png)

The fits that fed them are not in this tree, and `docs/models.md` says exactly where the record
stops.

### How far that answer can be verified

One number, all the way back: from the plotted point to the claim row, the metric output, the
predictions and their hash, the configuration, the input manifest, and the command that re-runs
it. The earlier CNN's pair is drawn beside it, stopping where the delivered material stops.

![One result traced back to its run](docs/figures/fig_evidence_trace.png)

## 2 · Can a wrong training label follow the person?

205 subjects at CDR 0 or 0.5, with at least three raw MPRAGE repeats, give 70 disjoint
same-sex nearest-age pairs. Training uses each person's first two repeats and the third is
frozen: never trained on, never used to fit any transform. Three arms plus a control, all scored
on the same frozen scan: the person's own acquisitions with their recorded labels, the same
images with labels swapped within the matched pairs, a donor arm that replaces the person with
matched training-only controls, and an equal-count swap of labels drawn from unrelated people.
65 subjects are targeted and 75 untouched.

![The same scan under three training labels](docs/figures/fig_frozen_scan.png)

The decision follows the label attached to the person's own training images, and a label from
an unrelated person does not move it: adoption of the partner's label is 1.000 by 1-NN and
0.985 by the MLP on the targeted subjects, against 0.000 and 0.040 on the unrelated swap, with
logistic 0.800, 5-NN 0.754 and nearest centroid 0.738 in between. How it was measured:
[the arms and their controls](docs/pages/mechanism.md) · Trace the result:
[claim rows T01-T04](docs/claims.md#t01)

![The acquisition crossover](docs/figures/fig_acquisition_crossover.png)

With two training scans carrying different labels, the answer follows whichever one is nearer
the held-out scan. This is the readout's own rule rather than a measurement of this cohort:
the delivered run holds no per-acquisition distances, so where the crossover falls for these
people is not measured anywhere here. How it was measured:
[what the readout does](docs/pages/mechanism.md) · Trace the result:
[the nearest-neighbour counts](claims/claim_table.csv)

![The fifth neighbour breaks the ties](docs/figures/fig_neighbour_replay.png)

At four neighbours the vote ties for 26 of the 65 targeted people; the fifth breaks every tie,
10 to the wrong label and 16 to the recorded one, while the 39 majorities already there do not
move. How it was measured: [the vote, one neighbour at a time](docs/interactive/vote_trace.html), and
because GitHub serves that file as source rather than as a page, its two anchor states are also
committed as images: [one neighbour, 1.000](docs/interactive/vote_trace_k1.png) and
[five, 0.754](docs/interactive/vote_trace_k5.png) ·
Trace the result: [claim rows N15-N19](claims/claim_table.csv)

## 3 · What else did the images reveal?

**Task 2 · where in the stack the result changes.** The linear arm's paired gap by slice
position runs from +0.055 at position 160 to +0.147 at 120, and all 61 intervals exclude zero;
attribution mass is 0.089 to 0.108 across slice deciles. The stored index is not an anatomical
coordinate, and the figure draws that absence instead of an axis it did not measure: the 30 to
35 indices of spread between people sit on the strip as a dashed band, with no two-scan
comparison behind them to put them on anatomy.

![Paired gap by slice position, linear arm](docs/figures/fig_task2_position.png)

How it was measured: [stored index, and what it is not](docs/pages/task2-slice-position.md) ·
[why no anatomical claim is available, not even in controls](docs/pages/task2-anatomical.md) ·
Trace the result: [claim rows P01-P17](docs/claims.md#p01)

**Task 3 · which part of the input carries the shortcut.** One of the three interventions was
run: the intensity control, Gaussian blur. On the brain interior it takes wrong-label transfer
from 0.950 to 0.495; unseen-person AUROC moves 0.011, which is the observed change and not a
preservation result, because the paired interval admits a loss of up to 0.055 and no tolerance in
the tree is that wide. Heavy smoothing removes most of the transfer, and what it costs in
unseen-person performance stays open. The interior number is provisional for a second reason: the
brain mask that defines the interior is an average of repeat acquisitions from one session, so
the held-out scan may have entered it, and that mask input is being traced. That is a different
object from the sheet's mask row, which is masking the input as an intervention. The border edit
and the mask intervention were both declared and never run, and the page draws them as
declared-not-run, in the dashed mark the other figures use for an absence, rather than
borrowing a result. Head geometry, which the write-up quotes at 0.35 to 0.42
balanced accuracy against 0.25 chance, comes from claim row M07, which records a research-map number
that has no artefact in this tree, and is quoted here rather than recomputed.

![The interventions actually tested](docs/figures/fig_shortcut_sheet.png)

How it was measured: [what was masked, cropped and rescaled](docs/pages/task3-shortcuts.md) ·
[the border, the shell, and what the probe cannot separate](docs/pages/border-shell.md) ·
Trace the result: [claim row V05](docs/claims.md#v05) for the transfer and AUROC numbers, and [M07-M08 and D22-D23](claims/claim_table.csv) for the head geometry and the intensity maxima

One provenance note on this section. The position curve and its intervals are claim rows P01
to P17, and each resolves to a file in this tree. The attribution mass, the head-geometry and
masking numbers, and the intensity maxima come from the research map the write-up was built
from (M04 to M08, D22), which is not in this tree, so they are quoted here rather than
recomputed here.

## Exposure, and whose slices are in the gallery

![The exposure curve](docs/figures/fig_exposure_curve.png)

On the fixed 347-patient panel and a fixed gallery, each exposure slice replaces one gallery row
matched on class and stored position, so the gallery's size and its class composition never move:
what changes is whose rows they are. Eight slices per patient take the score from 0.7522 accuracy
and 0.2731 balanced accuracy to 0.8646 and 0.5476, 11.2 and 27.5 points against the same patients at
zero. No model is fitted anywhere in the probe. The sham that would separate identity exposure from
the replacement itself was designed and not run: the slices it needs are not on this machine, and the
page says so beside the result rather than in a footnote.

How it was measured: [the design, the nine checks, and the sham's status](docs/pages/exposure.md)

## 4 · What reproduced, and where the trail stops

[Section 1](#how-far-that-answer-can-be-verified) draws the trace of one number back to its run,
beside the earlier CNN's pair, which stops where the delivered material stops.

51 reconstructions of the CNN arm's unrecorded choices all produce a positive accuracy gap,
+3.2 to +48.7 points; the earlier run's −0.3 sits beside them as a reference, not as a result,
and two of the 51 reach the published balanced-accuracy inflation. What that costs to
reconstruct is the honest limit of section 2 of the report.

Training reproduces on this box, separately from scoring. A clean fit of fold 0 in both arms,
from the verified export through `research/cnn_fresh_20261215/run.py --stage fit`, saves
out-of-fold predictions that hash identically to the arrays the 14 December run retained
(`probs_random_0.npz` 65ce56ec..., `probs_grouped_0.npz` 120b2d45...). That is a statement about
training, and it is checked apart from the scoring replay, which regenerates the table from saved
predictions in a fresh directory with no fit at all.

How it was measured: [the sweep's own table](experiments/16_cnn_reconstruction_sweep/results/all_combinations.csv) ·
Trace the result: [the row-by-row map](RESULTS_TO_CODE.md)

## The experiments

| directory | paper | claim rows | runs without restricted data? |
| --- | --- | --- | --- |
| `01_four_cells` | Table 1, Figure 1, section 1 and 2 | L01-L11, C01-C07, N06-N09, N34 | no: needs the prediction exports |
| `02_accuracy_cancellation` | section 2 | C01-C07, N09-N11 | no code: half regenerates from 01, half is quoted |
| `03_wrong_label_adoption` | section 3, Table 2 | T01-T04, N14-N22, N26, N32, N33, N37-N39 | no: needs the 205-panel features |
| `04_smoothing_tolerance` | section 4, the pre-registered paired tests | V01-V06, N25, N40, N41 | no: needs the JPEG tree |
| `05_magnitude` | section 4, the failed explanation | S01, S02, N23, N24, N38, N39 | no: needs the crossover scores |
| `06_identity_205_and_audit` | section 5, the identity paragraph | I01-I05, N27, N35, N36 | no: needs the OASIS-1 discs (account) |
| `07_dallas` | section 5, the second cohort | D01-D21 | yes: ds004856 is CC0 and public |
| `08_onharmony` | not in the paper | none | yes: ds004712 is CC0 and public |
| `09_exposure_control` | section 2, the matched-exposure control | E01-E04 | code reconstructed from a transcript, not re-run |
| `10_age_matched_pair_test` | the matched-pair reconciliation in section 5 | none by design | no: needs the per-subject score export |
| `11_official_mlp_rebuild` | section 2, the official-release arm, rebuilt | O01-O05 | no: needs the twelve discs and the workbook (account) |
| `12_routeA_predictive` | section 4, the pre-registered magnitude test | F01-F10 | no: needs the twelve discs and two inputs that cannot ship |
| `13_dallas_rerun` | section 5, the second cohort, re-run | D01-D21 | yes: ds004856 is CC0 and public |
| `14_table2_and_identity` | section 3 Table 2 and the section 5 identity paragraph, checked | T01-T04, I01-I05 | yes: the Hugging Face mirror is public and ungated |
| `15_routeA_smoothing` | section 4, the smoothing test | none: a check on the readout chain | no: needs the twelve discs (account) |

One hop from a number to its script: find the row in `claims/claim_table.csv`, read its
`where` column for the paper section, then open the directory above. Each experiment README
names its scripts against the paper's own names for the table, figure or sentence.

## Start here

| if you want | read |
| --- | --- |
| the argument | `docs/writeup.md` and `docs/writeup.pdf`, the long document; the short version, and the one the brief asks for, is `docs/writeup-short.md` and `docs/writeup-short.pdf` |
| what each dataset, tool and paper is, and how to cite it | `CREDITS.md` |
| to check a number | `claims/claim_table.csv`, then the experiment README the table above names |
| checking your own split before trusting a score | `docs/check-split.md`, and `scripts/check_split.py`: the remedy the audit recommends, label-free, no model, exit status gates a build |
| to run something without the data | `make check`, `make test`, `make data-status` |
| to know what you cannot get | `docs/data-availability.md` |
| to know which cells regenerate, per arm | `docs/withheld.md`, the last section |
| to know how an arm was built | `experiments/<dir>/run_spec.json`, then `docs/pipeline.md` |
| to know what changed in the code | `CHANGES.md` |
| what was withheld, and why | `docs/withheld.md` |
| the row-by-row claim check on the delivered exports | `docs/claim-check.md` |
| how one person becomes one prediction | `docs/models.md` |
| the evidence behind each headline number, and the rows with none | `docs/evidence.md` |
| the wrong-label arms, in the order they were run | `docs/wrong-label.md` |
| where the AI assistant was wrong, and what caught it | `docs/ai-use.md`, five cases with the claim row behind each number |
| slice position, and which shortcut controls were actually run | `docs/image-analysis.md` |

## What you need before you run anything

Python 3.10 and `pip install -r requirements.txt` (numpy, pandas, matplotlib, scipy,
scikit-learn, nibabel, openpyxl; torch only for two CNN scripts). Then a data root with
something in it, because none of the data ships:

- to rebuild Table 1 and Figure 1: three prediction CSVs under `<root>/predictions/`,
  described in `docs/input-schema.md`;
- to run any other experiment: the datasets in `docs/data-availability.md`, of which two
  need an account;
- to run something with no data at all: `make check`, `make test`, `make data-status`.

The one experiment a stranger can run end to end today is ON-Harmony, from public CC0
data, in about five minutes; `experiments/08_onharmony/README.md` records a fresh-clone
run of it that reproduced that run's own numbers.

## The one edit: the data root

Every script reads its inputs and writes its outputs under one root, set in one place,
`src/oasis_audit/paths.py`, from the environment variable `OASIS_AUDIT_DATA_ROOT`. The
default is `~/oasis-audit-data`. Each script carries a marked block at the top that
binds that root to the variable name it already used, so the body of the script is
unchanged apart from its literal path prefixes. Nothing else in this repository
hardcodes a path, and no expression, seed, threshold or hyperparameter was touched.

    export OASIS_AUDIT_DATA_ROOT=/path/to/your/oasis-audit-data

The layout under it, one directory per experiment that needs working files:

    <root>/kaggle/Data        the Kaggle OASIS-1 2D slice JPEG tree
    <root>/predictions        subject-level and slice-level prediction exports
    <root>/oasis_release      OASIS-1 discs, clinical workbook, reliability workbook
    <root>/wrong_label        the 205-panel wrong-label run's sessions, features, outputs
    <root>/crossover          the crossover run's 24^3 volumes and outputs
    <root>/dallas             ds004856 volumes, blocks, features, outputs
    <root>/onharmony          ds004712 images, features, outputs
    <root>/official_mlp       the 205-panel feature array and cohort, built by 11
    <root>/table2             the Table 2 re-run's sessions, volumes, features, outputs
    <root>/identity           the identity protocol's panel run, reliability features, outputs
    <root>/smoothing          the Route A smoothing test's slice cache, scratch and outputs

## The tree

    README.md  LICENSE  CITATION.cff  CREDITS.md  requirements.txt  Makefile  CHANGES.md
    claims/claim_table.csv       267 rows: every number, its cohort, denominator, interval, source
    docs/                        writeup.md, the long document's markdown, the source of truth
                                 writeup.pdf, the built long document, 14 pages of text and a
                                 7-page evidence appendix
                                 writeup-short.md and writeup-short.pdf, the short version: a
                                 5-page body and a 7-page evidence appendix
                                 build.py, markdown to HTML for the PDF, one file at a time
                                 style.css, the PDF's stylesheet and page margins
                                 claim-table.md, withheld.md, claim-check.md, input-schema.md,
                                 evaluation.md, pipeline.md, data-availability.md,
                                 spec-provenance.md, check-split.md, RUNS.md, the register
                                 of every run and where its numbers went, WORK.md, the brief
                                 that tells a cold reader what was done and where to look,
                                 pages/, figures/, interactive/, pre-registration/
    src/oasis_audit/             paths.py: the one place the data root is set
    experiments/                 01 to 21, one directory per experiment, each with its README
    runs/                        provenance records, the path-normalisation log, seeds, checksums
    research/research-map-20261213.pdf
                                 the working research map and method document, kept as the record of
                                 how the work was organised. Its first page is a notice saying exactly
                                 that, and that the body is unaltered from the version delivered on
                                 13 December. It is superseded by docs/writeup.md and docs/submission.md
                                 wherever the two disagree, and it carries claims since withdrawn,
                                 including the historical retrieval figure and the pre-258-feature
                                 framing; read those two documents, not this one.
    scripts/                     check_coverage.py, check_figure_coverage.py, check_provenance.py,
                                 verify_checksums.py, data_status.py
    provenance/                  archives.txt: the run packages this repository ships

## What `make` does

    make check        the coverage check (every number in the paper has a row), the provenance
                      check (every row says where its artefact lives and a named path resolves),
                      the run-spec check (every experiment directory carries its construction
                      record with no empty field), the checksum verification (every shipped file
                      matches runs/checksums.sha256), the link check (every reference in this
                      file and the handover resolves), the AI-use count check (the note's own
                      count, asserted against every document that quotes it) and the runs
                      register (every probe and experiment has a row, and every artefact a row
                      names exists). The build fails on any of them.
    make test         arithmetic on hand-computed rows, no data needed
    make data-status  which experiments have their inputs under the data root, and which do not
    make all          checks, tests, rebuilt PDFs and the hash-verified public-mirror
                      metadata check; prints what it skipped and why
    make reproduce    the full 01 pipeline with the claim check against claims/claim_table.csv
    make paper        rebuild both PDFs from their Markdown into docs/build/. It is not
                      what ships: the checked-in PDFs are untouched.

Every row of `claims/claim_table.csv` also carries a `provenance` column naming where its
artefact lives: a path in this repository, a run package listed in
`provenance/archives.txt`, a number that exists and was run whose script with the exact
settings is not in this repository and is marked `no artefact in repo`, so a reviewer cannot
regenerate it here, or `unsupported` for a number with nothing behind it.
`scripts/check_provenance.py` fails if a path does not resolve or an archive is not listed,
and prints every `no artefact in repo` row so the count cannot grow quietly. `docs/spec-provenance.md` is the spec. What it proves
is that a named path exists, and nothing about whether the numbers in the row came from
it.

## What is not here, and why

- **Which datasets, and how to get them.** `docs/data-availability.md` has the size, the access
  route and the hash of every dataset the runs read, and [CREDITS.md](CREDITS.md) has the
  citation for each.
- **One training run, and it is not the CNN.** The 01 pipeline starts from exported
  predictions. The single run here that trains a model is
  `11_official_mlp_rebuild`, which rebuilds the official-release MLP from the twelve
  discs on 205 subjects at CDR 0 or 0.5; its README says before anything else that the
  rebuild is not a reproduction of the published numbers, and how the two differ. The CNN
  arm that produced C01 and C02 was run earlier, its per-slice predictions were not
  retained, and no CNN is trained anywhere in this repository: those cells are quoted
  rather than regenerated.
- **One experiment's code is a reconstruction.** `09_exposure_control` was rebuilt from
  the deleted agent's archived transcript, not delivered as a working copy. It compiles
  and matches the frozen spec, and it has not been re-run against the reported numbers
  because the inputs, fold arrays and weights are not in the archive. Its README says all
  of that before it says anything else. `02_accuracy_cancellation` holds no code of its
  own: its linear and CNN grouped cells regenerate from 01, the official-release arm
  regenerates from 11, and the CNN's slice-random cells are the only part of section 2
  whose code was never delivered. `docs/withheld.md` names that run and its numbers.
- **The pre-registration is here, with its hashes.** Five frozen documents live in
  `docs/pre-registration/`, each with its sha256 on the first line; the body below that
  line reproduces the hash with `tail -n +2 <file> | sha256sum`, and Appendix C stays in
  marked withdrawn because a frozen document that is wrong in a known way is evidence.
  Hashing a Google Docs export of the same text will not match: the Doc carries appendix
  header lines the files do not.

## Conventions that change numbers

All four are enforced in `experiments/01_four_cells/metrics.py` and stated in
`docs/input-schema.md`.

- Intervals resample **subjects**, never slices. 249 slices of one person are not 249
  independent observations; that is the assumption the audit prices.
- Balanced accuracy averages per-class recall over all four classes, so the two-subject
  Moderate class enters at recall 0 rather than being dropped.
- Macro F1 keeps a never-predicted class at F1 = 0.
- AUC is macro one-vs-rest with ties counted half.

## Known issues, kept from the write-up

- The CNN's slice-random decision thresholds were fitted on out-of-fold predictions from
  the same subjects they are scored on, so that arm's sensitivity is contaminated twice.
  No sensitivity figure is quoted from it.
- The four-class restricted-cohort numbers are structurally broken; three-class is the
  publishable restriction.
- `lambda`, the fraction of a metric's headroom a leak captures, is not cohort-invariant.
- The identity result the paper quotes is 20 people aged 19 to 34, all non-demented: an
  existence proof, not a population estimate.

## AI use

An AI assistant was used throughout: to run experiments, to write and refactor code, and to
draft prose. Three cases where it was wrong, and how each was caught. Five more are set out with
the claim row behind each number in [the AI-use note](docs/ai-use.md); the strongest is the border
blackout, where the obvious probe gave an answer far smaller than the donor swap and erred in the
reassuring direction.

First, it reported a result as holding that did not. A similarity test gave 0.931 on 58 matched
pairs, and the assistant reported that similarity explains part of the model's behaviour. A
held-out split-half check, run afterwards, put both readouts at chance, 30 of 58 and 26 of 58,
because the original panel had each subject's own scans inside the training set that scored them.

Second, it stated that accuracy goes blind while the leak persists. On the arm where that can be
tested, the linear arm, accuracy moves ten points between the two splits, so the claim is false
there; the arm it is about, the CNN, has no per-slice predictions anywhere in the census, so it
cannot be tested at all. The section now says both.

Third, it predicted that gradient-based attribution would recover which training scan drives a
prediction. It did not: TracIn 0.474 and linear influence 0.517 on the near-duplicate panel, 0.500
and 0.440 on the distinct-donor panel. Only the representer recovered it, at 0.931, and only on
the distinct-donor panel. No artefact in this repository holds any of those five numbers (claim row
N91): they were reported during the project and never delivered, and the row records that rather than
letting them pass as results.

In each case the correction came from a check specified before the result was seen. Which of those
checks have code in this repository, and which do not, is stated row by row in
`RESULTS_TO_CODE.md`. The full record of what was withdrawn, and why, is in the claim table and in
that results map.

Three prediction exports are needed for Table 1, Figure 1 and the original slice analysis. None ships; the input table in [REPRODUCE.md](REPRODUCE.md) records the names, digests and access limits.

The 258-feature builders were verified on the mounted Kaggle dataset: 94.63 s for the feature
matrix, 2.06 s for labels. The compact NPZ matched the original byte-for-byte. The label arrays
matched, but ZIP member order changed the container hash. [Commands and digests](REPRODUCE.md#build-the-two-derived-feature-inputs).

If you have your own split and want to know whether it is leaking before you train
anything, `docs/check-split.md` is the check the audit recommends: label-free, no model,
and it exits non-zero when the split puts the same person or acquisition on both sides.

## Where the AI-use requirement is answered

| her item | where it is answered | note |
| --- | --- | --- |
| task 2, slice position | `docs/writeup.md`, section 7 | Accuracy by slice position for both splits. The linear arm reports logit-contribution mass of 0.089 to 0.108 across slice deciles and leave-one-position-out sensitivity capped at 0.0015. No CNN saliency map: the weights are not held. |
| task 3, shortcut and confound probing | `docs/writeup.md`, sections 4 and 7 | Masking and mean intensity are covered. Head position and extent were tested: 0.35 to 0.42 balanced accuracy against 0.25 chance, with the splits differing by 0.004. |
| the AI-use note | [docs/ai-use.md](docs/ai-use.md), the AI use section above, and section 6 of the record | names five cases where the tool was wrong, each with the number that was wrong and the claim row that corrects it |

## Licence, citation, and the data statement

Code: MIT (`LICENSE`). Figures: the acquisition tile is traced from a CC0 brain icon
(Wikimedia Commons, File:Red Silhouette - Brain.svg, CC0 1.0, author ben via Openclipart),
stored as `experiments/03_wrong_label_adoption/assets/brain_tile.json` with its source,
licence and derivation. It is a lateral brain icon, not a mid-sagittal section: the CC0
mid-sagittal source would not reduce to a usable single contour, and the icon reads as an
image of a person at the sizes the figures use. Data: not included here, and not ours to
licence. [CREDITS.md](CREDITS.md) gives the citation and the identifier for every
dataset, tool and paper this repository uses; this paragraph is the short version of it.

If you use OASIS-1, cite Marcus et al. 2007, *Journal of Cognitive Neuroscience*
19(9):1498-1507, doi 10.1162/jocn.2007.19.9.1498, and carry the OASIS acknowledgement with its
grant numbers (below). The slices every OASIS number here is computed on come from the Kaggle
upload `ninadaithal/imagesoasis` (Aithal, Kaggle), a 2D derivative of that release; its page
label is Apache 2.0, which covers the uploader's packaging and not the images. The NIfTI
volumes and the FSL FAST segmentations come from the public mirror
`ProbioticFarmer/oasis-1-lab-processed` on Hugging Face. If you use ds004856, cite Park et al., *Scientific Data* 12:846 (2025),
doi 10.1038/s41597-025-04847-7; ds004712, Warrington et al., *Scientific Data* 12:609 (2025),
doi 10.1038/s41597-025-04822-2; the AFIDs protocol, Lau et al., *Human Brain Mapping*
40(14):4163-4179 (2019), doi 10.1002/hbm.24693, with its OASIS annotation release,
doi 10.5281/zenodo.7641090; FSL, Jenkinson et al., *NeuroImage* 62(2):782-790 (2012),
doi 10.1016/j.neuroimage.2011.09.015, and FAST, Zhang, Brady and Smith, *IEEE Transactions on
Medical Imaging* 20(1):45-57 (2001), doi 10.1109/42.906424. `CITATION.cff` carries the
references; [CREDITS.md](CREDITS.md) carries the terms and the access routes.

### Acknowledgements

> Data were provided [in part] by OASIS. Principal Investigators: D. Marcus, R. Buckner,
> J. Csernansky, J. Morris. Grant numbers: P50 AG05681, P01 AG03991, P01 AG026276,
> R01 AG021910, P20 MH071616, U24 RR021382.

That wording is the acknowledgement the OASIS data use agreement requires of work that uses the
data, so it travels with the submission and not only with the repository. The anatomical
landmarks are from the AFIDs-OASIS release (Lau et al.), and the two public cohorts are
OpenNeuro ds004856 (Park et al.) and ds004712 (Warrington et al.), both CC0.

## Release and data handling

This repository is the artefact. It is published as it stands, history included: there is no
separate export to build, and the commits behind the tip are part of what a reader is shown.
Visibility is the author's switch and it can be closed again; nothing in the tree depends on
it staying open.

The licence covers the code, the figures and the text of the three documents: [MIT](LICENSE).
It does not cover the data. `docs/data-availability.md` names every dataset the runs used with
its size, access route and hash, and [CREDITS.md](CREDITS.md) carries the citation for each and
the acknowledgement the release asks for.

The limits a reader should carry are the ones the documents state rather than hide: the
published accuracy cancellation is unverified rather than refuted; one experiment's code is a
reconstruction from an archived transcript, not a delivered working copy; the CNN cells are
quoted rather than regenerated; and the attribution analysis is of this repository's rebuild
of the CNN, not of the published model, whose weights are not available. Section 4 and
`docs/withheld.md` say which numbers those sentences touch.

History was swept read-only before the switch. No credential, token, key or private key
appears at any commit, no home directory, sandbox path or machine identifier, no personal
email address and no phone number. The one address in history is Dr Bhat's institutional
address, published deliberately as the provenance of the assignment attachment. The delivered
code's original data roots do appear, in `CHANGES.md` and `runs/path-normalisation.tsv` by
design: documenting the substitution is what those two files are for. See
[the results map](RESULTS_TO_CODE.md) and [reproduction instructions](REPRODUCE.md).
