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

## G1. The Dallas repeat-cohort family (D01 to D23) — closed 2026-12-18

**Was missing:** the `dallas_rerun_2026-12-12` run package, which carries the repeat-scan identity
and rank-1 readouts, and its outputs were never delivered into this tree.
**Closed: the tree's own code reproduces the package.** `experiments/13_dallas_rerun/regenerate.sh`
was run from an empty data root on 2026-12-18. All 660 input volumes were re-downloaded from the
public CC0 bucket and hash-checked, and the run reproduced every recorded output: 33 entries verify
against `outputs.sha256` with 0 failures, and the sixteen outputs shipped in `outputs/` match the new
run byte for byte — `readouts_w1w2.json` at sha256 `266d83bfe9a656f9`, `readouts_w1w3.json` at
`c02ddadaeac1e60e`, `e1e2_summary.json` at `31055b620cd75b4b`, `T2_arm1.json` at `5d8dded4df433a9e`,
`matched86.json` at `d8894f62d87d6a10`, and the rest of the sixteen the same way.
**Counts:** the artefacts carry the counts the rows needed. D07's five readouts are 32, 17, 32, 52
and 51 of 162, and its numerator now reads them from `readouts_w1w2.json`; D02, D03, D04, D09, D10,
D14, D18 and D22 already carried theirs.
**Still not in the tree, and not claimed:** the fourteen withheld files the package names, the
per-subject prediction arrays, which are subject-keyed and stay out of Git.

## G2. The ON-Harmony family (H01 to H08) — closed 2026-12-18 by recomputation

**Was missing:** `onh_run_20261212`, twenty participants and 165 T1w volumes, with the per-query
table and both scripts lost when the research agent's workspace was rebuilt.
**Closed:** `experiments/08_onharmony/regenerate.sh` rebuilt the run from public OpenNeuro ds004712
(CC0, no account) on 2026-12-18 under its own id, `onh_rerun_20261218`. This is a fresh
recomputation, not a recovery of the lost table, and the ticket says so. It reproduces the family:
closed-set rank-1 over the twelve ordered pairs 0.5292 on 20 people, phase A 0.4767 and phase B
0.5567 on 10 each, same-scanner 0.6889 on the nine people with repeats, paired drop +0.1889 with
interval 0.0111 to 0.3519, shuffled-label control 0.0443 and derangement 0.0333 against chance 0.050.
**Artefact:** `experiments/08_onharmony/out/rerun-20261218/summary.json`, aggregate fields only. The
per-person rates and the per-query table are keyed to participant ids and stay out of Git; the script
rebuilds them in about six minutes from the public dataset.
**One thing checked hardest before closing:** the run folder's headline says 0.529 and its paragraph
on the paired drop says 0.500, which reads as a contradiction. It is not one. 0.529 is the closed-set
arm over twelve ordered pairs with galleries of 20; 0.500 is the cross-scanner side of the
same-scanner pairing over nine people, thirty ordered pairs each. H02 and H06 carry the two
separately and H06's note already says the 0.500 is not a second cross-scanner estimate. Both
reproduce, so no number in the record needed replacing, and this ticket changes none.

## G3. The route-A families (F01 to F10, X01 to X08, V07 to V09) — closed 2026-12-18 as a partial recovery

**Was missing:** `routeA-predictive-20261212` and `routeA-smoothing-20261212`, which carry the
R-squared, MAE and smoothing readouts.
**Recovered:** the readouts themselves are in the tree and match their own manifests.
`experiments/12_routeA_predictive/out/predictive.json` verifies at sha256 `fb9a1975` and carries the
counts, 21 splits per cell with 0 having both directions positive; `out/folds.csv` and `out/run.log`
are present too. `experiments/15_routeA_smoothing/out/smoothing_aggregate.json` and `out/smoothing.log`
are present.
**Still absent, named exactly:** `inputs/features_12cubed_routeA.npz`,
`inputs/manifest_routeA_162.csv`, `inputs/oasis_cdr.csv`, `out/predictions_oos.csv` and
`out/smoothing.json`.
**Route checked and not taken inside the deadline:** both `regenerate_*.sh` scripts rebuild the run
from the twelve public OASIS-1 release discs, 17 GB, hashes in `inputs/disc_sha256.txt`, but they also
read `manifest_routeA_162.csv` and `oasis_cdr.csv`, which are not in the tree and would have to be
rebuilt from the discs first, and the download does not fit this machine's disk quota beside the
Dallas rerun that G1 needed. Seven discs were fetched and hash-checked before the route was dropped;
nothing from it was committed. The recomputation stays open to anyone with the discs, which are
public and need no account.
**What the rows still need:** the per-row reading the ticket asked for. It is not done, and this
ticket does not claim it.

