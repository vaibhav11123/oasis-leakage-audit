"""Does smoothing explain the readout? One script, both outcomes, one output file.

The chain is identical in both arms: 24^3 from the cached native slices, 12^3 features,
per-feature standardisation from the training rows, logistic C=1.0 max_iter 3000. The only
difference is a Gaussian applied to the native slice before masking, cropping and
resampling, at the sigma in the pre-registered grid.

Outputs (one file, no switch emits one without the other):
  - AUROC on the untouched half, fitted-half value beside it
  - transfer (arm-10 movement toward the wrong label) on the untouched half, beside it
  - at the fitted sigma, paired bootstrap intervals and the pre-registered decision rule
"""
import os, csv, json
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
# --- end shim ---

CACHE = os.environ.get('SLICECACHE', _root('smoothing/slicecache'))
MAN = os.environ.get('MANIFEST', _os.path.join(_HERE, '..', 'inputs', 'manifest_routeA_162.csv'))
CDR = os.environ.get('CDRCSV', _os.path.join(_HERE, '..', 'inputs', 'oasis_cdr.csv'))
OUT = os.environ.get('SMOOTH_OUT', _root('smoothing/smoothing.json'))
SIGMAS = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]
ROW_MM, COL_MM = 1.25, 1.00
SEED = 0
NBOOT = 2000
TOL_AUROC, TOL_TRANSFER = 0.02, 0.05
RES = 24


def load(sid, mpr):
    z = np.load(os.path.join(CACHE, '%s_%s.npz' % (sid, mpr)))
    S = z['S'].astype(np.float32)
    M = np.unpackbits(z['M'], axis=1)[:, :S.shape[1] * S.shape[2]].reshape(S.shape).astype(bool)
    return S, M, tuple(int(x) for x in z['box'])


def resize(a, res=RES):
    a8 = np.clip(a, 0, 255).astype(np.uint8)
    return np.asarray(Image.fromarray(a8).resize((res, res), Image.BILINEAR), dtype=np.float32)


def zresample(vol, res=RES):
    nz = vol.shape[0]
    pos = np.linspace(0, nz - 1, res)
    i0 = np.floor(pos).astype(int); i1 = np.minimum(i0 + 1, nz - 1)
    w = (pos - i0).astype(np.float32)[:, None, None]
    return vol[i0] * (1 - w) + vol[i1] * w


def features(S, M, box, sigma_mm, mode):
    if sigma_mm > 0:
        if mode == '2d':
            S = gaussian_filter(S, sigma=(0.0, sigma_mm / ROW_MM, sigma_mm / COL_MM), mode='nearest')
        else:
            S = gaussian_filter(S, sigma=(sigma_mm / 1.0, sigma_mm / ROW_MM, sigma_mm / COL_MM), mode='nearest')
    ys0, ys1, xs0, xs1 = box
    full, inter = [], []
    for k in range(S.shape[0]):
        a = S[k]
        full.append(resize(a))
        m = M[k]
        if m.sum() < 50:
            inter.append(np.zeros((RES, RES), np.float32)); continue
        c = np.zeros_like(a); c[m] = a[m]
        inter.append(resize(c[ys0:ys1, xs0:xs1]))
    return (zresample(np.stack(full) / 255.0).astype(np.float32),
            zresample(np.stack(inter) / 255.0).astype(np.float32))


def feats12(v):
    return v.reshape(12, 2, 12, 2, 12, 2).mean(axis=(1, 3, 5)).ravel()


def std_fit(X):
    mu = X.mean(0); sd = X.std(0); sd[sd < 1e-6] = 1e-6
    return mu, sd


def auc_cv(X, y, groups):
    prob = np.zeros(len(y))
    for tr, te in GroupKFold(n_splits=5).split(X, y, groups):
        mu, sd = std_fit(X[tr])
        m = LogisticRegression(C=1.0, max_iter=3000).fit((X[tr] - mu) / sd, y[tr])
        prob[te] = m.predict_proba((X[te] - mu) / sd)[:, 1]
    return float(roc_auc_score(y, prob))


def auc_holdout(Xtr, ytr, Xte, yte):
    mu, sd = std_fit(Xtr)
    m = LogisticRegression(C=1.0, max_iter=3000).fit((Xtr - mu) / sd, ytr)
    p = m.predict_proba((Xte - mu) / sd)[:, 1]
    return float(roc_auc_score(yte, p)), p


