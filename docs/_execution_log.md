# Execution log — FAU ranking-grade archive

**Mode:** ONE-CLICK AUTOPILOT  
**Plan tip expected:** `1a06e28`  
**Started:** 2026-12-16  
**Finished (agent):** 2026-12-16 — Release candidate prepared; **HARD STOP** for Vaibhav commit/push/visibility

## DoR (Definition of Ready)

| Criterion | Result |
| --- | --- |
| Intent: FAU 3-pager + README door + technical index; owner Vaibhav | PASS |
| Scope in/out explicit | PASS |
| Acceptance = brief + route tests; score diagnostic | PASS |
| Mandatory paths exist (scores, sham, claim_table, submission.md) | PASS |
| RF*/ES* templates + figure recipe in plan | PASS |
| No commit/push without explicit user turn | PASS |
| Failed check → rework, never silent complete | PASS |
| Ambiguity ≤ A1 | PASS (A0) |
| This log stub | PASS |
| User authorized Build/execute = full autopilot | PASS |

**DoR decision:** Approved → Baseline

---

## Packet: BASELINE

Revision at start: `1a06e281b74d2dd892b21ede5f6a460cdc7bbd3e`  
Dirt: clean at start; working tree dirty at RC with uncommitted ranking-archive edits.

### Numbers opened (anchors)

| Anchor | Value | Source |
| --- | --- | --- |
| L10 / L11 | 6.34 / 25.43 | `claims/claim_table.csv` → linear_converged cells |
| Border unweighted | 0.7876 / 0.7876 / 0.8807 / 0.5819 | `research/border_refit_20261215/outputs/scores.json` |
| Sham contrast | +10.951 → **10.95**; display 86.46−75.50 → **10.96** | `research/exposure_curve_20261215/outputs/sham.json` |
| Refit receipt | `probs_identical_to_bundle: true` | `research/linear_converged_20261215/results/refit_receipt.json` |
| Aggregate cells | grouped 0.7666 / 0.2736 | empty-dir `aggregate/check.py` |

**Decision:** Approved

---

## Packet: PATH HYGIENE

| Step | Result |
| --- | --- |
| H.1 inventory draft | `docs/_inventory_draft.md` — 22 experiments + probes |
| H.2 README first screen | submission / REPRODUCE / ai-use / CREDITS / technical index; AGENTS → footer |
| H.3 banners | pipeline, claim-inventory, claim-check, WORK, HANDOVER |
| H.4 voice | `docs/_voice_defects.md` stub |
| H.5 no deletes | PASS |

**Decision:** Approved

---

## Packet: EVIDENCE

| Step | Result |
| --- | --- |
| E.T3 | task3-shortcuts.md frozen four arms; RF01–RF04; no unrun/below-chance lead |
| E.T2 | task2 three-part; spread ≠ paired CI; links attribution + task2-anatomical |
| E.T1 | stratification sentence on evaluation + submission + README |
| E.SHAM | ES01–ES02; exposure.md explains 10.95 vs 10.96 |
| E.MISC | REPRODUCE cites refit_receipt; N42 census 178 path / 291 rows; purge active 10.4/32.9; `make check` 0 |

**Decision:** Approved

---

## Packet: TASK3 FIRST PATH

| Step | Evidence |
| --- | --- |
| Figure script | `docs/figures/fig_task3_frozen_four.py` reads scores.json |
| PNG Read | Four arms only; AUROC 0.788 / 0.788 / 0.881 / 0.582; amber on opposite; RF01–RF04 footer |
| Visual QA | PASS — parallel panels; no shell/mask; squint hierarchy OK |
| Cold-reader 15s | “Edit paste does nothing; opposite-class border drops AUROC 0.788→0.582” |
| Wire | task3 page + submission.md + README Task 3 card |
| Draft PDF | `docs/submission.pdf` — 2 pages (brief allows 2–3; W10 length PASS) |
| Route ≤2 clicks | README → task3-shortcuts.md → scores.json |

**Decision:** Approved

Taste note (Nature/Wong): one accent (amber) for “what changed”; navy for structure; ground `#fbfaf7`; no drop shadows; parallel construction across four panels.

---

## Packet: EXPAND

| Step | Result |
| --- | --- |
| X.1 README door | Directory dump removed; technical index linked |
| X.2 technical index | `docs/README.md` — 22 exp + 31 probes status+link |
| X.3–X.4 routes | Task1/2/3, sham, reproduce cards with Inspect/Replay |
| X.6 sibling figures | `fig_task2_fold_window`, `fig_exposure_sham` + visual QA |
| X.8 ai-use | Lead = blackout; ties to frozen four-arm |
| X.9 submission | Editorial 2-pager with Task3 figure + ES01/ES02 + RF* |
| X.10 make check | Exit 0 |

**Decision:** Approved

---

## Packet: REVIEWER PATH

| ID | Check | Result |
| --- | --- | --- |
| R.1 | Five route acceptances | PASS — see routes below |
| R.2 | Draft 3-pager rebuilt | `docs/submission.pdf` (2 pp) |
| R.3 | Page visual QA | p1: four-cell + Task2/exposure; p2: frozen four-arm figure legible |
| R.4 | Technical index | 22+31 MATCH tree |
| R.5 | Task3 four arms only | PASS (PNG + PDF) |
| R.6 | Sham 10.95 vs 10.96 | PASS in submission + exposure |
| R.7 | Voice/hygiene | Banners + AGENTS demoted |
| R.8 | make check && make test | both 0 |

**90s:** Split leaks people; grouping costs ~6.3 / 25.4; border donor opposite drops AUROC.  
**5-min:** README → Task3 → scores.json Inspect; Replay needs private bundle + receipt.

**Click paths recorded**

1. Task3: README §3 Task3 → `docs/pages/task3-shortcuts.md` → `outputs/scores.json` (≤2)  
2. Task1: README lead → L01–L11 / `docs/evaluation.md` stratification  
3. Task2: README Task2 → task2-slice-position → `routed.json`  
4. Sham: README Exposure → exposure.md → `sham.json` ES01/ES02  
5. Aggregate: REPRODUCE / `research/linear_converged_20261215/aggregate/check.py` → 0 problems  

**Decision:** Approved

---

## Packet: RELEASE CANDIDATE

| Step | Result |
| --- | --- |
| RC.1 checks | `make check` 0; `make test` 0 |
| RC.2 aggregate | 4 cells, 0 problems (grouped patient 0.7666 / 0.2736) |
| RC.3 handover PDF | `docs/submission.pdf` Read; Task3 figure present |
| RC.4 Inspect routes | No private path required for Inspect of scores/sham/routed |
| RC.5 completeness | technical index covers tree |
| RC.6 diagnostic | ~87 → presentation/nav lift (score diagnostic only) |
| RC.7 | **HARD STOP** — commit / push / visibility need Vaibhav’s explicit word |

### Page counts (wkhtmltopdf 0.12.6 local)

| PDF | pages | note |
| --- | --- | --- |
| submission.pdf | 2 | brief 2–3; W10 length PASS |
| writeup-short.pdf | 12 | W10 band 12–14 |
| writeup.pdf | 20 | W10 band 20–22 (was 22 at tip; census edit + engine) |

### Claim spine delta

+ RF01–RF04, ES01–ES02; N42 → 178 path / 291 rows.

### Not committed by agent

- No `git commit`  
- No `git push`  
- No visibility change  
- `.local/wkhtmltox` gitignored (PDF toolchain on this machine)

**Decision:** Release candidate ready — awaiting Vaibhav.
