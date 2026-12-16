<!--
Canonical print PDF: docs/submission/main.tex → docs/submission.pdf (Tectonic).
This Markdown mirror carries the same scientific numbers for claim coverage and
the ledger. Keep tokens aligned with main.tex when either changes.
-->

# Patient Overlap in the OASIS-1 MRI Slice Benchmark

Vaibhav Singh · Indian Institute of Technology Delhi  
FAU Pattern Recognition Lab internship assignment · December 2026  
[Email](mailto:vaibhavsinghiitd28@gmail.com) ·
[Personal website](https://vaibhav11123.github.io/) ·
[Code and evidence](https://github.com/vaibhav11123/oasis-leakage-audit)

**Abstract.** We audited 86,437 MRI slices from 347 patients in the Kaggle OASIS-1 export. Random slice splitting put all 347 patients on both sides of a training–evaluation boundary. Grouping by patient removed the overlap. Grouped accuracy matched the majority baseline at 76.66%, while balanced accuracy fell from 52.79% to 27.36%. In a separate matched gallery experiment, same-patient replacements raised accuracy by 10.95 percentage points over unrelated replacements.

## 1. Patient overlap and scoring

Prior work documented slice-level leakage in brain MRI and measured patient overlap in this same Kaggle export. We compared random-slice and patient-grouped five-fold protocols using the export’s four folder labels. Within each protocol, we scored the same held-out predictions per slice and per patient. Patient predictions used mean slice probabilities. The grouped folds were class-stratified and the random-slice folds were unstratified.

All ten initial linear fits reached the 200-iteration cap. We raised the cap for both protocols and refitted. All ten met the convergence criterion, and the grouped patient-level scores stayed unchanged ([convergence record](https://github.com/vaibhav11123/oasis-leakage-audit/blob/1855fc1/research/linear_converged_20261215/README.md)).

Measured patient overlap was 347/347 under random slice splitting and 0/347 under patient grouping (N89).

**Table 1. Linear baseline by split policy and scoring unit.**

| | Random slice accuracy | Random slice bal. acc. | Patient-grouped accuracy | Patient-grouped bal. acc. |
| --- | ---: | ---: | ---: | ---: |
| Per slice · 86,437 | 83.29% | 54.17% | 75.46% | 29.97% |
| Per patient · 347 | 83.00% | 52.79% | 76.66% | 27.36% |

Patient-level differences, random slice minus patient-grouped, were +6.34 percentage points in accuracy (95% CI 4.03 to 8.93) and +25.43 points in balanced accuracy (95% CI 9.17 to 41.60). Intervals use paired patient resampling. These gaps compare two protocols that also differ in stratification (grouped class-stratified; random-slice unstratified), so they are protocol contrasts, not a pure overlap effect. [Check the four scores](https://github.com/vaibhav11123/oasis-leakage-audit/tree/1855fc1/research/linear_converged_20261215/aggregate) · [bootstrap JSON](https://github.com/vaibhav11123/oasis-leakage-audit/blob/1855fc1/research/linear_converged_20261215/results/bootstrap.json).

The grouped model and an always–Non Demented baseline both classified 266 of 347 patients correctly. On class supports 266 / 58 / 21 / 2, Mild and Moderate recalls were zero and the Very Mild share supplied the only gain over chance. The model gained seven correct Very Mild predictions and lost seven correct Non Demented predictions relative to the baseline. Balanced accuracy, the mean of the four class recalls, rose from 25.00% to 27.36%. Across the CNN refits, patient-level accuracy was 19.59–22.77 points higher under random slice splitting ([CNN runs](https://github.com/vaibhav11123/oasis-leakage-audit/blob/1855fc1/research/cnn_refit_20261215/run_table.json)).

## 2. Slice position and window removal

In the linear model, grouped slice accuracy ranged from 71.4% to 77.3% across the 61 stored positions. The reconstructed CNN gave a different question: gradient attribution was nearly flat, while occlusion peaked in the middle of the sampled range. We selected a 17-position window per fold using training-side data, then excluded the corresponding slice predictions when aggregating that fold’s held-out patient scores. We repeated the comparison with 200 equal-width random-window evaluations.

The gradient and occlusion windows changed mean true-class score by −0.0026 and −0.0044, respectively. Both point estimates fell within the random-window reference span. We also checked the export-to-native slice indices. The sampled indices matched, but the available registration did not establish a common anatomical plane across patients.

[Position data](https://github.com/vaibhav11123/oasis-leakage-audit/blob/1855fc1/results/slice_position.csv) · [Removal results](https://github.com/vaibhav11123/oasis-leakage-audit/blob/1855fc1/research/window_removal_20261215/outputs/routed.json).

## 3. Border substitution in a frozen model

The earlier blackout and donor-swap probes changed the border in different ways. In the refit, we added a self-paste control to check the editing operation. We froze the logistic model within each patient-disjoint fold and changed only the outer two-pixel ring of its 16 × 16 inputs. Donor rings came from training-fold patients at the same stored position.

Self-paste left AUROC unchanged. Same-class donor borders raised AUROC to 0.881. Different-class donor borders reduced it from 0.788 to 0.582 (paired change −0.206, 95% CI −0.277 to −0.136). The tested model was sensitive to the substituted ring. Which features in the ring account for the effect remains open.

[Protocol](https://github.com/vaibhav11123/oasis-leakage-audit/blob/1855fc1/research/border_refit_20261215/outputs/protocol.json) · [Arm scores](https://github.com/vaibhav11123/oasis-leakage-audit/blob/1855fc1/research/border_refit_20261215/outputs/scores.json).

## 4. Controlled exposure and wrong-label transfer

The exposure curve first compared same-patient replacement with zero exposure. To separate whose slices entered the gallery from the act of replacement, we filled the same eight slots with either same-patient slices or unrelated slices matched on class and stored position. With the same 5-nearest-neighbour rule and 347-patient panel, the same-patient condition was 10.95 percentage points more accurate (95% CI 7.78 to 14.12).

**Table 2. Accuracy at the same eight replacement slots.**

| Gallery replacement source | Patient accuracy |
| --- | ---: |
| Same-patient slices | 86.46% |
| Matched unrelated slices | 75.50% |

The paired difference uses unrounded scores. [Matched comparison](https://github.com/vaibhav11123/oasis-leakage-audit/blob/1855fc1/research/exposure_curve_20261215/outputs/sham.json) · [Dose curve](https://github.com/vaibhav11123/oasis-leakage-audit/blob/1855fc1/docs/pages/exposure.md).

In a separate OASIS-1 volume experiment, we changed training labels while holding the evaluation acquisition fixed. A 1-nearest-neighbour rule adopted the imposed label for 65 of 65 targeted subjects. The unrelated comparator could match the flip direction for only 33 upward targets. In that post-hoc direction-matched subset (33 of 65), the 5-nearest-neighbour vote fraction shifted by +0.200 toward the imposed label relative to the unrelated comparator (95% CI +0.105 to +0.297). [Wrong-label design](https://github.com/vaibhav11123/oasis-leakage-audit/blob/1855fc1/docs/wrong-label.md) · [Matched estimate](https://github.com/vaibhav11123/oasis-leakage-audit/blob/1855fc1/research/path3_out/delivered/recomputed.json).

## 5. Limits and reproducibility

For evaluation on unseen patients, split by patient, aggregate predictions before scoring, and report class recalls and balanced accuracy alongside accuracy. A matched-stratification control would isolate overlap from the protocol difference named beside Table 1. Verified anatomical registration would be needed to interpret stored slice indices as anatomical levels. The published CNN accuracy cancellation of −0.3 points does not reproduce on this export: patient-level accuracy inflation under random slice splitting runs from 19.59 to 22.77 points across retained refits ([CNN runs](https://github.com/vaibhav11123/oasis-leakage-audit/blob/1855fc1/research/cnn_refit_20261215/run_table.json)).

**Reproducibility.** The aggregate checker recomputes the linear scores and paired correctness test from the supplied counts. Prediction replay and refitting have separate input requirements and receipts. The experiment index also covers the CNN reconstruction sweep, intensity and mask controls, acquisition crossover, and scanner analyses. [Check the four scores](https://github.com/vaibhav11123/oasis-leakage-audit/tree/1855fc1/research/linear_converged_20261215/aggregate) · [Replay or refit](https://github.com/vaibhav11123/oasis-leakage-audit/blob/1855fc1/REPRODUCE.md) · [Full experiment index](https://github.com/vaibhav11123/oasis-leakage-audit/blob/1855fc1/docs/README.md).

**AI use.** AI suggested that a discrepancy in the 5-nearest-neighbour vote count came from a tie. A per-target trace found no tie at that rank and showed that the count had been assigned to the wrong swap arm. Correcting the arm label recovered the recorded contrasts. The AI-use note records six cases where the tool was wrong ([AI-use record](https://github.com/vaibhav11123/oasis-leakage-audit/blob/1855fc1/docs/ai-use.md)).

## Acknowledgment

Data were provided in part by OASIS. Principal Investigators: D. Marcus, R. Buckner, J. Csernansky, J. Morris. Grant numbers: P50 AG05681, P01 AG03991, P01 AG026276, R01 AG021910, P20 MH071616, U24 RR021382. [CREDITS.md](https://github.com/vaibhav11123/oasis-leakage-audit/blob/1855fc1/CREDITS.md).

## References

1. Marcus et al. OASIS cross-sectional MRI. *J Cogn Neurosci*, 2007. DOI 10.1162/jocn.2007.19.9.1498.
2. Aithal. *OASIS Alzheimer's Detection*. Kaggle dataset.
3. Yagis et al. Data leakage in brain MRI classification with 2D CNNs. *Sci Rep*, 2021. DOI 10.1038/s41598-021-01681-w.
4. Santhoshkumar and Lanitha. Patient-level and duplicate-image leakage in OASIS and KAAD. *Sci Rep*, 2026. DOI 10.1038/s41598-026-77108-1.