## G4. The official-MLP family (O01 to O13) — closed 2026-12-18

**Was missing:** `official_mlp_20261212`, the published notebook's own readouts at 205 subjects.
**Closed: a dead end for that package, with the in-tree rebuild replacing its numbers.** Sources
checked: the repository tree, where `experiments/11_official_mlp_rebuild` holds the code and
`out/metrics.json` with `manifest.json`, `inputs.sha256` and `env.txt`; `provenance/archives.txt`,
which lists the name against that directory; the git history of every path matching
`*official_mlp*`, which never held the package's outputs; the delivered bundles on this machine; and
the published paper the research agent checked, Santhoshkumar and Lanitha, *Scientific Reports*,
14 November 2026, doi 10.1038/s41598-026-77108-1, which reports 100 per cent falling to about 46 per
cent and carries none of 0.937, 0.924, 0.607 or 0.549 anywhere in 21 pages. The package behind those
four numbers was never delivered and cannot be recovered.
**What replaced it:** `experiments/11_official_mlp_rebuild/out/metrics.json`, sha256
`7cd7d83e9e599dded72271ed57b0224aafb4a41224041019f802ba0613aa21fc`, which prints 0.9951 and 0.9929
naive against 0.6488 and 0.5820 grouped, recalls 1.0000 and 0.9857 against 0.7926 and 0.3714, and
McNemar 71 against 0 at exact p 8.5e-22. O01 to O05 now carry those numbers, the count each row needs
(204 of 205 subjects, 133 of 205, and the per-class counts), and a note naming the figure each one
replaced; O13 records where the published figures went. The direction strengthens the leakage
argument rather than weakening it.
**Recorded rather than tidied away:** `out/checksums.sha256` names five files that are not in the
tree, the four `predictions_*.csv` exports, which are per-subject and not shipped, and `data/feat.dat`,
the feature array at sha256 `95b2ac16`; and two entries whose hashes no longer match, `manifest.json`
and `README_RUN.md`, both edited after the manifest was written. It also mixes paths relative to two
different roots, so no single `sha256sum -c` verifies it as shipped. The entries stay in place and
that README says which is which.

## G5. The converged linear run's per-fold arrays — closed 2026-12-18

**Was missing:** the ten `probs_*.npz` arrays and the `state1000` receipts of
`research/linear_converged_20261215`, which are what `score.py` reads.
**Closed:** recovered, not lost. The state directory survived the 2026-12-15 pause as
`state1000_and_score_inputs.tgz`, 3,830,957 bytes, sha256
`8c7d080bfba39e94b2d101358a61d0b11a0f3cdcb0d6e7e8281e9c5c376c5764`; its own manifest verifies all 23
files. `replay.py --bundle` on it checks the bundle hash, re-runs `run.py check` and `score.py` and
compares the four cells, the per-class counts and the paired intervals with the committed results:
**0 differences**.
**Why the arrays are still not in Git:** the bundle holds one probability per slice keyed to OASIS
subject ids, so by this repository's own rule it travels with the authorised inputs and stays out of
the tree (`replay.py`, module docstring). The committed `results/cells.json` carries the numbers the
rows cite, and it is what the replay is compared against.
**What a reader reproduces without the bundle, verified 2026-12-18:** the two pinned builders rebuild
the run's inputs byte for byte from the public export — `images.csv` identical (sha256
`872de93f584fb6dcd26255be00927537b8a58b7dde312881f1005969b3101c2e`, 86,437 slices) and both fold files
identical — and the ten fits then take about two minutes on one core. Details and commands in
`research/linear_converged_20261215/README.md`.
**Also corrected in the same pass:** `config.json` recorded the export's sha256 as a 62-character
string that cannot be a hash; it now carries the full
`441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0` with a note of the correction.
`spec.md` stays as frozen.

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
