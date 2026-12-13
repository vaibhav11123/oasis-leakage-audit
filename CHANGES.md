# Changes made to the delivered code

Everything here is the code that produced the numbers, as it ran, with one class of
edit: the hardcoded data root. This file lists every edit, file by file, so a reader
can check that the published code differs from the code that produced the paper only
where this file says it does.

## 1. The one edit: the data root

The delivered scripts hardcoded the root of their own working directory. Six
different roots arrived:

| delivered root | what it was | now |
| --- | --- | --- |
| `/tmp/oas` | the wrong-label panel's features and outputs | `$OASIS_AUDIT_DATA_ROOT/wrong_label` |
| `/downloads/wl` | the crossover run's 24^3 volumes and outputs | `$OASIS_AUDIT_DATA_ROOT/crossover` |
| `/downloads/oasis/Data` | the Kaggle JPEG tree | `$OASIS_AUDIT_DATA_ROOT/kaggle/Data` |
| `/downloads` | the independence audit's discs, workbooks and per-subject files | `$OASIS_AUDIT_DATA_ROOT/oasis_release` |
| `~/dl` | the Dallas run's volumes, blocks, features and outputs | `$OASIS_AUDIT_DATA_ROOT/dallas` |
| `~/onh` | the ON-Harmony run's images, features and outputs | `$OASIS_AUDIT_DATA_ROOT/onharmony` |
| `/tmp/oasis_cs.txt`, `/downloads/oasis_subject_scores_kaggle-9d892b4f.csv` | the pair test's two inputs | `$OASIS_AUDIT_DATA_ROOT/oasis_release`, `.../predictions` |

All of them now resolve through one file, `src/oasis_audit/paths.py`, which reads
`OASIS_AUDIT_DATA_ROOT` and appends one directory per experiment. That file is the
only place the root is set. The default is `~/oasis-audit-data`.

Each normalised script carries a block at the top marked

    # --- path shim: added for the public tree, see CHANGES.md ---

which imports the root and binds it to the variable name the script already used
(`OAS`, `WL`, `REL`, `D`, `ONH`, `KG`). After that, every line in the body differs
from the delivered file only in its literal prefix: `'/tmp/oas/out/x.csv'` became
`OAS+'/out/x.csv'`. No expression, operator, seed, threshold or hyperparameter was
touched.

## 2. Every substitution, by file

Counts are of literal occurrences in the delivered file. The machine-readable version
of this table is `runs/path-normalisation.tsv`.

| file | substitutions |
| --- | --- |
| `claim_table.csv` | `T04 interval +0.903 to +0.962 -> +0.901 to +0.963` x1; `N16 interval [+0.903, +0.962] -> [+0.901, +0.963]` x1; `N17 interval [+0.297, +0.523] -> [+0.303, +0.523]` x1; `N18 interval [+0.321, +0.485] -> [+0.324, +0.486]` x1; `N19 interval [+0.316, +0.466] -> [+0.323, +0.464]` x1 |
| `experiments/01_four_cells/reproduce.py` | `scripts/selftest.py` x1; `scripts/make_main_table.py` x1; `scripts/make_main_figure.py` x1; `scripts/record_provenance.py` x1; `ROOT / "claims" / "claim_table.csv"` x1 |
| `experiments/03_wrong_label_adoption/cnn.py` | `f'/tmp/oas` x2; `'/tmp/oas` x2 |
| `experiments/03_wrong_label_adoption/exp.py` | `'/tmp/oas` x5 |
| `experiments/03_wrong_label_adoption/exp2.py` | `'/tmp/oas` x6 |
| `experiments/03_wrong_label_adoption/exp3.py` | `'/tmp/oas/exp2.py'` x1; `'/tmp/oas` x1 |
| `experiments/03_wrong_label_adoption/export.py` | `'/tmp/oas` x6; `'/downloads/wrong-label/export` x7 |
| `experiments/03_wrong_label_adoption/feat.py` | `'/tmp/oas` x3 |
| `experiments/03_wrong_label_adoption/feat_v.py` | `f'/tmp/oas` x3; `'/tmp/oas` x1 |
| `experiments/03_wrong_label_adoption/fig.py` | `'/tmp/oas` x2; `'/downloads/wrong-label` x2 |
| `experiments/03_wrong_label_adoption/fig_inputs.py` | `'/tmp/oas` x1 |
| `experiments/03_wrong_label_adoption/leak.py` | `'/tmp/oas` x3 |
| `experiments/03_wrong_label_adoption/leak2.py` | `'/tmp/oas` x3 |
| `experiments/03_wrong_label_adoption/mlp_seeds.py` | `'/tmp/oas/exp2.py'` x1; `f'/tmp/oas` x1; `'/tmp/oas` x2 |
| `experiments/03_wrong_label_adoption/sex.py` | `'/tmp/oas` x3 |
| `experiments/03_wrong_label_adoption/sex5.py` | `'/tmp/oas` x3 |
| `experiments/03_wrong_label_adoption/sex67.py` | `'/tmp/oas` x3 |
| `experiments/03_wrong_label_adoption/variant.py` | `'/tmp/oas/exp2.py'` x1; `f'/tmp/oas` x1; `'/tmp/oas` x4 |
| `experiments/04_smoothing_tolerance/analyze.py` | `'/downloads/wl` x2 |
| `experiments/04_smoothing_tolerance/boot.py` | `sys.path.insert(0, '/downloads/wl')` x1; `'/downloads/wl` x2 |
| `experiments/04_smoothing_tolerance/crossover.py` | `sys.path.insert(0, '/downloads/wl')` x1; `'/downloads/wl` x2 |
| `experiments/04_smoothing_tolerance/donor.py` | `sys.path.insert(0, '/downloads/wl')` x1; `'/downloads/wl` x2 |
| `experiments/04_smoothing_tolerance/exp4.py` | `'/tmp/oas/exp2.py'` x1; `'/tmp/oas` x3 |
| `experiments/04_smoothing_tolerance/export.py` | `sys.path.insert(0, '/downloads/wl')` x1; `'/downloads/wl` x2 |
| `experiments/04_smoothing_tolerance/extract.py` | `ROOT = "/downloads/oasis/Data"` x1; `'/downloads/wl` x1 |
| `experiments/04_smoothing_tolerance/route_a.py` | `sys.path.insert(0, '/downloads/wl')` x1; `'/downloads/wl` x2 |
| `experiments/05_magnitude/analyse.py` | `'/tmp/oas` x3; `'/downloads/wrong-label/export` x1 |
| `experiments/05_magnitude/graded.py` | `'/tmp/oas` x4 |
| `experiments/05_magnitude/held_out_graded.py` | `'/tmp/oas` x1 |
| `experiments/05_magnitude/magnitude.py` | `sys.path.insert(0, '/downloads/wl')` x1; `'/downloads/wl` x2 |
| `experiments/05_magnitude/measures.py` | `'/tmp/oas` x6 |
| `experiments/05_magnitude/rule.py` | `'/tmp/oas` x5 |
| `experiments/06_identity_205_and_audit/audit/audit1_features_nz.py` | `'/downloads` x2 |
| `experiments/06_identity_205_and_audit/audit/audit1_measure.py` | `'/downloads` x3 |
| `experiments/06_identity_205_and_audit/audit/audit1_summary.py` | `'/downloads` x1 |
| `experiments/06_identity_205_and_audit/audit/audit2_retrieval.py` | `'/downloads` x2 |
| `experiments/06_identity_205_and_audit/audit/audit3_labels.py` | `'/downloads` x1 |
| `experiments/06_identity_205_and_audit/audit/audit_lib.py` | `'/downloads` x1 |
| `experiments/06_identity_205_and_audit/audit/build_manifest.py` | `'/downloads` x5 |
| `experiments/06_identity_205_and_audit/audit/manifest.json` | `subjects block redacted (205 subjects)` x1 |
| `experiments/07_dallas/code/common.py` | `HOME=os.path.expanduser('~'); D=HOME+'/dl'` x1 |
| `experiments/07_dallas/code/extract1.py` | `HOME=os.path.expanduser('~'); D=HOME+'/dl'` x1 |
| `experiments/07_dallas/code/extract1_t2.py` | `HOME=os.path.expanduser('~'); D=HOME+'/dl'` x1 |
| `experiments/07_dallas/code/extract2.py` | `HOME=os.path.expanduser('~'); D=HOME+'/dl'` x1 |
| `experiments/07_dallas/code/extract2_t2.py` | `HOME=os.path.expanduser('~'); D=HOME+'/dl'` x1 |
| `experiments/07_dallas/code/prep.py` | `HOME=os.path.expanduser('~'); D=HOME+'/dl'` x1 |
| `experiments/07_dallas/regenerate.sh` | `D="$HOME/dl"` x1; `cp "$RUN/inputs/keys.tsv" "$D/keys.tsv"` x1 |
| `experiments/08_onharmony/regenerate.sh` | `WORK=${1:-$HOME/onh_regen}` x1; `resolve $0 before cd (bug fix)` x1 |
| `experiments/08_onharmony/scripts/analysis.py` | `os.path.expanduser('~/onh/...')` x4 |
| `experiments/08_onharmony/scripts/extract.py` | `os.path.expanduser('~/onh/...')` x2 |
| `experiments/08_onharmony/scripts/montage2.py` | `'/downloads/reg2_check.png'` x1 |
| `experiments/08_onharmony/scripts/register3.py` | `os.path.expanduser('~/onh/...')` x2; `os.path.expanduser('~/onh/ (concatenated)` x2 |
| `experiments/08_onharmony/scripts/sens.py` | `os.path.expanduser('~/onh/...')` x5 |
| `experiments/09_exposure_control/analyze.py` | `'/downloads/work` x2 |
| `experiments/09_exposure_control/build_folds.py` | `'/downloads/work` x3 |
| `experiments/09_exposure_control/cnn_fit.py` | `'/downloads/work` x5 |
| `experiments/09_exposure_control/eval_preds.py` | `'/downloads/work` x5 |
| `experiments/09_exposure_control/prep.py` | `'/downloads/imagesoasis.zip'` x1; `'/downloads/work` x2 |
| `experiments/09_exposure_control/run_all.py` | `'/downloads/work` x6 |
| `experiments/10_age_matched_pair_test/01_pair_universe_and_volume_baseline.py` | `/tmp/oasis_cs.txt` x1 |
| `experiments/10_age_matched_pair_test/02_demographic_ceiling.py` | `/tmp/oasis_cs.txt` x1 |
| `experiments/10_age_matched_pair_test/03_model_pair_test.py` | `/tmp/oasis_cs.txt` x1; `/downloads/oasis_subject_scores_kaggle-9d892b4f.csv` x1 |
| `experiments/10_age_matched_pair_test/04_paired_comparisons.py` | `/tmp/oasis_cs.txt` x1; `/downloads/oasis_subject_scores_kaggle-9d892b4f.csv` x1 |
| `experiments/10_age_matched_pair_test/05_age_share_and_cohort_composition.py` | `/tmp/oasis_cs.txt` x1; `/downloads/oasis_subject_scores_kaggle-9d892b4f.csv` x1 |
| `scripts/check_coverage.py` | `default='docs/writeup.md'` x1; `default='claims/claim_table.csv'` x1; `every number in the write-up has a row in claims/claim_table` x1 |

## 3. Three substitutions that are more than a prefix swap

- `exec(open('/tmp/oas/exp2.py').read()...)` in `03/exp3.py`, `04/exp4.py`,
  `03/mlp_seeds.py` and `03/variant.py` now opens the sibling file from the script's
  own directory (`_os.path.join(_HERE, 'exp2.py')`). The scripts were run from a
  directory that held `exp2.py`; here `exp2.py` sits beside them.
- `sys.path.insert(0, '/downloads/wl')` in `04/route_a.py`, `04/boot.py`,
  `04/export.py` and `05/magnitude.py` became `sys.path.insert(0, _HERE)`. They
  imported `analyze.py` from the data root; `analyze.py` now sits in the same
  directory as they do.
- `os.path.expanduser('~/onh/...')` in the ON-Harmony scripts became
  `_os.path.join(ONH, "...")`, because the literal was a single-quoted string and a
  prefix swap alone would have left the closing quote in place.

The two shell drivers changed the same way: `07/regenerate.sh` sets
`D="${OASIS_AUDIT_DATA_ROOT:-$HOME/oasis-audit-data}/dallas"` where it set `$HOME/dl`,
and `08/regenerate.sh` sets `WORK` to the ON-Harmony directory under the same root.
`07/regenerate.sh` also gained a check that stops with a message when
`inputs/keys.tsv` is absent, because that file is a 29,008-line inventory of the
public bucket and is not shipped.

## 4. Moves and renames

Nothing was rewritten, but files moved into the tree the paper's shape asks for.

| delivered | here |
| --- | --- |
| `scripts/check_coverage.py` | `scripts/check_coverage.py` |
| the write-up pipeline's other nine files (`metrics`, `aggregate_slices`, `adapt_predictions`, `make_splits`, `record_provenance`, `make_main_table`, `make_main_figure`, `reproduce`, `selftest`) | `experiments/01_four_cells/`, together and unedited except `reproduce.py` |
| `docs/writeup.md` | `docs/paper.md` |
| `claims/claim_table.csv` | `claim_table.csv` |
| `claims/claim_table.md`, `withheld.md`, `check_on_delivered_export.md` | `docs/claim-table.md`, `docs/withheld.md`, `docs/claim-check.md` |
| `data/README.md`, `results/README.md`, `README.md` | `docs/input-schema.md`, `docs/results.md`, `docs/pipeline.md` |
| `provenance/*.json` | `runs/provenance/` |
| the wrong-label and crossover bundle | `experiments/03_wrong_label_adoption/`, `04/exp4.py`, `05/` |
| the Route A export | `experiments/04_smoothing_tolerance/`, `05/magnitude.py` |
| the independence audit | `experiments/06_identity_205_and_audit/audit/` |
| the 205-panel identity run | `experiments/06_identity_205_and_audit/` |
| the Dallas run | `experiments/07_dallas/` |
| the ON-Harmony run | `experiments/08_onharmony/` |
| the age-matched pair test | `experiments/10_age_matched_pair_test/` |
| the reconstructed exposure-control bundle | `experiments/09_exposure_control/` |
| the crossover source (`crossover.py`, `donor.py`, `NOTES_tolerance.md`) | `experiments/04_smoothing_tolerance/` |
| the pre-registration checker | `docs/pre-registration/` |

Two files were renamed so that each directory's own README stays readable beside the
experiment README written for this tree: `06/README.md` became
`06/README_identity-205.md`, `07/README.md` became `07/README_dallas.md`, and
`08/README.md` became `08/README_onharmony.md`.

## 5. Adjustments inside the write-up agent's own pipeline

Nine of its ten files are byte-identical to what was delivered. They stay together in
one directory because they import each other by bare name (`import metrics as M` after
putting their own directory on `sys.path`); splitting them into a package would have
meant editing files that produced published numbers, for no gain.

Two files needed path edits, because the tree moved around them:

- `experiments/01_four_cells/reproduce.py`: `ROOT` is now `parents[2]`, the five script
  paths it invokes follow the new locations, and it reads `claim_table.csv` from the
  repository root instead of `claims/claim_table.csv`. Its `--predictions` and
  `--slices` defaults are unchanged.
- `scripts/check_coverage.py`: its two defaults are now `docs/paper.md` and
  `claim_table.csv`.

No computation, threshold, seed or output format changed.

## 6. Redactions

- `experiments/06_identity_205_and_audit/audit/manifest.json`: the delivered file
  carried a `subjects` block of 205 entries (subject id, CDR, repeat list, mpr-1 and
  mpr-2 header md5). That is per-subject clinical data, so the block was removed and
  replaced with a one-line note saying so. `build_manifest.py` rebuilds it from a run
  directory that has the per-subject records.

No other delivered file was altered in content.

## 7. Not shipped, and why

No data, no volumes, no derived arrays, no feature dumps, no per-subject predictions.
The specific files that arrived inside the tarballs and are not in the tree:

| file | what it is |
| --- | --- |
| `07_dallas/inputs/{participants.tsv,keys.tsv,manifest.csv,manifest_t2.csv}` | participant table, public bucket inventory, per-volume sha256 and QC |
| `07_dallas/predictions/*.npy`, `identity_predictions_w1w2.csv`, `w1w3.csv` | per-person identity predictions and the wave-1 template |
| `07_dallas/results/*.json`, `*.csv`, `*.jsonl` | per-person ranks, per-seed control rows, aggregate results |
| `06_identity_205_and_audit/data/{clinical.xlsx,feat.dat,cohort.json,panel.csv}` | the clinical workbook and the 205 x 4 x 16384 feature array |
| `06_identity_205_and_audit/out/{results,per_person,ranks,misses,controls_deranged}.csv` | per-person predictions and ranks |
| `06_identity_205_and_audit/out/regeneration_test.log` | the run's own log |
| `04_smoothing_tolerance/export/{per_subject_routeA.csv,manifest_routeA_162.csv}` | per-subject scores and the panel manifest |
| `07_dallas/code/__pycache__/` | a compiled bytecode file |

