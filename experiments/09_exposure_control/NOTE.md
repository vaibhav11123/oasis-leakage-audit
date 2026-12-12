# Exposure bridge, frozen note (written 2026-12-12 06:37 IST after all 30 fits)

## What was run
Data: Kaggle ninadaithal/imagesoasis, whole (1,322,017,985 bytes). Verified 86,437 JPEGs,
347 subjects, classes 67,222 / 13,725 / 5,002 / 488, subjects per class 266 / 58 / 21 / 2.
19 subjects carry an MR2 second acquisition, all Non Demented (4,636 images), so a panel of
"earlier acquisitions of the same person" would be single-class; the exposure channel used is
therefore the same person's other slices from the same scan, which is the channel an
image-level split creates.

Design (frozen before any fit, see FROZEN.md): 5 subject-level folds, panel 70/70/69/69/69.
Fixed evaluation panel = 20% of each panel subject's sampled slices (4,251 images), identical
in both arms, in no training set. Arm A trains on panel subjects' remaining slices
(3,347-3,615 images) + training-only subjects; arm B trains on training-only subjects only,
same count (17,298 vs 17,098-17,298) and same per-class composition. Recipe identical:
64x64 grayscale, Conv 16/32/64 + BN + maxpool + GAP, Adam 1e-3, batch 64, 3 epochs,
unweighted CE, same weight and batch-order seeds. Sample = every 4th slice, 21,622 images.
Three seeds per fold per arm = 30 fits.

## What it shows
Pooled over 347 subjects, per seed (accuracy / balanced accuracy, A exposed vs B unexposed):
  seed 0: A 0.7003 / 0.3768   B 0.5879 / 0.3266   dacc +0.1124  dbal +0.0502
  seed 1: A 0.6311 / 0.3643   B 0.7550 / 0.2732   dacc -0.1239  dbal +0.0911
  seed 2: A 0.8156 / 0.3671   B 0.7925 / 0.3487   dacc +0.0231  dbal +0.0185
Seed-averaged: dacc +0.0041 (subject bootstrap 95% [-0.017, +0.026]); dbal +0.0560
([+0.030, +0.088]); fold-seed level dbal +0.0636 (t95 [-0.013, +0.140]).

Per-fold accuracy gap A-B, the primary result:
  fold  seed0   seed1   seed2   mean +- sd over seeds
  f0   +0.157  -0.014  +0.086   +0.076 +- 0.070
  f1   +0.571  -0.357  +0.014   +0.076 +- 0.382
  f2   -0.203  -0.058  +0.043   -0.072 +- 0.101
  f3   +0.058  -0.232  -0.029   -0.068 +- 0.121
  f4   -0.029  +0.043  +0.000   +0.005 +- 0.030
15 fold-seed gaps: mean +0.003, sd 0.199, range -0.357 to +0.571, positive in 7 of 15.

Per-class recall change A-B, seed-averaged, against the audit's image-random minus grouped:
  Mild         +0.206 (sd 0.137)   audit +0.762   agree
  Moderate     +0.000 (sd 0.000)   audit +0.000   agree (trivially)
  NonDemented  -0.016 (sd 0.168)   audit -0.184   agree
  VeryMild     +0.023 (sd 0.156)   audit +0.551   agree
  Pearson r over the four classes = 0.81.

Degeneracy, recorded as the finding: 25 of 30 fits have Non Demented as their modal predicted
class. The modal class agrees between arms in 10 of 15 fold-seed pairs. In those 10 pairs the
mean absolute accuracy gap is 0.038; in the 5 pairs where the arms collapsed into different
classes it is 0.304 (range -0.357 to +0.571). Every large accuracy gap is a basin difference.
Within the 10 same-basin pairs, balanced accuracy still moves in the exposure direction:
mean dbal +0.075, positive in 7 of 10, while dacc is +0.012.

## What it cannot show
At this budget the fits collapse into a single class and which class is partly arbitrary, so
no per-class recall here can be read as a graded effect of exposure. The per-class direction
agrees with the audit only after averaging three seeds, at roughly a fifth of the audit's
balanced-accuracy move and a quarter to a twenty-fifth of its per-class moves, with
seed-to-seed SDs larger than the mean change for Non Demented and Very mild. The
balanced-accuracy advantage survives the subject-level bootstrap but not a fold-seed level
interval. This design therefore cannot establish the magnitude of the exposure effect, and
cannot separate a small real effect from fit noise.

## Sentence
The benchmark's class-error cancellation remains unexplained by controlled exposure rather
than contradicted by it: exposure reproduces the direction of the audit's class-level
movement but only at a fraction of its magnitude, inside a regime where a three-epoch fit
collapses to one class and which class it picks is largely a property of the seed.
