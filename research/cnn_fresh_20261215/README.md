# cnn_fresh_20261215

The four-cell comparison from a run whose inputs, folds, checkpoints and out-of-fold predictions
are all retained, with fitting and scoring as two separate commands.

## The two commands

    # FIT: verify the archive, prepare, assert the splits, fit every arm and fold
    OASIS_ZIP=/path/to/imagesoasis.zip python3 research/cnn_fresh_20261215/fit.py --work DIR

    # SCORE: regenerate the table from the saved predictions, no torch, no images
    python3 research/cnn_fresh_20261215/score.py --work DIR --out results/table.json

    # one fold's own metrics, for a smoke test
    python3 research/cnn_fresh_20261215/score.py --work DIR --fold-metrics --out results/folds.json

    # the rejection cases, no data needed
    python3 research/cnn_fresh_20261215/score.py --self-test

`fit.py` copies the repository's own pipeline into the run directory unmodified and calls
`code/run1_fit.py` once per arm and fold. It is resumable: a finished fold is skipped only when its
saved predictions still hash to what `predictions.sha256` records. It refuses a directory prepared
from a different archive, or one whose prepared arrays changed underneath it.

`score.py` reads only `probs_{arm}_{fold}.npz` and `idx.npz`, so running it in a clean directory is
what proves the table regenerates from the predictions rather than from the fitting process. It
refuses a run with a missing fold, a slice scored twice or not at all, a prediction file that does
not match the recorded hash, or a prepared array that changed, and `--self-test` builds those four
cases plus a clean one and asserts each outcome.

## Smoke test, 15 December (runner check, not a result)

One fold per arm on CPU, in `/home/sandbox/cnn-smoke-20261215`, from the verified archive:

| arm | fold | eval slices | eval patients | fold accuracy | fold balanced accuracy |
| --- | --- | --- | --- | --- | --- |
| slice-random | 0 | 4,736 | 72 | see `results/folds.json` in the run directory | |
| patient-grouped | 0 | 4,736 | 72 | 0.7778 | 0.3565 |

Both folds' saved predictions hash identically to the arrays the 14 December run retained
(`probs_random_0.npz` 65ce56ec..., `probs_grouped_0.npz` 120b2d45...), so a clean fit of fold 0 in
both arms reproduces that run on this box. That is a check on the runner and on training
reproducibility; it is not a result and it is not in the report.

## The run, 15 December

Ten fits, both arms, on this box, from the verified export:

| arm | accuracy | balanced accuracy | per-class recall |
| --- | --- | --- | --- |
| slice-random | 0.8703 | 0.5140 | 0.9887 / 0.4483 / 0.6190 / 0.0000 |
| patient-grouped | 0.6744 | 0.3312 | 0.7556 / 0.5690 / 0.0000 / 0.0000 |

Gap on 347 paired patients: +19.60 points of accuracy [14.12, 24.50] and +18.29 of balanced
accuracy [11.63, 24.49], patients resampled in both arms in each draw.

All ten saved out-of-fold probability arrays hash identically to the ones the 14 December run
retained, so this is a clean full refit that reproduces that run fold by fold. The table itself is
SCORE's output on the saved predictions, run from a different directory with no torch and no
images: the same predictions scored twice, once by the fitting run and once from a clean directory.

## The second clean fit

All ten folds were fitted again in a separate run directory, `/home/sandbox/cnn-cpu-20261215b`,
prepared from the same verified export and never reading the first run's state. Every saved
out-of-fold probability array is byte-identical to the first run's, all ten, and SCORE regenerates
the same cells, the same confusion matrices and the same McNemar from either. The comparison is
recorded in `results/refit_agreement.json`, hashes only.

That is the training-reproduction check, and it is a different check from the scoring replay: the
replay shows the table regenerates from saved predictions, this shows a second full fit produces
the same predictions.

## Files

| path | what it is |
| --- | --- |
| `spec.md` | question, frozen recipe, cohort, the two commands, assertions, decision rule |
| `config.json` | the parameters, the archive hash and the exact commands |
| `common.py` | hashing, the frozen configuration, the run-directory layout |
| `run.py` | the entry point: `--stage fit` and `--stage score` forward to the two below |
| `fit.py` | FIT |
| `score.py` | SCORE, and its self-test |
| `verify.py` | the probe verifier: the scorer's self-test, and the declared values once a run exists |
