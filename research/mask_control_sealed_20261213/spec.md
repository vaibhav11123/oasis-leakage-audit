SHA-256 (body): 63e3afdbca622e6da47a34ea53dfc334e6e481dcb54e3de35775fac3759b0e62
# Pre-registration: the mask-only attribution control, on the 258-feature probe

## 1. What this is and is not

This seals a probe study of the failure mode where the pattern of removed pixels, rather than the evidence inside them, carries the prediction. It runs on the repository's 258-feature linear model and on nothing else.

It is explicitly not evidence about her architecture. The instrument here is a multinomial logistic regression over a 16 by 16 greyscale downsample, and her model is a ResNet-18 at 224 pixels. A result on this probe says what a linear model over a coarse grid does when its own saliency pattern is transplanted from another person. It does not transfer to her heatmaps, and no sentence in the write-up may imply that it does. The real control on her architecture is described in section 11 and stays queued behind freezing that arm.

It is also a different question from the brain-mask result already in hand. That result is about anatomical masks; this one is about saliency masks. Section 8 carries the earlier numbers so they are not confused with these.

## 2. The instrument

The model is the one the four cells used: a multinomial logistic regression on 16 by 16 greyscale slices plus the slice mean and standard deviation, 258 features, L2 penalty 1e-3, five folds, seed 20261212, aggregation by the mean of per-slice probabilities. It is re-fitted deterministically from the 258-feature dump, one vector per slice for all 86,437 slices with subject and class ids. Nothing is retuned, no hyperparameter moves, and the folds are the same folds, verified group-disjoint by the trustcv validator before the run.

The probe needs only that dump. Its input is the 258 features, so a mask is applied in feature space and no image is read. That is why this runs in minutes on one core while the ResNet control does not.

## 3. The attribution, defined for this model

The attribution is exact rather than approximated, because a linear model over a 16 by 16 grid has no hidden layer to attribute through. For a slice and its predicted positive class, the attribution of cell i is the model's weight for that cell multiplied by the cell's input value, with the class's intercept excluded. That gives a 16 by 16 map whose cells sum, together with the mean and standard deviation terms, to the class's logit.

The mask is the set of the 64 cells with the largest attribution for that class, which is a quarter of the grid, with ties broken in row-major order so the mask is reproducible from the dump alone. No other threshold is used and none is chosen after seeing an effect.

## 4. The three masks

**Own mask.** The mask defined in section 3 for that slice's predicted positive class.

**Donor mask.** A mask of the same size, 64 cells, taken from another participant at the matched slice level. The donor rule is fixed now: participants are ordered by ascending subject id, a derangement of that order is drawn with seed 13, so no participant donates to themselves, and each participant receives exactly one donor for the whole study. The matched slice level is operational: the donor's slice is the one sitting at the same quantile position inside that donor's own slice range as the query slice sits inside its own, rounded to the nearest index. This is a substitute for a verified anatomical slice mapping, not a verification of one, and it is stated as such.

**Random mask, the null floor.** One hundred masks of 64 cells each, drawn uniformly with seed 13 from the same slice, applied through the identical code path. This is the pre-registered null that fixes what counts as an effect at all.

## 5. The two fill methods

**Zero fill.** Every masked cell is set to zero in the feature vector.

**Blur fill.** Every masked cell is replaced by the value of a Gaussian-smoothed copy of the same slice, sigma fixed at two cells, computed from the unmasked slice, so the fill preserves local context rather than inserting a flat patch.

Both fills are applied to all three mask types. No third fill method is added later, and a result that holds in one fill and not the other is reported as mixed.

## 6. The score

For each slice, the margin is the predicted probability of the positive class minus the predicted probability of the control class. The subject's score is the mean of its slices' margins, using the same aggregation as the four cells.

The effect of a mask is the unperturbed margin minus the masked margin, so a positive value means the mask lowered the margin. Effects are reported per participant, paired across mask types, and every interval resamples participants rather than slices, at 1,000 resamples.

## 7. The decision rule, locked before the run

The primary comparison is the own-mask effect against the donor-mask effect, paired by participant, in each fill method.

- **Similar effects.** If the paired difference has an interval covering zero and its point estimate lies inside the 95 per cent band of the random-mask null, then the pattern of removed cells alone can produce the change, and a shared spatial pattern could explain the heatmaps. The write-up says that, in those words, and makes no claim about sensitivity to highlighted locations.
- **Own mask consistently larger.** If the paired difference excludes zero in the direction own greater than donor, and the own-mask effect exceeds the 97.5th percentile of the random-mask null, in both fill methods, then the scan's own map has a larger effect under these edits, which supports sensitivity to the highlighted locations. The claim is limited to that: sensitivity under these two edits, on this instrument.
- **Mixed.** If own is larger in one fill and not the other, or the difference excludes zero but does not clear the null floor, both numbers are reported and no claim is made either way.

