# Spec: the claim table's `provenance` column

*Placed here from the write-up agent's `claims/SPEC_provenance.md`. One path difference from
that copy and nothing else: this tree keeps the spec at `docs/spec-provenance.md`. The table
sits at `claims/claim_table.csv`, the one copy in the tree, and the checker's table constant
is that path.*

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
    no artefact in repo:<name>
                         a number that exists and was run, whose script with the exact
                         settings is not in this repository, so a reviewer cannot regenerate
                         it here
    unsupported          no artefact exists behind the number

Rules:

1. Every row carries exactly one of the four. A blank field fails.
2. `path:` must resolve. The checker tests existence against the repository root.
3. `archive:` must be named in `provenance/archives.txt`. That file lists the run packages
   the repository ships, one name per line, `#` for comments. A package that is added to the
   tree is added there in the same commit.
4. `no artefact in repo:` is not a pass and not a failure. The checker prints every one of
   them, so the count is visible in CI output and cannot grow quietly. The label says where
   the artefact is not; it does not say the number was never run. The number exists and was
   run, and what is missing is the script with the exact settings that produces it, or the
   input it was computed from, which is why a reviewer cannot regenerate it from this
   repository. `no artefact in repo:` with no name fails.
5. `unsupported` carries no location. A row that names a path or an archive and is also
   marked unsupported fails, because that is the contradiction this column exists to catch.
6. The column does not replace `source_kind`. `source_kind` says what stands behind the
   number; `provenance` says where to look. A `quoted` row is `no artefact in repo:` or
   `archive:`; a `regenerated` row is `path:` or `archive:`; an `unsupported` row is
   `unsupported`.

## The checker

`scripts/check_provenance.py`, exit 0 when every row resolves, exit 1 otherwise, and it
prints the no-artefact-in-repo list either way. Wire it into `make check` beside
`scripts/check_coverage.py`, which is the same discipline: a claim that cannot be traced
stops the build rather than being noticed later by someone drawing a chart.

    check:
    	python3 scripts/check_coverage.py
    	python3 scripts/check_provenance.py

## Current state

Run `python3 scripts/check_provenance.py` and read its line. That line is the census; the
paragraphs below it are snapshots of two moments, and the numbers in them move whenever a row is
reclassified from `no artefact in repo:` to a shipped archive or to a path in this tree. A file cannot be
the authority for a count that its own checker computes, so where this page and that line
disagree, the line is right and this page is stale.

At the commit this page ships with, the line reads: 212 rows, 55 `path:`, 69 `archive:`, 56
`no artefact in repo:`, 1 `unsupported`, counting the census row N42 with the rest. The paper's production
note quotes the same four numbers, and it quotes them from this table rather than from arithmetic
done anywhere else.

At the commit the spec was delivered, it read: 151 rows, 31 `path:`, 67 `archive:`, 52
`no artefact in repo:`, 1 `unsupported`. The one unsupported row is N24, the two covariate-rule accuracies
that nothing computes. The three rows that spec named as upgradeable are since upgraded, N23, S01
and S02, to `experiments/05_magnitude/rule.py` and `held_out_graded.py`. Five rows left
`no artefact in repo:` in the batch that checked their packages against this tree: C13 to a shipped
archive, N14, N21 and N28 to the run specs that carry their counts, and T04 to the table2
archive.

The `no artefact in repo:` rows are the other agents' runs: the CNN cancellation arm, the identity
cross-session run, the crossover and widened-panel mechanism runs, the donor arm, the
readout comparison, the embedding dump and the four cited publications. If any of those
packages lands in the tree, its rows move to `archive:` and its name goes into
`provenance/archives.txt` in the same commit.
## Delivered paths that this file still names

Some paths in the delivered text were written before this tree's layout existed. They are kept as
they were written, and their current homes are:

| delivered path | where it lives now |
| --- | --- |
| `claims/SPEC_provenance.md` | `docs/spec-provenance.md` |
| `claims/check_on_delivered_export.md` | `docs/claim-check.md` |
| `claims/withheld.md` | `docs/withheld.md` |
| `data/README.md` | `docs/input-schema.md` |
