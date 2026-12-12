# OASIS-1 slice leakage: an audit, a cancellation, and a wrong label

This repository holds the OASIS-1 slice-leakage audit, the code we can share, and a map of which results are reproduced, reconstructed, gated or missing their scripts.

From a fresh checkout, follow [REPRODUCE.md](REPRODUCE.md) to install the dependencies, then run the checks, PDF builds and public-mirror metadata check:

```sh
make all
```

## AI use

An AI assistant was used throughout: to run experiments, to write and refactor code, and to
draft prose. Three cases where it was wrong, and how each was caught.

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
the distinct-donor panel.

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
| the AI-use note | the AI use section above, and section 6 of the record | names three cases where the tool was wrong and the checks that caught each |

## What the paper found

On the Kaggle OASIS-1 slice export, a from-scratch CNN shows **no accuracy inflation at
all** between a slice-random and a patient-grouped split (-0.3 points, McNemar 49 against
50, p = 1.0) while showing **28.2 points of balanced-accuracy inflation on the same
folds**. A linear model on the same export shows 10.4 points of accuracy inflation and
32.9 of balanced accuracy, McNemar 36 against 0. So whether a leaky benchmark looks
inflated depends on the metric and on the model, and accuracy is the reading most likely
to go blind. The other half of the paper asks what travels with the person rather than
the image: a deliberately wrong label on a held-out acquisition of the same person is
adopted at 1.000 by 1-NN and 0.985 by the MLP, against 0.000 and 0.040 on untouched
people, and the movement is toward that person's own wrong label rather than toward
label noise in general.

Three things to know before reading further.

1. **No data is here.** Not a volume, not a derived array, not a per-subject prediction.
   `docs/data-availability.md` names every dataset with its licence, size, sha256 and
   how to obtain it, and says which of them need an account.
2. **The code is as it ran.** The only edit is the data root, and `CHANGES.md` lists
   every substitution, file by file, with counts.
3. **`claims/claim_table.csv` is the map.** Every number in the paper has a row there, and the
   table below says which experiment directory produced each row's quantity.

## Four things to look at

![The two split assignments and the four cells](docs/figures/fig1_split_and_cells.png)
**1 · The assignment comes before the score.** Slices drawn one at a time put every person
on both sides of a fold (127 of 347 people do). People assigned first put none. Under both:
the four cells for the linear readout, 10.4 points of accuracy inflation and 32.9 of
balanced-accuracy inflation on the same folds. The from-scratch CNN's pair is −0.3 and
+28.2.

![51 reconstruction constructions on one scale](docs/figures/fig2_sweep_accuracy.png)
**2 · What the earlier run's near-zero gap costs to reconstruct.** All 51 constructions of
the CNN arm's unrecorded choices produce a positive accuracy gap, +3.2 to +48.7 points;
none reproduces the pair the earlier run reported. The sweep's own table in this repository
is `experiments/16_cnn_reconstruction_sweep/results/all_combinations.csv`; the figure's
footer names the write-up agent's path for the same file.

![The wrong-label design and its paired effects](docs/figures/fig3_wrong_label.png)
**3 · A wrong label on a scan the model never saw.** One label moved, one frozen scan,
five readouts. 1-NN adopts the wrong label on every targeted subject; the learned readouts
move +0.391 to +0.935; the untouched group does not. This is the part that is not the
standard split comparison.

**Interactive · The vote, one neighbour at a time.** Add neighbours and watch the wrong label
hold at one, two and three, then tie at four (39 of 65 favour it, 26 tie, so no strict
majority), then take a five-neighbour majority for 49 of the 65 targeted subjects. Open
`docs/interactive/vote_trace.html`; every count on it is an aggregate over the 65 and
reproduces the panel's 1-NN and 5-NN adoption exactly.

![One result traced back to its run](docs/figures/fig4_trace.png)
**4 · One number, all the way back.** From the plotted point to the claim row, the metric
output, the predictions and their hash, the configuration, the input manifest, and the
command that re-runs it. The earlier CNN's pair is drawn beside it, stopping where the
delivered material stops.

## Start here

