# cnn_refit_20261215

The CNN arm refitted on this box, with the frame checked before any fit and the fitted arrays
retained. `spec.md` states the question and the recipe, `run.py` reruns the pipeline,
`verify.py` checks the retained artefacts and the claim rows, and `refit_receipt.json` records both
number sets and which one regenerates.

Retained here: `results/` (37 files: ten per-fit arrays, ten checkpoints, per-slice and per-subject
predictions, `manifest.sha256`, the frame check, the run log) and `RECORD.json`. The bundle is held
by reference at `~/oasis-audit-data/probe_bundles_20261215/cnn_refit_20261215`, manifest sha256
`15d6d81ae0dd6b1ea32ede60b286ec0c7c5feff512022a798ccdb4bcb297482e`.

    python3 research/cnn_refit_20261215/verify.py
    python3 research/cnn_refit_20261215/verify_refit.py --bundle ~/oasis-audit-data/probe_bundles_20261215/cnn_refit_20261215 --refit --zip /path/to/imagesoasis.zip --work /tmp/refit_check

## `cells.json`

The collector's own `run1_cells.json`, committed here because `.gitignore` keeps `results/` out of the
tree: a fresh clone has to be able to open the file the claim rows bind to. The arrays and the fitted
state stay out of git and travel in the bundle.