The null case is reported with the same table, the same intervals and the same sentence structure as the positive one.

## 8. What is already known, carried in rather than rediscovered

Mask geometry alone carries 91 to 97 per cent of nearest-neighbour transfer with no diagnostic label, at AUC 0.49 to 0.63 against 0.62 to 0.83 on pixels. That is a result about brain masks, and it is the reason this control exists at all: geometry is already known to be informative in this pipeline, so a saliency pattern that behaves the same way on two different people would be the same failure in a new place.

This probe is not that measurement. It asks whether a saliency mask from another person produces the same change as the scan's own, which is a question about attribution rather than about anatomy.

## 9. The standing limit

Anatomical claims still need independent landmarks. Nothing in this document, whatever the result, licenses a statement about which brain region a model uses, because the instrument is a 16 by 16 grid and the mask is 64 of its cells. Region-level claims require registration to an atlas and are outside this study.

## 10. Sufficiency and precision

The panel is the 347 subjects already in the export, and it is fixed. The study reports a comparison only if at least 300 participants have a usable predicted positive class and a donor. Between 200 and 299 it reports descriptives and no claim. Below 200 it reports the count and says in those words that the panel is too small to answer.

Precision is judged against the null floor rather than against a number invented in similarity units: the interval on the paired difference must be narrower than the 95 per cent band of the random-mask null. If it is wider, the study is reported as inconclusive with its numbers, not as a small effect.

## 11. What the real control on her architecture still requires

Named here so the two are never confused later. A frozen ResNet-18 at her exact configuration, 224 RGB, ImageNet weights, classifier replaced, AdamW at 1e-4, five epochs, RandomRotation five degrees, Normalize 0.5, with the weights saved and identified by hash and the preprocessing recorded beside them. HiResCAM as the primary attribution, because it carries a faithfulness guarantee for a CNN ending in one fully connected layer, with Grad-CAM as the comparability check. The native activation grid defined as that model's last convolution layer, 7 by 7 at 224 input. A verified slice mapping, either the release index with its meaning stated or a registered anatomical reference. Only then does a heatmap claim on her architecture become testable, and it takes its own sealed addendum with those four things named by hash.

## 12. What is open before the run

The 258-feature dump. It is the same artifact the blocking experiment E15 requires, one vector per slice for 86,437 slices with subject and class ids, and neither study can run without it. Whichever runs first writes it for the other. Nothing else is outstanding: the model is deterministic from the dump, the folds are fixed, the seeds are fixed, and the masks are defined by rules that read only the dump.

## Freeze record

Probe pre-registration sealed 2026-12-12 22:31:58 IST (+0530), before any mask was applied and before the dump exists. SHA-256 of the untouched body is recorded in the first line and in HASHES.md. It is not committed to the repository from this task, which holds no checkout; it is handed over as a sealed file for the tree to commit.

**Source record**

- The failure mode this checks: the published attribution audit reporting that removed-pixel patterns alone predicted CIFAR-10 classes at nearly 80 per cent.
- The instrument and its four cells, and the brain-mask numbers in section 8, are the repository's own results as reported in the research document at generation 32 (`research/research-map-20261213.pdf`), superseded by the write-up wherever the two disagree


## Declared values

| value | declared | file |
| --- | --- | --- |
| `fill.zero.own_minus_donor` | 0.00372 | `results/sealed_out.json` |
| `fill.zero.own_minus_donor_ci[0]` | 0.00138 | `results/sealed_out.json` |
| `fill.zero.own_minus_donor_ci[1]` | 0.00642 | `results/sealed_out.json` |
| `fill.blur.own_minus_donor` | 0.23653 | `results/sealed_out.json` |
| `fill.blur.own_minus_donor_ci[0]` | 0.19700 | `results/sealed_out.json` |
| `fill.blur.own_minus_donor_ci[1]` | 0.277095 | `results/sealed_out.json` |
| `fill.zero.own_mean_subject_level` | 0.7559 | `results/sealed_out.json` |
| `fill.zero.donor_mean_subject_level` | 0.7522 | `results/sealed_out.json` |
| `fill.blur.own_mean_subject_level` | 0.6277 | `results/sealed_out.json` |
| `fill.blur.donor_mean_subject_level` | 0.3911 | `results/sealed_out.json` |
| `fill.zero.random_null_subject_p97_5` | 1.2719 | `results/sealed_out.json` |
| `fill.blur.random_null_subject_p97_5` | 0.7785 | `results/sealed_out.json` |
