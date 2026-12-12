"""Two outcomes, measured together, for each representation x readout.

1. Wrong-label transfer on the repeat-acquisition panel: how far a person's
   score on an untouched repeat acquisition moves toward a deliberately wrong
   training label, paired against the both-correct arm. Plus an unrelated-swap
   control on the same evaluation scans.
2. Recorded-CDR prediction on people never seen in training (patient-grouped
   5-fold CV over all subjects, CDR 0 vs CDR >= 0.5).
"""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
WL = _root("crossover")
KG = _root("kaggle")
# --- end shim ---

import os, glob, json, sys, time, argparse
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score, balanced_accuracy_score
from scipy.ndimage import gaussian_filter

NAT = 24
ND, VM, MI, MO = 'Non Demented', 'Very mild Dementia', 'Mild Dementia', 'Moderate Dementia'


# ---------- data ----------
def load_vols(dirpath):
    vols, cls = {}, {}
    for f in sorted(glob.glob(os.path.join(dirpath, 'shard*.npz'))):
        z = np.load(f)
        for k in z.files:
            if k.startswith('cls|'):
                cls[k[4:]] = str(z[k][0])
            else:
                rep, key = k.split('|', 1)
                vols[(rep, key)] = z[k]
    return vols, cls


def downsample(v, r, blur=0.0):
    """v: (NAT,NAT,NAT) float32 -> (r,r,r) block mean, optional gaussian blur."""
    if blur:
        v = gaussian_filter(v, blur, mode='nearest')
    if r == NAT:
        return v
    b = NAT // r
    return v.reshape(r, b, r, b, r, b).mean(axis=(1, 3, 5))


# ---------- readouts ----------
def std_fit(X):
    mu = X.mean(0)
    sd = X.std(0)
    sd[sd < 1e-6] = 1e-6
    return mu, sd


def fit_score(name, Xtr, ytr, Xte, seed=0):
    mu, sd = std_fit(Xtr)
    A = (Xtr - mu) / sd
    B = (Xte - mu) / sd
    if name == 'nn1':
        m = KNeighborsClassifier(n_neighbors=1).fit(A, ytr)
        return m.predict_proba(B)[:, 1]
    if name == 'nn5':
        m = KNeighborsClassifier(n_neighbors=5).fit(A, ytr)
        return m.predict_proba(B)[:, 1]
    if name == 'centroid':
        c0 = A[ytr == 0].mean(0); c1 = A[ytr == 1].mean(0)
        d0 = ((B - c0) ** 2).sum(1); d1 = ((B - c1) ** 2).sum(1)
        return 0.5 + 0.5 * (d0 - d1) / (d0 + d1 + 1e-12)
    if name == 'logistic':
        m = LogisticRegression(C=1.0, max_iter=3000).fit(A, ytr)
        return m.predict_proba(B)[:, 1]
    if name == 'mlp':
        m = MLPClassifier(hidden_layer_sizes=(256,), max_iter=200, alpha=1e-4,
                          random_state=seed).fit(A, ytr)
        return m.predict_proba(B)[:, 1]
    raise ValueError(name)


SEEDS = {'mlp': [0, 1, 2]}
if os.environ.get('MLP_SEEDS'):
    SEEDS['mlp'] = list(range(int(os.environ['MLP_SEEDS'])))


def score_multi(name, Xtr, ytr, Xte):
    seeds = SEEDS.get(name, [0])
    return np.mean([fit_score(name, Xtr, ytr, Xte, s) for s in seeds], axis=0)


# ---------- panel ----------
def build_panel(vols, cls):
    """Return dict with targeted rows (A,B,E per subject) and unrelated set."""
    subj_mprs = {}
    for (rep, key) in vols:
        if rep != 'full':
            continue
        s, sess, mpr = key.split('|')
        subj_mprs.setdefault(s, {}).setdefault(sess, set()).add(mpr)
    subj_cls = {}
    for (rep, key) in vols:
        if rep == 'full':
            subj_cls[key.split('|')[0]] = cls[key]
    ok = {}
    for s, d in subj_mprs.items():
        m = sorted(d.get('MR1', set()))
        if len(m) >= 3 and 'mpr-1' in m and 'mpr-2' in m:
            ok[s] = dict(A='mpr-1', B='mpr-2', E=m[-1])
    vm = sorted([s for s in ok if subj_cls[s] == VM])
    nd = sorted([s for s in ok if subj_cls[s] == ND])
    dem = sorted([s for s in ok if subj_cls[s] in (MI, MO)])
    return dict(ok=ok, vm=vm, nd=nd, dem=dem, subj_cls=subj_cls)