Two checksum manifests were delivered inside run folders and are kept, because they
are provenance: `06_identity_205_and_audit/out/{inputs,checksums}.sha256` and
`07_dallas/checksums.sha256`. They name files that are not shipped, so
`sha256sum -c` run against them will report missing files. A missing file there means
an unshipped derived input, not a corrupt one. `make check` verifies the repository's
own manifest, `runs/checksums.sha256`, which covers shipped files only.

## 8. What was not changed

Seeds, folds, hyperparameters, panel definitions, print statements, result keys and
column names are as delivered. The three design documents that arrived with the code,
`03/definitions.md`, `03/panel_definition.md`, `07/SPEC.md`, `07/SPEC_T2.md` and
`07/STATE_T2.md`, are byte-identical to what was delivered.

## 9. Gaps in the delivered code, recorded rather than filled

- The wrong-label figure's chain is complete: `fig.py` reads `results_paired_targ.json`
  and `results_paired.json`, and `fig_inputs.py` writes both from the saved
  `scores_per_subject.csv` and `label_swaps.csv` without fitting anything. That is the
  figure behind Table 2, not Figure 1; Figure 1 is drawn by
  `experiments/01_four_cells/make_main_figure.py` from the same two prediction files the
  table reads.
- The two held-out AUCs in claim rows S01 and S02 are not produced by any delivered
  script. `05/rule.py` reports the accuracy, sensitivity, specificity and confusion
  counts of the same rule.
- `02_accuracy_cancellation` has no code, and correctly so: section 2's regenerated half
  comes from 01, and the quoted half comes from two runs whose code was never delivered.
  Its README says which half is which.
- `09_exposure_control` holds a reconstruction from an archived transcript, not the
  original working copy. It compiles and its design matches the frozen spec, but it has
  not been re-run against the reported numbers, because the inputs, fold arrays, weights
  and per-fit predictions are not in the archive. See section 11.
- `04/analyze.py` sweeps whatever blur values it is given; the delivered result files
  for the sigma 8 sweep behind claim rows V01 and V02 were not part of the delivery.

## 10. One bug fixed, in the ON-Harmony driver

`experiments/08_onharmony/regenerate.sh` changed directory before resolving its own
location, so `bash experiments/08_onharmony/regenerate.sh WORK` from the repository root
failed with `cd: experiments/08_onharmony: No such file or directory` before downloading
anything. The two lines are swapped so the script's own directory is resolved first, and
nothing else in it changed. This is the only edit in the repository that fixes a defect
rather than relocating a path, and it is here because a script that cannot be invoked the
way its own README says is worse than a recorded one-line fix.

## 11. The exposure bundle

`experiments/09_exposure_control/` was reconstructed from the deleted agent's archived
transcript: each file appears there as a heredoc inside the shell command that wrote it,
and two later inline-Python edits were recovered and applied. It is not the working copy,
and its README says so before anything else. The only edits made here are the same data
root substitutions as everywhere else: `/downloads/work` became
`$OASIS_AUDIT_DATA_ROOT/exposure/work` and `/downloads/imagesoasis.zip` became
`$OASIS_AUDIT_DATA_ROOT/kaggle/imagesoasis.zip`. `FROZEN.md` and `NOTE.md` are the run's
own frozen documents and are shipped unedited.

## 12. The crossover source

Four files of the crossover source arrived late: `crossover.py`, `donor.py`,
`NOTES_tolerance.md` as individual attachments, and `boot.py` and `route_a.py` again. The
two that were already here from the export tar matched the new copies byte for byte before
the data-root substitution, so nothing was replaced. The three new files carry the same
one substitution as everything else: `/downloads/wl` became
`$OASIS_AUDIT_DATA_ROOT/crossover`. The directory's README states which file came from
which bundle.

One dependency is worth recording because the file names do not show it: `route_a.py`
imports `auc` from `boot.py`, and all four scripts import `analyze.py`, so all three must
sit in the same directory. They do. No script in this directory imports
`05_magnitude/magnitude.py`.

## 13. S01 and S02 move from quoted to regenerated

Two claim rows changed kind, and the claim table itself carries the edit, so it is
recorded here.

The held-out AUCs in S01 and S02 existed only as an inline computation at 05:43. That
computation was reconstructed as `experiments/05_magnitude/held_out_graded.py`, and it
reproduces both rows exactly. Before the change was made the script was run against the
run's own per-subject file: it returned AUC 0.815 and 0.792 with Brier 0.1805 and 0.1889
for the signed difference, and 0.470 and 0.453 with Brier 0.2512 and 0.2505 for the
magnitude, which is what the paper reports.

So in `claim_table.csv` the `source_kind` of S01 and S02 is now `regenerated` rather than
`quoted`, and each row's note names the script. `docs/claim-table.md` is re-rendered from
the CSV rather than edited by hand. The similarity-rule run is no longer listed in
`docs/withheld.md`, because it is no longer a run whose code is missing.

The per-subject file the script reads carries a diagnosis on every row and is not in this
repository; it is regenerated by `rule.py` and `measures.py` from the panel.

One thing fell out of re-rendering the markdown: the delivered `docs/claim-table.md` was
stale, carrying 93 rows against the CSV's 106 at the time. The markdown is now generated
from the CSV by the same build step that edits it, so the two cannot drift apart again.

## 14. The paper and the claim table, both replaced with their current sources

The paper in this tree was the copy cut at 06:41. Two later revisions had changed it: the
control in Table 2 is now measured on the targeted 65 subjects rather than over all 140,
which moved four of the five intervals, and a paragraph on acquisition-level intensity was
added. `docs/paper.md` is now the current source and `docs/paper.pdf` is rendered from it
by `make paper`, not the binary that came with it. Same text, 4,413 words either way.

The claim table was replaced whole rather than patched: the copy that arrived first had
106 rows, and the current one has 108, ending on D23. The two extra rows are the
acquisition-level intensity observation (D22, which names who measured the per-slice maxima
and on what, and says the native-RAW rebuild is a separate confirmation that has not
landed) and the confound it implies (D23, derived, not quantified). Swapping the table in
whole is why those two rows carry their real provenance instead of a reconstruction.

The five Table 2 intervals that moved with the corrected control definition (T04, N16,
N17, N18 and N19) are already corrected in the current table. A guard in the build step
rewrites them only if an older copy is put back.

## 15. The wrong-label figure

Two files arrived last for `experiments/03_wrong_label_adoption/`:

- `fig_inputs.py`, which writes the two result files `fig.py` reads. Its own docstring
  says what it is: reconstructed from the ad-hoc computation that produced those files at
  05:22, reproducing the same values from `scores_per_subject.csv`, with no fitting and no
  new numbers. Its only edit here is the data root, `/tmp/oas` to
  `$OASIS_AUDIT_DATA_ROOT/wrong_label`.
- `figure_wrong_label_transfer.png`, the figure as it stands, committed because a figure
  is a picture rather than data. It was drawn from the corrected definition, where the
  control is measured on the targeted 65 subjects rather than over all 140, so its
  intervals differ from an earlier version while its point estimates do not. The earlier
  version is not in this repository and should not be presented anywhere.

## 16. The pre-registration documents

Five frozen documents arrived last, each with one added first line carrying its
sha256, freeze timestamp, source name and status. The body below that line is
byte-identical to the frozen original, and `tail -n +2 <file> | sha256sum` reproduces
the header hash for all five. They are documents, not code, so no other rule in this
file applies to them. `docs/pre-registration/HASHES.md` lists the five hashes and the
check command.

## 17. The paper's own PDF, and the sentence about the rebuild

The paper was replaced again, source and PDF together, at the revision that softens the
sentence about the native-RAW rebuild to "is separately confirming ... though that
confirmation is not yet in the record". Nothing numeric changed with it: the coverage
check still reports 108 rows and no uncovered tokens, so the claim table did not move.

`docs/paper.pdf` is now the reviewed PDF as it was sent, not a re-render of the markdown.
`make paper` writes `docs/build/paper-rebuilt.pdf` instead of overwriting it, because a
local toolchain can paginate the same 4,501 words differently (5 pages here against the
reviewed 4) and a repository whose PDF changes when someone runs `make` is a repository
where nobody can tell whether they are reading the same document. The committed PDF is
authoritative and the README says so. `docs/paper.pdf` was already excluded from
`runs/checksums.sha256` for the same reason; `docs/paper.md` is in the manifest and was
re-hashed.
One thing that went wrong while cutting this revision, kept here because it is exactly the
kind of thing a stranger would hit: the first attempt at this commit rewrote
`runs/checksums.sha256` while a local `docs/build/paper-rebuilt.pdf` was sitting in the
tree, so the manifest named a file that is not shipped and `make check` failed on a fresh
extract with one missing file. The checksum script now skips `docs/build/` outright, and
`make check` passes on a clean extract of this archive with a local rebuild present.

## 18. The acquisition-level naming correction, and a markdown that has not arrived

Two files were replaced together: `docs/paper.pdf` with the revision that stops calling the
official-release arm slice-level, and `claim_table.csv` with the matching 108-row table.
`docs/claim-table.md` was re-rendered from the CSV by the same rule as before, so it carries
the corrected cohort text on O01 to O05 without being edited by hand.

The change is a naming correction, not a re-measurement. The arm's sample unit is one raw
acquisition aggregated to the subject, so the paper now says that, and O01 to O05 carry the
corrected cohort plus a note saying how the unit was established: from the model column
(`mlp-3d`) and the documented feature chain, not from the original sample table, because
that run's code was never delivered. The word "slice" is left where it means the Kaggle 2D
export. `experiments/02_accuracy_cancellation/README.md` was corrected to match, since it
described the same arm.

Checked rather than assumed: a word-level diff of the two PDFs shows exactly two changes.
One is the section 2 naming correction and its new sentence about how the unit was
established. The other is the half-clause dropped from section 4 to hold four pages, "and
the pre-registered paired test says why", which the surrounding text still supports from the
record entries it names. Nothing else in the paper moved. The two PDFs also contain exactly
the same set of numeric tokens, which is why the coverage check below still means something.

`docs/paper.md` arrived after the PDF, which left the tree briefly in the state this
paragraph describes and then out of it. For a few minutes the markdown was the previous
revision while the PDF was current, so the markdown still said "a slice-level MLP over 205
subjects" and contradicted the PDF it sat beside. The reason was a file name rather than a
missing revision: the write-up agent calls the source `docs/writeup.md`, this tree calls the
same content `docs/paper.md`, and the source looked absent because it was not named the way
this tree names it. Once it arrived it was swapped in, coverage was re-run against it
(108 rows, 0 uncovered), and the README note about the gap was removed.

The markdown was checked against the PDF rather than trusted: the word-level diff between
the previous markdown and this one is the same two changes the word-level diff between the
two PDFs shows, the naming correction in section 2 and the dropped half-clause in section
4. Markdown and PDF now describe the same document, and `docs/paper.pdf` still hashes to
the file that was sent.

## 19. The official-release arm, rebuilt

A run arrived that closes one of the three declared gaps: `official_mlp_2026-12-12`,
rebuilt on 2026-12-12 from the public release on the 205 subjects at CDR 0 or 0.5, because the
original arm's code was never delivered. It is in `experiments/11_official_mlp_rebuild/`
with its own `README_RUN.md` exactly as delivered, the six scripts it runs
(`train_mlp.py`, `regenerate.sh`, `fetch.sh`, `features_driver.sh`, and `clinical.py` and
`features.py`), and its `out/` exports.

`clinical.py` and `features.py` are byte-identical to the copies already in
`experiments/06_identity_205_and_audit/scripts/` (`0a5be1e3...` and `d75b900b...`), so this
directory reuses the feature chain rather than re-deriving it, and the run's feature array
hashes to `95b2ac16...`, the same value `README_identity-205.md` records for its own build.

**Four files are not shipped.** The run wrote `predictions_subjects_slice_random.csv`,
`predictions_subjects_patient_grouped.csv`, `predictions_samples_slice_random.csv` and
`predictions_samples_patient_grouped.csv`. Each row carries a subject id, the diagnosis and
a probability: that is a per-subject prediction file, which this repository does not ship
for any dataset, and OASIS-1's agreement permits redistribution only under the same terms, which a per-subject prediction file does not satisfy. `out/checksums.sha256`
is shipped unmodified and names all four, so it is provenance rather than a checkable
manifest, the same treatment as `06/out`'s and `07`'s manifests. `regenerate.sh` rebuilds
them from the discs.

