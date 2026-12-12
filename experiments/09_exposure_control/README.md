# 09 The matched-exposure control

**Paper:** section 2, "The cancellation was attacked directly and not closed".
**Claim rows:** E01-E04.

## Provenance: reconstructed, not the working copy

This code was **not** delivered by the agent that ran it. That agent was deleted before
its code was collected, and these files were reconstructed from its archived transcript,
where each file appears as a heredoc inside the shell command that wrote it. Two files
were later edited by inline Python rather than rewritten, and both of those edits were
recovered and applied.

Read the code with three caveats:

1. The transcript is the only source. An edit that left no trace in it would be missing
   here.
2. The two inline edits were re-applied by hand, not recovered as patches.
3. The files compile, but they have **not been re-run against the reported numbers**,
   because the inputs, the fold arrays, the model weights and the per-fit predictions are
   not in the archive.

`FROZEN.md` and `NOTE.md` are the run's own frozen spec and frozen note, recovered the
same way. They are the authority on the design and on what the run showed.

## The numbers it is supposed to produce, from the paper's own rows

- seed-averaged accuracy +0.0041 [-0.017, +0.026] and balanced accuracy +0.0560
  [+0.030, +0.088] (E01);
- on the ten same-basin fold-seed pairs, balanced accuracy +0.0747 and accuracy +0.0115
  (E02), with the paired difference between the two movements at +0.0633 (E03);
- 25 of the 30 fits collapsing to Non Demented, which is why the control cannot be
  separated from fit noise at this size;
- per-class direction agreement with the audit at Pearson r = 0.81 over the four classes
  (E04).

Those numbers come from the transcript's own recorded outputs. They are not re-derived
here, and this directory does not claim to reproduce them. What can be checked without the
inputs is that the code compiles and that its design matches `FROZEN.md`.

## Scripts

| file | stage |
| --- | --- |
| `prep.py` | the Kaggle zip to a 64x64 grayscale array, every fourth slice, 21,622 images |
| `build_folds.py` | five subject-level folds stratified by class, seed 2026, and the fixed 20% evaluation panel per fold, seed 4242 |
| `cnn_fit.py` | one fit: one fold, one arm, one seed, with the frozen 16/32/64 convolutional recipe |
| `run_all.py` | the 30-fit budget runner: five folds, two arms, three seeds |
| `eval_preds.py` | scoring the stored fits: per-subject mean softmax, argmax, accuracy, balanced accuracy |
| `analyze.py`, `analyze3.py` | the paired A-B differences, the subject bootstrap with seed 7, the per-class direction comparison, and the fold-seed and same-basin accounting behind E02 and E03 |

## Seeds and hyperparameters, from FROZEN.md

Folds seed 2026; evaluation panel seed 4242; torch seed 1234; batch-order seed 1000 plus
the fold, identical across arms; bootstrap 1,000 resamples with seed 7; three seeds per
fold per arm, so 30 fits; 64x64 input; Conv 16/32/64 with batch norm and max pooling;
global average pooling; linear to 4 classes; Adam at 1e-3; batch 64; three epochs;
unweighted cross-entropy.

## Inputs

`<root>/kaggle/imagesoasis.zip`, the Kaggle export, 1,322,017,985 bytes as recorded in
`FROZEN.md` (public, a free Kaggle account is enough), and the working arrays that
`prep.py` and `build_folds.py` write under `<root>/exposure/work`. No array and no weight
is shipped.

## Read it as what it is

This is not reproducible in the same sense as the other experiments here: the code is a
reconstruction and the numbers are quoted from the run's own record. The paper's
conclusion about this control is that it could not be closed, and this directory is the
evidence for that conclusion rather than a reproduction of it.
