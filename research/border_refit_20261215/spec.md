# border_refit_20261215: spec

**Question.** The 13 December border delivery is 28 aggregate rows with no spec and no code, so its
fits and its scoring path cannot be recovered. Can the same probe be run again as a result that is
defensible end to end, with a fitted model a reviewer can retrieve and replay?

**Panel.** The 347 patients and five patient-disjoint folds of `exposure_curve_20261215`, seed 20260615.
Positive class CDR 0.5 or worse.

**Features and model.** 16x16 grayscale / 255; `StandardScaler` and logistic regression at C=1.0, lbfgs,
max_iter 1000, fitted inside each training fold; unweighted and `class_weight="balanced"`.

**Arms.** `original`, `self_paste`, `same_class_donor`, `opposite_class_donor`, every one through
`research/border_auroc_20261213/arms.py::apply_edit` at ring width 2 pixels of the 16-pixel frame, fixed
before any score was read.

**Readout.** Patient-level mean positive-class probability, AUROC against CDR 0.5 or worse, with a paired
patient bootstrap of 2000 draws for the change against `original`.

**Evidence.** `replay verified`: ten frozen pipelines in the data store, a SHA-256 manifest, and a receipt
from a replay run in a directory outside this checkout. `verify.py` re-checks the hashes and the receipt
without refitting.