**The rebuild is not a reproduction, and the tree now says so in the places that matter.**
The rebuilt numbers sit above the published ones in all eight cells with the same sign, and
the published naive cells fall below the rebuilt naive intervals: the leak costs 34.6
accuracy points and 41.1 balanced-accuracy points here against the 33 and 38 the paper
reports. So `11`'s README leads with that, `02`'s README now splits section 2 three ways
(01 regenerates the linear and CNN grouped cells, 11 rebuilds the official-release arm, the
CNN's slice-random cells stay quoted), `docs/withheld.md` drops the official-release bullet
from "code not delivered" and says what replaced it, and `README.md` and `docs/pipeline.md`
no longer say this repository never retrains anything.

What happened to the rows, when the table arrived: they did not become `regenerated` in
place. The write-up agent split them instead, which is better. O01 to O05 stay as the
published cells, marked `quoted`, with "published cells" in their cohort so they cannot be
read as this arm's result, and O06 to O13 are new rows for the rebuilt cells and the
comparison between the two. Section 20 has that change; this paragraph is kept because it
records what was expected before the table landed.

## 20. The paper revision with the magnitude failure, the 126-row table, and the commit that carries them

`docs/paper.md` and `docs/paper.pdf` are the revision that rewrites section 4 so the
magnitude hypothesis fails in public: the pre-registered test fixed at 07:10, its numbers on
two RAW representations and twenty splits, the saturated brain-interior arm, the
fit-dependence mechanism, and the note that the run's first version refitted the logistic
inside the held-out half and was fixed before it reported anything. Four pages, 5,087 words,
and the deliberate page break is gone because the new material filled page 3.

`claim_table.csv` is the matching table, 126 rows, taken whole. Eighteen rows are new: F01 to
F10 for the pre-registered magnitude test, O06 to O13 for the rebuilt official-release cells
and the comparison against the published ones. Coverage is clean at 126 rows with nothing
uncovered, which is the check that the paper's numbers and the table agree.

The split the write-up agent chose for the official arm is kept as it sent it. O01 to O05 are
the published cells, `quoted`, their cohort reading "published cells" so a reader cannot take
them for this arm's result; O06 to O13 are `regenerated` and `derived`. That is a better
shape than turning O01 to O05 into regenerated rows would have been, because it keeps what
the original run reported and what this rebuild produced as separate, comparable claims.

One deliberate deviation, the same one as before: S01 and S02 arrive marked `quoted` and are
set to `regenerated` here, with a note naming `experiments/05_magnitude/held_out_graded.py`,
which ships. That is the only cell changed from the delivered file.

Three sentences now agree with the write-up agent's own wording of what "regenerated" means:
a delivered file reproduces the number, and for the official arm that file is the run archive
in `11_official_mlp_rebuild`, not an output in the repository, because the per-subject
predictions cannot ship under the data use agreement. `docs/pipeline.md`, the run's README
and the row notes all say that, and `docs/pipeline.md` now carries the current counts: 27
regenerated, 81 quoted, 9 derived, 6 cohort, 1 summary, 1 scope, 1 citation.

`docs/withheld.md` gains the pre-registered magnitude test in its "code not delivered" list,
with rows F01 to F10 named, because nothing in this repository computes those numbers. Its
official-release bullet stays replaced by the paragraph pointing at the rebuild.

## 21. The pre-registered magnitude test, integrated

The run behind rows F01 to F10 arrived as a package and is now
`experiments/12_routeA_predictive/`: the test script as it ran, the RAW extract and driver,
the end-to-end regenerate script, the pre-registration as written at 07:10 before any number
existed, the fold assignments, the aggregate metrics, the log, the disc and RAW-feature
hashes, and the run's own checksums.

**Three files are withheld, and the run's README says so before it says anything else.**
`inputs/manifest_routeA_162.csv` is the 162-person panel with a diagnosis class on every row,
`inputs/features_12cubed_routeA.npz` is 5.3 MB of frozen derived features, and
`out/predictions_oos.csv` is the per-person held-out predictions with the label on each row.
This repository ships no per-subject table and no derived feature array for any dataset, and
OASIS-1's agreement permits redistribution only under the same terms, which these do not satisfy. That has a cost worth stating plainly: the
delivered `README_RUN.md` answers "can it re-run from this package alone?" with yes, and in
this directory the answer is no, because `regenerate_predictive.sh` reads both withheld
inputs. The tree's README says that in those words rather than leaving the delivered claim
standing, and `out/checksums.sha256` ships unmodified as provenance, naming the three.

**Two facts the tree carries rather than hides.** The RAW arms rebuild from the twelve
OASIS-1 release discs, about 18 GB, hash-pinned in `inputs/disc_sha256.txt` and fetched by
`regenerate_predictive.sh`; that is an external dependency and it is stated in the run's
README and in `docs/data-availability.md`, which already lists the discs and their hashes.
And the six brain-interior figures are large negatives because the relation is not estimable
at 80 training people, with the logistic saturating and the slope exploding: the run's README
opens with that, so nothing in the tree can present minus 41 or minus 240,000 as a clean
negative effect.

The claim rows are untouched. F01 to F10 stay `quoted` until the revision that maps them to
this directory arrives, because the mapping is being settled with the write-up agent and
guessing it here would put wrong ids on real numbers. `docs/withheld.md` was corrected rather
than left saying the run's code was never delivered, and `05_magnitude`'s README now points
at 12 for the pre-registered test instead of claiming nothing in the tree computes it.

## 22. The F-row revision: the paper corrected in three places, the table's split moved

`docs/paper.md` and `docs/paper.pdf` are the revision the magnitude package forced, and
`claim_table.csv` is the matching table at the same 126 rows with a different split: 36
regenerated, 72 quoted, 9 derived, 6 cohort, 1 summary, 1 scope, 1 citation. The delivered
file reads 34 and 74; the difference is S01 and S02, which arrive `quoted` again and are set
to `regenerated` here, the same deviation as in sections 18 and 20, recorded here so the
counts can be reconciled by anyone holding both files.

F01 to F09 move from `quoted` to `regenerated` and are backed by the package in
`12_routeA_predictive`, held outside the repository on the same treatment as the
official-release arm. F10 stays `quoted`, and this time because it is genuinely unbacked:
the row records that the first version of the run refitted the logistic inside the held-out
half, and the package does not contain that version. `docs/withheld.md` now names F10 alone
rather than the whole block, so the one unbacked row is visible instead of hiding inside a
group.

Three corrections in the paper, and the tree follows rather than keeps the old wording:

- The split sentence no longer claims an impossible 81/81 class balance in both halves. Each
  half keeps its own balance: 40 pairs against 41, 80 people against 82. The slip survives in
  the frozen pre-registration and in the delivered `README_RUN.md`, both shipped as written,
  and `12`'s README says which sentence is wrong and what the run actually does.
- The brain-interior range reads minus 41 to minus 240,000 across the six cells, which is
  the same warning as before in the paper's own numbers: not an effect, a saturated fit.
- The fitted-against-unseen sentence is scoped to the full-frame arms, 0.40 to 0.45 fitted
  against 0.05 to 0.25 unseen, because the interior arms sit higher on the fitted side.

## 23. S01 and S02 checked against the script, not against a recollection

The write-up agent labelled S01 and S02 `regenerated` against
`experiments/05_magnitude/held_out_graded.py` on instruction rather than on evidence, because
its copy of the tree has no `experiments/` directory. The label is correct, and here is the
evidence rather than the assurance:

    git show 5f74c48:experiments/05_magnitude/held_out_graded.py | sed -n '26,33p'

shows the loop `for col in ['signed','gap']`, so one script fits and scores both models: the
signed similarity difference (S01) and the magnitude of the gap (S02). Running it against a
synthetic frame at a temporary data root, and deleting that root afterwards, prints both
lines, which is the mechanical check that neither branch is dead:

    signed  held-out brier 0.2471 / 0.2479   AUC 0.559 / 0.563   coef -0.2 / -0.3
    gap     held-out brier 0.2547 / 0.2549   AUC 0.467 / 0.469   coef +0.3 / -0.3

The synthetic numbers mean nothing; the two lines are the point. The real input,
`measures_per_subject.csv`, is a per-subject file with the diagnosis on every row and is not
in this repository, so the run cannot be repeated here from the shipped files, which is why
the script's own docstring records what it reproduced when it was written.

One wording defect is carried rather than fixed, because the table and its markdown mirror
were committed as delivered: both rows' notes say "That script is not in my copy of the
tree", which is true of the write-up agent's copy and false here. In this repository the
script ships at `experiments/05_magnitude/held_out_graded.py`, and the row above is what
verifies it. Say the word and the two notes can be reworded in one commit.

## 24. The two notes that said the script was missing

The last table changed exactly two cells, the S01 and S02 notes, and both now say what is
true of this repository: the script ships at `experiments/05_magnitude/held_out_graded.py`,
it grades both the signed difference and the magnitude, and its input
`measures_per_subject.csv` is withheld under the OASIS-1 agreement, so the values are the
ones the script recorded when it was written and the ones the run's own CSV carries. The
sentence claiming the script was not in the tree is gone, and with it the last place where
the CSV and the repository contradicted each other.

`docs/claim-table.md` is untouched, as it should be: it renders id, where, cohort, outcome,
estimate, interval, source and kind, and does not carry the note column, so the mirror was
already correct.

## 25. The CNN slice-random cells are held quoted, and nothing here says otherwise

C01, C02, C05, C06 and C07 stay `quoted`. A rebuild of that arm is in progress outside this
repository and its construction is being reviewed before there is a verdict, so the tree
records no result for it either way. This section is a hold, not a finding: it is here so
that a later reader can see the cells were deliberately left where they were rather than
overlooked.

Checked before writing this: no file in the tree describes the arm as rebuilt, as having
failed to reproduce, or as replaced. `README.md`, `docs/pipeline.md`,
`experiments/02_accuracy_cancellation/README.md` and `docs/withheld.md` all still say the
same thing they said at the last commit, that the arm was run earlier, its per-slice
predictions were not retained, and those cells are quoted. Nothing needed putting back.

## 26. A machine-readable construction record per experiment, and a check that keeps it

Each of the twelve experiment directories now carries `run_spec.json`: the same fields the
paper's construction record names, so a reader can rebuild an arm and land on the same cells
without asking anyone. Input and its hash, sampling rule, split construction and seed, fold
population, model and init seed, training budget, aggregation rule, evaluation level, metric
definitions, bootstrap seed, and the artefact that carries the numbers, plus the paper
section and claim rows the directory serves.

Where the original construction is not documented, the field says `unrecorded` and names what
the reconstruction found. Eleven fields across the twelve specs are in that state, and the
list is short enough to read: `03`'s input hash, `04`'s init seed and training budget, `05`'s
input hash, `06`'s training budget, `08`'s training budget, `09`'s input hash, `10`'s input
hash, and `02`'s model, init seed and training budget. `02` is the CNN arm: its construction
is being swept on four choices, so the spec does not restate them and the note says the sweep
will decide whether the README's account is the construction. No number moved.

`scripts/check_run_specs.py` is wired into `make check` and fails on an experiment directory
with no spec, a missing field, an empty field, or an `unrecorded` field with no note. Checked
against a temporary tree rather than asserted: a copy with an empty `split_seed` and a
directory with no spec produced exit 1 naming both, and the real tree produces exit 0 with
the eleven unrecorded fields listed by name. `docs/pipeline.md` has a section on the record
and `README.md`'s `make check` line and start-here table both mention it.

## 27. The construction table's paper, the 129-row table, and the withheld page reconciled

Four files arrived together and are committed together: the paper source and PDF at four
pages with the construction table and the production note that points at the per-arm list;
the 129-row claim table, up from 126 with X01, X02 and X03 for the bootstrap convention, the
MLP hyperparameters and the alternative split seeds, all three `regenerated`; and the
write-up agent's withheld page.

The withheld page was merged rather than overwritten, because it is an earlier copy of the
same document with the new section bolted on. Everything this tree already had is kept: the
corrected restricted-cohort paragraph, the "code not delivered" section, the official-arm
paragraph and the F10 bullet. Two lines in the new section were corrected against this
tree's own evidence, and both are worth naming:

- The delivered line pointed at `results/table1_four_cells.csv` for the linear arm. That path
  does not exist here: `results/` is build output and is not tracked. The line now points at
  `experiments/01_four_cells/make_main_table.py` and the claim rows it produces, which is
  where the numbers actually come from.
- The delivered line said the magnitude test regenerates from `predictive.json`, `folds.csv`
  and `predictions_oos.csv` in the routeA package. Two of those three ship here; the third is
  withheld because it carries the label on every row. The line now says which is which,
  rather than implying a file in this repository that is not in it.

The third disagreement is the old one, settled the same way as before: the delivered page
still says the restricted-cohort rerun is not done, and the paper says it is. The tree's
version stands, because the paper is the artefact under review and the tree's line was
corrected against it two revisions ago.

The CNN line reads as you asked: under reconstruction, with the four construction choices
named as the four this repository records for the arm (the 64x64 input, the three
convolutional blocks, the every-fourth-slice subsample, no pretraining), no verdict, and the
cells held as they are. The paper's pointer sentence now lands on a section that exists:
`## What regenerates, per arm` at the end of `docs/withheld.md`, and `README.md`'s start-here
table points at it too.

## 28. The four swept choices, named correctly

Section 27 named the wrong four. The 64x64 input, the three blocks, the every-fourth-slice
subsample and no pretraining are the CNN arm's recorded construction, not its unrecorded
choices, so naming them as the sweep described the arm backwards: it made the recorded part
look open and left the genuinely open part unnamed.

The line now separates the two. Recorded and not in question: the architecture and input
pipeline, as above. Unrecorded and under sweep, four of them: the naive fold population, the
full 86,437-slice manifest against the 22,672-slice sample; the initialisation seed; the
slice-to-subject aggregation rule, mean softmax against majority vote against mean logits; and
the training budget, since three epochs is recorded nowhere and the published arm behaves
like a near-majority predictor. `02_accuracy_cancellation/run_spec.json` carries the same
wording in its three `unrecorded` fields, so the spec and the withheld page cannot drift.

Still a hold, still no verdict, still every C cell quoted and no number moved.

## 29. The Dallas re-run

`experiments/13_dallas_rerun/` holds the re-run of the Dallas arm made from this tree at
7ce7b25 against OpenNeuro ds004856 v1.3.0: 74 files, the run's own `README_RUN.md`, the code,
the inputs and their hashes, the logs, the commands log, the seeds, the regenerate script, the
per-seed control CSVs, the aggregate outputs, the run's checksums over all 89 files, and the
regeneration check. All nineteen rows that were quoted reproduce exactly, and the
regeneration check is the part that matters: from an empty data root the script re-downloaded
all 660 volumes and reproduced all 31 outputs bit for bit.

**Fifteen files are withheld**, the same rule as every other dataset: nine per-subject
prediction arrays under `predictions/`, three derived arrays (`Z.npy`, `template.npy`,
`template_t2.npy`), and the two per-participant rank files. ds004856 is CC0, so this is a
house rule rather than a licence term, and `regenerate.sh` rebuilds all fifteen from the
public bytes. Seventeen of the 31 outputs ship, so an in-tree re-verification covers those
seventeen and the rest need the package; the run's `checksums.sha256` ships unmodified and
names all 89, which makes it provenance rather than a checkable manifest.

Two things the run exposed are documented in the directory's README rather than left in the
package:

- `code/extract2.py` buffers its QC log line. A terminated run can lose the line, the QC gate
  then reads NCC 0.0, excludes the volume, and the cohort silently shrinks from 162 to 147.
  The README says how to catch it (a `reg_ncc0` of exactly 0.0 beside a nonzero `bytes`) and
  how to recover (re-run that volume rather than resuming from the manifest that recorded the
  exclusion). The run shipped here did not hit it: the T1 manifest runs 0.588 to 0.915 with
  no zero, the T2 manifest's second pass 0.741 to 0.944 with no zero.
- T2 registration NCC runs 0.741 to 0.944 here against 0.741 to 0.987 published, the same
  minimum, one or two volumes in a different optimum, no QC decision changed and no row moved.

The withheld page's Dallas line now says the re-run reproduces every quoted row but that the
rows stay `quoted` until the claim-table revision moves them, because committing a
`regenerated` claim before the table says so would put the page ahead of the artefact it
describes. The next commit flips it with the table.

## 30. The Dallas rows move to regenerated

The table revision arrived and is committed with the withheld-page flip that was being held:
129 rows, 57 regenerated, 54 quoted, 9 derived, 6 cohort, 1 summary, 1 scope, 1 citation. The
eighteen rows that moved are D02 to D12, D14 to D18, D20 and D21. D01 stays `cohort`, D13
`scope`, D19 `citation`, and D22 and D23, the OASIS intensity rows, did not move.

Two checks before committing, because the notes carry facts about this tree rather than about
the write-up agent's copy:

- Every path the Dallas notes cite was resolved inside `experiments/13_dallas_rerun/`. All of
  them exist in the committed run folder; none was missing.
- The notes open with the regeneration check, and the run folder supports it line for line:
  `regeneration_check.txt` reads 31 OK and no failure, and `inputs/inputs_sha256.txt` pins 660
  volumes.

`docs/withheld.md` now reads "Dallas. Regenerated" with the eighteen row ids named, and
`docs/pipeline.md`'s counts move with the table, from 39 and 72 to 57 and 54.

## 31. The native-voxel magnitude run, beside the predictive one

`experiments/12_routeA_predictive/raw_magnitude/` now holds the second package for experiment
12: `RUN.md` as delivered, the fifteen code files, the disc hashes, the aggregate outputs and
logs, the run's checksums over all thirty files, and the regeneration log. It backs the
geometry claim and the robustness of the association to the input pipeline, and it does not
replace or renumber anything: F01 to F09 stay backed by the predictive package.

**Five files are withheld** on the same rule as everywhere else: the 162-person panel table
with a diagnosis on every row, the frozen feature array, a 9.7 MB JPEG sample of three
subjects, and the two per-person tables that carry the label. Two of the four outputs the
regeneration check verifies are those per-person tables, so an in-tree re-verification covers
`results_raw.json` and `export_probe.json` and the other two need the package. The run's
`checksums.sha256` ships unmodified, naming all thirty.

**Both limits the run states are carried into the tree**, because each one caps what a
comparison between the two pipelines can mean: the export's per-acquisition intensity rule is
not pinned (the one subject that would distinguish the rules was processed and its disc
dropped before the volumes were kept, and `code/probe_rule_0354.py` is ready for that subject's
RAW directory), and the export's provenance is unknown beyond the fact that its slices match
the release's raw volumes plane for plane. The directory's README states both, and so does
12's, which now distinguishes the two packages in one paragraph.

`12`'s run spec names both packages in its `input` and `artefact` fields, so the construction
record covers the raw run without a second spec file.

## 32. The Hugging Face mirror, checked instead of assumed

`docs/data-availability.md` said the mirror the wrong-label pipeline reads was unverified
and that it needed an account, on the strength of the brief the page was written from. Both
were wrong. The page now carries what the endpoints return:

- `GET huggingface.co/api/datasets/ProbioticFarmer/oasis-1-lab-processed` gives
  `private: false`, `gated: false`, `disabled: false`, so the files download over plain
  HTTPS with no token and no account.
- `metadata/sessions.parquet` hashes to
  `968d85744a634a2f3e77fa7d37a83469800a65a3980e33c71000179866d944ff`, downloaded and
  hashed here rather than taken on trust, and the datasets server reports the sessions
  config as 436 rows and 29 columns including `cdr`, `age`, `sex`, `n_raw_mprage_scans`,
  `raw_mprage_paths` and `is_test_retest_rescan`.
- The audit's 205-panel subset is 205 sessions and 796 raw volumes.
- The volumes are the release's volumes: the identity work's validated chain, run on one of
  them, reproduces the disc-built feature array at maximum absolute difference zero.

What stays open is narrower than before: the card's tag is `license: other` and names no
terms, so the OASIS-1 agreement is the only licence this page can point at, and per-volume
hashes were never written down. The "two of these need an account" sentence is corrected to
one, and the row in the dataset table now reads verified rather than unverified.

## 33. The two untouched-group quantities, named, and the identity that tells them apart

`experiments/03_wrong_label_adoption/definitions.md` defined four quantities and neither of
the two that can be computed on the 75 untouched subjects, which is how a column with no
glossary entry came to be compared against a computation of something else. Both are now
named there:

- **untouched spillover movement**: mean over the 75 of `sign_i * (p_i(65-swap) - p_i(correct))`.
  Movement caused in people whose own labels were left alone. This is Table 2's fifth column.
- **untouched own-swap movement**: mean over the same 75 of `sign_i * (p_i(unrelated-swap) - p_i(correct))`.
  The same people with their own labels flipped, because the unrelated-swap arm flips exactly
  the untouched pool. Not a claim row.

No number and no row changed. The section also records the check that decides which quantity a
column is, because it needs nothing but the table: column four minus column five is the
difference in differences, and the paper's five values (1.000, 0.926, 0.483, 0.491, 0.364)
reproduce to the digit against the published columns. N32 stays as it is until the re-run's
owner prints both quantities from its saved predictions.

**Corrected in entry 34.** The attribution of the fifth column to spillover in the first bullet
above is wrong: the column is the control-adjusted quantity, and the identity described here is
satisfied by that quantity rather than by spillover. The two definitions themselves stand, with
the unrelated-arm term now named in `definitions.md` as the control for the untouched group.

## 34. Resolved: the fifth column is control-adjusted, not spillover

Entry 33 named the two untouched-group quantities correctly and then attached the wrong one to
Table 2's fifth column. The column is the control-adjusted quantity, mean over the 75 untouched
subjects of `sign_i * (p_i(65-swap) - p_i(unrelated-swap))`: the same estimator as the targeted
group's column, applied to the people whose own labels were never flipped. The unrelated-swap arm
flips the 65 unpaired donor controls, so for the untouched 75 that term is a control, not a
movement of their own.

The check that settles it was run on the saved per-subject predictions from the same 75 subjects,
one value per candidate definition, against the published fifth column:

| readout | published | spillover | control-adjusted |
| --- | --- | --- | --- |
| 1-NN | 0.000 | 0.0000 | 0.0000 |
| 5-NN | +0.027 | +0.0347 | +0.0267 |
| nearest centroid | -0.066 | +0.0042 | -0.0661 |
| logistic | -0.085 | -0.0145 | -0.0851 |
| MLP | +0.009 | -0.0054 | +0.0091 |

Control-adjusted reproduces all five to within 0.0003; spillover does not, and on nearest centroid
it has the opposite sign. The own-swap and unrelated-arm candidates are further out again:
+0.3964 and +0.0703 for nearest centroid, +0.3124 and +0.0705 for logistic, +0.8712 and -0.0145
for the MLP.

The difference in differences is satisfied by the control-adjusted quantity and not by spillover.
Substituting the spillover values into column four minus column five misses the reported
difference on four of five readouts: nearest centroid 0.413 against 0.483, logistic 0.421 against
0.491, 5-NN 0.356 against 0.364, MLP 0.940 against 0.926. Entry 33 presented that identity as
evidence for spillover; it is a check on the table's arithmetic and, read the other way, it rules
spillover out. `definitions.md` now carries four untouched-group entries and no longer makes the
claim that the identity names the quantity.

The re-run's +0.070 and +0.071 were the unrelated-arm term alone, one term of the difference, so
the disagreement was a label on our side rather than a number on theirs. No number, no row, no
script and no claim row changed: N32 keeps its five values, N33 keeps its five, and the fifth
column's description in the claim table ("movement toward the wrong label in the untouched
group") is still accurate. Recorded here so it is not re-litigated: the fifth column is
control-adjusted, the spillover quantity is a smaller number the paper does not print, and the
own-swap quantity is large and positive because it flips those 75 people's own labels.

## 35. The table and paper revision: T01 to T03 regenerated, the fifth column renamed

Two delivered files arrived together and were swapped in whole, not patched:
`claim_table-e40325e9.csv` (129 rows) and the writeup pair
`writeup-611b94b7.md` / `writeup-54ecde9d.pdf`. No row was edited here and no number was
retouched; what the delivered table says is what the tree says.

**The table.** Still 129 rows, and the split moves from 57 regenerated / 54 quoted to
**60 regenerated / 51 quoted**, with 9 derived, 6 cohort, 1 summary, 1 scope and 1 citation
unchanged.

- **T01, T02, T03 are regenerated**, on a re-run of `experiments/03_wrong_label_adoption/exp2.py`
  and `feat.py`, unmodified, against the Hugging Face mirror's own volumes. The notes carry the
  reproduction to three decimals: adoption 1.000 targeted and 0.000 untouched for 1-NN; 0.7385,
  0.7538, 0.8000 and 0.9846 against the quoted 0.738, 0.754, 0.800 and 0.985; untouched 0.0400,
  0.2000, 0.2133 and 0.2267 against 0.040, 0.200, 0.213 and 0.227.
- **T04 stays quoted**, and its note now records why: a fresh run gives plus 0.954 with
  overlapping intervals, which is within noise rather than a contradiction, so the row carries
  the original estimate and is not claimed as reproduced. The estimate itself is unchanged.
- **N33's note** now reads "targeted movement minus the untouched control-adjusted movement",
  which is the wording entry 34 established.
- `docs/claim-table.md` is regenerated from the CSV by the same mapping as before (id, where,
  cohort, outcome, bold estimate, interval, source, kind); run against the previous CSV that
  mapping reproduces the previous page byte for byte, so the page differs only where the table
  does.

**The paper.** Three changes, all of them wording, and none of them a number:

- Table 2's caption and its fifth column header now read control-adjusted movement on the
  untouched subjects, with the estimator spelled out (sign times the 65-swap arm minus the
  unrelated arm, on people whose own labels were never flipped).
- The result paragraph's "the untouched group has its own movement" becomes "the untouched
  group's control-adjusted movement is not zero either". That sentence and the caption were the
  two places entry 34 flagged as colliding with the own-swap term; both are now consistent with
  `definitions.md`.
- The production note gains one clause: the 205-subject identity protocol regenerates cell for
  cell in the repository, and it is not in the paper's body.

`docs/paper.pdf` is the new render. Checked in its text layer rather than assumed: the string
"Untouched, control-adjusted" is present in the new PDF and absent from the old one.

**One doc line follows from the new rows.** `docs/data-availability.md` said a reader with the
discs alone cannot rebuild Table 2; it now also records that the mirror route has been taken,
naming `feat.py` and `exp2.py` and the three rows it reproduces.

## 36. Table 2 and the identity work as their own experiment directory

`experiments/14_table2_and_identity/` holds two delivered packages, kept in the folders
they arrived in, with their separation intact: `table2_oasis/` is a regeneration and
`identity_oasis/` is a regeneration of the delivered 06 protocol plus a reconstruction of
I01-I05. The directory README states which is which before anything else, because the two
kinds of result must not be read as one.

**Table 2.** Ten of the twelve cells are adoption shares and all ten reproduce to three
decimals from the mirror's own volumes; the MLP's control-adjusted movement comes back at
+0.954 [+0.927, +0.979] against a published +0.935 [+0.903, +0.962], each estimate inside
the other's interval. T04 therefore stays `quoted`, and the claim table says so.

**Identity.** The delivered 06 protocol reproduces cell for cell: 204/205 on four readouts,
32/205 on 5-NN, the single failure 0330 matching 0345 with its own identity ranked 110th,
and the deranged control at 0/205. I01-I05 are a reconstruction with a 40-cell sweep of the
four undocumented choices, and no cell of it reaches the published pattern, so those rows
are uncheckable from the record rather than contradicted.

**The claim table revision that came with them** changes five notes and nothing else: I01
to I05 now carry the sweep's verdict, the row count is unchanged at 129, and the split is
unchanged at 60 regenerated and 51 quoted. `docs/claim-table.md` is regenerated from the
CSV by the same mapping as before, and the delivered rendered page was checked against it
byte for byte before that.

**One disagreement between the two delivered things, flagged and not edited.** The I03 and
I04 notes say the brain-only mask "moves nothing beyond about 0.02 either way". That is
true of the one-scan gallery cells and false of the four-scan cells, where the shipped
`identity_sweep.csv` puts the same comparison at 0.12 for 1-NN and 0.23 for the MLP, making
the mask the largest single lever there. The directory README states the numbers the CSV
supports and names the mismatch; the note itself is delivered text and is left as it
arrived. The same README corrects nothing else in the package's prose.

**The N32 check ships.** `table2_oasis/n32_check.py` execs `exp2.py` unmodified and prints
the untouched-group movement under the unrelated-swap arm for the main run and its positive
control, which is the one-command answer to the contradiction entry 34 records. Its
docstring predates that entry: it calls what it prints "the quantity definitions.md names
for the untouched subjects", and `definitions.md` now names four untouched-group quantities.
What the script prints is the unrelated-arm term, the control subtracted from spillover, not
spillover and not the fifth column. The directory README says so in the same place a reader
meets the script, and the script's own prose is unedited.

**Path normalisation.** Eleven substitutions, all of them a path literal and nothing else,
recorded in `runs/path-normalisation.tsv`: `feat.py` and `exp2.py` in
`table2_oasis/regenerate.sh`; the run root, the `exp2.py` source and the output path in
`n32_check.py`; the run, panel and manifest paths in `identity_2afc.py` and
`identity_sweep.py`; and the panel default in `identity_oasis/regenerate.sh`. Three new
directories join the one data root, listed in `src/oasis_audit/paths.py` and `README.md`:
`<root>/official_mlp` (the 205-panel array, built by 11), `<root>/table2` and
`<root>/identity`.

**Nothing per-person ships, and none was delivered.** The run folders behind both packages
hold `scores_per_subject.csv`, `label_swaps.csv`, `split_manifest.csv`, the 796 panel
feature arrays and the 160 reliability arrays; none of those is in the tree, each folder's
`checksums.sha256` names only what shipped, and `docs/withheld.md` carries the statement.

## 37. The I-row notes corrected to the sweep's own numbers

Three claim-row notes changed and nothing else: 129 rows, 60 regenerated and 51 quoted
unchanged, no estimate, interval or status touched.

- **I03 and I04** carried "the brain-only mask moves nothing beyond about 0.02 either way",
  which held only for the one-scan gallery cells. They now say the mask moves nothing beyond
  about 0.02 with a one-scan gallery and up to 0.12 for 1-NN and 0.23 for the MLP with four
  scans, where it is the largest lever and still leaves the best cell at 0.84, short of
  1.000.
- **I01** read a four-scan 1-NN range of 0.70 to 0.82; the shipped `identity_sweep.csv` has
  0.70 to 0.85, and the note now says so.

The direction of the correction is worth recording: the sweep table in
`experiments/14_table2_and_identity/` was right and the note was wrong, so the table stays
exactly as delivered and the note moved. The directory README's wording note now points at
this entry instead of flagging a live disagreement, and entry 36's paragraph about that
disagreement stands as the record of how it was found.

## 38. The Route A smoothing test as its own experiment directory

`experiments/15_routeA_smoothing/` holds the run: pre-registration, run README, four
scripts, two hash lists, the log and the run's checksums. Nine files of fourteen ship.

**What the directory says the run establishes**, in its own words and not softer: on
untouched people, with AUROC and transfer produced by one script in one run and the
tolerance fixed at 09:00 before any number, the readout's AUROC and its transfer are
preserved under Gaussian smoothing out to 4 mm in both representations and both kernel
dimensionalities, and at every sigma in the grid both gaps stay inside the pre-registered
band of plus or minus 0.02 (AUROC) and plus or minus 0.05 (transfer). So the chain is
using coarse structure rather than fine detail.

One number in the summary that came with the package does not survive the log, and the
directory README states the log's version: the AUROC gap never leaves minus 0.013 to plus
0.015, but the transfer gap reaches plus 0.027 in the 3D full arm at 4 mm, so "the gap
never leaves plus or minus 0.015" holds for AUROC and not for transfer. Both gaps stay
inside the pre-registered band, which is the claim the test was built to make.

**The three limits travel with it, in the README and not only in the paper.** Sigma is not
identified: the fit lands on the grid edge in three of four arms, so the grid was not
extended and the fit gives no answer. The producer's code implements one clause of its own
pre-registered rule with the sign reversed, so two arms read "smoothing explains the
readout" as computed and all four are inconclusive read against the wording; both readings
are reported. And the smoothing arm shares the model's architecture, so the test cannot
carry a claim that a smoothing-only classifier reproduces the model.

**Five files are withheld** on the same rule as everywhere else: `out/smoothing.json`
(per-person held-out scores and their labels for every sigma, representation and mode),
`out/folds_smoothing.csv` (one row per subject with the CDR label and the role), the
162-person panel manifest with a diagnosis on every row, the parsed CDR column, and the
OASIS clinical workbook, which the agreement does not allow to be redistributed. The log
keeps every sigma row and all four verdicts in the tree, `out/checksums.sha256` ships
unmodified naming all fourteen, and `docs/withheld.md` records the set.

**Path normalisation.** The scripts carried absolute run paths as environment-variable
defaults. Eight literals became `OASIS_AUDIT_DATA_ROOT` paths (`<root>/smoothing/...`) and
two became paths inside this directory's own `inputs/`; the substitutions are in
`runs/path-normalisation.tsv`. No expression, seed, sigma, threshold or hyperparameter was
touched, and `<root>/smoothing` joins the layout list in `paths.py` and `README.md`.

**Regeneration is not yet verified end to end.** The checksum half of
`code/regenerate_smoothing.sh` was exercised on the producer's machine; the full
empty-directory pass is running and the README carries a line saying so, to be replaced
with the result when it lands.

## 39. The smoothing JSON ships as an aggregate redaction, and the bound is stated wide

Entry 38 left `out/smoothing.json` out of the tree because it carries per-person held-out
scores and their labels. That left the directory's numbers uncheckable in place, so the
file now ships as `out/smoothing_aggregate.json`: the delivered JSON with three keys
removed, `p_untouched`, `y_untouched` and `m_untouched`, each 36 times, once per sigma,
representation and mode. Nothing else is touched and no value is rounded; the per-sigma
fitted-half and untouched-half AUROC and transfer, the population counts, the grid, the
tolerances and the four `verdicts` blocks with their paired intervals are the delivered
values.

Both hashes are recorded in the directory README, with the one-line command that rebuilds
the redaction from the delivered file, so a reader can see it is a redaction rather than
the original: `cc00f1a3...3d140` for the delivered file, `9937b969...f4d02` for the
redaction that ships. `out/checksums.sha256` still ships unmodified and names all fourteen
delivered files, so `sha256sum -c` reports six unchanged, three normalised scripts and five
missing, which the README now spells out line by line instead of summarising.

**The tolerance sentence is corrected in the tree and the wide version is the one used.**
Plus or minus 0.02 on AUROC and plus or minus 0.05 on transfer, both pre-registered, are
the bounds; plus or minus 0.015 holds on AUROC only. The AUROC gap runs minus 0.013 to plus
0.015 across the grid, the transfer gap runs minus 0.009 to plus 0.027, and the README now
says both rather than the narrower figure.

**One line added for the other direction, because it is the stronger claim.** The gap is
already zero at the smallest sigma: at 0.5 mm every arm sits within 0.004 of the model on
both outcomes, and the largest departure anywhere on the grid, the 3D full arm's transfer
at 4 mm, is plus 0.027 against a band of 0.05. So the grid contains no width at which the
smoothed chain is meaningfully worse or better than the model, which is what makes this a
negative result about smoothing rather than an unidentified parameter.

## 40. The blur unit, recorded where the code already decides it

`experiments/04_smoothing_tolerance/README.md` gave the blur grid as 0, 4 and 6 and never
said what sigma counted in, which is the same gap the paper has. The README now records
what the code does: `analyze.py:50` applies `gaussian_filter(v, blur, mode='nearest')`
inside `downsample()`, on the volume as built at 24 cubed (`extract.py:26`, `analyze.py:29`),
with no spacing passed or divided out. Sigma is in voxels of the 24-cubed representation,
one voxel being a twenty-fourth of that representation's in-plane field: the whole frame for
`full`, the acquisition crop for `interior`, a 2.6r window for `aligned`. So sigma 4 is one
sixth of the frame width.

The millimetre figures are marked as an estimate from the resize geometry rather than a
recorded value, because the tree records no frame size and 04 stores no spacing: about 10.7
to 13.3 mm per voxel for `full` at a 256-pixel frame, sigma 4 near 43 to 53 mm, and 6 to 8
mm per voxel for the crops, sigma 4 near 25 to 32 mm. The README says in as many words that
nobody should quote those as measurements.

Nothing else changed: no code, no number, no claim row. The point of the entry is that the
unit is now stated where a reader meets the grid, so the paper's sigma 4 can be compared
with the 4 mm of the Route A smoothing test (entry 38) instead of being read as the same
width.

## 41. The paper states sigma's unit and points at the smoothing test

The write-up source and PDF were swapped in whole. Section 4 now says what sigma is counted
in: voxels of the 24-cubed grid, one about a twenty-fourth of the in-plane field of view, of
order ten millimetres full-frame, so sigma 4 is tens of millimetres and not the few the
paper's later paragraph compares it with. The millimetre figure is given as an order, which
is how entry 40 records it in `04_smoothing_tolerance`'s README, so the paper and the
directory now say the same thing in the same form and neither quotes it as a measurement.

The end of the smoothing passage now names the pre-registered test in the repository: the cue
is preserved under blur out to 4 mm, an order of magnitude below sigma 4 here, with the gap to
the model inside its band throughout, and bands and limits on that page. That closes the
comparison entry 38 and entry 40 were written for.

Two smaller edits came with the same revision and are recorded here because they touch the
construction record: the section 5 sentence now reads "removable by heavy smoothing", and the
construction record's wording is tightened in two cells ("centroid" for "nearest centroid",
and the unrecorded clauses). No number moved.

