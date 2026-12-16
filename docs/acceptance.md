# Acceptance: what the build proves, and what it does not

`scripts/acceptance.py` runs the pass and writes its log to `runs/acceptance-2026-12-15.log`. The log
is the record; this page is how to read it.

## What the pass does

1. **A fresh checkout.** `git clone` of the candidate commit into a temporary directory, so no file
   left over in the working tree can make a check pass. `git archive` is not enough: the results-to-code
   check reads commit membership from `.git`, and an export without it fails that check for a reason
   that has nothing to do with the repository.
2. **The three build targets** in that checkout: `make check`, `make test`, `make paper`. Then the
   three rebuilt PDFs are compared with the committed ones by page count and by the sha256 of their
   text layer. They match on both. Their bytes do not match, because a PDF carries a build timestamp;
   that difference is recorded in the log rather than smoothed away.
3. **The corrected Task 2 scorer** against the authorised data root, where it is on this machine. Its
   output is compared with the committed `routed.json` as parsed JSON, and comes back identical.
4. **Four deliberate failures**, each on its own copy of that checkout, each of which must be caught.
   The log names every check tried for each drill, so a drill that nothing catches is visible as a gap.

## The four drills, and what caught them

| injected fault | where | caught by |
| --- | --- | --- |
| swapped folds | `test_routing.py`'s routing function applies each window to the other fold's patients | the routing fixture, 8 checks, exit 1 |
| mismatched hash | one byte appended to a committed canvas | `scripts/verify_checksums.py`, exit 1 |
| wrong denominator | a derived numerator moved to a count none of the row's estimates supports | `scripts/check_numerators.py`, exit 1 |
| stale score source | a headline estimate changed in the claim table | `build_ledger.py --check`, `check_coverage.py --writeup docs/submission.md` and `render_claims.py --check`, all exit 1 |

The third drill found a real gap on its first run: no check reconciled a derived numerator with the
estimate and denominator it was derived from, so a count could drift and every check would still pass.
`scripts/check_numerators.py` now closes it for the 35 rows whose numerator says `(derived: stored
estimate x stored n)`. Where such a row prints several estimates the count may reconcile with any of
them, which is the weakest form that still catches a count drifting from all of them; a drift of one
patient on the first row tried happened to match a second estimate in that same row, which is why the
drill moves the count to a value no printed estimate can explain.

## The evidence tiers

Every claim row carries a `provenance` and a `source_kind`, and the pair is what a reader should read
before trusting a number. The tiers, with the counts as of this commit:

| tier | what it proves | rows |
| --- | --- | --- |
| path | an artefact in this tree carries the number, and `make check` re-derives or re-reads it | 178 |
| archive | the number lives in a delivered run package listed in `provenance/archives.txt`, not in this tree | 72 |
| quoted | the number comes from a publication or a delivered document, and is cited rather than recomputed | 5 |
| no artefact in repo | the number exists and was run, but nothing a reviewer can open carries it; each row says why | 35 |
| unsupported | nothing behind it at all, and the row says so | 1 |

`source_kind` refines the tier and is not a synonym for it: 11 rows are `fresh run`, 1 is a
`score replay`, 93 `regenerated` rows are path-backed and 59 archive-backed, and 4 are a
`quoted with a recorded partial rerun`. The one `unsupported` row is N42, the census row that counts
the table itself.

A passing no-data build is evidence about the checks it ran, not about the archive-backed rows: those
72 rows are checked by reading the package's recorded values, not by re-running the runs that produced
them. The distinction is the same one ticket 02 drew between a re-score and a refit.

## What this pass cannot close, and where it is handed over

- **The linear audit from authorised inputs.** It runs from the state-1000 bundle; ticket 02 closed it
  with a score replay that reproduces every cell, and that replay is recorded under
  `research/linear_converged_20261215/results/score_replay.json`. This pass does not re-run it, because
  the bundle is an input a reviewer supplies, not a file in the tree.
- **An independent redo of one headline number.** "Have someone else redo one headline number from its
  linked source" is the reviewer's job, not the builder's, and the review task carries it. This pass
  records the handover rather than claiming it.
- **Reviewer-equivalent access.** That is ticket 12, and it is the portable bundle: a lab that can open
  a bundle and reproduce from it does not need the repository, and a clean clone by another account
  would need an invitation only the owner can send.

## Reproduce this page

```sh
python3 scripts/acceptance.py --out runs/acceptance-2026-12-15.log
```

It exits non-zero if any expectation fails, so a stale record cannot outlive a broken build.
