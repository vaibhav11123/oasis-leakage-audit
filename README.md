# OASIS-1 slice leakage audit

**What changes when a model has already seen the same person, and can we make that effect
visible in a single prediction?**

The Kaggle OASIS-1 2D export: 86,437 slices from 347 people, 1,417 series of 61, four CDR
classes. Everything below is measured on that export or says plainly that it is not.

Tip-pinned claim spine · 22 experiment directories · 31 research probes · 3-page report plus
longer write-ups.

[Read the report](docs/submission.pdf) · [Reproduce a result](REPRODUCE.md) ·
[How AI was used](docs/ai-use.md) · [Credits](CREDITS.md) · [Technical index](docs/README.md)

Maintainer: Vaibhav Singh · vaibhavsinghiitd28@gmail.com · [GitHub Issues](https://github.com/vaibhav11123/oasis-leakage-audit/issues)

## Quick start

Python 3.10 and `pip install -r requirements.txt`. `make check` also needs
`pdftotext` / `pdfinfo` from poppler-utils (`brew install poppler` or
`apt-get install poppler-utils`) and a CPU torch install for the AI-use
behaviour assertion (see [REPRODUCE.md](REPRODUCE.md)).

Primary gate (checks, metric tests, regenerated PDFs when Tectonic / wkhtmltopdf are
installed, then a data-status report that never fails the build):

```bash
make all
```

Green means the public Makefile gate finished: checks, metric tests, regenerated PDFs, and
public-mirror metadata arithmetic. `make data-status` then reports which local inputs are
still absent; it does not fail the build. Without PDF tools, run the same triad CI runs:

```bash
make check
make test
make data-status
```

From a claim id (or a 1-based [claim table](claims/claim_table.csv) row) to that claim's
probe verifier:

```bash
make verify CLAIM=L01
# CLAIM=47 resolves to N09
```

The one experiment a stranger can run end to end today, from public CC0 data, is
[experiments/08_onharmony/](experiments/08_onharmony/). Full routes:
[REPRODUCE.md](REPRODUCE.md).

## Map

| if you want | go |
| --- | --- |
| the 3-page argument | [docs/submission.pdf](docs/submission.pdf) |
| verify one claim from its id | `make verify CLAIM=L01` |
| Task 1 · split and scoring | [Task 1](#task-1--split-and-scoring) |
| Task 2 · slice position | [Task 2](#task-2--slice-position) |
| Task 3 · border shortcut | [Task 3](#task-3--border-shortcut) |
| mechanism, exposure, shelf | [More in this archive](#more-in-this-archive) |
| wrong-label arms | [docs/wrong-label.md](docs/wrong-label.md) · [mechanism](docs/pages/mechanism.md) |
| exposure curve and sham | [docs/pages/exposure.md](docs/pages/exposure.md) |
| CNN reconstruction sweep | [experiments/16_cnn_reconstruction_sweep/](experiments/16_cnn_reconstruction_sweep/) |
| claim table (292 rows) | [claims/claim_table.csv](claims/claim_table.csv) |
| every run | [docs/RUNS.md](docs/RUNS.md) |
| figure inventory | [docs/figures/README.md](docs/figures/README.md) |
| long write-up | [docs/writeup.pdf](docs/writeup.pdf) · [docs/writeup-short.pdf](docs/writeup-short.pdf) |
| every experiment and probe | [technical index](docs/README.md) |
| AI-use note | [docs/ai-use.md](docs/ai-use.md) |
| citations and terms | [CREDITS.md](CREDITS.md) · [CITATION.cff](CITATION.cff) |
| operating notes | [AGENTS.md](AGENTS.md) |
| what you cannot get | [docs/data-availability.md](docs/data-availability.md) |
| check a split before trusting a score | [docs/check-split.md](docs/check-split.md) |
| how one person becomes one prediction | [docs/models.md](docs/models.md) |
| evidence behind each headline | [docs/evidence.md](docs/evidence.md) |

## What this archive holds

| workstream | established result | open |
| --- | --- | --- |
| Task 1 · leakage | Linear accuracy −6.34 / BA −25.43 when people are grouped; CNN same direction; 347/347 overlap under slice-random | [Task 1](#task-1--split-and-scoring) |
| Task 2 · position | Grouped slice accuracy ~71.4–77.3% along the stack; window cost inside random-window spread | [Task 2](#task-2--slice-position) |
| Task 3 · border | Frozen four-arm AUROC 0.788 → 0.582 (opposite-class donor) | [Task 3](#task-3--border-shortcut) |
| Wrong-label | Partner label adoption 1.000 (1-NN) / 0.985 (MLP); own rows supply the votes | [More](#more-in-this-archive) |
| Exposure | Sham +10.95 accuracy points [7.78, 14.12] at dose 8 | [exposure.md](docs/pages/exposure.md) |
| CNN sweep | 51 reconstructions; published −0.3 accuracy is not a live result here | [Receipt](#receipt--what-reproduced) |
| Claim / provenance | 292 claim rows; `make check` fails on a missing path or census drift | [claims/claim_table.csv](claims/claim_table.csv) |
| Long write-ups | Full argument and evidence appendix | [writeup.pdf](docs/writeup.pdf) · [writeup-short.pdf](docs/writeup-short.pdf) |
| Full inventory | All 22 experiments and 31 probes | [docs/README.md](docs/README.md) |

## Task 1 · split and scoring

DIAGRAM 01 / "THE SPLIT" / read left to right

```mermaid
flowchart LR
  subgraph randomSlice ["RANDOM SLICES"]
    rPerson["one person / mixed tiles"]
    rBill["347/347"]
    rPerson --> rBill
  end
  subgraph groupedPeople ["GROUPED PEOPLE"]
    gPerson["one person / whole row"]
    gBill["0/347"]
    gPerson --> gBill
  end
  train["TRAINING"]
  evalNode["EVAL"]
  randomSlice --- train
  groupedPeople --- evalNode
```

Random slice splits put the same person on both sides of a fold; grouped splits put zero people
on both sides.

![Who crosses the split, and what it does to the score](docs/figures/fig_split_grid.png)

Under a slice-random split, 347 of 347 people have a slice in their own fold's training set;
under the grouped split, none do. That overlap is printed by `scripts/make_splits.py` and
recorded in [experiments/01_four_cells/run_spec.json](experiments/01_four_cells/run_spec.json).

The linear arm's accuracy falls from 0.830 to 0.767 when people are grouped, 6.34 points, and
its balanced accuracy from 0.528 to 0.274, 25.43 points (L01–L11). The two split arms also differ
in class stratification / balancing; those gaps are between these two measured protocols, not a
pure isolation of patient overlap alone. Scoring every slice instead of every person moves
accuracy by under two points in both splits and balanced accuracy by one to three, without
changing which split looks better.

The from-scratch CNN, fitted from the verified export, moves the same way and further: 0.8703 to
0.6744 accuracy, 19.59 points, and 0.5140 to 0.3312 balanced accuracy, 18.28 points (C01–C07).
The published pair this repository started from, −0.3 accuracy and +28.2 balanced accuracy, is
kept as history in [Receipt](#receipt--what-reproduced).

How it was measured: [docs/check-split.md](docs/check-split.md) · Trace:
[claim rows L01–L11](docs/claims.md#l01) · Report: [docs/submission.pdf](docs/submission.pdf)

![How one person becomes one prediction](docs/figures/fig_model_walk.png)

How a slice score becomes a person's prediction is the other half of the arithmetic. The figure
draws that chain. The fits that fed some historical arms are not all in this tree;
[docs/models.md](docs/models.md) says exactly where the record stops. Live CNN refits and fresh
fits sit under `research/cnn_*` (see [Receipt](#receipt--what-reproduced)).

## Task 2 · slice position

![Paired gap by slice position, linear arm](docs/figures/fig_task2_position.png)

Position moves accuracy along the stored slice axis. On the patient-grouped arm, slice accuracy
runs about 71.4% to 77.3% across the 61 positions (P03). Fold-routed removal of a middle window
costs true-class score, with that cost inside the random-window spread (spread ≠ paired CI;
R01–R03). Whether the same JPEG index is the same anatomy in two people is unverified here.

Method → Evidence → Verify:
[task2-slice-position.md](docs/pages/task2-slice-position.md) ·
[anatomical limits](docs/pages/task2-anatomical.md).

## Task 3 · border shortcut

![Frozen four-arm border refit](docs/figures/fig_task3_frozen_four.png)

Frozen four-arm border refit (`border_refit_20261215`): original AUROC 0.788, self-paste Δ 0
(edit control), same-class donor 0.881, opposite-class donor 0.582 — headline **0.788 → 0.582**
(RF01–RF04). Shell and mask are separate pages, not arms of this figure.

Method → Evidence → Verify: [task3-shortcuts.md](docs/pages/task3-shortcuts.md).

## More in this archive

The page-limited report is [docs/submission.pdf](docs/submission.pdf). The repository also holds
mechanism, exposure, reconstruction, and verification work beyond that page count. Open the
[technical index](docs/README.md) for every experiment and probe.

### Wrong-label

205 subjects at CDR 0 or 0.5, with at least three raw MPRAGE repeats, give 70 disjoint same-sex
nearest-age pairs. Training uses each person's first two repeats; the third is frozen. 65
subjects are targeted and 75 untouched.

![The same scan under three training labels](docs/figures/fig_frozen_scan.png)

Adoption of the partner's label is 1.000 by 1-NN and 0.985 by the MLP on the targeted subjects,
against 0.000 and 0.040 on the unrelated swap, with logistic 0.800, 5-NN 0.754 and nearest
centroid 0.738 in between (T01–T04).

![The acquisition crossover](docs/figures/fig_acquisition_crossover.png)

With two training scans carrying different labels, the readout follows whichever one is nearer
the held-out scan. The delivered run holds no per-acquisition distances, so where the crossover
falls for these people is not measured anywhere here.

![The fifth neighbour breaks the ties](docs/figures/fig_neighbour_replay.png)

At four neighbours the vote ties for 26 of the 65 targeted people; the fifth breaks every tie,
10 to the wrong label and 16 to the recorded one, while the 39 majorities already there do not
move (N15–N19). Interactive:
[vote_trace.html](docs/interactive/vote_trace.html) ·
[one neighbour, 1.000](docs/interactive/vote_trace_k1.png) ·
[five, 0.754](docs/interactive/vote_trace_k5.png).

Arms and controls: [docs/pages/mechanism.md](docs/pages/mechanism.md) ·
[docs/wrong-label.md](docs/wrong-label.md).

### Exposure

![The exposure curve](docs/figures/fig_exposure_curve.png)

On the fixed 347-patient panel and a fixed gallery, eight slices per patient take the score from
0.7522 accuracy and 0.2731 balanced accuracy to 0.8646 and 0.5476. No model is fitted. The
matched sham at dose 8 (same-person minus unrelated) is **+10.95** accuracy points [7.78, 14.12]
(ES01–ES02). Design: [docs/pages/exposure.md](docs/pages/exposure.md).

### Named shelf streams

| stream | one line | open |
| --- | --- | --- |
| Identity | Cross-session / cross-scanner recovery probes | [docs/README.md](docs/README.md) |
| Magnitude | How large the leak is under varied settings | [docs/README.md](docs/README.md) |
| Scanner / ON-Harmony | Public CC0 stranger path | [experiments/08_onharmony/](experiments/08_onharmony/) |
| Anatomy (AFIDs) | Landmark displacement and coverage rows | [docs/README.md](docs/README.md) |
| Mask control | MIXED: own minus donor excludes zero; neither clears random-mask floor (N81–N83) | [docs/README.md](docs/README.md) |
| Pre-registration | Frozen docs with sha256 on the first line | [docs/pre-registration/](docs/pre-registration/) |

### Long write-ups and auditability

[docs/writeup.pdf](docs/writeup.pdf) · [docs/writeup-short.pdf](docs/writeup-short.pdf) ·
[claims/claim_table.csv](claims/claim_table.csv) · [docs/RUNS.md](docs/RUNS.md) ·
[runs/checksums.sha256](runs/checksums.sha256)

Hard close: [technical index — all 22 experiments and 31 probes](docs/README.md).

## Receipt · what reproduced

DIAGRAM 02 / "THE RECEIPT" / claim to check

```mermaid
flowchart LR
  claimRow["CLAIM ROW"] --> metricOut["METRIC"]
  metricOut --> predsHash["PREDS+HASH"]
  predsHash --> configNode["CONFIG"]
  configNode --> manifestNode["MANIFEST"]
  manifestNode --> makeCheck["make check"]
  historyStops["HISTORY STOPS"] -.-> predsHash
```

Every asserted number traces claim row to metric output, predictions and hash, config, manifest,
then `make check`; some historical CNN trails stop where material was not delivered.

![One result traced back to its run](docs/figures/fig_evidence_trace.png)

51 reconstructions of the CNN arm's unrecorded choices all produce a positive accuracy gap,
+3.2 to +48.7 points; the earlier run's −0.3 sits beside them as a reference, not as a live
result, and two of the 51 reach the published balanced-accuracy inflation.

Training reproduces on this box, separately from scoring. A clean fit of fold 0 in both arms,
from the verified export through `research/cnn_fresh_20261215/run.py --stage fit`, saves
out-of-fold predictions that hash identically to the arrays the 14 December run retained
(`probs_random_0.npz` 65ce56ec..., `probs_grouped_0.npz` 120b2d45...). Scoring regenerates the
table from saved predictions in a fresh directory with no fit at all.

How it was measured:
[the sweep's own table](experiments/16_cnn_reconstruction_sweep/results/all_combinations.csv) ·
[RESULTS_TO_CODE.md](RESULTS_TO_CODE.md).

## Run this repository

DIAGRAM 03 / "THE DATA ROOT" / one env var

```mermaid
flowchart TB
  root["OASIS_AUDIT_DATA_ROOT"]
  notGit["NOT IN GIT"]
  root --- notGit
  root --> kaggle["kaggle/Data"]
  root --> predictions["predictions"]
  root --> oasisRelease["oasis_release"]
  root --> wrongLabel["wrong_label"]
  root --> crossover["crossover"]
  root --> dallas["dallas"]
  root --> onharmony["onharmony"]
  root --> officialMlp["official_mlp"]
  root --> table2["table2"]
  root --> identity["identity"]
  root --> smoothing["smoothing"]
```

All experiment working files live under `OASIS_AUDIT_DATA_ROOT`; none of that data ships in git.

```bash
export OASIS_AUDIT_DATA_ROOT=/path/to/your/oasis-audit-data
```

Every script reads and writes under that root, set in one place:
[`src/oasis_audit/paths.py`](src/oasis_audit/paths.py). Default: `~/oasis-audit-data`.

### Prerequisites

- Python 3.10 and `pip install -r requirements.txt` (numpy, pandas, matplotlib, scipy,
  scikit-learn, nibabel, openpyxl; torch for CNN scripts under `research/cnn_*`
  and for the AI-use behaviour half of `make check`).
- Table 1 / Figure 1 rebuilds need three prediction CSVs under `<root>/predictions/`
  ([docs/input-schema.md](docs/input-schema.md)).
- Other experiments need the datasets in [docs/data-availability.md](docs/data-availability.md);
  two need an account.
- No data at all: `make check`, `make test`, `make data-status`.

### What `make` does

| target | what it does |
| --- | --- |
| `make check` | Coverage, provenance, run-spec, checksums, links, AI-use count, runs register — build fails on any |
| `make test` | Arithmetic on hand-computed rows; no data needed |
| `make data-status` | Which experiments have inputs under the data root |
| `make all` | Checks, tests, rebuilt PDFs, hash-verified public-mirror metadata |
| `make reproduce` | Full 01 pipeline with claim check against `claims/claim_table.csv` |
| `make paper` | Rebuild long and short write-ups from Markdown, and the 3-pager from Tectonic (`docs/submission/main.tex` → `docs/submission.pdf`); rebuilt copies land under the local build output directory |

Every row of `claims/claim_table.csv` carries a `provenance` column naming where its artefact
lives: a path in this repository, a run package listed in `provenance/archives.txt`,
`no artefact in repo`, or `unsupported`. `scripts/check_provenance.py` fails if a path does not
resolve or an archive is not listed, and prints every `no artefact in repo` row so the count
cannot grow quietly. Spec: [docs/spec-provenance.md](docs/spec-provenance.md). What it proves is
that a named path exists — not that the numbers in the row came from it.

### What is not here, and why

- **Which datasets, and how to get them.** [docs/data-availability.md](docs/data-availability.md)
  has size, access route and hash; [CREDITS.md](CREDITS.md) has the citation for each.
- **CNN training in this tree.** The 01 pipeline starts from exported predictions. Live CNN
  refits and fresh fits are under `research/cnn_arm_rerun_20261214/`,
  `research/cnn_fresh_20261215/`, and related `research/cnn_*` probes; some historical CNN
  trails still stop where per-slice material was not retained. `11_official_mlp_rebuild`
  rebuilds the official-release MLP on 205 subjects and is not a reproduction of the published
  numbers.
- **One experiment's code is a reconstruction.** `09_exposure_control` was rebuilt from an
  archived transcript; it has not been re-run against the reported numbers.
  `02_accuracy_cancellation` holds no code of its own: linear and CNN grouped cells regenerate
  from 01, the official-release arm from 11. [docs/withheld.md](docs/withheld.md) names the
  rest.
- **The pre-registration is here, with its hashes.** Five frozen documents live in
  `docs/pre-registration/`, each with its sha256 on the first line.

### Conventions that change numbers

All four are enforced in `experiments/01_four_cells/metrics.py` and stated in
[docs/input-schema.md](docs/input-schema.md).

- Intervals resample **subjects**, never slices.
- Balanced accuracy averages per-class recall over all four classes.
- Macro F1 keeps a never-predicted class at F1 = 0.
- AUC is macro one-vs-rest with ties counted half.

### Known issues

- The CNN's slice-random decision thresholds were fitted on out-of-fold predictions from the
  same subjects they are scored on; no sensitivity figure is quoted from that contamination.
- The four-class restricted-cohort numbers are structurally broken; three-class is the
  publishable restriction.
- `lambda`, the fraction of a metric's headroom a leak captures, is not cohort-invariant.
- The identity result the paper quotes is 20 people aged 19 to 34, all non-demented: an
  existence proof, not a population estimate.

## AI use

An AI assistant was used throughout: to run experiments, to write and refactor code, and to
draft prose. The AI-use note records six cases where the tool was wrong
([docs/ai-use.md](docs/ai-use.md)). The lead case is a right number attached to the wrong arm
(N70). Three further README examples below; the full six are in the note.

- It reported a similarity result of 0.931 as explanatory; a held-out split-half check put both
  readouts at chance (30 of 58 and 26 of 58) because each subject's own scans sat in the
  training set that scored them.
- It stated that accuracy goes blind while the leak persists. On the linear arm, accuracy moves
  about ten points between the two splits, so the claim is false there.
- It predicted that gradient-based attribution would recover which training scan drives a
  prediction. TracIn, linear influence and representer numbers were reported during the project
  and never delivered (claim row N91).

Which of those checks have code here is stated row by row in
[RESULTS_TO_CODE.md](RESULTS_TO_CODE.md).

Three prediction exports are needed for Table 1, Figure 1 and the original slice analysis. None
ships; the input table in [REPRODUCE.md](REPRODUCE.md) records the names, digests and access
limits.

The 258-feature builders were verified on the mounted Kaggle dataset: 94.63 s for the feature
matrix, 2.06 s for labels. The compact NPZ matched the original byte-for-byte. The label arrays
matched, but ZIP member order changed the container hash.
[Commands and digests](REPRODUCE.md#build-the-two-derived-feature-inputs).

If you have your own split and want to know whether it is leaking before you train anything,
[docs/check-split.md](docs/check-split.md) is the check the audit recommends: label-free, no
model, and it exits non-zero when the split puts the same person or acquisition on both sides.

## Licence, citation, and acknowledgement

Code: MIT ([LICENSE](LICENSE)). Figures: the acquisition tile is traced from a CC0 brain icon
(Wikimedia Commons, File:Red Silhouette - Brain.svg, CC0 1.0), stored as
`experiments/03_wrong_label_adoption/assets/brain_tile.json`. Data: not included here, and not
ours to licence.

If you use this work, cite [CITATION.cff](CITATION.cff). Every dataset, tool and paper this
repository uses — Marcus / OASIS, the Kaggle export, OpenNeuro cohorts, AFIDs, FSL — is listed
with identifier and terms in [CREDITS.md](CREDITS.md). If you use OASIS-1, cite Marcus et al.
2007, *Journal of Cognitive Neuroscience* 19(9):1498-1507, doi 10.1162/jocn.2007.19.9.1498, and
carry the OASIS acknowledgement below.

### Acknowledgements

> Data were provided [in part] by OASIS. Principal Investigators: D. Marcus, R. Buckner,
> J. Csernansky, J. Morris. Grant numbers: P50 AG05681, P01 AG03991, P01 AG026276,
> R01 AG021910, P20 MH071616, U24 RR021382.

That wording is the acknowledgement the OASIS data use agreement requires of work that uses the
data.

Operating notes for working in this tree: [AGENTS.md](AGENTS.md). The assignment argument is
[docs/submission.pdf](docs/submission.pdf).

### Release note

This repository is the delivered artefact, history included. History was swept for credentials,
tokens, private keys, and private machine paths before publication. The contact email on the door
is intentional. Original data-root substitutions are documented in [CHANGES.md](CHANGES.md) and
[runs/path-normalisation.tsv](runs/path-normalisation.tsv). See
[RESULTS_TO_CODE.md](RESULTS_TO_CODE.md) and [REPRODUCE.md](REPRODUCE.md).