No claim row changed: 129 rows, 60 regenerated and 51 quoted, as before. The PDF is the new
render, checked in its text layer rather than assumed: the unit sentence, "tens of
millimetres", and the sentence naming the pre-registered test all appear in it, across four
pages.


## 42. The paper swapped for the six-page revision, and the 143-row table it was written against

`docs/writeup.md`, `docs/writeup.pdf`, `docs/build.py` and `docs/style.css` are the write-up
agent's files from its commit 98b55af, taken whole. `docs/paper.md` and `docs/paper.pdf` are
deleted rather than kept beside them, because the new write-up supersedes them: it carries the
smoothing section and the reconstruction sweep, which the four-page version did not. No
reference to the old names survives anywhere in the tree outside this file.

Four pieces of machinery moved with the names. `check_coverage.py` defaults to
`docs/writeup.md`; `verify_checksums.py` skips `writeup.pdf` instead of `paper.pdf`, so the
PDF is still outside the checksum set for the reason it always was, that it is a build product;
`.gitignore` drops the `paper.pdf` exception and gains `docs/writeup.html`, the intermediate
`build.py` leaves behind; and the `paper` target now runs `build.py` and wkhtmltopdf into
`docs/build/writeup-rebuilt.pdf`, replacing the pandoc invocation that built the old file.

