"""Does the full-frame arm's movement carry an acquisition-level brightness signature?

The export scales intensity per acquisition, so A and B can differ in brightness and
contrast for reasons that have nothing to do with anatomy. If m_i tracks that difference,
the full-frame transfer figure is partly a session-level intensity effect."""
import numpy as np
import probe_core as P

z = np.load('/downloads/features_12cubed_routeA-ff45bfab.npz')
y = z['label'].astype(int)
for rep, key in (('interior', 'X_interior'), ('full', 'X_full')):
    X = np.asarray(z[key], np.float64)
    A, B, E = X[:, 0], X[:, 1], X[:, 2]
    rec, per = P.probe(A, B, E, y, n_labelperm=1)
    m = per['m']; s = per['sE']
    brightA, brightB, brightE = A.mean(1), B.mean(1), E.mean(1)
    db = brightA - brightB
    # contrast: within-volume standard deviation
    cA, cB = A.std(1), B.std(1)
    print('%-9s r(m, brightness A-B) %+.3f   r(m, |A-B|) %+.3f   r(m, contrast A-B) %+.3f'
          % (rep, np.corrcoef(m, db)[0, 1], np.corrcoef(m, np.abs(db))[0, 1],
             np.corrcoef(m, cA - cB)[0, 1]))
    print('          r(s_i, brightness A-B) %+.3f   r(brightness A-B, |E-A| - |E-B|) n/a'
          % np.corrcoef(s, db)[0, 1])
    print('          brightness A-B: mean %+.4f sd %.4f   brightness level sd %.4f'
          % (db.mean(), db.std(), np.concatenate([brightA, brightB]).std()))
    # how much of m is explained by brightness difference and distance together
    Xd = np.c_[np.ones(len(m)), per['dA'], per['dB'], db]
    coef, *_ = np.linalg.lstsq(Xd, m, rcond=None)
    pred = Xd @ coef
    print('          R2 of m on (dA, dB, brightness A-B): %.3f' %
          (1 - ((m - pred) ** 2).sum() / ((m - m.mean()) ** 2).sum()))
