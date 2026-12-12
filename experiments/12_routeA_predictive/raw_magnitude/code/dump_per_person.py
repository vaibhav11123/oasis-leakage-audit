"""Per-person quantities for the export and each RAW arm, plus a paired bootstrap of
the change in r between them (resampling people, no refitting, as the published CI does)."""
import os, csv
import numpy as np
from sklearn.linear_model import LogisticRegression

MAN = os.environ.get('MANIFEST', '/downloads/routeA/export/manifest_routeA_162.csv')
EXPORT = os.environ.get('EXPORT_NPZ', '/downloads/features_12cubed_routeA-ff45bfab.npz')
VOL = os.environ.get('VOLRAW', '/downloads/run/volraw')
OUT = os.environ.get('PERPERSON', '/downloads/run/per_person_both.csv')


def std_fit(X):
    mu = X.mean(0); sd = X.std(0); sd[sd < 1e-6] = 1e-6
    return mu, sd


def per_person(XA, XB, XE, y):
    n = len(y)
    Xtr = np.empty((2 * n, XA.shape[1]), np.float64)
    Xtr[0::2] = XA; Xtr[1::2] = XB
    ytr = np.repeat(np.asarray(y, np.int64), 2)
    mu, sd = std_fit(Xtr)
    ZA, ZB, ZE = (XA - mu) / sd, (XB - mu) / sd, (XE - mu) / sd
    dA = np.sqrt(((ZE - ZA) ** 2).sum(1)); dB = np.sqrt(((ZE - ZB) ** 2).sum(1))
    flip = np.where(np.tile([True, False], n), 1 - ytr, ytr)
    lr0 = LogisticRegression(C=1.0, max_iter=3000).fit((Xtr - mu) / sd, ytr)
    lr1 = LogisticRegression(C=1.0, max_iter=3000).fit((Xtr - mu) / sd, flip)
    s00 = lr0.predict_proba(ZE)[:, 1]; s10 = lr1.predict_proba(ZE)[:, 1]
    direction = np.where(np.asarray(y) == 0, 1.0, -1.0)
    return dict(dA=dA, dB=dB, sE=dA - dB, m=(s10 - s00) * direction, s00=s00, s10=s10)


def load_raw(sub, mpr, rep, arm):
    z = np.load(os.path.join(VOL, '%s_%s.npz' % (sub, mpr)))
    v = np.asarray(z['%s|%s' % (rep, arm)], np.float32)
    return v.reshape(12, 2, 12, 2, 12, 2).mean(axis=(1, 3, 5)).ravel()


man = list(csv.DictReader(open(MAN)))
y = np.array([int(r['label']) for r in man])
z = np.load(EXPORT)
spare = np.asarray(z['spare_ok'], bool)
rows = []
for rep, key in (('interior', 'X_interior'), ('full', 'X_full')):
    E = np.asarray(z[key], np.float64)
    pe = per_person(E[:, 0], E[:, 1], E[:, 2], y)
    for arm in ('pvmax', 'native'):
        X = np.stack([[load_raw(r['subject'], m, rep, arm) for m in
                       ('mpr-1', 'mpr-2', r['acq_heldout'])] for r in man]).astype(np.float64)
        pr = per_person(X[:, 0], X[:, 1], X[:, 2], y)
        for i, r in enumerate(man):
            rows.append(dict(subject=r['subject'], rep=rep, arm=arm, y=int(y[i]), spare=bool(spare[i]),
                             d_A_export=pe['dA'][i], d_B_export=pe['dB'][i], s_export=pe['sE'][i],
                             m_export=pe['m'][i], s00_export=pe['s00'][i], s10_export=pe['s10'][i],
                             d_A_raw=pr['dA'][i], d_B_raw=pr['dB'][i], s_raw=pr['sE'][i],
                             m_raw=pr['m'][i], s00_raw=pr['s00'][i], s10_raw=pr['s10'][i]))
with open(OUT, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader()
    for row in rows:
        w.writerow({k: (('%.10g' % v) if isinstance(v, float) else v) for k, v in row.items()})
print('wrote', OUT, len(rows), 'rows')
for rep in ('interior', 'full'):
    for arm in ('pvmax', 'native'):
        s = [r for r in rows if r['rep'] == rep and r['arm'] == arm]
        a = np.array([r['m_export'] for r in s]); b = np.array([r['s_export'] for r in s])
        c = np.array([r['m_raw'] for r in s]); d = np.array([r['s_raw'] for r in s])
        rng = np.random.default_rng(0); dr = []
        for _ in range(2000):
            i = rng.integers(0, len(a), len(a))
            dr.append(np.corrcoef(c[i], d[i])[0, 1] - np.corrcoef(a[i], b[i])[0, 1])
        dr = np.array(dr)
        print('%-9s %-7s r_export %+.4f  r_raw %+.4f  delta %+.4f [%+.4f, %+.4f]  '
              'corr(s) %.3f  corr(m) %.3f'
              % (rep, arm, np.corrcoef(a, b)[0, 1], np.corrcoef(c, d)[0, 1],
                 np.corrcoef(c, d)[0, 1] - np.corrcoef(a, b)[0, 1],
                 np.percentile(dr, 2.5), np.percentile(dr, 97.5),
                 np.corrcoef(b, d)[0, 1], np.corrcoef(a, c)[0, 1]))