The README carries the four items from the delivery's `README_INSERT.md`. Item 3's paragraph,
the one about what a reader should do when `make` stops for the missing predictions file, sits
at the end of the repository-layout section where the old note about the PDF being
authoritative stood. The insert placed it before a paragraph beginning "Consequence, stated
plainly", which this README does not contain; that sentence lives in `docs/pipeline.md`. The
subject is the same one the old note covered, so that is where it went, and the wording is the
insert's, not mine.

`check_coverage.py` now ignores numbers that belong to a citation. It blanks DOI strings, a
`volume(issue):pages` reference and the year that follows one, before the body is tokenised,
because no claim row should ever carry `41598` out of `10.1038/s41598-026-77108-1`. Measured
before and after: exactly five spans are masked, in the three reference strings and two
DOI-bearing sentences, and no other token in the file changes. The check went from 26
uncovered tokens to 18, and the eight that went are the DOI and page fragments.

`claim_table.csv` and `docs/claim-table.md` are the same commit's 143-row table, replacing the
129-row one this tree held. Fourteen rows are new: C08-C13 for the reconstruction sweep,
V07-V09 for the smoothing run, X04-X08 for the published sources the paper cites. None is
removed. Four intervals are corrected: C04 to 0.255-0.323, L04 to 0.254-0.303, L06 to
0.573-0.717 and L08 to 0.287-0.327. The first two are the ones printed in the paper's Table 1,
which is the independent check on the swap: the PDF and the table now state the same two
intervals, 0.277 [0.254, 0.303] and 0.285 [0.255, 0.323]. The table now reads 69 regenerated,
48 quoted, 9 derived, 6 cohort, 1 summary, 2 scope and 8 citation, and the counts in
`README.md` and `docs/pipeline.md` are updated to those figures rather than left at the old
ones.

The thirteen numbers that had no row under the older table are the smoothing readings and the
sweep range. I checked the smoothing ones against the file the tree already ships rather than
taking the table's word for them: `experiments/15_routeA_smoothing/out/smoothing_aggregate.json`
carries 1.25 mm rows by 1.00 mm columns, the four pairs (0.6221 against 0.6221, 0.452 against
0.449, 0.6117 against 0.6119, 0.418 against 0.415), the gaps 0.0121, 0.0218, 0.0002 and
0.0001, the bound 0.0382, and sigma 3.5 mm in the fourth arm with the other three at the 0.5 mm
edge. The rows are regenerated in this repository, not quoted.

C09-C12 stay `quoted`, as the delivery had them. The reconstruction sweep is not in this
repository: no file here holds 51 constructions, and the string `48.7` appears only in the
paper. The delivery flagged that these could be flipped if the tree held the run, and it does
not. One consequence is recorded here rather than fixed: the construction record's row for the
from-scratch CNN arm (line 379 of `docs/writeup.md`) ends "the sweep is in the repository", and
in this repository it is not. That sentence is the paper's, and correcting it means either
shipping the sweep or editing the paper, so it is left standing and named here.

N01 is the one regenerated row whose source is not a file in the tree: it is the Kaggle starter
notebook's own `make_splits`, run at its own seed on the export's verified per-class slice
counts. Both are inputs under the data root, which is where the paper says the notebook ships,
so the row regenerates against data a reader downloads rather than against anything committed.

The PDF was checked in its own text layer before the commit, not assumed from the markdown: six
pages, text bounding box x 57.000 to 537.248 on a 595-point A4 page, and Table 1 carrying
0.277 [0.254, 0.303] and 0.285 [0.255, 0.323]. A rebuild from `docs/writeup.md` through
`build.py` reproduces the same extracted text, md5 ac7d339e2573b5976216f0269b995ebd; the
committed PDF's bytes differ from the rebuild's, which is expected and is why the text digest
rather than the file digest is the check.

`make check` on the committed tree: 143 rows, 0 distinct numeric tokens with no row, 332 files
verified against `runs/checksums.sha256`. `make test` passes. Both were re-run on a fresh
extract of the commit, not only in the working tree.

## 43. The reconstruction sweep ships, and C08-C12 move from quoted to regenerated

The 51-construction CNN sweep arrived as a self-contained package and ships here as
`experiments/16_cnn_reconstruction_sweep/`. It is what the paper's construction record and
claim rows C08-C12 stand on: fold population, torch seed, training budget, capacity and
aggregation, 51 constructions, every one reported rather than selected.

Shipped: the run owner's own documents (`README_RUN.md`, `RUNBOOK.md`, `SWEEP.md`), his scripts
in `code/` (16 files, including the scoring and comparison code), `regenerate.sh`,
`commands.sh`, `inputs.sha256`, the package's `checksums.sha256`, and the thirteen aggregate
files in `results/`, among them `all_combinations.csv`, one row per construction. Two files are
mine rather than his: `README.md`, because every experiment directory in this tree carries one,
and `run_spec.json`, because `scripts/check_run_specs.py` requires it and a reader rebuilding
this arm needs the fields it holds. Both are labelled here so the run owner's files stay
distinguishable from mine.

Not shipped: `predictions/`, 6.2 MB of the package's 6.4 MB. It holds the per-fit arrays the
scoring reads (`slices/run1.npz`, `slices/sweep.npz`, `slices/capacity.npz`,
`slices/manifest.csv`), 30 per-fit subject-level probability files in `run2/`, and two per-slice
exports, `run1_slice_predictions.csv.gz`
(`7a4eb1e497cee0338fa48ec644f64e3d7600c9bc5dbbbc2c0e84ab43446de406`, 45,344 rows with subject,
path, true label and predicted label) and `run1_subject_predictions.csv`
(`236a20006c3fc9249df747948db6a7caa1a164669f0180d2cf3c9fa79c201c14`). Those are per-subject
probability vectors keyed to OASIS subject IDs with the true label attached, which is
identifiable clinical data joined to a diagnosis, and section 7's rule excludes them: no data,
no derived arrays, no per-subject predictions, for any dataset. They stay in the run archive.
`HELD_IN_RUN_ARCHIVE.sha256` lists all 36 held files with the hashes they had as delivered, so
the omission is named rather than discovered; it is a record, not a check, and the package's
own `checksums.sha256` names the same files, so `sha256sum -c` against either reports them
missing and that is the correct answer.

One edit inside the run owner's `README_RUN.md`: the `predictions/` line is gone from its
"What is here" list and a section says what is held and why. Nothing else in his three
documents changed. `RUNBOOK.md` still names `predictions/run1_slice_predictions.csv.gz` where
it describes the export; that path is now the archive's, and the new section in `README_RUN.md`
says so.

`regenerate.sh` rebuilds every table in `results/` from the public Kaggle export and refuses
any file whose sha256 is not `441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0`.
The copy here differs from the run owner's by dropping `manifest/` and the one line that
referenced it. When this section was first written the script had not been executed; it has
been since, and section 44 records that run. Re-scoring with `REFIT=0` needs the held arrays;
the shipped `results/` tables are the ones the rows cite.

C08, C09, C10, C11 and C12 move from `quoted` to `regenerated`, each with the source now named
as `results/all_combinations.csv` and a note saying when and on what evidence it moved. I
checked the four numbers rather than taking the delivery's summary: 51 rows; accuracy inflation
positive in all 51, 0.0317 to 0.4870; grouped accuracy 0.4323 to 0.7233, so never reaching the
published 0.775; exactly one construction at the published balanced-accuracy inflation, 0.2858,
which is capacity 16-32-64-128 with mean softmax at three epochs. The three cells C12 names
check out as well: 0.7723 slice-random subject accuracy at two epochs with majority vote,
0.0317 accuracy inflation at two epochs with mean logits, and the 0.2858 above. The table now
reads 74 regenerated, 43 quoted, 9 derived, 6 cohort, 1 summary, 2 scope and 8 citation, and
`README.md` and `docs/pipeline.md` carry those counts.

`docs/claim-table.md` is regenerated from `claim_table.csv` by the same render the delivery
used: id, where, cohort, outcome, estimate in bold, interval, source, kind, under the same
eight-line legend. Checked before using it, by regenerating the delivered pair from the
delivered table and diffing: byte-identical. Only the five rows above differ from the previous
render.

The paper is the write-up agent's rebuild at its commit c017597. Its construction row for the
from-scratch CNN arm now ends "grouped cells regenerate; slice-random predictions not retained;
the 51-construction sweep ships with the reconstruction package in this repository", which is
true of this tree now that the package ships. The PDF was checked in its text layer: six pages
on A4, text box x 57.000 to 537.248, Table 1 carrying 0.277 [0.254, 0.303] and 0.285
[0.255, 0.323], md5 e55a5e6e81e35ca5111742dc9c2c2c94.

`make check` on the committed tree: 143 rows, 0 distinct numeric tokens with no row, every
file verified against `runs/checksums.sha256`. `make test` passes. Both were re-run on a fresh
extract of the commit.

## 44. The sweep corrected to two constructions, and the script's own run

The paper is the write-up agent's rebuild at its commit 073483a, and the claim table is the one
delivered with it. Two things were wrong in what this repository said before, and both are his
corrections rather than mine.

The sweep README said exactly one construction reaches or exceeds the published balanced-accuracy
inflation of 28.2 points. That was wrong: `results/all_combinations.csv` has two, both at
capacity 16-32-64-128 with three epochs, mean softmax at 0.2858 with accuracy inflation 0.4495
and mean logits at 0.3418 with accuracy inflation 0.4870, which is the largest accuracy
inflation in the sweep. Both sit at grouped accuracy 0.4323, the sweep's minimum. The paper's
construction record now says that, claim row C11's estimate now reads two and its note records
that the earlier wording was wrong, and the reissued package README carries the correction and
says so itself. The table arrived reworded, so nothing in this section is my wording of a
number.

`README_RUN.md` is the reissued copy, swapped whole, and then two tree-specific edits re-applied
on top, because his copy is written for the full package and not for this repository. Those two
edits are: the `predictions/` line is out of the "What is here" list, and the section on what is
held in the run archive is back in, with the same two hashes. Everything else in that file is
his text, including the two-construction paragraph and the provenance paragraph below. The
boundary matters, so it is stated: his sentences and this repository's edits share one file, and
this section is the record of which is which.

The provenance paragraph in that file is his account of the run: `regenerate.sh` has since been
run end to end from this subset, from an empty directory against the verified export, exit 0 in
65.8 seconds, 51 rows rebuilt, subject-level maximum absolute difference 0.00e+00 against
`results/all_combinations.csv`, and slice-level 3.00e-04, inside the documented float16
tolerance.

What is not yet in this commit, and is deliberately not claimed by it: the run's own stdout and
the regenerated `run1_cells.json`, which together carry the quoted output and the note on why
the two regenerated export hashes differ from the ones this tree holds. Those arrive next and
will be recorded here in a following section. Until then this repository has the run owner's
summary of the run and not the run's output, and it says so rather than implying the stronger
thing.

`docs/claim-table.md` is regenerated from the new `claim_table.csv` by the same render as
before, checked the same way: the delivered pair regenerates byte-identically. The counts are
unchanged at 74 regenerated, 43 quoted, 9 derived, 6 cohort, 1 summary, 2 scope and 8 citation,
because C11 changed wording and not kind.

`make check` on this tree: 143 rows, 0 distinct numeric tokens with no row, every file verified
against `runs/checksums.sha256`. `make test` passes.

## 45. The script's own run, quoted, and why two export hashes move

The run happened outside this environment, in one execution, and its output is the record.
Three artefacts came with it and each one hashes to what it was sent with:

| artefact | sha256 |
| --- | --- |
| the complete stdout and stderr of `OASIS_ZIP` with `REFIT=0` | `f901d5ec80cc6059723f92580358d36a021a9790d91c2401ad8cd7e68c9da542` |
| the regenerated `results/run1_cells.json` | `56c28b5079f577f28276e193a782f15a78779e9d3626b43c98b0ec38c85313fc` |
| the regenerated `results/all_combinations.csv` | `cfdf839e74c268b2ff36813d27984ab9f5f8c922275a42aa8a214a3251297b90` |

The command, as `regenerate.sh` documents it, with `REFIT` unset so the default path ran:

    OASIS_ZIP=/downloads/imagesoasis.zip ./regenerate.sh /tmp/regen-sweep

Quoted from that stdout, not summarised from it:

```
== input: /downloads/imagesoasis.zip
-rw-r--r-- 1 sandbox sandbox 1322017985 Dec 12 14:33 /downloads/imagesoasis.zip
   sha256 ok, 1,322,017,985 bytes expected
== fresh directory: /tmp/regen-sweep
== rebuild the derived arrays from the zip
{"slices": 86437, "subjects": 347, "class_slices": [67222, 13725, 5002, 488], "class_subjects": [266, 58, 21, 2], "series": 1417}
decode complete: 22672 images in 19s total; mean 41.86 std 42.05
== compare against the shipped tables
rows 51; subject-level max abs difference 0.00e+00 over 4 columns
slice-level max abs difference 3.00e-04 over 4 columns (float16 exports, tolerance 1e-3)
PASS: tables reproduce
real	1m0.085s
user	0m57.889s
sys	0m0.974s
```

The input hash line is the one the script enforces: 1,322,017,985 bytes and
`441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0`, and it refuses anything
else. The derived arrays it rebuilds are 86,437 slices over 347 subjects in 1,417 series, with
the per-class slice counts 67,222 / 13,725 / 5,002 / 488 and the subject counts 266 / 58 / 21 /
2, and 22,672 images decoded from the quarter sample.

Read against the shipped tables, the comparison is: 0 of 204 subject-level printed values
differ; 63 of 204 slice-level printed values differ, none by more than 3.00e-04, inside the
1e-3 float16 tolerance; and one per-class predicted count differs by a single subject, at
population `sample`, seed 7, three epochs, capacity 16-32-64, majority vote, where `very_mild`
63 becomes 64 and `mild` 26 becomes 25 with accuracy identical at 0.8703. That last one is a
float16 rounding flip between two adjacent classes that leaves the subject right, and it sits
outside the four columns per level that the script compares, which is why the script reports a
clean subject level and says nothing about the count dicts.

`results/run1_cells.json` differs from the shipped copy in eleven fields. Nine are the `.npz`
input hashes, which move because `np.savez_compressed` writes a fresh archive every run. The
other two are the export hashes, and they are not drift. `slice_export_sha256` hashes a gzip
file that pandas writes, and the gzip header carries the write time, so the bytes change on
every run even when the rows do not: two runs gave `e8f0b95c` and then `3f20d8f9` for that
reason alone, and the decompressed content is 6,596,803 bytes against 6,596,800 shipped because
the rows come from float16 arrays restored to float32 and formatted at six decimals.
`subject_export_sha256` hashes an uncompressed CSV, so it is stable across runs and both runs
printed `c1569b30`; it differs from the shipped `236a2000` only because the probabilities are
the float16 copies restored to float32 at six decimals rather than the run owner's original
float32 arrays. Both fields therefore identify the files the regenerating run wrote and not the
shipped copies, and the shipped exports remain `7a4eb1e4` and `236a2000`.

`REFIT=1` is not feasible here and is recorded as such rather than left to be discovered: no
torch installed, 1 vCPU and about 2 GB of RAM, about four hours for the 165 fits on one CPU,
and the sandbox terminates a process when the shell call that started it returns. `REFIT=0` is
the reproducible path, and it is now demonstrated rather than asserted.

The same record, in the same words, is in the sweep README, so a reader who opens the directory
before this file sees it too. Section 44 said the run's output would follow; this is it, and
nothing in section 44 is left standing that this section contradicts.

## 46. ON-Harmony, shipped at the line the precedent draws

A new arm arrived and ships as `experiments/17_onharmony_cross_scanner/`. It re-runs the frozen
`08_onharmony` pipeline on a fresh download of OpenNeuro ds004712 v2.0.1 and gets the published
table back to the digit, cross-scanner 1-NN 0.5292 at n=20 against chance 0.05, which is the
check that the pipeline here is the frozen one. On top of that it adds one readout, ordered
scanner pairs scored by same-person against different-person cosine in the same frozen feature
space.

Shipped: the run owner's `README_RUN.md`, `commands.sh`, `environment.txt`, `inputs_sha256.txt`
covering all 165 volumes and 165 sidecars, `manifest_sessions.csv`, `analysis.log`, the package's
`checksums.sha256`, the seven scripts including the frozen three, and `results.json` and
`pair_sim.json`. Two files are mine rather than his, for the same reasons as in section 43: a
`README.md`, because every experiment directory carries one, and a `run_spec.json`, because
`scripts/check_run_specs.py` requires it.

Held in the run archive: `predictions.csv`
(`1e0e69c1953a415fa1f3ea2c3346d85362a70c68500dae87d6cfad0d93343669`, 1,080 rows, one per person
per gallery and query session with the predicted match, whether it was correct and the rank of
the true match) and `predictions_repeats.csv`
(`0ab6dc194592efc6d41741a0f724c7f5d6b97a33f0fa63dadd9d1dabcd0a3d86`, 315 rows).
`HELD_IN_RUN_ARCHIVE.sha256` names both, and the package's own `checksums.sha256` names them
too, so `sha256sum -c` reports those two missing. That is the record of what is held, not a
corrupt package.

