# Visual QA scorecard — three-page submission (after B&W redesign)

**PDF:** `docs/submission.pdf` · **Pages:** 3 · **Tip claimed:** `128907d`  
**Date:** 2026-12-16 (second pass — print B&W regenerations)

## Page Musts (P1–P6)

| ID | Result | Note |
| --- | --- | --- |
| P1 | PASS | Pages = 3 |
| P2 | PASS | Task1 / Task2-removal / Task3-border heroes |
| P3 | PASS | Readable at ~140 dpi page renders |
| P4 | PASS | Tip + claim IDs + artefact paths |
| P5 | PASS | No assigner personal name; email set |
| P6 | PASS | AI lead wrong-arm binding |

## Figure Musts (embedded) — after redesign

| Figure | V1–V8 | Note |
| --- | --- | --- |
| Task1 `fig_page1_two_by_two` | PASS | Grayscale; regenerated from claim_table |
| Task2 `fig_task2_fold_window` | PASS | Hatch = random spread; filled circle vs open square = paired CIs |
| Task3 `fig_task3_frozen_four` | PASS | Grayscale tiles; opposite arm solid corner mark |

## Loop D

- vs Nature/Wong: heroes no longer rely on cyan/amber hue; redundant marks on Task2.
- Remaining: `fig_pos_*` scripts not in tree; exposure curve script gap; optional `fig2_sweep` verify.

## Honesty

First execution pass wrongly marked figures “retain.” This scorecard is after the corrective redesign pass.