| if you want | read |
| --- | --- |
| the argument | `docs/writeup.md`, and `docs/writeup.pdf`, the built copy of it; the short version is `docs/writeup-short.md` and `docs/writeup-short.pdf` |
| to check a number | `claims/claim_table.csv`, then the experiment README the table below names |
| checking your own split before trusting a score | `docs/check-split.md`, and `scripts/check_split.py` | the remedy the audit recommends: label-free, no model, exit status gates a build |
| to run something without the data | `make check`, `make test`, `make data-status` |
| to know what you cannot get | `docs/data-availability.md` |
| to know which cells regenerate, per arm | `docs/withheld.md`, the last section |
| to know how an arm was built | `experiments/<dir>/run_spec.json`, then `docs/pipeline.md` |
| to know what changed in the code | `CHANGES.md` |
| what was withheld, and why | `docs/withheld.md` |
| the row-by-row claim check on the delivered exports | `docs/claim-check.md` |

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

    README.md  LICENSE  CITATION.cff  requirements.txt  Makefile  CHANGES.md
    claims/claim_table.csv       181 rows: every number, its cohort, denominator, interval, source
    docs/                        writeup.md, the paper's markdown, the source of truth
                                 writeup.pdf, the built paper, seven pages, from that markdown
                                 writeup-short.md and writeup-short.pdf, the short version
                                 build.py, markdown to HTML for the PDF, one file at a time
                                 style.css, the PDF's stylesheet and page margins
                                 claim-table.md, withheld.md, claim-check.md, input-schema.md,
                                 results.md, pipeline.md, data-availability.md,
                                 spec-provenance.md, pages/, figures/, interactive/,
                                 pre-registration/
    src/oasis_audit/             paths.py: the one place the data root is set
    experiments/                 01 to 17, one directory per experiment, each with its README
    runs/                        provenance records, the path-normalisation log, seeds, checksums
    scripts/                     check_coverage.py, check_provenance.py, verify_checksums.py,
                                 data_status.py
    provenance/                  archives.txt: the run packages this repository ships

## From a number in the paper to the script that made it

One hop: find the number in `claims/claim_table.csv`, read its `where` column for the paper
section, then open the directory below. Each experiment README names its scripts
against the paper's own names for the table, figure or sentence.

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

## What `make` does

    make check        the coverage check (every number in the paper has a row), the provenance
                      check (every row says where its artefact lives and a named path resolves),
                      the run-spec check (every experiment directory carries its construction
                      record with no empty field), and the checksum verification (every shipped
                      file matches runs/checksums.sha256). The build fails on any of the four.
    make test         arithmetic on hand-computed rows, no data needed
    make data-status  which experiments have their inputs under the data root, and which do not
    make all          checks, tests, rebuilt PDFs and the hash-verified public-mirror
                      metadata check; prints what it skipped and why
    make reproduce    the full 01 pipeline with the claim check against claims/claim_table.csv
    make paper        rebuild the paper from docs/writeup.md into docs/build/. It is not
                      what ships: see the note under this list.

`make paper` builds both PDFs from their Markdown under ignored `docs/build/`. It does not overwrite the checked-in PDFs. Follow [REPRODUCE.md](REPRODUCE.md) for system dependencies and inputs.

Every row of `claims/claim_table.csv` also carries a `provenance` column naming where its
artefact lives: a path in this repository, a run package listed in
`provenance/archives.txt`, a run reported by another agent and not held here, or
`unsupported` for a number with nothing behind it. `scripts/check_provenance.py` fails
if a path does not resolve or an archive is not listed, and prints every unverified row
so the count cannot grow quietly. `docs/spec-provenance.md` is the spec. What it proves
is that a named path exists, and nothing about whether the numbers in the row came from
it.

## What is not here, and why

- **No data of any kind.** OASIS-1 is under a data use agreement: non-commercial, no
  redistribution, request-based access. The Kaggle redistribution's Apache-2.0 label
  does not override it. A per-subject predictions file is a row per person with their
  diagnosis on it, which is exactly what the agreement covers. `docs/data-availability.md`
  has the detail, including which datasets a reader cannot get without an account.
- **One training run, and it is not the CNN.** The 01 pipeline starts from exported
  predictions. The single run here that trains a model is
  `11_official_mlp_rebuild`, which rebuilds the official-release MLP from the twelve
  discs on 205 subjects; its README says before anything else that the rebuild is not a
  reproduction of the published numbers, and how the two differ. The CNN arm that
  produced C01 and C02 was run earlier, its per-slice predictions were not retained, and
  no CNN is trained anywhere in this repository: those cells are quoted rather than
  regenerated, and Figure 1 names the omission on its own canvas.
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

## Licence, citation, and the data statement

Code: MIT (`LICENSE`). Data: not included, not redistributable. If you use OASIS-1,
cite Marcus et al. 2007, *Journal of Cognitive Neuroscience* 19(9):1498-1508,
doi 10.1162/jocn.2007.19.9.1498. If you use ds004856, cite Park et al., *Scientific
Data* 12, 846 (2025), doi 10.1038/s41597-025-04847-7. `CITATION.cff` has both.

## Release and data handling

The private working repository is not the artifact for public release. When
a release is approved, build and inspect a clean export of the reviewed tip
without `.git`; do not make this repository or its history public. Exclude
clinical tables, subject- or slice-level outcomes, and derived arrays. See
[the results map](RESULTS_TO_CODE.md) and [reproduction instructions](REPRODUCE.md).
