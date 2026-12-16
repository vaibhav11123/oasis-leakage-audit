# AGENTS.md

Read this first. It is written for an agent arriving with no context, and it is the fastest path to
being useful here without breaking something.

## What the task was, and who set it

Dr Sheethal Bhat, FAU Pattern Recognition Lab, set an interview task on 2026-12-12: audit the
Kaggle OASIS-1 2D slice export for leakage and evaluation failure, answer her numbered tasks, and
deliver a 2 to 3 page write-up plus a repository that reproduces the work, with a note on how AI
tools were used and one case where the tool was wrong. Vaibhav Singh (me2230304@iitd.ac.in) owns
the submission; the repository is his.

The export: 86,437 slices from 347 people, 1,417 series of 61, four CDR classes.

## The answer, in four parts

Each part is a set of claim rows, and every number in the documents resolves to one.

1. **A slice-random split leaks people, and grouping costs the score.** Accuracy 6.34 points,
   balanced accuracy 25.43 points (L10, L11; cells L01-L08). The older delivered aggregate
   quoted 10.4 / 32.9; the claim spine and linear_converged run are 6.34 / 25.43.
2. **A wrong training label follows the person onto a scan the model never saw.** Adoption runs from
   1.000 for a parameter-free rule to 0.391 for 5-NN (T01-T04), and it is the person's own rows that
   supply the votes (N70).
3. **The published accuracy cancellation does not reproduce.** Published −0.3 points; this
   project's re-run of the documented recipe, with every artefact retained, gives +19.59 (C06) and
   +18.28 (C07), and her notebook's own configuration gives an inflation, not a cancellation
   (N72, N77).
4. **The mechanism first offered for part 2 fails its own test.** Movement is a property of the
   person, not the fit: 0.749 across two disjoint fits for 5-NN (N55-N60).

## How the repository hangs together

`claims/claim_table.csv` is the spine. One row per asserted number: cohort, denominator, estimate,
interval, the run behind it, and where its artefact lives. If a number is in a document and not in
that table, the build fails.

| directory | what it answers |
| --- | --- |
| `claims/` | what is asserted, and where each assertion's artefact lives; `declared_limits.csv` lists the rows whose named file does not carry their headline number, with the reason |
| `docs/` | the three documents (`writeup`, `writeup-short`, `submission`), their build, the AI-use note, the runs register (`RUNS.md`), the state of the tree (`HANDOVER.md`), and the brief for a cold reader (`WORK.md`) |
| `research/` | one folder per probe: a spec written before the run, a config with pinned hashes, `run.py`, `verify.py`, outputs, README. `REGISTRY.md` is one row per probe |
| `experiments/` | the delivered code, one directory per experiment, each with `run_spec.json` carrying its construction record |
| `runs/` | provenance records, the path-normalisation log, the seeds, the delivered Table 1 aggregate, the repository checksums |
| `scripts/` | the checks the build runs, and the tools that regenerate tables |
| `patches/` | claim-row patches as delivered, and the merged record of what each changed |
| `provenance/`, `results/`, `src/` | the archive list, the reconstruction sweep's aggregates, and the one file that sets the data root |

## What `make check` enforces

Run it before and after any change. It fails on: a claim row whose provenance path does not exist;
a path row whose named file does not carry the row's headline number unless the row is declared in
`claims/declared_limits.csv`; a row naming a `runs/provenance/` record, which holds a command rather
than a result; a document quoting a census that disagrees with the table; a probe folder without a
registry row, or a run without a row in `docs/RUNS.md`; a reference to a path that does not exist or
that git does not track; an AI-use count that disagrees with the note's heading; a probe whose
declared values its output does not reproduce; and a checksum mismatch.

A failure there is a real defect in the tree, not an obstacle. Fix the tree. `make test` is
arithmetic on hand-computed rows and needs no data.

## Four findings that replaced earlier text

Older prose may still assume the earlier answer. The table and these four win.

