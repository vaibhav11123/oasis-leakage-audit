# Spec: the claim table's `provenance` column

*Placed here from the write-up agent's `claims/SPEC_provenance.md`. Two path differences from
that copy and nothing else: this tree keeps the table at `claim_table.csv` in the root rather
than under `claims/`, and it keeps the spec at `docs/spec-provenance.md`. The checker's two
constants carry the same note.*

Written for the tree owner, who owns the repository's make check. Column name and marker
values are fixed here so the checker can be written against them.

## The column

`provenance`, one per row, in `claim_table.csv`, every row populated. It answers one
question: where does the artefact behind this number live? Before it existed, the table said
"not in the delivered files" for two opposite cases, a run that lives elsewhere and a number
with nothing behind it, and neither a reader nor a checker could tell them apart.

## The four values

    path:<relpath>       a file in this repository; the path is relative to the repository root
    archive:<name>       a delivered run package, listed in provenance/archives.txt
    unverified:<name>    a run reported by another agent, with no artefact in this repository
    unsupported          no artefact exists behind the number

Rules:

1. Every row carries exactly one of the four. A blank field fails.
2. `path:` must resolve. The checker tests existence against the repository root.
3. `archive:` must be named in `provenance/archives.txt`. That file lists the run packages
   the repository ships, one name per line, `#` for comments. A package that is added to the
   tree is added there in the same commit.
4. `unverified:` is not a pass and not a failure. The checker prints every one of them, so
   the count is visible in CI output and cannot grow quietly. `unverified:` with no name
   fails.
5. `unsupported` carries no location. A row that names a path or an archive and is also
   marked unsupported fails, because that is the contradiction this column exists to catch.
6. The column does not replace `source_kind`. `source_kind` says what stands behind the
   number; `provenance` says where to look. A `quoted` row is `unverified:` or `archive:`;
   a `regenerated` row is `path:` or `archive:`; an `unsupported` row is `unsupported`.

## The checker

`scripts/check_provenance.py`, exit 0 when every row resolves, exit 1 otherwise, and it
prints the unverified list either way. Wire it into `make check` beside
`scripts/check_coverage.py`, which is the same discipline: a claim that cannot be traced
stops the build rather than being noticed later by someone drawing a chart.

    check:
    	python3 scripts/check_coverage.py
    	python3 scripts/check_provenance.py

## Current state, in my tree at the commit this ships with

151 rows: 31 `path:`, 67 `archive:`, 52 `unverified:`, 1 `unsupported`. The one unsupported
row is N24, the two covariate-rule accuracies that nothing computes.

Rows marked `unverified:` that the tree can upgrade to `path:` once the checker runs against
it, because the script does ship there: N23 (`experiments/05_magnitude/rule.py`), S01 and S02
(`experiments/05_magnitude/held_out_graded.py`). I left them unverified because they do not
exist in my tree and a path I cannot test is a path I will not write.

The 52 unverified rows are the other agents' runs: the CNN cancellation arm, the identity
cross-session run, the crossover and widened-panel mechanism runs, the donor arm, the
readout comparison, the embedding dump and the four cited publications. If any of those
packages lands in the tree, its rows move to `archive:` and its name goes into
`provenance/archives.txt` in the same commit.
