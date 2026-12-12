"""Slice-level MLP on the documented 205-subject OASIS-1 panel, two splits.

Recipe is fixed from the repository's own documentation and not tuned:

  features  experiments/06_identity_205_and_audit/scripts/features.py
            (Analyze 7.5 header, 99.5th percentile of positive voxels, 8x8x8 block
             mean -> 32x32x16 uint8 per raw acquisition)
  prep      experiments/06_identity_205_and_audit/scripts/experiment.py: per-row
            mean normalisation then log1p; per-fold z-score and PCA(120,
            random_state=0) fitted on training rows only
  readout   experiment.py's MLP: MLPClassifier(hidden_layer_sizes=(256,),
            alpha=1e-3, max_iter=800, random_state=1000)
  splits    experiments/01_four_cells/make_splits.py: 5 folds, seed 20261212;
            patient-grouped = subjects shuffled per class, fold = i % 5;
            slice-random = fold drawn per sample
  metrics   experiments/01_four_cells/metrics.py: balanced accuracy averages
            per-class recall over present classes; McNemar exact binomial on
            paired subject-level correctness; intervals resample subjects.
"""
import argparse, json, os, csv
import numpy as np
from sklearn.decomposition import PCA
from sklearn.neural_network import MLPClassifier
from math import comb

ap = argparse.ArgumentParser()
for f in ('--feat', '--cohort', '--out'):
    ap.add_argument(f, required=True)
ap.add_argument('--folds', type=int, default=5)
ap.add_argument('--seed', type=int, default=20261212)
ap.add_argument('--draws', type=int, default=2000)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)

co = json.load(open(a.cohort)); coh = co['cohort']
n = len(coh)
mm = np.memmap(a.feat, dtype=np.uint8, mode='r', shape=(n, 4, 32 * 32 * 16))

# ---- sample table: one row per raw acquisition present on disk ----
samples = []          # (subject_index, acquisition_index)
for k, p in enumerate(coh):
    for j in range(4):
        if mm[k, j].sum() > 0:
            samples.append((k, j))
subj = np.array([s[0] for s in samples])
acq = np.array([s[1] for s in samples])
y_sample = np.array([1 if coh[k]['cdr'] == 0.5 else 0 for k in subj])   # 1 = impaired (CDR 0.5)
nsamp = len(samples)
print('subjects', n, 'samples', nsamp, 'per-subject acquisition counts',
      np.bincount(np.bincount(subj)), flush=True)

# ---- prep: per-row mean normalisation + log1p (documented), float32 ----
X = mm[subj, acq].astype(np.float32)
X /= np.maximum(X.mean(1), 1e-6)[:, None]
np.log1p(X, out=X)

# ---- splits ----
rng = np.random.default_rng(a.seed)
# patient-grouped: stratified over the subject-level class
fold_subject = np.zeros(n, dtype=int)
subs = np.array([1 if c['cdr'] == 0.5 else 0 for c in coh])
for cls in (0, 1):
    ids = np.where(subs == cls)[0]
    rng.shuffle(ids)
    for i, s in enumerate(ids):
        fold_subject[s] = i % a.folds
fold_grouped = fold_subject[subj]
fold_naive = rng.integers(0, a.folds, nsamp)
print('grouped: max subjects shared fold/train',
      max(len(set(subj[fold_grouped == f]) & set(subj[fold_grouped != f])) for f in range(a.folds)),
      '| naive: max shared',
      max(len(set(subj[fold_naive == f]) & set(subj[fold_naive != f])) for f in range(a.folds)), flush=True)

def run(fold):
    prob = np.zeros(nsamp)
    for f in range(a.folds):
        tr = fold != f; te = fold == f
        mu = X[tr].mean(0); sd = X[tr].std(0) + 1e-6
        Ztr = (X[tr] - mu) / sd
        pca = PCA(n_components=120, random_state=0).fit(Ztr)
        A = pca.transform(Ztr).astype(np.float32)
        B = pca.transform((X[te] - mu) / sd).astype(np.float32)
        am, asd = A.mean(0), A.std(0) + 1e-9
        A = (A - am) / asd; B = (B - am) / asd
        clf = MLPClassifier(hidden_layer_sizes=(256,), alpha=1e-3, max_iter=800,
                            random_state=1000).fit(A, y_sample[tr])
        prob[te] = clf.predict_proba(B)[:, list(clf.classes_).index(1)]
        print('  fold %d train %d test %d' % (f, tr.sum(), te.sum()), flush=True)
    return prob