def proxy(vols, s, mpr):
    v = vols[('interior', '%s|MR1|%s' % (s, mpr))]
    return float(np.asarray(v, np.float32).sum())


def match(vals_vm, vals_nd):
    """greedy 1-D nearest matching, vm order."""
    used = set()
    out = []
    order = np.argsort(vals_vm)
    for i in order:
        v = vals_vm[i]
        best, bd = None, 1e18
        for j, w in enumerate(vals_nd):
            if j in used:
                continue
            d = abs(w - v)
            if d < bd:
                best, bd = j, d
        used.add(best)
        out.append((i, best))
    return out


BLUR = 0.0

def rows_for(vols, rep, res, items, labels):
    X = []
    for (s, mpr) in items:
        v = np.asarray(vols[(rep, '%s|MR1|%s' % (s, mpr))], np.float32)
        X.append(downsample(v, res, BLUR).ravel())
    return np.stack(X), np.asarray(labels, np.int64)


def boot_ci(per_pair, n=2000, seed=0):
    rng = np.random.default_rng(seed)
    a = np.asarray(per_pair, float)
    idx = rng.integers(0, len(a), size=(n, len(a)))
    m = a[idx].mean(1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def run_transfer(vols, rep, res, panel, readout):
    ok, subj_cls = panel['ok'], panel['subj_cls']
    pairs = panel['pairs']          # list of (vm_subject, nd_subject)
    # brain-size matching values already computed
    targ = []
    for vm_s, nd_s in pairs:
        targ.append((vm_s, 1)); targ.append((nd_s, 0))
    targ_s = [t[0] for t in targ]; targ_y = np.array([t[1] for t in targ])

    items, labels = [], []
    for s, y in targ:
        items.append((s, ok[s]['A'])); labels.append(y)
        items.append((s, ok[s]['B'])); labels.append(y)
    Xtr, ytr = rows_for(vols, rep, res, items, labels)

    ev_items = [(s, ok[s]['E']) for s in targ_s]
    Xev, _ = rows_for(vols, rep, res, ev_items, [0] * len(ev_items))

    # arm C: correct labels
    sC = score_multi(readout, Xtr, ytr, Xev)
    # arm W: every targeted person's label flipped (class counts preserved)
    sW = score_multi(readout, Xtr, 1 - ytr, Xev)

    # unrelated-swap control: same images, plus 46 unrelated subjects whose
    # labels are swapped between pair members (priors preserved)
    un_items, un_labels = [], []
    for u_s, y in panel['unrelated']:
        un_items.append((u_s, ok[u_s]['A'])); un_labels.append(y)
        un_items.append((u_s, ok[u_s]['B'])); un_labels.append(y)
    Xtr2 = np.vstack([Xtr, rows_for(vols, rep, res, un_items, un_labels)[0]])
    ytr2 = np.concatenate([ytr, np.asarray(un_labels)])
    sC2 = score_multi(readout, Xtr2, ytr2, Xev)
    # swap the unrelated labels only
    ytr2_swap = np.concatenate([ytr, 1 - np.asarray(un_labels)])
    sU = score_multi(readout, Xtr2, ytr2_swap, Xev)

    direction = np.where(targ_y == 0, 1.0, -1.0)      # toward the wrong class
    mv_w = (sW - sC) * direction
    mv_u = (sU - sC2) * direction
    per_pair_w = mv_w.reshape(-1, 2).mean(1)
    per_pair_u = mv_u.reshape(-1, 2).mean(1)

    predC = (sC >= 0.5).astype(int)
    predW = (sW >= 0.5).astype(int)
    adopt = float(np.mean((predW == 1 - targ_y) & (predC == targ_y)))
    out = dict(
        transfer_w=float(mv_w.mean()),
        transfer_w_ci=boot_ci(per_pair_w),
        transfer_u=float(mv_u.mean()),
        transfer_u_ci=boot_ci(per_pair_u),
        adopt_wrong=adopt,
        acc_correct=float(np.mean(predC == targ_y)),
        conf_correct=float(np.mean(np.abs(sC - 0.5))),
        conf_wrong=float(np.mean(np.abs(sW - 0.5))),
    )
    return out, (targ_s, targ_y, sC, sW, sU, sC2)


def run_cv(vols, rep, res, panel, readout):
    ok, subj_cls = panel['ok'], panel['subj_cls']
    subs = sorted(ok)
    items, labels, groups = [], [], []
    for s in subs:
        for mpr in ('mpr-1', 'mpr-2'):
            if mpr in (ok[s]['A'], ok[s]['B']):
                items.append((s, mpr))
                labels.append(0 if subj_cls[s] == ND else 1)
                groups.append(s)
    X, y = rows_for(vols, rep, res, items, labels)
    groups = np.asarray(groups)
    prob = np.zeros(len(y))
    gkf = GroupKFold(n_splits=5)
    for tr, te in gkf.split(X, y, groups):
        mu, sd = std_fit(X[tr])
        prob[te] = score_multi(readout, X[tr], y[tr], X[te])
    auc = roc_auc_score(y, prob)
    bacc = balanced_accuracy_score(y, (prob >= 0.5).astype(int))
    m = np.array([subj_cls[s] in (ND, VM) for s in groups])
    auc_vm = roc_auc_score(y[m], prob[m])
    return dict(cv_auc=float(auc), cv_bacc=float(bacc), cv_auc_ndvm=float(auc_vm),
                cv_n=int(len(y)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--vol', default=WL+'/vol')
    ap.add_argument('--res', default='12')
    ap.add_argument('--reps', default='full,interior,aligned')
    ap.add_argument('--readouts', default='nn1,nn5,centroid,logistic,mlp')
    ap.add_argument('--out', default=WL+'/results.json')
    ap.add_argument('--dump-scores', default='')
    ap.add_argument('--blur', default='0')
    a = ap.parse_args()

    t0 = time.time()
    vols, cls = load_vols(a.vol)
    panel = build_panel(vols, cls)
    print('acqs loaded %d  vm %d nd %d dem %d  %.1fs' % (
        len(vols) // 3, len(panel['vm']), len(panel['nd']), len(panel['dem']), time.time() - t0), flush=True)

    # match VM to ND on interior volume
    vals_vm = [proxy(vols, s, panel['ok'][s]['A']) for s in panel['vm']]
    vals_nd = [proxy(vols, s, panel['ok'][s]['A']) for s in panel['nd']]
    pairs = [(panel['vm'][i], panel['nd'][j]) for i, j in match(vals_vm, vals_nd)]
    panel['pairs'] = pairs
    used_nd = {nd_s for _, nd_s in pairs}
    pool_dem = panel['dem'][:23]
    pool_nd = [s for s in panel['nd'] if s not in used_nd][:23]
    panel['unrelated'] = [(s, 1) for s in pool_dem] + [(s, 0) for s in pool_nd]
    print('pairs %d  unrelated %d' % (len(pairs), len(panel['unrelated'])), flush=True)

    results = []
    global BLUR
    for bl in [float(x) for x in a.blur.split(',')]:
     BLUR = bl
     for rep in a.reps.split(','):
        for res in [int(x) for x in a.res.split(',')]:
            for ro in a.readouts.split(','):
                t1 = time.time()
                tr, scores = run_transfer(vols, rep, res, panel, ro)
                cv = run_cv(vols, rep, res, panel, ro)
                row = dict(rep=rep, res=res, blur=bl, readout=ro, **tr, **cv,
                           secs=round(time.time() - t1, 1))
                results.append(row)
                with open(a.out, 'a') as fh:
                    fh.write(json.dumps(row) + '\n')
                print('%-9s r=%-2d b=%.1f %-9s transfer %+.3f [%+.3f,%+.3f] ctrl %+.3f '
                      'adopt %.2f | AUC %.3f bAcc %.3f AUCvm %.3f  (%.1fs)' % (
                          rep, res, bl, ro, tr['transfer_w'], tr['transfer_w_ci'][0], tr['transfer_w_ci'][1],
                          tr['transfer_u'], tr['adopt_wrong'], cv['cv_auc'], cv['cv_bacc'],
                          cv['cv_auc_ndvm'], time.time() - t1), flush=True)
                if a.dump_scores:
                    s, yv, sC, sW, sU, sC2 = scores
                    np.savez(os.path.join(a.dump_scores, 'scores_%s_r%d_%s.npz' % (rep, res, ro)),
                             subj=np.array(s), y=yv, sC=sC, sW=sW, sU=sU, sC2=sC2)
    with open(a.out + '.all', 'w') as f:
        json.dump(results, f, indent=1)
    print('done %.1fs -> %s' % (time.time() - t0, a.out), flush=True)


if __name__ == '__main__':
    main()