The line is where `07_dallas` drew it: per-person rates and cosine summaries ship, per-query
match predictions and ranks do not. `results.json` and `pair_sim.json` carry the per-person
rates the README reports, and they stay in for that reason.

Why this is worth writing down rather than leaving as a judgement a reader has to infer. The
argument for shipping everything here is real and it is not the one that applied to the sweep:
ds004712 is CC0, no clinical label is attached to anything in it, and which public subject
attended which scanner session is in the dataset itself. So the held files disclose nothing a
reader cannot get from OpenNeuro. They are held anyway, because a rule that reads no per-subject
predictions and then makes an exception for whichever arm happens to be permissive is worth less
than the files it releases, and this paper exists partly to say what an audit has to hold itself
to. `08_onharmony`, this arm's predecessor, ships neither the predictions nor `results.json`;
the difference here is only that the summaries carry the numbers the arm reports, not that the
rule moved.

Two things in the run owner's account are recorded rather than restated, because a reader will
trip over both otherwise. `scripts/register3_resumable.py` is the frozen `register3.py` with two
execution changes only, temporary-name-then-rename and a wall-clock budget that stops between
volumes, the registration itself untouched. And the frozen PCA is fitted on the gallery rows;
fitted on all 165 volumes instead the cross-scanner contrast is 0.000 and the AUC 0.505, with
both variants in `pair_sim.json`.

Regeneration needs no account and no archive, unlike section 45's sweep: the bucket at
`https://s3.amazonaws.com/openneuro.org/ds004712/` is public, the downloader's paths are in
`commands.sh`, and the whole route is download, extract, register, analyse, pair readout.

`run_spec.json` names H01 to H08, the rows the write-up agent's table carries for this arm, and
they are regenerated against `results.json` and `pair_sim.json` from the moment that table
arrived with the paper. Section 47 records the swap and the one change to the coverage check
that came with it.

## 47. The table with the ON-Harmony rows, and the identifier skip beside the DOI one

`claim_table.csv` and `docs/claim-table.md` are the table from the write-up agent's commit
e4d6652, and the paper in `docs/` is that commit's. 151 rows: 81 regenerated, 43 quoted, 9
derived, 8 citation, 7 cohort, 2 scope and 1 summary. The render is the same one as before and
was checked the same way, by regenerating the delivered pair from the delivered table and
diffing to zero.

The ON-Harmony group lands as H01 to H08. H01 is the cohort definition, 20 participants and 165
T1w volumes at eight scanner instances, and it is the only row in the group that is not
regenerated. H02 to H08 are regenerated against the files this repository now ships, each row
naming its own source: `results.json` for the rank-1 and same-scanner cells and the vendor
groups, `pair_sim.json` for the cosine contrast, the AUCs and the gallery-fit sensitivity, and
`README_RUN.md` for the confounding statement, which is a reading of the design rather than a
number.

`scripts/check_coverage.py` also learned one identifier class. It blanks `\bds\d{6}\b`, an
OpenNeuro accession, in the same masking block as the DOI and volume:pages patterns, with a
comment saying what it matches and why: `ds004712` names a dataset, and a claim row asserting
its digits would be nonsense rather than a claim. Measured on the paper in this tree, the mask
drops 004712 and 004856 and nothing else, and adds no token. 004856 is the Dallas accession in
the same body text and goes for the same reason.

The row wins if a row ever carries an accession: the table as delivered carries none, in either
accession, so the pattern stays. That is the test to repeat if this check is ever widened again,
because the difference between teaching the checker about identifiers and quietly lowering the
bar is a row that should have existed and did not.

`make check` on this tree: 151 rows, 0 distinct numeric tokens with no row, 375 files verified
against `runs/checksums.sha256`, 17 experiment directories all carrying a spec. `make test`
passes.

## 48. Four README visuals, the interactive, and the withheld page brought up to date

The root README now opens with a "Four things to look at" section, and the four visuals behind it
are committed: `docs/figures/fig1_split_and_cells`, `fig2_sweep_accuracy`, `fig3_wrong_label` and
`fig4_trace`, each as `.png` and `.svg`. The interactive is `docs/interactive/vote_trace.html`,
self-contained with its data embedded, and the same data sits beside it in `vote_trace.json`. The
block is the write-up agent's, applied in its words.

Two things about it are deviations and are named rather than smoothed over. Three files the block
refers to were not delivered with the rest: `fig2_sweep_paired.png`, `fig2_sweep_balanced.png` and
the still `vote_trace_k1.png`. Rather than link to files that do not exist, the block's two links
and that one image are left out, and the sentence around them goes with them; the README says
nothing about those panels until they arrive. And one sentence is added, not his: the sweep's own
table in this repository is `experiments/16_cnn_reconstruction_sweep/results/all_combinations.csv`,
while `fig2_sweep_accuracy`'s canvas footer names the write-up agent's path for the same file,
`experiments/02_accuracy_cancellation/sweep/all_combinations.csv`, which does not exist here. The
added sentence says so, so a reader who reads the footer and greps for it is not sent to nothing.
The block carried no note about OASIS redistribution, so nothing was dropped for that reason.

The visuals were checked at full size rather than trusted, and against the table rather than
against the message that carried them. `fig1` shows 0.859 [0.821, 0.896], 0.606 [0.441, 0.771],
0.755 [0.712, 0.801] and 0.277 [0.254, 0.303], which are L01 to L04, and the retired L04 interval
0.254-0.385 appears nowhere in it. `fig3` shows the five readouts at 1.000, 0.935, 0.417, 0.406 and
0.391 with adoptions 1.000/0.000, 0.985/0.040, 0.738/0.200, 0.800/0.213 and 0.754/0.227, which are
N15 to N19. `fig4` shows 0.859 against 0.755 with +10.4, and 0.772 against 0.775 with -0.3, which
are L01, L03, L10, C01, C03 and C06, and the predictions hash it prints, 3c31134d9af95edd…, is the
one in `runs/provenance/table1_four_cells.json`. `fig2` states 51 rows and +3.2 to +48.7 points,
which are C09 to C11.

`docs/figures/README.md` said no figure file is committed. That is now true only of the paper's
own figures, so it says both: the four README visuals are here, their drawing scripts are the
write-up agent's and are not in this tree, and each canvas names the rows and files it was drawn
from so the numbers can be checked even though the drawing cannot be reproduced. The rule that a
figure checked in can drift from the code that drew it is kept where it still applies, for the
paper's figures, which stay uncommitted.

`docs/withheld.md` was audited against the 151-row table, every claim id it names, and updated
rather than retired, because all but two of its statements were still true and the page is pointed
at by the root README and by `experiments/02_accuracy_cancellation/README.md`. What changed:

- Its opening rule said nothing it lists appears in `claim_table.csv`. The section on runs whose
  code was never delivered lists rows that do exist, by design, so the opening now names that
  section as the exception instead of contradicting it four paragraphs later.
- The CNN arm's paragraph said the arm was under reconstruction and that no verdict on the rebuild
  appeared in the write-up or on the page. The sweep has since run and ships in
  `experiments/16_cnn_reconstruction_sweep/`, C08-C12 are `regenerated` against it, and the paper
  reports that no construction reproduces the pair. The paragraph now says that and keeps what is
  still true: the earlier arm's four cells and its McNemar stay quoted.
- The per-arm list gained the two arms that are newer than it, the 51-construction sweep and
  ON-Harmony, with the rows and the files each regenerates against, so the list the paper's
  production note points at still covers every arm.
- The matched-exposure sentence said E01 to E04 sat in the same position as the runs with no
  delivered code. Their rows are `regenerated`, from shipped outputs that reproduce them across 30
  fits, so the sentence now says that what is reconstructed there is the code and not the numbers.

Every other claim id the page names matches its row's kind today: C01, C02, C05, C06, C07, F10 and
I01 to I05 quoted, C03 and C04 regenerated, D02-D12, D14-D18, D20 and D21 regenerated with D01
cohort, D13 scope and D19 citation, L01-L08, L10 and L11 regenerated, O01-O05 quoted and O06-O12
regenerated with O13 derived. Nothing in it needed retiring.

## 49. The sweep's results directory was never committed, and a third copy of the wrong uniqueness claim

Two defects, both found by the figures agent reading the pushed tree rather than the working one.

`.gitignore` has ignored a bare `results/` since the tree was assembled, and the reconstruction
sweep's thirteen aggregate tables live in `experiments/16_cnn_reconstruction_sweep/results/`. So
they were silently dropped by every `git add`, and the commit that shipped the sweep carried 26
files where it should have carried 39. The paper's construction record says the 51-construction
sweep ships with the reconstruction package in this repository, and until this section it did
not: `results/all_combinations.csv` was not in the tree at HEAD, and claim rows C08-C12 named a
file that was not there. The file itself was authentic and unchanged all along, sha256
`bb8547dd6439de4775433c495bdac674e133da6e5bb688f776e73b3f79d2bdf7`, the same hash the package's
own `checksums.sha256` records for it.

