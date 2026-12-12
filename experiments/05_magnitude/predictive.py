"""Cross-person predictive test: does the m_i on s_i relation predict held-out people?

Split by pair (both members of a matched pair stay together). The held-out half
contributes nothing to the fit: standardisation statistics, both logistic fits and the
linear relation all come from the training half alone. See
PRE_REGISTRATION_predictive.md for the thresholds, fixed before this ran.
"""
import os, sys, csv, json, warnings
import numpy as np
from sklearn.linear_model import LogisticRegression

warnings.filterwarnings('ignore')
ROOT = os.environ.get('OASIS_AUDIT_DATA_ROOT') or os.path.expanduser('~/oasis-audit-data')
MAN = os.environ.get('MANIFEST', os.path.join(ROOT, 'routeA', 'export', 'manifest_routeA_162.csv'))
EXPORT = os.environ.get('EXPORT_NPZ', os.path.join(ROOT, 'features_12cubed_routeA-ff45bfab.npz'))
VOL = os.environ.get('VOLRAW', os.path.join(ROOT, 'run', 'volraw'))
OUT = os.environ.get('PRED_OUT', os.path.join(ROOT, 'run', 'predictive.json'))
if '--print-paths' in sys.argv:
    for _l, _p in (('root', ROOT), ('manifest', MAN), ('export', EXPORT),
                   ('volumes', VOL), ('output', OUT)):
        print('%-10s %s' % (_l, _p))
    raise SystemExit(0)
SEED = 0
NBOOT = 2000
NSPLITS = 20


def load_raw(sub, mpr, rep, arm):
    z = np.load(os.path.join(VOL, '%s_%s.npz' % (sub, mpr)))
    v = np.asarray(z['%s|%s' % (rep, arm)], np.float32)
    return v.reshape(12, 2, 12, 2, 12, 2).mean(axis=(1, 3, 5)).ravel()


def train_models(XA, XB, y):
    n = len(y)
    Xtr = np.empty((2 * n, XA.shape[1]), np.float64)
    Xtr[0::2] = XA; Xtr[1::2] = XB
    ytr = np.repeat(np.asarray(y, np.int64), 2)
    mu = Xtr.mean(0); sd = Xtr.std(0); sd[sd < 1e-6] = 1e-6
    Z = (Xtr - mu) / sd
    flip = np.where(np.tile([True, False], n), 1 - ytr, ytr)
    lr0 = LogisticRegression(C=1.0, max_iter=3000).fit(Z, ytr)
    lr1 = LogisticRegression(C=1.0, max_iter=3000).fit(Z, flip)
    return dict(mu=mu, sd=sd, lr0=lr0, lr1=lr1)


def measure(models, XA, XB, XE, y):
    """s_i and m_i under an existing fit; nothing here sees the data's own statistics."""
    ZA = (XA - models['mu']) / models['sd']
    ZB = (XB - models['mu']) / models['sd']
    ZE = (XE - models['mu']) / models['sd']
    s = np.sqrt(((ZE - ZA) ** 2).sum(1)) - np.sqrt(((ZE - ZB) ** 2).sum(1))
    m = (models['lr1'].predict_proba(ZE)[:, 1] - models['lr0'].predict_proba(ZE)[:, 1]) \
        * np.where(np.asarray(y) == 0, 1.0, -1.0)
    return s, m


def metrics(m_te, pred, base):
    sse_m = float(((m_te - pred) ** 2).sum()); sse_b = float(((m_te - base) ** 2).sum())
    return dict(r2_oos=1 - sse_m / sse_b, mae_model=float(np.abs(m_te - pred).mean()),
                mae_baseline=float(np.abs(m_te - base).mean()))


def boot_metrics(m_te, pred, base, rng):
    r2, dm = [], []
    n = len(m_te)
    for _ in range(NBOOT):
        i = rng.integers(0, n, n)
        sse_m = ((m_te[i] - pred[i]) ** 2).sum(); sse_b = ((m_te[i] - base[i]) ** 2).sum()
        r2.append(1 - sse_m / sse_b)
        dm.append(np.abs(m_te[i] - pred[i]).mean() - np.abs(m_te[i] - base[i]).mean())
    return ([float(np.percentile(r2, 2.5)), float(np.percentile(r2, 97.5))],
            [float(np.percentile(dm, 2.5)), float(np.percentile(dm, 97.5))])


