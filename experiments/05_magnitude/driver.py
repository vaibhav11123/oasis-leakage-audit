"""Drive the RAW rebuild across the 12 release discs without holding the whole release
on disk: extract one disc, build the features for the panel people it contains, drop
the disc, keep the tarball's sha256."""
import os, sys, csv, glob, shutil, subprocess, hashlib, time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_raw as R

ROOT = os.environ.get('OASIS_AUDIT_DATA_ROOT') or os.path.expanduser('~/oasis-audit-data')
RAW = os.environ.get('RAWTAR', os.path.join(ROOT, 'raw'))
SCRATCH = os.environ.get('SCRATCH', os.path.join(ROOT, 'scratch'))
OUT = os.environ.get('VOLRAW', os.path.join(ROOT, 'run', 'volraw'))
MAN = os.environ.get('MANIFEST', os.path.join(ROOT, 'routeA', 'export', 'manifest_routeA_162.csv'))
os.makedirs(OUT, exist_ok=True)
os.makedirs(SCRATCH, exist_ok=True)

man = {r['subject']: r for r in csv.DictReader(open(MAN))}
log = open(os.environ.get('DRIVERLOG', os.path.join(ROOT, 'run', 'driver.log')), 'a')


def say(msg):
    print(msg, flush=True)
    log.write(msg + '\n'); log.flush()


def needed(r):
    mprs = ['mpr-1', 'mpr-2', r['acq_heldout']]
    if int(r['n_mpr_MR1']) >= 4:
        mprs.append('mpr-3')
    return sorted(set(mprs))


for i in range(1, 13):
    tar = os.path.join(RAW, 'oasis_cross-sectional_disc%d.tar.gz' % i)
    if not os.path.exists(tar):
        say('disc %d: tarball missing, skipped' % i); continue
    hs = os.path.join(RAW, 'hashes', os.path.basename(tar) + '.sha256')
    if not os.path.exists(hs):
        h = hashlib.sha256()
        with open(tar, 'rb') as f:
            for chunk in iter(lambda: f.read(1 << 24), b''):
                h.update(chunk)
        os.makedirs(os.path.dirname(hs), exist_ok=True)
        open(hs, 'w').write('%s  %s\n' % (h.hexdigest(), os.path.basename(tar)))
    s1, s2 = -1, -2
    while s1 != s2 or s1 < 1_000_000_000:
        s1 = os.path.getsize(tar); time.sleep(5); s2 = os.path.getsize(tar)
    d = os.path.join(SCRATCH, 'disc%d' % i)
    stamp = os.path.join(d, '.extracted_ok')
    if not os.path.exists(stamp):
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        try:
            subprocess.run(['tar', 'xzf', tar, '-C', d], check=True)
        except Exception as e:
            say('disc %d: tar failed %r' % (i, e)); shutil.rmtree(d, ignore_errors=True); continue
        open(stamp, 'w').write('ok\n')
    subs = []
    for root, dirs, files in os.walk(d):
        keep = []
        for x in dirs:
            if x.startswith('OAS1_') and '_MR' in x:
                subs.append(os.path.relpath(os.path.join(root, x), d))
            else:
                keep.append(x)
        dirs[:] = keep
    did = 0
    for s in sorted(subs):
        sid = os.path.basename(s).split('_MR')[0]
        if sid not in man:
            continue
        for m in needed(man[sid]):
            out = os.path.join(OUT, '%s_%s.npz' % (sid, m))
            if os.path.exists(out):
                continue
            hdr = os.path.join(d, s, 'RAW', '%s_MR1_%s_anon.hdr' % (sid, m))
            if not os.path.exists(hdr):
                say('MISSING %s %s' % (sid, m)); continue
            try:
                vols = R.slices_from_volume(hdr)
            except Exception as e:
                say('FAIL %s %s %r' % (sid, m, e)); continue
            np.savez_compressed(out, **vols)
            did += 1
    present = sum(1 for s in subs if os.path.basename(s).split('_MR')[0] in man)
    pend = 0
    for s in subs:
        sid = os.path.basename(s).split('_MR')[0]
        if sid not in man:
            continue
        for m in needed(man[sid]):
            if not os.path.exists(os.path.join(OUT, '%s_%s.npz' % (sid, m))):
                pend += 1
    say('disc %d: %d subject dirs, %d panel, wrote %d, total %d, pending %d'
        % (i, len(subs), present, did, len(glob.glob(OUT + '/*.npz')), pend))
    shutil.rmtree(d, ignore_errors=True)
    if pend == 0:
        os.remove(tar)
        say('disc %d: dropped scratch and tarball' % i)
    else:
        say('disc %d: KEPT tarball, %d features still missing' % (i, pend))
say('DRIVER_DONE')