The fix is a negation by full path rather than a change to the general rule:

    !experiments/16_cnn_reconstruction_sweep/results/
    !experiments/16_cnn_reconstruction_sweep/results/**

with a comment saying why, and that comment names the earlier instance of the same mistake: a
bare `wrong_label/` once swallowed `14_table2_and_identity/table2_oasis/wrong_label/out/`. The
rule that outputs are not committed stays for every other directory, and this is the only
`results/` directory in the tree, so nothing else moves. All thirteen tables are committed now,
and `results/` is the only directory the exception covers.

The same false uniqueness claim the write-up agent corrected in the paper, in claim row C11 and in
the reissued package README had a third copy in this tree: the sweep directory's own `README.md`,
which I wrote before the correction arrived, still said "exactly one construction at the published
balanced-accuracy inflation, 0.2858". It now says two, at 0.2858 with accuracy inflation 0.4495
and at 0.3418 with 0.4870, both at capacity 16-32-64-128 with three epochs and both at grouped
accuracy 0.4323, which is what the table says and what C11 says. Three places, one claim, and the
lesson recorded here is that a correction has to be swept for rather than waited for.

Neither defect would have been caught by `make check`: the checksums manifest is written from the
files on disk and walks past `results/` by its own rule, and the README line was prose. The
catch came from fetching the pushed tree and reading it. That is worth recording as the check
this repository does not have, and it is the reason the tree is now read back from the remote
rather than assumed from the working copy.

## 50. The slice-position page, and its table regenerated rather than quoted

`docs/pages/task2-slice-position.md` is the page, with its two canvases at
`docs/figures/fig_pos_curve.png` and `docs/figures/fig_pos_drift.png`. The table they read is
`experiments/16_cnn_reconstruction_sweep/results/position_curve.csv` and the script that writes
it is that experiment's `code/position_table.py`.

The table ships under the rule rather than as an exception to it: 32 rows, one per slice position
and split, with slices, subjects, accuracy, balanced accuracy and mean confidence, and no subject
identifier, no per-slice label and no image. It is the only thing that leaves the archive's
45,344-row per-slice export, which stays out and is hashed in `HELD_IN_RUN_ARCHIVE.sha256`. The
experiment's README says so in its own line, next to the thirteen tables the package delivered.

It is a regeneration, and it was checked as one rather than taken on trust: running
`code/position_table.py` against the archive's `run1_slice_predictions.csv.gz` writes 32 rows
over 45,344 slices and 347 subjects, and the result is byte-identical to the delivered
`position_curve.csv`. The page's numbers were then read back out of the table: grouped accuracy
0.625 at index 104 and 0.716 at 132, a 9.1-point spread; slice-random 0.740 at 100 and 0.805 at
132, 6.4 points; 1,417 slices and 347 subjects at every one of the 16 positions, at a step of 4
across a 61-slice span. All of it matches the page and both canvases.

`.gitignore`'s exception for the visuals was four file names and is now `!docs/figures/*.png`,
because the position canvases are the fifth and sixth and a list of names is the same trap as the
bare `results/` of section 49, one file later. The new `results/position_curve.csv` lands in the
commit through section 49's negation and was confirmed present rather than assumed: `git
ls-tree -r HEAD experiments/16_cnn_reconstruction_sweep/` is the check, and it is run below.

Two things in the page are true of the write-up agent's tree and not of this one, and both are
recorded where a reader meets them instead of here alone.

- The page says the canvas script asserts its inputs: that the table exists, that both splits
  carry the same 16 positions, that every position has the same slice count, and that the step is
  4 across a 61-slice span. That script is `fig_pos.py`, and it is not in this repository. The
  page now says so, and says what a reader can actually run instead: `code/position_table.py`,
  which carries no assertions of its own. I checked that last claim rather than inferring it, by
  reading the script for `assert`, `raise` and `sys.exit`, and there are none; what stands in
  their place is the rerun and the byte-identical diff recorded above.
- `fig_pos_curve` says on its face that it is a schematic and not a scan, and that no patient
  image is shown. `fig_pos_drift` says that the side-by-side it would need is withheld under the
  data-availability rule and that the anatomical check needs the Kaggle JPEG tree and is not
  reproducible from this repository by design, but the word schematic is not on that canvas; the
  page's own text says both stacks are schematic and drawn to no subject's anatomy. Fixing that
  means redrawing the canvas, so it is recorded rather than changed.

`docs/figures/README.md` lists the two new canvases with the others and says that their script is
not in this tree either, so the directory's two rules, committed visuals with uncommitted drawing
code and uncommitted figures with committed drawing code, stay distinguishable.

## 51. The figure scripts, two rebuilt canvases, the shortcut page, and the crossover that cannot run

Every canvas now has its script in the repository, which is the rule this tree works to from
here. `style.py` sits beside each one because each script puts its own directory on `sys.path`
before importing it: five copies of one byte-identical module, not five modules.
`fig_pos.py` went to `experiments/16_cnn_reconstruction_sweep/code/` and `fig_shortcuts.py` to
`experiments/04_smoothing_tolerance/`, as the pages name them; `fig1_split_and_cells.py`,
`fig2_sweep.py` and `fig_leak.py` to `02_accuracy_cancellation`; `fig3_wrong_label.py`,
`fig_mech.py` and `make_vote_trace.py` to `03_wrong_label_adoption`; `fig4_trace.py` to
`01_four_cells`.

`fig_provenance.py` went to `experiments/03_wrong_label_adoption/`, which is where its own
docstring runs it from, rather than to `01_four_cells/` as proposed. The script's own statement of
where it belongs is the better evidence than a proposal written before the file was read, and the
audit page's evidence row, when it arrives, is the thing to check against this.

Two canvases are rebuilt or new. `fig_pos_drift` now says on its face that every panel is a
schematic and that both stacks are drawn to no subject's anatomy, which the earlier copy left to
the page. `fig_shortcut_baselines` plots only the similarity rule at 0.725 and the majority
baseline at 0.707, and names the near-tie and low-confidence rules under "not plotted, because
nothing does". The task-three page refers to a third canvas, `fig_shortcut_sheet.png`, which was
not in the delivery; rather than leave the page pointing at nothing, I ran
`experiments/04_smoothing_tolerance/fig_shortcuts.py --root . --out` and it drew both canvases.

That run is also the check on the delivery, and it passed in the strong form: the
`fig_shortcut_baselines.png` it wrote is byte-identical to the one delivered, md5
`a92673bd036e3006350b9e657e4ac568`. The sheet's own numbers were read back against the table,
transfer 0.950 to 0.495 and 0.957 to 0.423 with AUROC differences minus 0.0111 and minus 0.0095,
which are rows V05 and V06, and the two rows with no measurement say so on the canvas rather than
borrowing the intensity result.

`docs/pages/task2-slice-position.md` is replaced with the corrected copy, which no longer claims
assertions from a script a reader could not open, and `docs/pages/task3-shortcuts.md` is added.
Both pages' evidence tables were checked path by path against the working tree, which is how the
missing sheet was found.

**`experiments/04_smoothing_tolerance/crossover.py` cannot be run here, and the missing input is
exact.** It loads `$OASIS_AUDIT_DATA_ROOT/crossover/vol/shard*.npz` through
`analyze.load_vols`, the 24-cubed volume shards for the repeat-acquisition panel. Those shards are
written by `experiments/04_smoothing_tolerance/extract.py` from the Kaggle JPEG tree at
`$OASIS_AUDIT_DATA_ROOT/kaggle`, and neither the shards nor the export exist in this environment:
no `crossover` directory, no `shard*.npz` anywhere, no `imagesoasis.zip`, and the same Kaggle
captcha gate that stopped the sweep's zip stops this one. So the mechanism page's empty canvas
stays empty here, and it is one 1.3 GB download away from being fillable rather than a dead end.
Nothing was invented to fill it.

`docs/data-availability.md` gained a section for the two cohorts that are registered and pending
rather than held: MIRIAD, registered on 12 December 2026 at 06:29 with the email verified, the
data use agreement accepted on its five terms and the account awaiting the UCL site
administrator's enablement, and ADNI, whose application has not been filed and needs the account
holder. Neither row carries a licence or a size, because a pending application is not a
permission, and both say no data has been accessed.

## 52. The provenance column, its checker, and the mechanism canvases drawn here

`claim_table.csv` gains a `provenance` column, one value per row, from the write-up agent's
commit dc24d98: `path:<relpath>` for a file in this repository, `archive:<name>` for a run
package listed in `provenance/archives.txt`, `unverified:<name>` for a run reported by another
agent with no artefact here, and `unsupported` for a number with nothing behind it. The spec is
`docs/spec-provenance.md`, and `scripts/check_provenance.py` is wired into `make check` beside
the coverage check.

Three adaptations to this tree, all of them paths and none of them markers:

- The table stays at `claim_table.csv` in the root rather than moving under `claims/`, because
  every page, the README and both checkers already name it there. Eight rows said
  `path:claims/claim_table.csv` and now say `path:claim_table.csv`.
- Twenty-one rows named `path:provenance/<file>.json`. Those files exist here under
  `runs/provenance/`, so the rows now name that prefix. The four names are the same four files.
- `provenance/archives.txt` lists the packages by run name, and each entry carries a comment
  naming the directory that holds it, because a name on its own does not tell a reader where to
  look. The checker reads only the lines that are not comments.

Three rows moved from `unverified:` to `path:` once the checker could test them, which is what
the spec asks for: N23 to `experiments/05_magnitude/rule.py`, S01 and S02 to
`experiments/05_magnitude/held_out_graded.py`. All three files ship here, so a row calling them
unverified was a false alarm, and false alarms are how a check gets switched off. The table now
reads 34 `path`, 67 `archive`, 49 `unverified` and 1 `unsupported`, and `make check` prints all
49 unverified names on every run so the count is visible rather than discovered.

**What this check proves, and what it does not.** It proves that a named path exists in the
clone and that an `archive:` name is listed. It cannot prove that the numbers in the row came
from that file: a path that resolves is a place to look, not evidence that anyone looked. That
distinction is the whole of what the column buys, and a later reader who treats the green check
as stronger than that will be wrong.

The mechanism page's two canvases are drawn here, by `experiments/03_wrong_label_adoption/fig_mech.py`.
`fig_mech_readout` reads rows N15-N19, N32 and N33 and the vote trace, and its numbers were read
back against the table: adoption 1.000, 0.985, 0.738, 0.800 and 0.754 with differences in
differences 1.000, 0.926, 0.483, 0.491 and 0.364, and the trace at k=1 to k=5 with 26 tied at
k=4. `fig_mech_crossover` is the stated gap, not a pending result: four cells with no value, what
exists, what does not, and the exact thing that stops it.

Two edits inside that script are mine and are recorded here. The first adds the paragraph naming
the blocker precisely, which the delivered canvas did not: `crossover.py` reads
`crossover/vol/shard*.npz`, the 24-cubed volume shards for the repeat-acquisition panel, and
those are written by `experiments/04_smoothing_tolerance/extract.py` from the Kaggle JPEG tree,
neither of which is present here. The second moves that canvas's `WHY IT MATTERS` block from the
right column to the left, because the added paragraph ran into it; the first render had the two
texts overlapping, which the screenshot check caught before anything was committed.

One line worth keeping from this round: the task-three page named a canvas,
`fig_shortcut_sheet.png`, that the delivery did not contain, and running the shipped script
produced it. That is the same class of catch as the bare `results/` rule, and it came from
checking a page's evidence table path by path rather than reading it.

`docs/data-availability.md` now says what a reader should conclude from the MIRIAD and ADNI rows:
no data from either has been accessed and no number in the paper depends on either yet.

`experiments/08_onharmony/README_onharmony.md` now points its table at the committed backing for
its numbers instead of restating a rounded figure: `17_onharmony_cross_scanner/results.json`
holds the unrounded `X4.mean_rate`, and that directory's `analysis.log` prints the same estimate
with its bootstrap interval. The Dallas arm needed no equivalent fix: `13_dallas_rerun/outputs/`
already carries sixteen committed result files, and `07_dallas` ships no outputs because its
results live in the re-run.

`docs/claim-table.md` is regenerated with the new column. The delivered render's separator row
was one cell short of its header; the regenerated one is not, and that is the only difference
between the two beyond the column itself.

## 53. The four rows that should never have been unverified, T04, and the 0.019 miss

The first batch of the reproduction standard. C13 moves to `archive:oasis-reconstruction-sweep`,
because the sweep it describes ships. N14, N21 and N28 move to paths, because the cohort and
design counts they carry are written down in shipped files: 205 subjects at CDR 0 or 0.5 to 70 pairs
with 65 targeted and 75 untouched in `experiments/03_wrong_label_adoption/run_spec.json` and
`panel_definition.md`, and the CNN's 86,437 slices against the 22,672-slice sample in
`experiments/02_accuracy_cancellation/run_spec.json`. Those four were a mislabel and three path
rewrites, and none of them should have been sitting in the unverified list.

T04 moves to `archive:table2_oasis_2026-12-12`: the shipped package's `results_final.json`
carries `positive_control/mlp/diff` = 0.9346 with its interval, which is the +0.935
[+0.901, +0.963] the row states.

Then the part that is a finding rather than bookkeeping. The same package settles the adoption
half of N16 to N19 to three decimals and does not settle the movement half. The MLP's
control-adjusted movement is published at +0.935 and the rerun's `main/mlp/diff` is +0.954, which
is 0.019 higher with overlapping intervals. The other three movements have no counterpart in that
file at all: it reports one movement row. N38 reproduces two cells, 5-NN 0.375 against
`main/5nn/d3m` = 0.3754 and nearest centroid 0.441 against `main/centroid/d3m` = 0.4411, and the
rest of its pairs have no column in the file. N39 has no counterpart anywhere in it, because its
control-adjusted numbers are the 140-swap reading and the package carries the 65-flip one.

All of that is in the row notes, and the same statement is in `docs/withheld.md` so a reader who
never opens the CSV still meets it. The four rows stay `unverified`, with the split named in each
note rather than the row being called partial and left there.

The paper states these four numbers, in its table and in the sentence about the MLP's movement,
and as far as I can find it does not disclose that the mirror rerun lands 0.019 higher on the one
movement cell that rerun reports. That is a paper-side question and it is reported rather than
edited here.

`docs/pipeline.md`'s tree block said `results/` is "outputs; regenerated, not committed", which
stopped being true when the sweep's results landed. The line now names the exception, and a
sentence above the block says it is the original pipeline's layout and that the root README is
the layout that ships, because the block was stale in three other ways as well.

The counts are 37 `path`, 69 `archive`, 44 `unverified` and 1 `unsupported`.

## 54. The ON-Harmony n=20 interval: in the log, not in the JSON

An audit of the paper's cross-scanner interval, 0.429 to 0.629 for the twenty-person arm,
reported it as having no computed backing: `results.json` carries `cross_ci` 0.381 to 0.607 and
`same_ci` 0.422 to 0.933, and neither is that interval. Both of those readings are right, and
the interval is still backed. `experiments/17_onharmony_cross_scanner/analysis.log` line 6, in
the X4 block, prints `1-NN mean person rate 0.529  CI(0.4291666666666667, 0.6291666666666667)`,
and the shipped log is byte-identical to the run package's, sha256 a60dd3b5.

The reason it is in the log and not the JSON is in `scripts/analysis.py`: `same_ci` and
`cross_ci` are assigned, and both come from the nine-person repeat arm, while the four arms
X4, XA, XB and X4_allfit have their interval computed inside the final print statement. So the
n=20 interval was never a field of the output. Recomputed from the rerun's own per-query
predictions, held in the run archive at sha256 1e0e69c1: per-person rate over 240 person-queries,
20 people, 12 ordered pairs, then `boot_mean` at 10,000 resamples and seed 7, which returns
0.4291666666666667 to 0.6291666666666667 exactly, with the mean rate 0.5291666666666667 matching
`X4.mean_rate`. The interval reproduces; it is not an unsupported number.

What was actually missing is a sentence saying where it lives, and `17_onharmony_cross_scanner`'s
README now carries one: the four arms' intervals with their exact bounds, the bootstrap settings,
and the fact that recomputing needs `predictions.csv` from the archive, so a reader can check the
interval against the log line but cannot rebuild it from the shipped files alone. `08_onharmony`'s
README already named `analysis.log` line 6 for the same interval.

## 55. The paper he is holding, and the census its note quotes

`docs/` replaced from the write-up agent's package at its commit 0e8f681: `writeup.md` and
`writeup.pdf`. The package's `build.py` and `style.css` arrived byte-identical to the tree's, so
the only files that changed are the paper and its built copy.

The PDF is the one built from that markdown, checked rather than assumed: rebuilt from the
delivered markdown with the command the package documents and the rendered text came back
identical, seven pages both, and `make paper` reproduces it again. The canonical rule is now in
the README in full: the markdown is what the paper says, the PDF is rebuilt from it, and a PDF
newer than its markdown means the markdown is stale, not the PDF.

What the newer paper carries that the tree's copy did not: the ON-Harmony external-site result in
section 5 with its three limits and the vendor structure; the paragraph in section 3 on what a
fresh run reproduces, adoption to three decimals, the one movement row 0.019 higher with
overlapping intervals, and the other three with no counterpart; section 6's sweep sentence
naming two constructions at or above the published gap; sigma as a limit rather than a fitted
value and the native-RAW rebuild as a conditional with its blocker; and Table 1's corrected
grouped balanced-accuracy intervals.

Its production note also counts the table's provenance split, and that count was stale by the
five rows this batch moved, then unbacked: `make check` failed on 67 with no row behind it. The
delivered sentence said 34 path, 67 archive, 49 unverified, one nothing. Counted, the table is 38
path, 69 archive, 44 unverified and one nothing, over 152 rows including the row that counts
them. So the sentence now says that, and the count has a row of its own, N42, on the same terms
as N29's reconciliation count, which is what the coverage check was asking for. The sentence is
the author's and the numbers in it are this table's; it is reported rather than quietly absorbed,
because the write-up agent should see that his note moved under him.

One weakness the episode exposes: `scripts/check_coverage.py` compares whole numeric tokens, so
34 and 49 had passed for months because other rows happen to contain them as values. That is
luck, not coverage. The census row makes this sentence honest; the general point is worth a
stricter check than a token lookup, and that is a bigger change than this commit.

## 56. The coverage check asks a row to carry the number, and the census rule is written down

`scripts/check_coverage.py` used to search every field of every row for the paper's numbers,
notes included. That is how the production note's stale counts passed for a while: 34 and 49
occur inside other rows' notes, so the check found them and moved on. A number appearing
somewhere in a row is not that row carrying it.

It now looks only at the fields that carry a row's own values, `estimate`, `interval`,
`denominator`, `cohort` and `outcome`. A number that lives only in a note is commentary. Proved
by emptying the census row's estimate and running both versions against the same table: the old
one passes with zero missing, the new one fails on 44 and 69, which is the sentence it should
have been failing on.

Tightening it turned up twenty-seven numbers the paper uses that no row carried as a value, and
almost all of them were already sitting in that row's note. Each was moved into the row's value
fields, not invented: the four wrong-label adoption cells to four decimals on N16-N19 with the
three-decimal quoted forms the paper's Table 2 uses, the mirror rerun's +0.954 and its 0.019 on
N16, the 270 person-queries and chance levels on H06, the sign-test p on E02, the smoothing
intervals on V07, the fold split's 40 and 41 pairs and 80 and 82 people on F02, the brain-interior
range down to minus 240,000 on F07, the two sweep constructions' accuracies +45.0 and +48.7 on
C11, which are `inflation_accuracy` 0.4495 and 0.4870 in `results/all_combinations.csv`, the
top-ten count on D02, and the re-seeded bootstrap's 0.005 on L01.

Two numbers are exempt by name, with reasons in the script, because the paper names them in order
not to claim them: 0.343, the endpoint an earlier draft carried that no delivered file supports,
and 0.99, a qualitative reference to the published slice-level accuracies. A row would assert
them, so they are not rows.

Identifiers and dates are blanked before tokenising now, which they were not: ISO and written-out
dates, `experiments/03_...` path segments, commit hashes, pre-registration ids like SM-02, and a
grid size written 24-cubed. Those digits were never claims and were only ever going to be noise.

What this does not fix, and it should be said in the same breath: a paper number can still be
matched by another row's value. D16's estimate carries "MLP 34", so a sentence saying 34 rows
name a path would pass on D16's 34. Token equality cannot tell the two apart, and the census row
is what makes that particular sentence true rather than the check.

The census rule is now written where the next person will meet it, in the claim table's own
legend: a `summary` row counts the table and is inside its own count, N42 is one of the 38 path
rows it reports, and a recount gets the paper's numbers rather than one fewer. Stated as
deliberate, so nobody corrects it to 37.

## 57. The census page leads with the line a reader can run

`docs/spec-provenance.md` opened its current-state section with the delivery snapshot, 151 rows,
31 `path:`, 67 `archive:`, 52 `unverified:`, 1 `unsupported`. It was labelled as the commit the
spec shipped with, but it is the first thing a reader meets, and the README points at that file as
the spec, so anyone following the pointer found it disagreeing with the paper it explains.

It now opens with the instruction that settles it: run `scripts/check_provenance.py` and read its
line, which is the census, because a file cannot be the authority for a count its own checker
computes, and where the page and the line disagree the line is right. Then the live figures, 152
rows, 38 `path:`, 69 `archive:`, 44 `unverified:`, 1 `unsupported`, with the sentence that the
paper's production note quotes those four numbers from this table. The delivery snapshot follows,
marked as a snapshot, with the five reclassifications named.

The census row N42 is in the table, its estimate carries the four numbers, and it counts itself:
it is one of the 38 path rows, which is why 38 and not 37, and the claim table's legend says so.
The paper's numbers are a count of the table, not arithmetic done beside it, and emptying N42's
estimate makes the coverage check fail on 44 and 69, which is the demonstration that they come
from that row.

## 58. The census guard, the short paper, and one file of the package that could not be taken

The write-up agent's census guard is applied: `scripts/check_census.py`, both papers and the
build script that now takes the markdown's name as an argument. The guard reads the census row's
estimate out of the table and requires that exact string in `docs/writeup.md` and in
`docs/writeup-short.md`, so a census that drifts in either document fails the build instead of
passing on the two numbers that happen to sit in unrelated rows. Negative-tested both ways here:
put the old 34/67/49/1 in the table and both documents fail, put a stale sentence in the short
paper alone and that document fails.

One file of the package could not be taken as delivered, and this is the part to know about. Its
`Makefile` is the author's staging pipeline Makefile, with `data/predictions/`, `scripts/
selftest.py`, `scripts/make_main_table.py` and a `results/` output directory: taken whole it would
have replaced this tree's data root, its checksum, paper and run-spec targets, and the build would
have stopped working. Its two substantive lines are instead in this tree's own `check` target,
which is where the claim is enforced: coverage on both write-ups, and the census guard. Everything
else from the package is taken as delivered. `check_census.py`'s default table path is repointed
from `claims/claim_table.csv` to `claim_table.csv`, the same relocation the spec and the provenance
checker already carry, because this tree keeps the table at its root. The two `.html` files are
build artifacts and are not taken; both names are gitignored.

`docs/writeup-short.md` is a new document, three pages, and it is coverage-checked like the full
paper. That needed one addition to `scripts/check_coverage.py`: both new papers name claim rows in
prose, and a row id like N24 was being read as the number 24, so claim ids are blanked before
tokenising along with the other identifiers. Both documents now report zero tokens with no row.

Both PDFs were checked rather than assumed: rebuilt from their markdown with the delivered
`build.py`, seven pages and three pages, and the rendered text is identical in each case. `make
paper` builds both into `docs/build/` and leaves the committed files alone.

Two more stale counts turned up in the same sweep. The README's tree block still said 143 rows and
now says 152, and it lists the short paper and both built copies.

Two things the guard's author flagged, answered here. Z01 does not appear anywhere in this tree,
in a README, the spec or the table, so nothing here dangles on it; it dangles in the staging tree
that owns those pointers. And `path:claim_table.csv` is used by nine rows, not ten: N11, N12, N13,
N22, N29, N31, N33, O13 and N42. `scripts/check_provenance.py` resolves a path value against the
repository root, so all nine resolve to the table at the root, and the census row is not a special
case; `make check` prints that every provenance form resolves.

## 59. Two sealed protocol drafts, and the two things a reader needs to know about them

`docs/pre-registration/` gains the ADNI1 scanner-penalty protocol and the cue-swap protocol,
both sealed at 20:40:05 IST on 12 December 2026, with their entries merged into `HASHES.md`
rather than replacing it. Both were checked against the convention before they were committed:
each carries its body's sha256 on the first line, `tail -n +2` recomputes to the same value, and
both values match the HASHES.md entries that came with them. The bodies are sealed and were not
touched, here or anywhere else.

Two things a reader needs. These are sealed protocol drafts: neither is registered, neither has
run, no ADNI access was requested for the scanner arm, no dataset was accessed and no panel
reserved for the cue-swap, and nothing has been scored. And the PIN pose test is not its own arm:
it sits inside the cue-swap document as an independent check, using the same baseline gallery
against neutral repositioning and an instructed 10-degree tilt, with the ordinary repeat as the
noise check.

Two deviations from the Dallas convention, recorded rather than fixed, because the bodies are
hashed and an edit would break the seal. Their first line carries the sha256 and nothing else: no
freeze timestamp, no source filename, no status, and none of the self-check instruction the five
Dallas documents carry, so their freeze time comes from their own Freeze record section and is
quoted in `HASHES.md` from there. And where the Dallas document says "the user's call" these two
say "Vaibhav's call"; if this tree is ever shared outside its author's hands that difference is
worth a re-seal rather than an edit.

## 60. The short paper's PDF was ignored by git, and a build artifact was in the manifest

Caught by running `make check` on a fresh extract of HEAD rather than in the working tree, which
is the only place this could show up. Two problems, both from the same afternoon's work.

`docs/writeup-short.pdf` was never committed. `.gitignore` excludes `*.pdf` with a single
exception for `docs/writeup.pdf`, and the new short paper's built copy was not added to it, so
`git add -A` silently left it out while the tree looked clean. The exception is there now and the
PDF is tracked, so a clone gets both built copies.

And `runs/checksums.sha256` listed `docs/writeup.html`, a file `docs/build.py` writes on the way
to a PDF and that nothing ships. `make checksums` walks the filesystem, so a stray build artifact
in the working tree entered the manifest and made a fresh extract fail on a file that was never
going to be there. The HTML names and both PDFs are now skipped by the manifest, which is what
the script already did for `writeup.pdf` alone, and the stray file is deleted.

The working tree's own check passed both times, which is exactly why the fresh extract is the
test that counts.

## 61. Why the export cannot stand in for the release, and the two blockers that are not data

`docs/withheld.md` now carries the answer to the question that will be asked again: can the
volumes be rebuilt from the JPEG export we already hold? For the 205-panel identity arm, no, and
the reason is a cohort rather than a quality bar. That arm needs two acquisitions of the same
person from the release on 205 people across four CDR classes; the export pins one series per
subject and its only repeats are 19 subjects with an MR2, all Non Demented. Nineteen people in one
class is not a worse version of 205 people across four, it is a different cohort, and a rate
computed on it would be a count on different people under the same row number.

Two blockers on the sixteen OASIS-1 rows are recorded in their provenance notes because they are
not about data. N26 and N37 fail on code first: no delivered package carries the donor assignment,
the donor scores or the donor-arm code. N02, N03, N04 and N30 read an embedding dump whose
extractor the record never names, so rebuilding it from the export would be a new measurement in
a different feature space rather than a reproduction.

N02 itself is the one row of the sixteen the export could settle, because it is a count and needs
no features: 347 subjects by 61 slices is 21,167. It is not settled here because the export is not
in this workspace; the Kaggle download endpoint refuses an unauthenticated request and the dataset
page renders its file list client-side, so the count needs either the tree, which the phone
verification in flight will allow, or the dump itself. The check is two lines once either lands.

## 62. N02 settled, with the reading that makes it true stated in the row

N02 said "347 subjects x 61 slices = 21,167 slices", carried as unverified because the embedding
dump is not in this tree. The count has now been made against the mounted export by the kernel:
86,437 JPEGs, 347 distinct subjects, 366 distinct subject-visits, 1,417 distinct subject-visit
series, every series exactly 61 slices numbered 100 to 160, and no unparsed filenames. 347 times 61
is 21,167 and 86,437 divided by 61 is 1,417 exactly, and 1,417 is the same acquisition count the
crossover run's extract.py reported, arrived at independently.

The row is true as a one-series-per-subject count and false if a reader takes it as the tree's
file count, so the row now says which reading holds and which does not. Only the per-series count
is uniform: subjects hold 2, 3, 4, 6 or 8 series, distributed 2 subjects at 2, 45 at 3, 280 at 4,
1 at 6 and 19 at 8, and the extra 65,270 files are the additional 1,070 series times 61. The 19
subjects with an eighth series carry an MR2 second visit, which is why subject-visits is 366
rather than 347. The class split, from the same inventory, is 67,222 non-demented, 13,725 very
mild, 5,002 mild and 488 moderate images over 266, 58, 21 and 2 subjects.

The provenance form is unchanged, `unverified:`, because what the row is a count of, the dump,
still is not held here. What changed is that the count itself is now measured rather than quoted.

## 63. The task 3 row's two limits: where the mask comes from, and what the AUROC interval supports

Two corrections to the task 3 pages, both of which make the claim smaller.

The mask. The OASIS-1 brain mask is an average of repeat acquisitions from a single session, so
the held-out repeat may have contributed to the mask that defines the brain interior. If it did,
the interior result is not free of the held-out scan. `docs/image-analysis.md`,
`docs/pages/task3-shortcuts.md`, the shortcut sheet's own prose and the README's task 3 paragraph
now say so and call the interior effect size provisional pending a trace of the exact mask input.
If the trace is clean the hedge comes out with the evidence; if the held-out acquisition is in the
average, the number is rerun or withdrawn.

The AUROC framing. The pages said unseen-person AUROC was preserved because it moved 0.011. A
point estimate does not support that. The paired interval is minus 0.0550 to plus 0.0315 on the
interior and minus 0.0636 to plus 0.0420 on the full frame, so the data are compatible with a loss
of up to 0.055 and 0.064. Preservation needs a tolerance fixed in advance and at least that wide.
The tree holds two and neither reaches it: plus or minus 0.02 AUROC in the pre-registration (V09),
on the Route A panel rather than this one, and the 0.045 the widened-panel note refers to (V05),
which still sits inside the interior interval's lower bound. The pages now report the change, the
interval, and that the question is open. The transfer fall, whose intervals clear zero by a wide
margin, is unaffected.

The delivered write-up PDFs are not edited. Both corrections live in the pages above and in this
file, so on these two sentences the shipped document claims more than the repository now does, and
the repository is the one to follow.

## 64. The donor arm and the 140-swap column, recomputed rather than quoted

Four rows (N26, N37, N38, N39) were carried as quoted because the wrong-label run's
outputs were never kept. `research/donor_140swap_20261213` runs the tree's own `exp2.py`
against the public mirror, whose 796 volumes and 796 feature arrays match the hashes the
Table 2 re-run pinned, and computes the four rows from its per-subject scores. All four
reproduce at three decimals, and the re-run's `results_final.json` is bit-identical to the
copy the tree holds. The probe also found that `exp2.py`'s stored `diff` field subtracts a
control averaged over all 140 evaluation subjects while `definitions.md` puts the control on
the same 65 as the arm, so the tree's `diff` is not the published N39 column; with the
control on the 65 the published column reproduces exactly. Both variants are kept in the
probe's `outputs/results.json`. The claim table is unchanged; the proposed row updates are in
`patches/claim_rows.json`.

## Results-to-code check

`scripts/check_results_to_code.py` checks the six-column `RESULTS_TO_CODE.md`
when it is present, with an optional preamble before the header. It accepts `original`, `reconstruction`, `needs_gated_input`,
`code_absent`, and `not_applicable`. The first three require a regular script file in the working
tree and Git HEAD; `needs_gated_input` also names the gated input. `code_absent` and
`not_applicable` require a blank, dash, or `none` script path. `make check` reports the map as pending
until it first lands. The check
needs a Git checkout and does not verify document coverage, accuracy of the
commands or input hashes, or whether a script is original.

## Results map and reconstruction import

Imported reviewed scripts and documentation from the write-up snapshot without
importing its ancestry. Omitted the four MLP prediction files; their provenance
hashes do not ship the records. Kept the configurable data root, parameterized
the N32, identity, magnitude and manifest entrypoints, and preserved existing
portable exposure-control code. The two write-ups now use the canonical
179-row `claims/claim_table.csv`. The coverage checker treats a document revision
ULID as an identifier, not as a measured number. The map distinguishes scripts
validated structurally from outcomes requiring data not in a clean checkout.
The MR-ART result file and its writer now retain only aggregates in the tracked
JSON. Its per-person CSV remains local and ignored. Existing Git history stays
private; any later public release starts from a separately reviewed clean export.

The next write-up snapshot adds gallery, identity and near-duplication
reconstruction scripts to `21_reconstructions/`. The map now has 32 rows.
These additional outcomes need the locally held image/feature inputs;
script-path and syntax checks are not outcome reruns.

Added the crossover similarity-test row to the results map. It records the
reported result and the missing script; no reproduction is claimed.

Updated the crossover similarity row to include its held-out split-half
check, which overturns the primary mechanism interpretation. The result
remains quoted and the code status is unchanged.

Added the within-panel similarity-rule row (N23). The portable script
already ships; its required subject-level inputs and aggregate output are
not held here. The historical result remains quoted and is not a held-out test.

Added seven separately labelled Kaggle notebook reconstructions and their
aggregate outputs. Removed the clinical cohort identifier list from its
JSON and writer; cohort size and reported aggregates are unchanged. The
map distinguishes this batch from exact reproduction of the original arms.

## Fresh-checkout reproduction commands

Aligned the guide and Makefile on one data root. Kept derived outputs out of
the recorded inputs and routed PDF builds to the ignored build directory.
The default environment pins Pillow and does not install optional PyTorch.
`make all` runs checks, tests, PDF builds and the public-mirror metadata
arithmetic check; the mirror is verified before use. The guide lists exact
digests, input access limits and commands for the notebook reconstructions.

Added the label-free split check, its guide, and section 9 of the record.
Recovered the JPEG-to-258-feature and label builders, kept their computation
and row ordering, parameterized paths and made alignment failures fatal.
Imported the delivered metric battery (source SHA-256
`84df2a68c6a3609240251d8b1a445c17e92d4f5971b726ce80c5f5b608b32122`),
changing its input path to the documented predictions directory.

Verified the committed feature and label builders on Kaggle with the mounted dataset and
pinned kernel. Reference digests are from the retained originals, measured independently
before the rerun. The compact container matched exactly; the label arrays matched, but ZIP
member ordering differs. Recorded both container digests and the matched array digests.

Shipped the aggregate linear-arm position CSV and added it to the checksum
manifest without tracking other generated results. Distinguished the linear
61-position table from the CNN sweep's 16-position figure. The PDF renderer
now handles inline Markdown code spans, so the artifact paths stay marked.

The position CSV now carries the paired subject-level difference and intervals
under mean-of-softmax aggregation. Updated P04 and the record against those
columns, retained the original per-slice columns, and included the method notes
in the checksum manifest. Clarified the limits of CNN saliency separately from
the reported linear attribution.

Added the delivered writer of the 17-column linear position table. The CSV
and its notes are independently verified; a data rerun requires the exact
delivered per-slice prediction export.

Verified the position generator against the retained prediction export through
the rebuild run. Corrected the first band's displayed balanced accuracy to
0.518, labelled band decisions as subject-level, and shipped the linear figure
from the corrected paired columns. Added the native midpoint interpretation
and aggregate provenance only; no person-level outputs ship.

The independence audit corrected one denominator. The panel the binary and matched-pair
arms rest on is 205 subjects at CDR 0 or 0.5, not "205 documented subjects": the release
has 235 subjects with a documented CDR, 135 at 0, 70 at 0.5, 28 at 1.0 and 2 at 2.0, and
181 blank. The phrase is corrected in the claim table's cohort column (13 rows; the
denominator column is unchanged at 205 subjects), in section 3 of the write-up, in the
interactive vote-trace page and its generator and data, in the 03 README and run spec, in
the 06 README and the label-audit docstring, and in the two earlier sections of this file
that carried it. Documents that arrived with the runs keep their own words
(`panel_definition.md`, `definitions.md`, `11/README_RUN.md`, `06/README_identity-205.md`),
and the frozen pre-registration is not edited at all.

The claim table has one copy again. The root `claim_table.csv` carried 152 rows and the
`claims/` copy 181, the 29 extra being M01-M10 and P01-P19; the figure scripts and
`experiments/01_four_cells/reproduce.py` read the root copy while the README and every
checker read `claims/`. The root copy is deleted, its nine readers now open
`claims/claim_table.csv`, and a subset is a filter over the canonical file rather than a
second file that can drift. `docs/claim-table.md` and `claims/claim_table.md` are 152-row
renders of the removed copy and lag the canonical table by the same 29 rows; re-rendering
them needs whatever produced them, which is not in this tree.

The delivered `experiments/03_wrong_label_adoption/panel_definition.md` states its
exclusions as "231 excluded". That sentence needs the participant-level count: CDR 1.0 and
2.0 account for 30 people and a blank CDR for 181, so 211 of the 416 participants sit
outside the panel, and 231 is session-level arithmetic, 436 sessions minus the 205 in the
panel. The delivered document is not edited; the slip is recorded here.

The three frozen documents in `docs/pre-registration/` still say "205 documented". They are
left exactly as sealed, because their value is the sha256 line that proves they were not
altered after the run, and a correction would void them as a pre-registration record. The
correction lives in the write-up and in both claim tables instead.

`experiments/03_wrong_label_adoption/figure_wrong_label_transfer.png` is the one shipped
image whose annotation still reads "205 documented participants (135 CDR 0, 70 CDR 0.5)".
It cannot be rebuilt here: `fig.py` reads the gated wrong_label data root, and the committed
image is a snapshot of a run on that root. The script is not edited either, because a script
that disagrees with the image it ships is worse than a stale annotation. Redrawing it needs
the data root, and the subtitle should then read "205 subjects at CDR 0 or 0.5". Redrawing
`fig3_wrong_label` in the same sweep is blocked for a second reason: the script formats
N17's full-precision 0.7385 as 0.739 where the table and the paper quote 0.738, so the
redraw would move a number as well as the label.

`fig3_wrong_label.py` now reproduces its own committed image. Two defects stood in the
way: it formatted N17's full-precision 0.7385 as 0.739 where the table quotes 0.738, and
it read N16's movement with a bare `float()` that the note now appended to that cell
broke, so the script could not run at all. It rounds the way the table quotes, half to
even on the decimal string, and takes the leading number of a cell that carries a note.
Regenerated into a scratch directory it is pixel-identical to the committed PNG, zero of
1,153,489 pixels differing, and its SVG differs only in matplotlib's generated clip ids.
The image itself is not replaced.

`docs/claim-table.md` and `claims/claim_table.md` now open with a note: each is a 152-row
render of the root table deleted above, the canonical table has 181 rows, the 29 missing
rows are M01-M10 and P01-P19, and nothing in this tree re-renders them.

`docs/pipeline.md` is refreshed to the canonical table: 181 rows, 99 `regenerated`,
53 `quoted`, 9 `derived`, 7 `cohort`, 2 `summary`, 2 `scope`, 8 `citation`, 1
`unsupported`, and its header no longer places the claim table at the root.

The delivered native-voxel magnitude package states OAS1_0354's intensity span as "about
5.9 percent of the 12-bit range (raw maximum roughly 240 of 4095)". Measured on the same 61
planes the peak is 448, which is 10.9 percent, and nothing in this tree accounts for 240.
No shipped document outside that package quotes it: the write-up, both claim tables and the
figure captions carry no 5.9 percent and no 240 for this subject. `raw_magnitude/RUN.md` and
the docstring of its `code/probe_rule_0354.py` keep the figure as delivered, so 5.9 percent
should not be quoted out of this repository until that run is re-measured.

The delivered `experiments/15_routeA_smoothing/README_RUN.md` reads the smoothing verdict as
all four arms inconclusive. Read against the pre-registered wording the rule gives one
explains and three inconclusive, which is what section 4 of the write-up says and what
`out/smoothing_aggregate.json` supports: the 2D full frame passes both point-estimate
clauses with both intervals inside the band, and the model is ahead on AUROC in the other
three. The delivered file keeps its reading; the correction lives in
`experiments/15_routeA_smoothing/README.md` and in the write-up.

`docs/results.md` is folded into `docs/evaluation.md` and deleted. Its content is the Outputs
section of that page, unchanged in substance: the four files `make` regenerates, the note that
they are not committed because a checked-in result drifts from its code, and the reason
slice-level rows resample subjects. The rename table in section 4 above records what
`results/README.md` became when it was renamed; this paragraph records that the page it became
no longer exists, so the table is history rather than a live path. Nothing else in this tree
pointed at it.

`claims/claim_table.csv` rows C08, C09 and C11 said "51 constructions" in their denominator and
estimate. The source file, `experiments/16_cnn_reconstruction_sweep/results/all_combinations.csv`,
holds 51 rows: 27 distinct settings on factor, population, epochs, capacity and aggregation, 21 run
once and 6 at five seeds. The three rows now say that. The sweep's own result is unchanged:
positive in all 51 rows, +3.2 to +48.7 points, and two settings at or above the published
balanced-accuracy inflation.

`docs/pages/mechanism.md` pointed its evidence table at
`experiments/04_smoothing_tolerance/results/crossover_unpinned.jsonl`, which does not exist; the
file is `experiments/20_crossover_mechanism/crossover_unpinned_kaggle.jsonl`. The page also read as
though no pinned crossover run had landed. One has: `crossover_pinned_v2.jsonl` in that directory,
identical to the unpinned file except the three MLP rows, and the page now names it as the file to
quote while saying the canvas still draws the unpinned rows.

The claim table's provenance census moved when N20 was closed by citation on 2026-12-13: it is now
56 path, 69 archive, 55 unverified and 1 unsupported, where row N42 and both write-ups said 55, 69,
56 and 1. N42's estimate is updated, and the long and short documents now quote it. scripts/check_census.py
enforces that the two documents quote the row, so the three had to move together; it did not catch
the stale census before the row changed, because the row was the source of truth and it had not.
