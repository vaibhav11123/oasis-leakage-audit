"""Frame split and rater disagreement for the AFIDs-OASIS release.

Rule, stated before any fit:
  * labels are compared case-insensitively with whitespace collapsed, because the release is
    inconsistent about capitalisation and about nothing else;
  * a rater file is comparable when at least 8 normalised labels match its subject's ground
    truth; a file whose label column is blank is not comparable and is excluded and counted;
  * the transform is the proper-rotation Kabsch fit of the matched rater landmarks onto the
    ground truth's, and it is reported as rotation angle in degrees, translation in mm, and
    residual RMS in mm;
  * a file is OUT OF FRAME when the fit needs more than 5 mm of translation or more than 2
    degrees of rotation while leaving a residual under 3 mm, which is the signature of the same
    anatomy carried by a rigid transform. A file IN FRAME needs a near-identity fit.
"""
import glob, math, os, itertools, statistics as st
import numpy as np


def parse(p):
    out = {}
    blank = 0
    for line in open(p, encoding="utf-8", errors="replace"):
        if line.startswith("#") or not line.strip():
            continue
        c = line.rstrip("\n").split(",")
        if len(c) < 13:
            continue
        lab = " ".join(c[12].split()).lower()
        if not lab:
            blank += 1
            continue
        out[lab] = (float(c[1]), float(c[2]), float(c[3]))
    return out, blank


def kabsch(A, B):
    ca, cb = A.mean(0), B.mean(0)
    H = (A - ca).T @ (B - cb)
    U, S, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    R = Vt.T @ np.diag([1.0, 1.0, d]) @ U.T
    t = cb - R @ ca
    res = (R @ A.T).T + t - B
    rms = float(np.sqrt((res ** 2).sum(1).mean()))
    ang = math.degrees(math.acos(max(-1.0, min(1.0, (np.trace(R) - 1) / 2))))
    return ang, float(np.linalg.norm(t)), rms


gt, raters = {}, {}
for f in glob.glob("derivatives/**/*.fcsv", recursive=True):
    sub = os.path.basename(os.path.dirname(os.path.dirname(f)))
    d, blank = parse(f)
    if "groundtruth" in f:
        gt[sub] = d
    else:
        raters.setdefault(sub, []).append((f, d, blank))

rows, excluded = [], []
for sub, lst in raters.items():
    g = gt.get(sub)
    if not g:
        continue
    for f, r, blank in lst:
        L = sorted(set(g) & set(r))
        if len(L) < 8:
            excluded.append((os.path.basename(f), len(L), blank))
            continue
        A = np.array([r[l] for l in L], float)
        B = np.array([g[l] for l in L], float)
        ang, trans, rms = kabsch(A, B)
        raw = float(np.sqrt(((A - B) ** 2).sum(1).mean()))
        rows.append(dict(file=os.path.basename(f), sub=sub, n=len(L), ang=ang, trans=trans,
                         rms=rms, raw=raw))

print("comparable pairs", len(rows), "excluded (fewer than 8 labels)", len(excluded), excluded[:4])
out = [r for r in rows if (r["trans"] > 5.0 or r["ang"] > 2.0) and r["rms"] < 3.0]
inn = [r for r in rows if r not in out]
print("out of frame %d of %d comparable (%d of 138 files)"
      % (len(out), len(rows), len(out)))
print("in frame %d, residual median %.2f max %.2f"
      % (len(inn), st.median([r["rms"] for r in inn]), max(r["rms"] for r in inn)))
print("out of frame: translation median %.1f max %.1f mm, rotation median %.1f max %.1f deg, "
      "residual %.2f-%.2f mm"
      % (st.median([r["trans"] for r in out]), max(r["trans"] for r in out),
         st.median([r["ang"] for r in out]), max(r["ang"] for r in out),
         min(r["rms"] for r in out), max(r["rms"] for r in out)))
print("raw coordinate RMS: in frame median %.2f, out of frame median %.1f"
      % (st.median([r["raw"] for r in inn]), st.median([r["raw"] for r in out])))

# P22 over the in-frame pairs only
pooled = []
for r in inn:
    f = [x for x in raters[r["sub"]] if os.path.basename(x[0]) == r["file"]][0]
    g = gt[r["sub"]]
    for l in set(g) & set(f[1]):
        pooled.append(math.dist(g[l], f[1][l]))
pooled.sort()
print("P22 in-frame pairs %d, pooled landmarks %d, median %.3f, p90 %.3f"
      % (len(inn), len(pooled), st.median(pooled), pooled[int(0.9 * len(pooled))]))