def subject_level(prob):
    """mean of the sample probabilities within subject, argmax at 0.5"""
    ps = np.array([prob[subj == k].mean() for k in range(n)])
    yt = subs.copy()
    return ps, yt, (ps > 0.5).astype(int)

def metrics(yt, yh):
    out = {'n_subjects': int(len(yt)),
           'accuracy': float((yt == yh).mean()),
           'recall_control': float((yh[yt == 0] == 0).mean()),
           'recall_impaired': float((yh[yt == 1] == 1).mean())}
    out['balanced_accuracy'] = float(np.mean([out['recall_control'], out['recall_impaired']]))
    return out

def boot(yt, yh, metric, draws, seed=20261212):
    r = np.random.default_rng(seed)
    v = []
    for _ in range(draws):
        i = r.integers(0, len(yt), len(yt))
        if len(np.unique(yt[i])) < 2:
            continue
        v.append(metrics(yt[i], yh[i])[metric])
    return float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))

def mcnemar(ca, cb):
    b = int(np.sum(ca & ~cb)); c = int(np.sum(~ca & cb)); m = b + c
    if m == 0:
        return b, c, 1.0
    k = min(b, c)
    return b, c, float(min(1.0, 2 * sum(comb(m, i) for i in range(k + 1)) / 2.0 ** m))

res = {}
preds = {}
for name, fold in (('slice_random', fold_naive), ('patient_grouped', fold_grouped)):
    print('==', name, flush=True)
    prob = run(fold)
    ps, yt, yh = subject_level(prob)
    m = metrics(yt, yh)
    for k in ('accuracy', 'balanced_accuracy'):
        lo, hi = boot(yt, yh, k, a.draws)
        m[k + '_lo'], m[k + '_hi'] = lo, hi
    m['n_samples'] = int(nsamp)
    m['sample_prior_impaired'] = float(y_sample.mean())
    m['subject_prior_impaired'] = float(subs.mean())
    m['sample_accuracy'] = float(((prob > 0.5).astype(int) == y_sample).mean())
    res[name] = m
    preds[name] = (prob, ps, yt, yh, fold)
    print(json.dumps(m, indent=1), flush=True)

b, c, p = mcnemar(preds['slice_random'][3] == preds['slice_random'][2],
                  preds['patient_grouped'][3] == preds['patient_grouped'][2])
mc = {'discordant_naive_only': b, 'discordant_grouped_only': c, 'p_exact': p,
      'delta_accuracy_points': 100 * (res['slice_random']['accuracy'] - res['patient_grouped']['accuracy']),
      'delta_balanced_points': 100 * (res['slice_random']['balanced_accuracy'] - res['patient_grouped']['balanced_accuracy'])}
print('McNemar', json.dumps(mc), flush=True)
json.dump({'splits': res, 'mcnemar': mc, 'n_subjects': n, 'n_samples': nsamp,
           'folds': a.folds, 'seed': a.seed, 'draws': a.draws},
          open(os.path.join(a.out, 'metrics.json'), 'w'), indent=1)

# ---- exports ----
for name, (prob, ps, yt, yh, fold) in preds.items():
    with open(os.path.join(a.out, 'predictions_samples_%s.csv' % name), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['subject_id', 'subject', 'cdr', 'y_true', 'acquisition', 'fold', 'p_impaired', 'y_pred'])
        for i in range(nsamp):
            k = subj[i]
            w.writerow([coh[k]['id'], coh[k]['subj'], coh[k]['cdr'], int(y_sample[i]),
                        'mpr-%d' % (acq[i] + 1), int(fold[i]), '%.6f' % prob[i], int(prob[i] > 0.5)])
    with open(os.path.join(a.out, 'predictions_subjects_%s.csv' % name), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['subject_id', 'subject', 'cdr', 'y_true', 'n_samples', 'fold', 'p_impaired', 'y_pred'])
        for k in range(n):
            w.writerow([coh[k]['id'], coh[k]['subj'], coh[k]['cdr'], int(yt[k]),
                        int((subj == k).sum()), int(fold[subj == k][0]), '%.6f' % ps[k], int(yh[k])])
print('done', flush=True)