def main():
    man = list(csv.DictReader(open(MAN)))
    y = np.array([int(r['label']) for r in man])
    pairs = np.array([int(r['pair_id']) for r in man])
    z = np.load(EXPORT)
    assert list(z['subj']) == [r['subject'] for r in man]
    sources = {}
    for rep, key in (('interior', 'X_interior'), ('full', 'X_full')):
        E = np.asarray(z[key], np.float64)
        sources['export|' + rep] = (E[:, 0], E[:, 1], E[:, 2])
        for arm in ('pvmax', 'native'):
            X = np.stack([[load_raw(r['subject'], m, rep, arm) for m in
                           ('mpr-1', 'mpr-2', r['acq_heldout'])] for r in man]).astype(np.float64)
            sources['%s|%s' % (arm, rep)] = (X[:, 0], X[:, 1], X[:, 2])

    upairs = np.unique(pairs)
    fold_rows = []
    pred_rows = []
    results = {}
    for name, (XA, XB, XE) in sources.items():
        rows = []
        for split_seed in [SEED] + [100 + k for k in range(NSPLITS)]:
            r = np.random.default_rng(split_seed)
            perm = r.permutation(upairs)
            half = set(perm[:len(upairs) // 2].tolist())
            tr = np.array([i for i in range(len(y)) if pairs[i] in half])
            te = np.array([i for i in range(len(y)) if pairs[i] not in half])
            for i in range(len(y)):
                fold_rows.append(dict(split_seed=split_seed, subject=man[i]['subject'],
                                      pair_id=int(pairs[i]), role=('train' if i in set(tr.tolist()) else 'test')))
            dirs = []
            for a, b in ((tr, te), (te, tr)):
                mods = train_models(XA[a], XB[a], y[a])
                s_tr, m_tr = measure(mods, XA[a], XB[a], XE[a], y[a])
                s_te, m_te = measure(mods, XA[b], XB[b], XE[b], y[b])
                A = np.c_[np.ones_like(s_tr), s_tr]
                coef, *_ = np.linalg.lstsq(A, m_tr, rcond=None)
                pred = coef[0] + coef[1] * s_te
                base = np.full(len(b), m_tr.mean())
                met = metrics(m_te, pred, base)
                met.update(slope=float(coef[1]), n_train=int(len(a)), n_test=int(len(b)),
                           r_train=float(np.corrcoef(s_tr, m_tr)[0, 1]),
                           r_test=float(np.corrcoef(s_te, m_te)[0, 1]),
                           m_test_mean=float(m_te.mean()), m_train_mean=float(m_tr.mean()),
                           s_test_range=[float(s_te.min()), float(s_te.max())])
                if split_seed == SEED:
                    ci, dci = boot_metrics(m_te, pred, base, np.random.default_rng(SEED))
                    met['r2_ci'] = ci; met['mae_diff_ci'] = dci
                if split_seed == SEED:
                    for k, i in enumerate(b):
                        pred_rows.append(dict(arm=name, direction=('train_first_half' if len(a) == 80 else 'train_second_half'),
                                              subject=man[i]['subject'], y=int(y[i]),
                                              s=s_te[k], m=m_te[k], pred=pred[k], baseline=base[k]))
                dirs.append(met)
            rows.append(dict(split_seed=split_seed, directions=dirs))
        allr2 = [d['r2_oos'] for r in rows for d in r['directions']]
        results[name] = dict(
            primary_split=rows[0],
            r2_median_over_splits=float(np.median(allr2)),
            r2_min_over_splits=float(np.min(allr2)), r2_max_over_splits=float(np.max(allr2)),
            n_splits_both_positive=int(sum(1 for r in rows
                                           if r['directions'][0]['r2_oos'] > 0 and r['directions'][1]['r2_oos'] > 0)),
            n_splits=int(len(rows)))
        print(json.dumps({name: results[name]}, indent=1), flush=True)
    json.dump(results, open(OUT, 'w'), indent=1, sort_keys=True)
    outdir = os.path.dirname(OUT)
    with open(os.path.join(outdir, 'folds.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(fold_rows[0].keys())); w.writeheader()
        for r in fold_rows:
            w.writerow(r)
    with open(os.path.join(outdir, 'predictions_oos.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(pred_rows[0].keys())); w.writeheader()
        for r in pred_rows:
            w.writerow({k: (('%.10g' % v) if isinstance(v, float) else v) for k, v in r.items()})
    print('wrote', OUT, '+ folds.csv + predictions_oos.csv', flush=True)


if __name__ == '__main__':
    main()
