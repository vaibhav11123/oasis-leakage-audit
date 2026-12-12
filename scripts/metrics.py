"""Metrics and resampling for the OASIS-1 slice-leakage audit.

Conventions, stated because they change the numbers:

* Intervals resample *subjects*, never slices. 249 slices of one person are not
  249 independent observations; that assumption is exactly what the audit is
  measuring the cost of.
* Balanced accuracy averages per-class recall over the classes present in y_true,
  so a two-member class with zero recall still enters the mean (four-class
  convention, as used in the write-up).
* A draw must contain every class the metric averages over. The two-member
  Moderate class is absent from 268 of 2,000 unstratified subject draws, and
  averaging over the three remaining classes silently redefines the statistic, so
  class-averaged metrics resample *within* class and `_guard` raises if a draw is
  ever missing a class. Accuracy does not average over classes and keeps the
  unstratified draw, which is the ordinary bootstrap of the empirical
  distribution.
* Macro F1 keeps a class that is never predicted at F1 = 0 instead of dropping it
  from the average. Dropping it turns a collapsed four-class model into a good one.
* AUC is one-vs-rest per class, averaged over present classes, with ties counted
  as half. The first pass of the audit counted ties as zero; the difference is
  reported in the write-up and does not change any conclusion.
"""
from __future__ import annotations

import numpy as np

CLASSES = ("non_demented", "very_mild", "mild", "moderate")


def present(y):
    return [c for c in CLASSES if bool((y == c).any())]


def accuracy(y, yhat):
    return float((y == yhat).mean())


def balanced_accuracy(y, yhat):
    return float(np.mean([(yhat[y == c] == c).mean() for c in present(y)]))


def per_class_recall(y, yhat):
    return {c: float((yhat[y == c] == c).mean()) for c in present(y)}


def macro_f1(y, yhat):
    scores = []
    for c in present(y):
        tp = float(((yhat == c) & (y == c)).sum())
        fp = float(((yhat == c) & (y != c)).sum())
        fn = float(((yhat != c) & (y == c)).sum())
        denom = 2 * tp + fp + fn
        scores.append(0.0 if denom == 0 else 2 * tp / denom)
    return float(np.mean(scores))


def auc_ovr(y, prob, classes=CLASSES):
    """Macro one-vs-rest AUC; prob is (n, len(classes)) aligned to `classes`."""
    scores = []
    for i, c in enumerate(classes):
        pos = y == c
        if pos.all() or not pos.any():
            continue
        s = prob[:, i]
        s_pos, s_neg = s[pos], s[~pos]
        # Mann-Whitney U with half credit for ties.
        order = np.argsort(np.concatenate([s_pos, s_neg]), kind="mergesort")
        ranks = np.empty(len(order), dtype=float)
        ranks[order] = np.arange(1, len(order) + 1, dtype=float)
        vals = np.concatenate([s_pos, s_neg])
        for v in np.unique(vals):
            m = vals == v
            if m.sum() > 1:
                ranks[m] = ranks[m].mean()
        r_pos = ranks[: len(s_pos)].sum()
        u = r_pos - len(s_pos) * (len(s_pos) + 1) / 2.0
        scores.append(u / (len(s_pos) * len(s_neg)))
    return float(np.mean(scores)) if scores else float("nan")


def cell_metrics(df):
    y = df["y_true"].to_numpy()
    yhat = df["y_pred"].to_numpy()
    prob = df[[f"p_{c}" for c in CLASSES]].to_numpy(dtype=float)
    return {
        "n_subjects": int(len(df)),
        "accuracy": accuracy(y, yhat),
        "balanced_accuracy": balanced_accuracy(y, yhat),
        "macro_f1": macro_f1(y, yhat),
        "macro_auc_ovr": auc_ovr(y, prob),
        "recall_non_demented": per_class_recall(y, yhat).get("non_demented", float("nan")),
        "recall_very_mild": per_class_recall(y, yhat).get("very_mild", float("nan")),
        "recall_mild": per_class_recall(y, yhat).get("mild", float("nan")),
        "recall_moderate": per_class_recall(y, yhat).get("moderate", float("nan")),
    }



CLASS_AVERAGED = ("balanced_accuracy", "macro_f1", "macro_auc_ovr")


def _guard(labels_present, expected, metric):
    if set(labels_present) != set(expected):
        raise ValueError(
            f"{metric}: draw is missing class(es) {sorted(set(expected) - set(labels_present))}. "
            "A class-averaged metric must see the same classes in every draw; "
            "resample within class instead of dropping the class from the mean."
        )


