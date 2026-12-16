# Leakage in the OASIS-1 slice benchmark: what a random-image split hides and what a subject-level split holds

Vaibhav Singh · `vaibhavsinghiitd28@gmail.com` · FAU Pattern Recognition Lab interview task.  
Every number resolves to `claims/claim_table.csv` at tip
[`128907d`](https://github.com/vaibhav11123/oasis-leakage-audit/tree/128907d).

**Abstract.** Slice-wise splits on 2D brain MRI can put the same person in train and test (Yagis et al., *Sci Rep* 11:22544, 2021, doi:10.1038/s41598-021-01681-w). The Kaggle OASIS-1 export (86,437 slices, 347 subjects) is widely used; random-image splits remain common. Under slice-random folds **347/347** subjects share a training slice (N89); grouping costs **6.34** accuracy and **25.43** balanced-accuracy points on a linear 16×16 arm (L10–L11), with both protocols differing also in class stratification. Separate controls then ask distinct questions: wrong-label adoption on a frozen scan (T01–T04), fold-routed position removal (R01–R03), matched same-person exposure (ES01), and frozen border donor swaps (RF01–RF04). Report subject-level splits, patient-level scores, and balanced accuracy; every digit here opens a claim row.

## Task 1 · Split policy × scoring unit

Five folds, seed 20261212; two assignment rules (slice-random vs patient-grouped). The subject arm is stratified by class; the image arm is not — so L10/L11 are protocol gaps, not pure overlap isolation. Patient score: mean slice probabilities within subject, then argmax. Features: 16×16 linear arm (`research/linear_converged_20261215`).

![Slice-random vs patient-grouped: who crosses the fold, and the four cells. Linear 16×16, 347 patients, seed 20261212; L01–L04, L10–L11. Stratification also differs.](../figures/fig_page1_two_by_two.png){w=58}

**Table · Accuracy / balanced accuracy by split and scoring unit** (L01–L08).

| Split | Slice-level (86,437) | Patient-level (347) |
| --- | --- | --- |
| Slice-random | 0.833 / 0.542 (L05/L06) | 0.830 / 0.528 (L01/L02) |
| Patient-grouped | 0.755 / 0.300 (L07/L08) | 0.767 / 0.274 (L03/L04) |
| Gap (patient-level) | — | **6.34** / **25.43** pts (L10/L11) |

Under grouping, patient accuracy equals the always-Non-Demented line (266/347); balanced accuracy collapses minority recall — that is the number to quote. Overlap census with no model: 347 of 347 share a training slice under slice-random, 0 under grouping (N89).

The from-scratch CNN, refitted on the same verified export across hosts, leaks the same way and further. On this box (CPU) 0.8588 and 0.4892 on the slice-random split against 0.6311 and 0.3272 grouped, a gap of 22.77 and 16.20 points, 105 against 26; on Kaggle's CPU 0.8703 / 0.5140 against 0.6744 / 0.3312, 19.59 and 18.28 points, 84 against 16 (C01–C07). Digits differ by machine; the leakage claim does not. The published near-zero accuracy cancellation does not reproduce on the documented recipe.

**What to report for unseen patients.** Split by patient, aggregate then score, report balanced accuracy beside accuracy. Majority baseline: 76.66% accuracy / 25.00% balanced.

## Task 2 · Where in the stack the score moves

**Accuracy by position.** On the stored slice axis (indices 100–160), patient-level accuracy is not flat: mid-stack bands can match or beat the full-series grouped decision, while edge positions sit lower (slice-position sweep; claim family P*). The brief’s “where in the volume” question is therefore answerable as a function of stored index before any removal test.

**Attribution-selected removal.** Fold-routed removal of an attribution-selected middle window then asks whether those selected positions matter under a controlled deletion. Occlusion costs true-class score **−0.0044** [−0.0072, −0.0018]; gradient **−0.0026** [−0.0056, +0.0004] (R01–R02). Both sit inside the **random-window percentile spread** of mean **−0.0019** spanning about −0.0072 to +0.0055 (R03). That spread is the distribution of same-width random deletions — **not** the same object as a paired patient confidence interval on a selected contrast. The figure encodes the distinction: shaded band = random-window percentiles; horizontal marks = paired CIs on the selected edits.

![Fold-routed selected windows vs random-window spread. Paired CI marks selected contrasts; shaded band is the random-window percentile span (R01–R03).](../figures/fig_task2_fold_window.png){w=58}

**Anatomical limit.** How far a JPEG index maps to anatomy is bounded by alignment evidence in the tree, not by assuming decoded volumes on every reviewer’s machine. Attribution remains exploratory on a reconstructed CNN.

**Matched exposure (extension, not a PDF hero).** On 347 patients, eight same-person gallery slots raise accuracy versus an unrelated gallery of equal size: **+10.95** points [7.78, 14.12] (ES01); displayed 86.46% − 75.50% rounds to 10.96 (ES02). Full figure and protocol: [`docs/pages/exposure.md`](pages/exposure.md) · `docs/figures/fig_exposure_sham.png`.

<!--break-->

## Task 3 · Frozen border arms

Frozen-model refit `border_refit_20261215`, four arms: original AUROC **0.788**, self-paste Δ **0** (edit control), same-class donor **0.881**, opposite-class donor **0.582** (RF01–RF04). Headline **0.788 → 0.582**. Shell geometry and mask-only controls are separate experiments (mask-only returned MIXED — no attribution claim).

![Frozen four-arm border refit. Unweighted AUROC; RF01–RF04; self-paste = edit control; donor arms substitute the border.](../figures/fig_task3_frozen_four.png){w=58}

**Wrong-label transfer (extension detail; Task 2 keeps the report space above).** Relabelling a person's own training scans moves the decision on a held-out scan. Populations differ by construction:

| Population | Denominator | Adoption (headline) | Claims |
| --- | --- | --- | --- |
| Targeted (own labels flipped) | **65** subjects | 1-NN **1.000**; learned **0.738–0.985** | T01, T02 |
| Untouched (never targeted) | **75** subjects | learned **0.040–0.227** | T03 |

T03 is not a sloganised “unrelated control” alone: it is the untouched population with its own denominator. Full table, donor controls, and movement-across-fits (N55–N60): long write-up / T01–T04.

## Honesty · AI use and limits

**Where the tool was wrong (lead).** A recomputation of the 5-NN wrong-label decomposition looked four votes off until a per-target trace showed the **224** changed-class votes belonged to the **65-target** swap, not the 140-swap arm; with the binding corrected every contrast reproduces (N70). The verifier exposed a right number on the wrong arm. The AI-use note records six cases where the tool was wrong ([`docs/ai-use.md`](ai-use.md)). Blackout versus donor swap remains a design lesson (different interventions; N52 vs N51), distinct from the frozen four-arm AUROC result above.

**Limits.** Stratification confounds pure overlap attribution for L10/L11; anatomy of JPEG indices unsettled; some `declared_limits` rows lack retained arrays. Prefer subject-level splits, aggregate-before-score, balanced accuracy beside accuracy, and treat border edits as pipeline risk under their own control.

**Reproduce.** `make check` / `make test`; Inspect JSON named in the README Tour; Replay needs authorised bundles; linear cold refit receipt: `research/linear_converged_20261215/results/refit_receipt.json`.

**Data.** OASIS-1 (Marcus et al., *J Cogn Neurosci* 19(9):1498-1507, 2007, doi:10.1162/jocn.2007.19.9.1498); required acknowledgement in `CREDITS.md`. Prior art: Yagis et al., *Sci Rep* 11:22544, 2021, doi:10.1038/s41598-021-01681-w; Santhoshkumar and Lanitha, *Sci Rep*, 14 November 2026, doi:10.1038/s41598-026-77108-1; Young et al., *Diagnostics* 15(18):2348, 2025 (claim rows X04–X06).
