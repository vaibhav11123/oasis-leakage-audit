# What this probe can and cannot show

This instrumented probe cannot measure leakage. That is a limit of this configuration, not of the
reconstruction, and the difference matters for what the document may claim.

## Why it cannot
- The random arm sits on the do-nothing baseline. 267 of 347 subjects correct, against 266 for a
  classifier that answers non_demented for every subject. Balanced accuracy 0.2543103448275862
  against 0.25, which is one very_mild subject out of 58.
- The grouped arm is also mostly collapsed. 251 correct, fifteen below do-nothing, balanced
  accuracy 0.3454649554921787.
- A leakage estimate needs an arm that fits, and then decays when patients are held out. Here
  there is no fitted model to decay. The inflation figure this run reports (+4.61 accuracy points,
  -9.12 balanced points) is the difference between two collapsed predictors, and it should not be
  quoted as a leakage measurement.
- The reason is the recipe, not the data: 266 non_demented, 58 very_mild, 21 mild and 2 moderate
  subjects, three epochs, no class weighting, subject-level argmax over averaged slice softmax.
  The majority class is 76.7% of subjects, so an underfitted model lands there.

## What it does support
- The split reproduces: 60,505 / 12,966 / 12,966 slices, all 347 patients present in all three
  splits, no class missing.
- The input identity reproduces: X.npy sha256 df8dcfff80667b1eef38cc841f6ecd614cedbec4950d2804421ac6eed8952e76,
  identical on CPU and on two GPU runs.
- The subject-level collapse is reproducible: three GPU runs on one T4 and one CPU run all land at
  or below the do-nothing baseline on the random arm, and the grouped arm stays within a few
  points of it.

## What is not being said
This is not a claim that the reconstruction cannot measure leakage. The documented-recipe rebuild
puts the random arm at balanced accuracy 0.4892, and the published arm at 0.567, both far above the
0.25 baseline. Both numbers are claim row C02's, and both are in
`research/cnn_rerun_20261213/results/rerun_cells.json`, which that row names and that probe's
`spec.md` declares them from; nothing in this package carries either of them. This probe never reaches that. The gap between this
probe and those arms is a gap in the recipe, and it is the honest centre of the document.

## What would change it (named, not run)
1. Train to convergence rather than three epochs, and record the training loss, so an underfit
   model reads as underfit instead of as a result.
2. Weight or oversample the minority classes, or use a class-balanced loss, so the subject-level
   argmax has a reason to leave the majority class.
3. Put the do-nothing baseline beside every cell in metrics.json, so no reader can mistake a
   collapse for a leakage measurement.
