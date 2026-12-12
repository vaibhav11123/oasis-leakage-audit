"""Shared core: the Route A magnitude probe and the two objections, input-agnostic.

Inputs are three arrays over the same 162 people, in the panel's pair order
(pos, neg, pos, neg, ...):
  XA, XB, XE : (n, p) features of acquisition A, B and the held-out scan E
  XC, spare  : (n, p) features of the spare acquisition C (mpr-3) and a bool mask
               saying where C exists. For the 15 three-repeat people mpr-3 IS the
               held-out scan, so they are excluded by the mask, never by a count.

Everything the published probe did is reproduced exactly: rows A then B per person,
standardisation from the training rows, LogisticRegression(C=1.0, max_iter=3000),
movement = (arm10 - arm00) * (+1 if y == 0 else -1), numpy default_rng(0) bootstrap
of 2,000 draws of people.
"""
import numpy as np
from sklearn.linear_model import LogisticRegression

SEED = 0
NBOOT = 2000
NPERM = 200
NLABELPERM = 200


def std_fit(X):
    mu = X.mean(0); sd = X.std(0); sd[sd < 1e-6] = 1e-6
    return mu, sd


def _boot(rng, a, b, n=NBOOT):
    rs, sl = [], []
    for _ in range(n):
        i = rng.integers(0, len(a), len(a))
        if np.std(b[i]) < 1e-12:
            continue
        rs.append(np.corrcoef(a[i], b[i])[0, 1]); sl.append(np.polyfit(b[i], a[i], 1)[0])
    rs = np.array(rs); sl = np.array(sl)
    return ([float(np.percentile(rs, 2.5)), float(np.percentile(rs, 97.5))],
            [float(np.percentile(sl, 2.5)), float(np.percentile(sl, 97.5))])


def probe(XA, XB, XE, y, XC=None, spare=None, n_labelperm=NLABELPERM, n_perm=NBOOT):
    n = len(y)
    Xtr = np.empty((2 * n, XA.shape[1]), dtype=XA.dtype)
    Xtr[0::2] = XA; Xtr[1::2] = XB
    ytr = np.repeat(np.asarray(y, np.int64), 2)
    mu, sd = std_fit(Xtr)
    S = lambda X: (X - mu) / sd
    ZA, ZB, ZE = S(XA), S(XB), S(XE)
    dA = np.sqrt(((ZE - ZA) ** 2).sum(1)); dB = np.sqrt(((ZE - ZB) ** 2).sum(1))
    sE = dA - dB
    flip = np.where(np.tile([True, False], n), 1 - ytr, ytr)
    lr0 = LogisticRegression(C=1.0, max_iter=3000).fit(S(Xtr), ytr)
    lr1 = LogisticRegression(C=1.0, max_iter=3000).fit(S(Xtr), flip)
    s00 = lr0.predict_proba(ZE)[:, 1]; s10 = lr1.predict_proba(ZE)[:, 1]
    direction = np.where(np.asarray(y) == 0, 1.0, -1.0)
    m = (s10 - s00) * direction
    r = float(np.corrcoef(m, sE)[0, 1]); slope = float(np.polyfit(sE, m, 1)[0])
    ci, sci = _boot(np.random.default_rng(SEED), m, sE)
    rec = dict(n=int(n), r=r, r_ci=ci, slope=slope, slope_ci=sci,
               frac_B_more_similar=float(np.mean(sE > 0)), mean_m=float(m.mean()),
               r_m_dA=float(np.corrcoef(m, dA)[0, 1]), r_m_dB=float(np.corrcoef(m, dB)[0, 1]))
    Xd = np.c_[np.ones(n), dA, dB]
    coef, *_ = np.linalg.lstsq(Xd, m, rcond=None)
    pred = Xd @ coef
    rec['r2_m_on_dA_dB'] = float(1 - ((m - pred) ** 2).sum() / ((m - m.mean()) ** 2).sum())
    rec['coef_dA'] = float(coef[1]); rec['coef_dB'] = float(coef[2])

    if XC is not None and spare is not None:
        idx = np.where(spare)[0]
        ZC = S(XC[idx])
        sC = np.sqrt(((ZC - ZA[idx]) ** 2).sum(1)) - np.sqrt(((ZC - ZB[idx]) ** 2).sum(1))
        mC_at_E = m[idx]; sE_sub = sE[idx]
        c00 = lr0.predict_proba(ZC)[:, 1]; c10 = lr1.predict_proba(ZC)[:, 1]
        mC_at_C = (c10 - c00) * direction[idx]
        rng = np.random.default_rng(SEED)
        nullC = np.array([np.corrcoef(mC_at_E, rng.permutation(sC))[0, 1] for _ in range(n_perm)])
        rec['probe_C'] = dict(
            n=int(len(idx)),
            r_at_E=float(np.corrcoef(mC_at_E, sC)[0, 1]),
            r_at_E_ci=_boot(np.random.default_rng(SEED), mC_at_E, sC)[0],
            slope_at_E=float(np.polyfit(sC, mC_at_E, 1)[0]),
            r_at_C=float(np.corrcoef(mC_at_C, sC)[0, 1]),
            r_at_C_ci=_boot(np.random.default_rng(SEED), mC_at_C, sC)[0],
            slope_at_C=float(np.polyfit(sC, mC_at_C, 1)[0]),
            r_published_same_subset=float(np.corrcoef(mC_at_E, sE_sub)[0, 1]),
            reliability_r_sC_sE=float(np.corrcoef(sC, sE_sub)[0, 1]),
            frac_B_more_similar_C=float(np.mean(sC > 0)),
            perm_null_ci=[float(np.percentile(nullC, 2.5)), float(np.percentile(nullC, 97.5))])

    rngp = np.random.default_rng(SEED)
    nullr = []
    import sys
    for _ in range(n_labelperm):
        yp = rngp.permutation(ytr)
        a = LogisticRegression(C=1.0, max_iter=3000).fit(S(Xtr), yp)
        b = LogisticRegression(C=1.0, max_iter=3000).fit(
            S(Xtr), np.where(np.tile([True, False], n), 1 - yp, yp))
        mm = (b.predict_proba(ZE)[:, 1] - a.predict_proba(ZE)[:, 1]) * direction
        nullr.append(float(np.corrcoef(mm, sE)[0, 1]))
        if len(nullr) % 25 == 0:
            print('  labelperm %d/%d' % (len(nullr), n_labelperm), flush=True)
    nullr = np.array(nullr)
    rec['label_permutation'] = dict(
        n=int(n_labelperm), observed_r=r, null_mean=float(nullr.mean()), null_sd=float(nullr.std()),
        null_ci=[float(np.percentile(nullr, 2.5)), float(np.percentile(nullr, 97.5))],
        frac_null_at_least_as_negative=float(np.mean(nullr <= r)),
        p_two_sided=float((np.sum(np.abs(nullr) >= abs(r)) + 1) / (n_labelperm + 1)))
    return rec, dict(subject=None, dA=dA, dB=dB, sE=sE, m=m, s00=s00, s10=s10,
                     sC=(None if XC is None else np.where(spare, np.nan, np.nan)))
