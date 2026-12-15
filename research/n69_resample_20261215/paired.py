"""The paired statistic N69 needed, and the guard that keeps the withdrawn one out.

The withdrawn N69 interval resampled one number per patient: 1 if the patient was predicted
correctly and, for the balanced-accuracy half, 1 if the patient was predicted correctly within
its own class. It then averaged that resampled vector over every patient. That average weights
each class by the number of patients in it, so on an unbalanced panel it estimates a
class-frequency-weighted recall, not macro recall. On eight majority patients and two minority
patients all predicted majority it returns 0.80 where balanced accuracy is 0.50. The same
function under a different name is in `slice_removal.py` of `research/cnn_saliency_20261213`,
which is where the withdrawn interval came from.

`macro_recall` recomputes each class's recall and averages over the classes the panel actually
has. `paired_macro_recall` resamples patients inside their own class in both arms at once, so
every draw keeps the class supports, and returns the difference of two macro recalls rather
than the difference of two frequency-weighted averages.
"""
from __future__ import annotations

import numpy as np


def class_support(y):
    """The classes present, in label order. Macro averages over these and no others."""
    return [int(c) for c in np.unique(y)]


def recall_by_class(pred, y, classes=None):
    classes = class_support(y) if classes is None else classes
    return {c: (float((pred[y == c] == c).mean()) if (y == c).any() else 0.0) for c in classes}


def macro_recall(pred, y, classes=None):
    """Mean of the per-class recalls, over the classes the panel has."""
    rec = recall_by_class(pred, y, classes)
    return float(np.mean([rec[c] for c in sorted(rec)]))


def accuracy(pred, y):
    return float((pred == y).mean())


def within_class_indicator(pred, y):
    """One number per patient: 1 when predicted correctly, and for its own class.

    This is the withdrawn statistic's per-patient vector. Its mean over all patients is not
    balanced accuracy unless every class has the same number of patients.
    """
    pred = np.asarray(pred)
    y = np.asarray(y)
    out = np.zeros(len(y))
    for c in class_support(y):
        m = y == c
        out[m] = (pred[m] == c).astype(float)
    return out


def withdrawn_balanced_accuracy(pred, y):
    """What the withdrawn bootstrap was estimating: a frequency-weighted recall."""
    return float(within_class_indicator(pred, y).mean())


def align_arms(*arms):
    """Assert every arm scores the same patients in the same order, then return them.

    A paired resample is only paired if the two vectors are the same patients in the same
    slots. A silent reordering would pair one patient's arm A with another's arm B, so this
    raises instead of aligning for the caller.
    """
    if len(arms) < 2:
        raise ValueError("align_arms needs at least two arms")
    first = list(arms[0])
    if len(set(first)) != len(first):
        raise ValueError("a patient id appears twice in an arm")
    for i, arm in enumerate(arms[1:], start=1):
        arm = list(arm)
        if len(arm) != len(first):
            raise ValueError("arm %d has %d patients, arm 0 has %d" % (i, len(arm), len(first)))
        if arm != first:
            raise ValueError("arm %d is not the same patients in the same order as arm 0" % i)
    return arms


def paired_macro_recall(pred_a, pred_b, y, draws, seed):
    """Difference of macro recalls, with patients resampled inside their own class.

    Both arms are scored on the same resampled patients in every draw, so the interval is the
    uncertainty of the paired change rather than of either arm alone. The interval is
    conditional on the folds and the model that produced the two arms.
    """
    pred_a = np.asarray(pred_a)
    pred_b = np.asarray(pred_b)
    y = np.asarray(y)
    classes = class_support(y)
    idx = {c: np.where(y == c)[0] for c in classes}
    rng = np.random.default_rng(seed)
    diffs = np.empty(int(draws))
    for d in range(int(draws)):
        take = np.concatenate([rng.choice(idx[c], len(idx[c]), replace=True) for c in classes])
        diffs[d] = macro_recall(pred_a[take], y[take], classes) - macro_recall(pred_b[take], y[take], classes)
    return {
        "mean": macro_recall(pred_a, y, classes) - macro_recall(pred_b, y, classes),
        "ci": [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))],
        "draws": int(draws),
        "seed": int(seed),
        "resample": "patients within class, both arms in the same draw",
    }


def paired_mean(values_a, values_b, draws, seed):
    """Paired mean difference, resampling patients (not within class) in both arms at once.

    Used for the true-class score, which is a mean over patients rather than a mean of recalls.
    """
    values_a = np.asarray(values_a, dtype=float)
    values_b = np.asarray(values_b, dtype=float)
    diff = values_a - values_b
    rng = np.random.default_rng(seed)
    bs = np.array([diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(int(draws))])
    return {"mean": float(diff.mean()),
            "ci": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
            "draws": int(draws), "seed": int(seed)}