def transfer(XA, XB, XE, y):
    n = len(y)
    Xtr = np.empty((2 * n, XA.shape[1]), np.float64)
    Xtr[0::2] = XA; Xtr[1::2] = XB
    ytr = np.repeat(np.asarray(y, np.int64), 2)
    mu, sd = std_fit(Xtr)
    Z = (Xtr - mu) / sd
    flip = np.where(np.tile([True, False], n), 1 - ytr, ytr)
    lr0 = LogisticRegression(C=1.0, max_iter=3000).fit(Z, ytr)
    lr1 = LogisticRegression(C=1.0, max_iter=3000).fit(Z, flip)
    ZE = (XE - mu) / sd
    m = (lr1.predict_proba(ZE)[:, 1] - lr0.predict_proba(ZE)[:, 1]) * np.where(np.asarray(y) == 0, 1.0, -1.0)
    return m


def main():
    man = list(csv.DictReader(open(MAN)))
    panel_y = np.array([int(r['label']) for r in man])
    cdr = {}
    for r in csv.DictReader(open(CDR)):
        cdr[r['subject'].split('_MR')[0]] = float(r['CDR'])
    have = sorted(set(os.path.basename(p).split('_mpr')[0] for p in os.listdir(CACHE) if p.endswith('.npz')))
    auc_subs = [s for s in have if s in cdr
                and os.path.exists(os.path.join(CACHE, '%s_mpr-1.npz' % s))
                and os.path.exists(os.path.join(CACHE, '%s_mpr-2.npz' % s))]
    print('cache %d acquisitions; %d documented-CDR subjects with both acquisitions; panel %d'
          % (len(os.listdir(CACHE)), len(auc_subs), len(man)), flush=True)

    rng = np.random.default_rng(SEED)
    y_auc = np.array([1 if cdr[s] >= 0.5 else 0 for s in auc_subs])
    fit_half = np.zeros(len(auc_subs), bool)
    for cls in (0, 1):
        idx = np.where(y_auc == cls)[0]
        perm = rng.permutation(idx)
        fit_half[perm[:len(perm) // 2]] = True
    pair_of = {r['subject']: int(r['pair_id']) for r in man}
    pair_fit = {}
    for i, s in enumerate(auc_subs):
        if s in pair_of:
            pair_fit.setdefault(pair_of[s], []).append(bool(fit_half[i]))
    panel_fit = np.array([bool(np.mean(pair_fit[pair_of[r['subject']]])) if pair_of[r['subject']] in pair_fit
                          else False for r in man])

    out = dict(sigmas=SIGMAS, row_mm=ROW_MM, col_mm=COL_MM, seed=SEED,
               tol_auroc=TOL_AUROC, tol_transfer=TOL_TRANSFER,
               n_auc_subjects=len(auc_subs), n_auc_fit=int(fit_half.sum()),
               n_panel_untouched=int((~panel_fit).sum()), modes={})
    ckpt = OUT + '.partial.json'
    done = {}
    if os.path.exists(ckpt):
        done = json.load(open(ckpt))
        print('resuming: %d sigma rows already done' % len(done), flush=True)
    for mode in ('2d', '3d'):
        rows = []
        for sg in [0.0] + SIGMAS:
            if '%s|%.1f' % (mode, sg) in done:
                rows.append(done['%s|%.1f' % (mode, sg)])
                print('%-2s sigma %.1f | cached' % (mode, sg), flush=True)
                continue
            F = {}
            need = [(s, m) for s in auc_subs for m in ('mpr-1', 'mpr-2')]
            need += [(r['subject'], m) for r in man for m in ('mpr-1', 'mpr-2', r['acq_heldout'])]
            for key in need:
                if key in F:
                    continue
                S, M, box = load(*key)
                f, i = features(S, M, box, sg, mode)
                F[key] = (feats12(f), feats12(i))
            row = dict(sigma_mm=sg)
            for rep, j in (('interior', 1), ('full', 0)):
                X = np.stack([F[(s, m)][j] for s in auc_subs for m in ('mpr-1', 'mpr-2')])
                g = np.repeat(np.arange(len(auc_subs)), 2)
                yv = np.repeat(y_auc, 2)
                mf = np.repeat(fit_half, 2)
                a_fit = auc_cv(X[mf], yv[mf], g[mf])
                a_unt, p_unt = auc_holdout(X[mf], yv[mf], X[~mf], yv[~mf])
                XA = np.stack([F[(r['subject'], 'mpr-1')][j] for r in man])
                XB = np.stack([F[(r['subject'], 'mpr-2')][j] for r in man])
                XE = np.stack([F[(r['subject'], r['acq_heldout'])][j] for r in man])
                mv = transfer(XA, XB, XE, panel_y)
                row[rep] = dict(auroc_fitted_half=a_fit, auroc_untouched=a_unt,
                                transfer_fitted_half=float(mv[panel_fit].mean()),
                                transfer_untouched=float(mv[~panel_fit].mean()),
                                p_untouched=p_unt.tolist(),
                                y_untouched=yv[~mf].tolist(),
                                m_untouched=mv[~panel_fit].tolist())
            rows.append(row)
            done['%s|%.1f' % (mode, sg)] = row
            json.dump(done, open(ckpt, 'w'))
            print('%-2s sigma %.1f | interior AUROC fit %.4f unt %.4f transfer fit %+.3f unt %+.3f | full AUROC fit %.4f unt %.4f transfer fit %+.3f unt %+.3f'
                  % (mode, sg, row['interior']['auroc_fitted_half'], row['interior']['auroc_untouched'],
                     row['interior']['transfer_fitted_half'], row['interior']['transfer_untouched'],
                     row['full']['auroc_fitted_half'], row['full']['auroc_untouched'],
                     row['full']['transfer_fitted_half'], row['full']['transfer_untouched']), flush=True)
        out['modes'][mode] = rows

    # fitted sigma per representation, then the pre-registered decision rule on the untouched half
    verdicts = {}
    for mode in ('2d', '3d'):
        rows = out['modes'][mode]
        for rep in ('interior', 'full'):
            fits = [r[rep]['auroc_fitted_half'] for r in rows[1:]]
            k = int(np.argmax(fits))
            sg = SIGMAS[k]
            base = rows[0][rep]; sm = rows[k + 1][rep]
            rng2 = np.random.default_rng(SEED)
            d_auc, d_tr = [], []
            p0 = np.array(base['p_untouched']); p1 = np.array(sm['p_untouched'])
            yv = np.array(base['y_untouched'])
            nsub = len(yv) // 2
            m0 = np.array(base['m_untouched']); m1 = np.array(sm['m_untouched'])
            for _ in range(NBOOT):
                ii = rng2.integers(0, nsub, nsub)
                rows_i = np.concatenate([2 * ii, 2 * ii + 1])
                d_auc.append(roc_auc_score(yv[rows_i], p1[rows_i]) - roc_auc_score(yv[rows_i], p0[rows_i]))
                jj = rng2.integers(0, len(m0), len(m0))
                d_tr.append((m1[jj] - m0[jj]).mean())
            ci_auc = [float(np.percentile(d_auc, 2.5)), float(np.percentile(d_auc, 97.5))]
            ci_tr = [float(np.percentile(d_tr, 2.5)), float(np.percentile(d_tr, 97.5))]
            point_auc = sm['auroc_untouched'] - base['auroc_untouched']
            point_tr = sm['transfer_untouched'] - base['transfer_untouched']
            inside = (ci_auc[0] >= -TOL_AUROC and ci_auc[1] <= TOL_AUROC and
                      ci_tr[0] >= -TOL_TRANSFER and ci_tr[1] <= TOL_TRANSFER)
            model_ahead = (ci_auc[0] > TOL_AUROC or ci_tr[0] > TOL_TRANSFER)
            verdict = ('smoothing explains the readout' if inside and point_auc <= 0 and point_tr <= 0
                       else 'smoothing does not explain the readout' if model_ahead else 'inconclusive')
            verdicts['%s|%s' % (mode, rep)] = dict(
                sigma_mm=sg, sigma_at_edge=(sg in (SIGMAS[0], SIGMAS[-1])),
                sigma_px_rows=sg / ROW_MM, sigma_px_cols=sg / COL_MM,
                auroc_model=base['auroc_untouched'], auroc_smoothed=sm['auroc_untouched'],
                auroc_diff=point_auc, auroc_diff_ci=ci_auc,
                auroc_fitted_half_model=base['auroc_fitted_half'],
                auroc_fitted_half_smoothed=sm['auroc_fitted_half'],
                transfer_model=base['transfer_untouched'], transfer_smoothed=sm['transfer_untouched'],
                transfer_diff=point_tr, transfer_diff_ci=ci_tr,
                transfer_fitted_half_model=base['transfer_fitted_half'],
                transfer_fitted_half_smoothed=sm['transfer_fitted_half'],
                verdict=verdict)
            print('VERDICT %s|%s sigma %.1f mm: %s  dAUROC %+.4f %s  dTransfer %+.4f %s'
                  % (mode, rep, sg, verdict, point_auc, [round(x, 4) for x in ci_auc],
                     point_tr, [round(x, 4) for x in ci_tr]), flush=True)
    out['verdicts'] = verdicts
    json.dump(out, open(OUT, 'w'), indent=1)
    print('wrote', OUT, flush=True)


if __name__ == '__main__':
    main()