def _draws(rng, y, draws, stratify):
    """Index draws. Stratified draws keep every class at its observed count."""
    n = len(y)
    if not stratify:
        for _ in range(draws):
            yield rng.integers(0, n, n)
        return
    groups = [np.flatnonzero(y == c) for c in present(y)]
    for _ in range(draws):
        yield np.concatenate([rng.choice(g, size=len(g), replace=True) for g in groups])

def bootstrap_cell(df, metric="accuracy", draws=2000, seed=20261212):
    """Percentile interval resampling subjects with replacement."""
    rng = np.random.default_rng(seed)
    y = df["y_true"].to_numpy()
    yhat = df["y_pred"].to_numpy()
    prob = df[[f"p_{c}" for c in CLASSES]].to_numpy(dtype=float)
    fn = {
        "accuracy": lambda yy, yh, pp: accuracy(yy, yh),
        "balanced_accuracy": lambda yy, yh, pp: balanced_accuracy(yy, yh),
        "macro_f1": lambda yy, yh, pp: macro_f1(yy, yh),
        "macro_auc_ovr": lambda yy, yh, pp: auc_ovr(yy, pp),
    }[metric]
    stratify = metric in CLASS_AVERAGED
    expected = present(y)
    vals = []
    for i in _draws(rng, y, draws, stratify):
        if stratify:
            _guard(present(y[i]), expected, metric)
        vals.append(fn(y[i], yhat[i], prob[i]))
    vals = np.array(vals)
    vals = vals[~np.isnan(vals)]
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def mcnemar_exact(correct_a, correct_b):
    """Exact McNemar on paired subject-level correctness (binomial on discordants)."""
    from math import comb

    b = int(np.sum(correct_a & ~correct_b))
    c = int(np.sum(~correct_a & correct_b))
    n = b + c
    if n == 0:
        return b, c, 1.0
    k = min(b, c)
    tail = sum(comb(n, i) for i in range(k + 1)) / 2.0 ** n
    return b, c, float(min(1.0, 2 * tail))


# ---------------------------------------------------------------------------
# Image-level cells
#
# Slice rows are not independent: 61 slices of one person are one observation in
# disguise. So an image-level interval still resamples subjects, pooling all of a
# resampled subject's slices. Accuracy, balanced accuracy and macro F1 are exact
# functions of the per-subject confusion tensor, so the bootstrap runs on the
# tensor (347 x 4 x 4) instead of on 86,437 rows.
# ---------------------------------------------------------------------------

def confusion_by_subject(df, subjects):
    """Return (subject_index, tensor[n, 4, 4]) with rows=true class, cols=predicted."""
    idx = {c: i for i, c in enumerate(CLASSES)}
    sub = df["subject_id"].to_numpy()
    t = df["y_true"].map(idx).to_numpy()
    p = df["y_pred"].map(idx).to_numpy()
    order = {s: i for i, s in enumerate(subjects)}
    tensor = np.zeros((len(subjects), len(CLASSES), len(CLASSES)))
    for s, tt, pp in zip(sub, t, p):
        tensor[order[s], tt, pp] += 1
    return tensor


def metrics_from_confusion(cm):
    total = cm.sum()
    diag = np.diag(cm)
    rows = cm.sum(axis=1)
    acc = float(diag.sum() / total) if total else float("nan")
    rec = [float(diag[i] / rows[i]) for i in range(len(CLASSES)) if rows[i] > 0]
    ba = float(np.mean(rec)) if rec else float("nan")
    f1s = []
    for i in range(len(CLASSES)):
        if rows[i] == 0:
            continue
        tp = diag[i]
        fp = cm[:, i].sum() - tp
        fn = rows[i] - tp
        den = 2 * tp + fp + fn
        f1s.append(0.0 if den == 0 else float(2 * tp / den))
    return {"accuracy": acc, "balanced_accuracy": ba,
            "macro_f1": float(np.mean(f1s)) if f1s else float("nan")}


def bootstrap_from_confusion(tensor, metric, draws=2000, seed=20261212):
    rng = np.random.default_rng(seed)
    by_true = tensor.sum(axis=2)
    classes = [c for i, c in enumerate(CLASSES) if by_true[:, i].sum() > 0]
    groups = [np.flatnonzero(by_true[:, i] > 0) for i, c in enumerate(CLASSES) if c in classes]
    n = tensor.shape[0]
    vals = []
    for _ in range(draws):
        if metric in CLASS_AVERAGED:
            i = np.concatenate([rng.choice(g, size=len(g), replace=True) for g in groups])
        else:
            i = rng.integers(0, n, n)
        cm = tensor[i].sum(axis=0)
        if metric in CLASS_AVERAGED:
            rows = cm.sum(axis=1)
            _guard([c for i2, c in enumerate(CLASSES) if rows[i2] > 0], classes, metric)
        vals.append(metrics_from_confusion(cm)[metric])
    vals = np.array([v for v in vals if not np.isnan(v)])
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))