- A claim row whose number no shipped file carries fails the build. The only way past is a row in
  `claims/declared_limits.csv`, which is counted as debt against `claims/declared_limits.budget`
  and printed on every run; a new declaration trips the budget until someone ships the artefact
  or raises the budget in the same commit with a reason.
- The CNN arm is now the re-run: ten fresh fits, every artefact shipped in
  research/cnn_arm_rerun_20261214, give 0.8703 / 0.5140 with McNemar 84 against 16 (C01, C02,
  C05-C07, N10). The published cells they replace are kept in each row's note.
- Identity is not the axis the panel was ordered on: nearest centroid and logistic come back at
  1.000 where I03 and I04 say 0.700 and 0.758.
- The fit-level account of the wrong-label effect fails: movement correlates 0.749 across two
  disjoint fits, so it belongs to the person (N55-N60).
- The published cancellation does not survive: +22.8 from the rebuild, and 13.21 to 16.98 on her
  own configuration (C07, N72, N77).

## Rules

- **Never trust a number you have not opened a file for.** Not from memory, not from a summary, not
  from an earlier agent. Open the claim row, then open the file it names.
- **Never repoint a provenance to make a check pass.** If a row's named file does not carry its
  number, the honest fix is a file that does, or a row in `claims/declared_limits.csv` with the
  reason. A repoint that satisfies the checker and nothing else is the defect the checker exists to
  find.
- **Never force-push, rebase, amend or rewrite history.** Not to remove a path, not to tidy a
  message, not to fix a secret. Report the commit, the file and the line instead, and let the owner
  decide.
- **Never change the repository's visibility**, and never push without the owner's explicit word.
  That switch is his.

## What is knowingly open

Do not report these as discoveries.

- Seven rows assert a number their named file does not carry, because the predictions, the per-slice
  export or the magnitude run's outputs were not retained (N07, N09, P02, P03, P06, P07, N23).
- The mask-only control returned MIXED: own minus donor excludes zero in both fills, and neither
  own-mask effect clears the random-mask floor, so the heatmaps carry no attribution claim
  (N81-N83).
- Her notebook's grouped arm has two readings, 0.8302 from the console transcription and 0.8679
  from the committed version's log, so the inflation is between 13.21 and 16.98 points. A second
  committed run was started to settle it (N72, N77).
- One experiment's code is a reconstruction from an archived transcript and has not been re-run
  against its reported numbers (`experiments/09_exposure_control`).
- The long document runs 21 pages and the short one 12; the 3-page submission is the one written to
  her page limit.

## How to work in the tree

1. `make check` and `make test` before you start, so you know the tree was green when you arrived.
2. Make the change. If it touches a number, add or update its claim row first, and point its
   provenance at a file in the tree that carries the number.
3. A new probe goes in `research/<name>/` with `spec.md` (question, population, statistic, decision
   rule, what would falsify it), `config.json` with `spec_status`, `spec_written`, `run_date` and
   every input pinned by sha256, `run.py`, `verify.py`, `README.md`, and a row in
   `research/REGISTRY.md`. `make probe-new NAME=<name>` scaffolds it.
4. Any run gets a row in `docs/RUNS.md`, including one that produced nothing, with what went wrong
   and what replaced it.
5. `git add` before `make check`, because a referenced file that git does not track is a dead
   reference by that check's rules.
6. Rebuild the documents with `make paper`, then copy `docs/build/*-rebuilt.pdf` over
   `docs/*.pdf`, and confirm the page counts: 21, 12 and 3.
7. Commit straight to `master`, then `git branch -f integration/all master`. Do not leave the trunk
   behind a working branch.
8. Report what changed, what is green, and what needs the owner's decision. Do not report a clean
   cycle as if it were work.

Deeper reading, in this order: `docs/WORK.md`, `README.md`, `docs/writeup-short.pdf`,
`docs/RUNS.md`, `research/REGISTRY.md`.
