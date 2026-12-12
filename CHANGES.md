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
| `experiments/01_four_cells/make_main_figure.py` | `sys.path.insert(0, str(Path(__file__).resolve().parent))` x1; `import metrics as M  # noqa: E402` x1 |
| `experiments/01_four_cells/make_main_table.py` | `sys.path.insert(0, str(Path(__file__).resolve().parent))` x1; `import metrics as M  # noqa: E402` x1 |
| `experiments/01_four_cells/reproduce.py` | `scripts/selftest.py` x1; `scripts/make_main_table.py` x1; `scripts/make_main_figure.py` x1; `scripts/record_provenance.py` x1; `ROOT / "claims" / "claim_table.csv"` x1; `default="data/predictions/subject_predictions.csv,"` x1; `ap.add_argument("--slices", default="data/predictions/slice_` x1 |
| `experiments/01_four_cells/selftest.py` | `sys.path.insert(0, str(Path(__file__).resolve().parent))` x1; `import metrics as M  # noqa: E402` x1 |
| `experiments/03_wrong_label_adoption/cnn.py` | `f'/tmp/oas` x2; `'/tmp/oas` x2 |
| `experiments/03_wrong_label_adoption/exp.py` | `'/tmp/oas` x5 |
| `experiments/03_wrong_label_adoption/exp2.py` | `'/tmp/oas` x6 |
| `experiments/03_wrong_label_adoption/exp3.py` | `'/tmp/oas/exp2.py'` x1; `'/tmp/oas` x1 |
| `experiments/03_wrong_label_adoption/export.py` | `'/tmp/oas` x6; `'/downloads/wrong-label/export` x7 |
| `experiments/03_wrong_label_adoption/feat.py` | `'/tmp/oas` x3 |
| `experiments/03_wrong_label_adoption/feat_v.py` | `f'/tmp/oas` x3; `'/tmp/oas` x1 |
| `experiments/03_wrong_label_adoption/fig.py` | `'/tmp/oas` x2; `'/downloads/wrong-label` x2 |
| `experiments/03_wrong_label_adoption/leak.py` | `'/tmp/oas` x3 |
| `experiments/03_wrong_label_adoption/leak2.py` | `'/tmp/oas` x3 |
| `experiments/03_wrong_label_adoption/mlp_seeds.py` | `'/tmp/oas/exp2.py'` x1; `f'/tmp/oas` x1; `'/tmp/oas` x2 |
| `experiments/03_wrong_label_adoption/sex.py` | `'/tmp/oas` x3 |
| `experiments/03_wrong_label_adoption/sex5.py` | `'/tmp/oas` x3 |
| `experiments/03_wrong_label_adoption/sex67.py` | `'/tmp/oas` x3 |
| `experiments/03_wrong_label_adoption/variant.py` | `'/tmp/oas/exp2.py'` x1; `f'/tmp/oas` x1; `'/tmp/oas` x4 |
| `experiments/04_smoothing_tolerance/analyze.py` | `'/downloads/wl` x2 |
| `experiments/04_smoothing_tolerance/boot.py` | `sys.path.insert(0, '/downloads/wl')` x1; `'/downloads/wl` x2 |
| `experiments/04_smoothing_tolerance/exp4.py` | `'/tmp/oas/exp2.py'` x1; `'/tmp/oas` x3 |
| `experiments/04_smoothing_tolerance/export.py` | `sys.path.insert(0, '/downloads/wl')` x1; `'/downloads/wl` x2 |
| `experiments/04_smoothing_tolerance/extract.py` | `ROOT = "/downloads/oasis/Data"` x1; `'/downloads/wl` x1 |
| `experiments/04_smoothing_tolerance/route_a.py` | `sys.path.insert(0, '/downloads/wl')` x1; `'/downloads/wl` x2 |
| `experiments/05_magnitude/analyse.py` | `'/tmp/oas` x3; `'/downloads/wrong-label/export` x1 |
| `experiments/05_magnitude/graded.py` | `'/tmp/oas` x4 |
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
| `experiments/08_onharmony/regenerate.sh` | `WORK=${1:-$HOME/onh_regen}` x1 |
| `experiments/08_onharmony/scripts/analysis.py` | `os.path.expanduser('~/onh/...')` x4 |
| `experiments/08_onharmony/scripts/extract.py` | `os.path.expanduser('~/onh/...')` x2 |
| `experiments/08_onharmony/scripts/montage2.py` | `'/downloads/reg2_check.png'` x1 |
| `experiments/08_onharmony/scripts/register3.py` | `os.path.expanduser('~/onh/...')` x2 |
| `experiments/08_onharmony/scripts/sens.py` | `os.path.expanduser('~/onh/...')` x5 |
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
| `scripts/{metrics,aggregate_slices,adapt_predictions,make_splits,record_provenance}.py` | `src/oasis_audit/` |
| `scripts/{make_main_table,make_main_figure,reproduce,selftest}.py` | `experiments/01_four_cells/` |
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
| the pre-registration checker | `docs/pre-registration/` |

Two files were renamed so that each directory's own README stays readable beside the
experiment README written for this tree: `06/README.md` became
`06/README_identity-205.md`, `07/README.md` became `07/README_dallas.md`, and
`08/README.md` became `08/README_onharmony.md`.

## 5. Adjustments inside the write-up agent's own pipeline

Five small edits, all in `experiments/01_four_cells/` and `scripts/`, all following
from the move:

- `make_main_table.py`, `make_main_figure.py` and `selftest.py`: the line that put
  their own directory on `sys.path` now puts `../../src` there, and `import metrics
  as M` became `from oasis_audit import metrics as M`, because `metrics.py` moved into
  the `src/oasis_audit/` package.
- `reproduce.py`: `ROOT` is now `parents[2]`, the five script paths and the claim
  table path follow the new tree, and the default `--predictions` / `--slices` paths
  are `predictions/...` under the data root rather than `data/predictions/...`.
- `scripts/check_coverage.py`: its defaults are now `docs/paper.md` and
  `claim_table.csv`.

No computation, threshold or output format changed.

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

- `03/fig.py` reads `results_paired_targ.json` and `results_paired.json` from the run
  directory, and no delivered script writes either file. The figure cannot be
  regenerated from the delivered code alone.
- The two held-out AUCs in claim rows S01 and S02 are not produced by any delivered
  script. `05/rule.py` reports the accuracy, sensitivity, specificity and confusion
  counts of the same rule.
- `02_accuracy_cancellation` and `09_exposure_control` have no delivered code. Their
  READMEs say what the runs were, from the claim table's own notes, and what would
  fill them.
- `04/analyze.py` sweeps whatever blur values it is given; the delivered result files
  for the sigma 8 sweep behind claim rows V01 and V02 were not part of the delivery.
