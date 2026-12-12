"""Test 2 on the native-RAW rebuild: same features, same readouts, native voxels.

Two intensity arms, because the export's own rule had to be measured rather than assumed:
  native : the release's voxels, 12-bit scaled by 1/16
  pvmax  : each volume normalised by its own maximum to 0..255 (what the export does)

Also reports how much the input actually changed, person by person: the correlation
between the export's 12^3 features and the rebuild's, and between the per-person s_i
and m_i the two pipelines produce.
"""
import os, csv, json
import numpy as np
import probe_core as P

VOL = os.environ.get('VOLRAW', '/downloads/run/volraw')
MAN = os.environ.get('MANIFEST', '/downloads/routeA/export/manifest_routeA_162.csv')
EXPORT = os.environ.get('EXPORT_NPZ', '/downloads/features_12cubed_routeA-ff45bfab.npz')
OUT = os.environ.get('RESULTS', '/downloads/run/results_raw.json')


def load(sub, mpr, rep, arm):
    z = np.load(os.path.join(VOL, '%s_%s.npz' % (sub, mpr)))
    v = np.asarray(z['%s|%s' % (rep, arm)], np.float32)
    return v.reshape(12, 2, 12, 2, 12, 2).mean(axis=(1, 3, 5)).ravel()


def main():
    man = list(csv.DictReader(open(MAN)))
    have = [r for r in man if all(os.path.exists(os.path.join(VOL, '%s_%s.npz' % (r['subject'], m)))
                                  for m in ('mpr-1', 'mpr-2', r['acq_heldout']))]
    print('panel %d, RAW features present %d' % (len(man), len(have)), flush=True)
    if len(have) < 162:
        print('WAITING: not all 162 have features yet', flush=True)
        return
    z = np.load(EXPORT)
    exp = {'interior': np.asarray(z['X_interior'], np.float32),
           'full': np.asarray(z['X_full'], np.float32)}
    assert list(z['subj']) == [r['subject'] for r in have], 'panel order differs from the export npz'
    y = np.array([int(r['label']) for r in have])
    spare = np.asarray(z['spare_ok'], bool)
    out = {}
    per_rows = []
    for arm in ('pvmax', 'native'):
        for rep in ('interior', 'full'):
            X = np.stack([[load(r['subject'], m, rep, arm) for m in
                           ('mpr-1', 'mpr-2', r['acq_heldout'], 'mpr-3')] for r in have])
            XA, XB, XE, XC = X[:, 0], X[:, 1], X[:, 2], X[:, 3]
            rec, per = P.probe(XA, XB, XE, y, XC=XC, spare=spare)
            rec['input'] = ('oasis-1 native RAW voxels, planes 100-160 along axis 1, '
                            + ('per-volume max normalisation' if arm == 'pvmax' else 'native 12-bit scale'))
            E = exp[rep]
            cos = [float(np.corrcoef(X[i, 0], E[i, 0])[0, 1]) for i in range(len(y))]
            cosB = [float(np.corrcoef(X[i, 1], E[i, 1])[0, 1]) for i in range(len(y))]
            cosE = [float(np.corrcoef(X[i, 2], E[i, 2])[0, 1]) for i in range(len(y))]
            rec['pipeline_agreement'] = dict(
                feature_corr_A_mean=float(np.nanmean(cos)), feature_corr_A_min=float(np.nanmin(cos)),
                feature_corr_B_mean=float(np.nanmean(cosB)), feature_corr_E_mean=float(np.nanmean(cosE)),
                n_degenerate_A=int(np.sum(~np.isfinite(cos))))
            out['%s|%s' % (arm, rep)] = rec
            for i, r in enumerate(have):
                per_rows.append(dict(subject=r['subject'], arm=arm, rep=rep, label=int(y[i]),
                                     d_A=per['dA'][i], d_B=per['dB'][i], s_E=per['sE'][i], m=per['m'][i],
                                     s00=per['s00'][i], s10=per['s10'][i], spare=bool(spare[i]),
                                     feature_corr_A=cos[i]))
            print(json.dumps({('%s|%s' % (arm, rep)): rec}, indent=1), flush=True)
    json.dump(out, open(OUT, 'w'), indent=1, sort_keys=True)
    with open(os.environ.get('PERPERSON_RAW', '/downloads/run/per_person_raw.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(per_rows[0].keys())); w.writeheader()
        for row in per_rows:
            w.writerow({k: (('%.10g' % v) if isinstance(v, float) else v) for k, v in row.items()})
    print('wrote', OUT, flush=True)


if __name__ == '__main__':
    main()
