# Gap tickets

Every bounded limitation in this repository is a ticket whose first step is research into how it can
be closed: from public sources, the delivered archive, a rerun, or a different route. A ticket may
close as a documented dead end, provided the source was actually checked and the check is recorded
here. "Unavailable" without a search is not a close.

Source of the list: the missing-evidence section of `docs/ledger.md` and the recovery notes under
`research/`. Row counts are the rows in `claims/claim_table.csv` whose numerator is a `none:` value,
grouped by the family that owns them.

Where the 149 count-less headline rows sit, measured from the claim table:

| family | rows |
| --- | --- |
| D, Dallas repeat cohort | 10 |
| H, ON-Harmony | 2 |
| F, X, V, route-A | 17 |
| O, official MLP | 11 |
| M, research map | 10 |
| N, mixed | 49 |
| P, position and anatomy | 32 |
| C, CNN | 7 |
| E, R, T, W, exposure and wrong-label | 11 |

## G1. The Dallas repeat-cohort family (D01 to D23)

**Missing:** the `dallas_rerun_2026-12-12` run package, which carries the repeat-scan identity and
rank-1 readouts. Its outputs are named in the archive index and were never delivered into this tree.
**Rows:** 10 of the D family carry no count (D01, D06, D07, D08, D12, D19, D20 and the rest of the
family that is not in the headline set).
**Route to research first:** the archive index lists the package by name; check whether the package
sits in the delivered archives, whether the source cohort is a public release that can be re-derived,
and whether any published table reports the same readouts with a stated denominator.
**Acceptance:** the package recovered with a sha256 and a provenance note, or a documented dead end
naming every source checked.

## G2. The ON-Harmony family (H01 to H08)

**Missing:** `onh_run_20261212`, twenty participants, 165 T1w volumes. N76 records that the per-query
table and both scripts sit in the strategy agent's downloads, not in this tree.
**Rows:** 2 of the headline set (H01, H02); the family's other rows carry no count either.
**Route to research first:** the write-up of record, `onharmony-margin-results.md`, is named in N76;
check whether it and the per-query table still exist in that location, and whether ON-Harmony is a
public dataset whose margins can be recomputed.
**Acceptance:** artefacts copied in with hashes, or a dead end with the location checked and the
reason recorded.

## G3. The route-A families (F01 to F10, X01 to X08, V07 to V09)

**Missing:** `routeA-predictive-20261212` and `routeA-smoothing-20261212`, which carry the R-squared,
MAE and smoothing readouts.
**Rows:** 17 across the three families: 4 in F, 8 in X, 5 in V.
**Route to research first:** the archive index names both packages; check the delivered archives and
whether the same contrasts can be recomputed from the retained feature arrays, which are present in
the private data root.
**Acceptance:** recovered outputs with hashes, or a recomputation that reproduces the rows, or a dead
end with the route named.

## G4. The official-MLP family (O01 to O13)

**Missing:** `official_mlp_20261212`, the published notebook's own readouts at 205 subjects.
**Rows:** 11 of the headline set.
**Route to research first:** this one is the most likely to be publicly recoverable, since it is
another author's published notebook; the notebook itself is quoted in N01's provenance. Check whether
the notebook is public, and whether its printed cells carry the counts the rows need.
**Acceptance:** the notebook fetched and quoted with its URL and version, or a dead end naming where
it was looked for.

## G5. The converged linear run's per-fold arrays

**Missing:** the ten `probs_*.npz` arrays and the `state1000` receipts of
`research/linear_converged_20261215`. The results and the convergence summary ship; the arrays do not,
and they are what `score.py` reads.
**Blocks:** ticket 02's regeneration step, and any future re-score of Tables 1 and 2.
**Route to research first:** the run's own work directory was under the private data root and is no
longer on this machine; check whether a copy exists in the delivered archives or on the machine that
ran it, and whether the ten fits can be cold-refitted from the pinned recipe, which is fully specified
in `config.json` down to the solver, C, tol and cap. A cold refit is a new fit and would carry a new
run id, not reproduce this one.
**Acceptance:** the arrays restored and `score.py` regenerating `results/cells.json` unchanged, or a
cold refit landed under its own run id with the old table retained as history, or a dead end.

## G6. The rows no family owns

**Missing:** the residual rows whose numerator is `none:` and whose family is none of the above: the
M family (research map, ten rows, never shipped), N91 and N92 (attribution readouts never delivered,
and an illustrative example), N02 to N04 (the 21,167-slice dump's gallery counts), and the handful of
design and position rows that are structurally uncountable.
**Route to research first:** classify each into recoverable-with-effort and structurally uncountable,
and ticket only the recoverable ones.
**Acceptance:** a per-row classification, with the uncountable ones marked as such in the claim table
and the recoverable ones either recovered or ticketed.

## What is not a ticket

Rows whose metric is a correlation, an AUC, an inflation or a design figure carry no numerator by
construction; the claim table marks them `not applicable` rather than missing. That is not a gap and
needs no ticket.
