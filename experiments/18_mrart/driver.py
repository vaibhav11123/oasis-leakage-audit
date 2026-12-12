#!/usr/bin/env python3
"""MR-ART: the frozen identity pipeline applied to real head motion.

This is a wrapper, not a re-implementation. It lays the MR-ART release out under a
data root the frozen scripts already read, calls `extract.py` and
`register3_resumable.py` from `experiments/17_onharmony_cross_scanner/scripts/` as
subprocesses, unmodified, and then scores the registered volumes with the same
matching code the frozen `analysis.py` uses.

Two things a wrapper has to supply that the frozen scripts hardcode for ON-Harmony:

  * the data root. `src/oasis_audit/paths.py` reads OASIS_AUDIT_DATA_ROOT and every
    frozen script uses `root("onharmony")`, so the MR-ART release is placed under
    `<root>/onharmony/{img,feat,reg3}` and the scripts run unchanged.
  * the registration template. `register3.py` builds it from the volumes whose key
    contains `ses-OXF1PRI001`, a scanner that does not exist in MR-ART. The template
    here is built from the STAND acquisitions of every participant, by the same code
    path and the same normalisation as the frozen script, and written to
    `reg3/template.npy`, which the frozen script then loads instead of building.

The execution addendum in this directory fixes those two choices, plus the interval
method, before any outcome is scored.

    python3 driver.py prepare     # data root, then extract features for every volume
    python3 driver.py register    # the frozen registration, one line of it dataset-specific
    python3 driver.py score       # rank-1 per person per condition, and the paired counts
    python3 driver.py check-copy  # the matching functions against the frozen analysis.py
"""
import collections
import json
import os
import subprocess
import sys

import numpy as np
from sklearn.decomposition import PCA

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
FROZEN = os.path.join(REPO, "experiments", "17_onharmony_cross_scanner", "scripts")
DATA = os.environ.get("MRART_ROOT", "/downloads/mrart")
ROOT = os.path.join(os.environ.get("MRART_DATA_ROOT", "/downloads/mrart-root"), "onharmony")
CONDITIONS = ("standard", "headmotion1", "headmotion2")


def key_of(filename):
    """The key the frozen scripts give a volume: basename without the T1w suffix."""
    return filename.replace("__anat__", "~").replace("_T1w.nii.gz", "")


def split_key(key):
    """(participant, condition) for an MR-ART key; condition is None if unparsable."""
    if "_acq-" not in key:
        return key, None
    person, acq = key.split("_acq-", 1)
    return person, acq


def volumes():
    d = os.path.join(ROOT, "img")
    return sorted(os.path.basename(f) for f in os.listdir(d) if f.endswith("_T1w.nii.gz"))


def prepare():
    """Lay the release out where the frozen scripts look, then extract features."""
    os.makedirs(ROOT, exist_ok=True)
    for sub in ("feat", "reg3"):
        os.makedirs(os.path.join(ROOT, sub), exist_ok=True)
    img = os.path.join(ROOT, "img")
    if os.path.islink(img):
        pass
    elif os.path.isdir(img):
        if not os.listdir(img):
            os.rmdir(img)
            os.symlink(os.path.join(DATA, "img"), img)
    else:
        os.symlink(os.path.join(DATA, "img"), img)
    run([sys.executable, os.path.join(FROZEN, "extract.py")])
    n = len([f for f in os.listdir(os.path.join(ROOT, "feat")) if f.endswith(".npz")])
    print("features extracted:", n, "of", len(volumes()))


REF_LINE = "refs = [k for k in keys if 'ses-OXF1PRI001' in k]"
MRART_LINE = "refs = [k for k in keys if '_acq-standard' in k]"


def patch():
    """Write the frozen registration with exactly one line changed, and show the diff.

    `register3_resumable.py` picks its template reference set by scanning for an
    ON-Harmony scanner code, and MR-ART has no such code, so the frozen file cannot
    even build a template there. The only change made here is that selector: the
    reference set becomes the STAND acquisitions. The objective, the grids, the
    normalisation, the optimiser, the thresholds and the resumable write are the
    frozen script's own, byte for byte.
    """
    import difflib
    src_path = os.path.join(FROZEN, "register3_resumable.py")
    src = open(src_path, encoding="utf-8").read()
    if src.count(REF_LINE) != 1:
        sys.exit("the frozen registration no longer carries the reference-set line this wrapper patches")
    out = src.replace(REF_LINE, MRART_LINE)
    diff = list(difflib.unified_diff(src.splitlines(), out.splitlines(),
                                     "register3_resumable.py", "build/register3_mrart.py", lineterm=""))
    minus = [d[1:] for d in diff if d.startswith("-") and not d.startswith("---")]
    plus = [d[1:] for d in diff if d.startswith("+") and not d.startswith("+++")]
    if minus != [REF_LINE] or plus != [MRART_LINE]:
        sys.exit("the patch is not the one-line change it claims; refusing to run it:\n" + "\n".join(diff))
    build = os.path.join(HERE, "build")
    os.makedirs(build, exist_ok=True)
    dst = os.path.join(build, "register3_mrart.py")
    open(dst, "w", encoding="utf-8").write(out)
    print("\n".join(diff))
    return dst


def register():
    """Run the patched frozen registration, in budgeted chunks."""
    dst = patch()
    run([sys.executable, dst])


def run(cmd):
    env = dict(os.environ, OASIS_AUDIT_DATA_ROOT=os.path.dirname(ROOT))
    p = subprocess.run(cmd, env=env, cwd=REPO)
    if p.returncode:
        sys.exit("failed: %s" % " ".join(cmd))


# ---------------------------------------------------------------------------
# The matching code, copied verbatim from experiments/17/.../scripts/analysis.py.
# `python3 driver.py check-copy` compares the text below with the frozen file and
# fails if the two have drifted, so this copy cannot quietly become its own method.
# ---------------------------------------------------------------------------
def pca_feats(Fm, fitrows, nc=120):
    X = Fm.reshape(Fm.shape[0], -1).astype(np.float32)
    if X.max() > 1.5:
        X = X / np.maximum(X.mean(1), 1e-6)[:, None]
        np.log1p(X, out=X)
    X = (X - X[fitrows].mean(0)) / (X[fitrows].std(0) + 1e-6)
    k = int(min(nc, max(2, len(fitrows) - 1)))
    p = PCA(n_components=k, random_state=0).fit(X[fitrows])
    Z = p.transform(X).astype(np.float32)
    return (Z - Z.mean(0)) / (Z.std(0) + 1e-9)


def knn_rank(Zg, Zq, glab, qlab):
    d = ((Zq[:, None, :] - Zg[None, :, :]) ** 2).sum(-1)
    order = np.argsort(d, 1)
    pred = [glab[j] for j in order[:, 0]]
    ranks = [int(np.where(np.array(glab)[order[i]] == qlab[i])[0][0]) + 1 for i in range(len(qlab))]
    pred5 = []
    for i in range(len(qlab)):
        votes = collections.Counter(glab[j] for j in order[i, :5])
        pred5.append(votes.most_common(1)[0][0])
    # centroid (identical to 1-NN when one gallery image per class)
    cent = np.stack([Zg[[j for j, l in enumerate(glab) if l == c]].mean(0) for c in sorted(set(glab))])
    cl = sorted(set(glab))
    predc = [cl[j] for j in np.argmin(((Zq[:, None, :] - cent[None]) ** 2).sum(-1), 1)]
    return dict(knn1=pred, knn5=pred5, centroid=predc, rank=ranks)


def boot_mean(vals, B=10000, seed=7):
    r = np.random.RandomState(seed); v = np.array(vals, float)
    bs = [r.choice(v, len(v), replace=True).mean() for _ in range(B)]
    return float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def check_copy():
    """Fail if the functions above have drifted from the frozen analysis.py."""
    import re
    src = open(os.path.join(FROZEN, "analysis.py"), encoding="utf-8").read()
    mine = open(os.path.abspath(__file__), encoding="utf-8").read()
    bad = []
    for fn in ("pca_feats", "knn_rank", "boot_mean"):
        a = re.search(r"^def %s\(.*?(?=^def |\Z)" % fn, src, re.S | re.M).group(0)
        b = re.search(r"^def %s\(.*?(?=^def |\Z)" % fn, mine, re.S | re.M).group(0)
        if a.strip() != b.strip():
            bad.append(fn)
    if bad:
        print("DRIFTED from the frozen analysis.py:", ", ".join(bad))
        return 1
    print("pca_feats, knn_rank and boot_mean are identical to the frozen analysis.py")
    return 0


def score():
    """Rank-1 per person per condition against a fixed gallery of other people's STAND."""
    import numpy as np
    keys = sorted(os.path.basename(f)[:-4]
                  for f in os.listdir(os.path.join(ROOT, "reg3"))
                  if f.endswith(".npz") and not f.startswith("template"))
    by_person = {}
    for k in keys:
        person, cond = split_key(k)
        if cond in CONDITIONS:
            by_person.setdefault(person, {})[cond] = k
    panel = sorted(p for p, c in by_person.items() if "standard" in c)
    if len(panel) < 2:
        sys.exit("not enough registered volumes to score: run register first")

    F = {}
    for k in keys:
        z = np.load(os.path.join(ROOT, "reg3", k + ".npz"))
        F[k] = z["vol"].ravel()
    allkeys = sorted(F)
    Fm = np.stack([F[k] for k in allkeys]).astype(np.float32)
    index = {k: i for i, k in enumerate(allkeys)}

    # The gallery is the STAND acquisition of every panel member, the person's own
    # included: their own STAND is the target their motion queries are scored against
    # and everybody else's is a distractor. A gallery that left the person out would
    # have no correct answer in it, and the frozen readout's rank-1 is closed-set, so
    # it cannot score that design at all (knn_rank raises on a missing true label).
    # One PCA fit for the whole experiment: the gallery is fixed across every
    # condition and every query (Lock 1), so the fit rows are the same for every
    # person and refitting per person would only add time, not information.
    gal_people = list(panel)
    gi = [index[by_person[p]["standard"]] for p in gal_people]
    q_idx, q_meta = [], []
    for person in panel:
        for cond in CONDITIONS:
            if cond in by_person[person]:
                q_idx.append(index[by_person[person][cond]])
                q_meta.append((person, cond))
    Z = pca_feats(Fm[np.array(gi + q_idx)], np.arange(len(gi)))
    Zg, Zq = Z[:len(gi)], Z[len(gi):]
    r = knn_rank(Zg, Zq, gal_people, [p for p, _ in q_meta])
    rows = []
    for j, (person, cond) in enumerate(q_meta):
        own = Zg[[i for i, p in enumerate(gal_people) if p == person]][0]
        cos = float((Zq[j] @ own) / (np.linalg.norm(Zq[j]) * np.linalg.norm(own) + 1e-12))
        rows.append(dict(person=person, condition=cond,
                         correct_knn1=int(r["knn1"][j] == person),
                         correct_knn5=int(r["knn5"][j] == person),
                         correct_centroid=int(r["centroid"][j] == person),
                         rank_true=r["rank"][j], n_gallery=len(gi), cos_to_own_standard=cos))

    def rate(cond, field="correct_knn1"):
        v = [x[field] for x in rows if x["condition"] == cond]
        return float(np.mean(v)) if v else None

    paired = {}
    for cond in ("headmotion1", "headmotion2"):
        people = [p for p in panel if cond in by_person[p]]
        s = [next(x["correct_knn1"] for x in rows if x["person"] == p and x["condition"] == "standard") for p in people]
        q = [next(x["correct_knn1"] for x in rows if x["person"] == p and x["condition"] == cond) for p in people]
        both = sum(1 for a, b in zip(s, q) if a and b)
        stand_only = sum(1 for a, b in zip(s, q) if a and not b)
        cond_only = sum(1 for a, b in zip(s, q) if b and not a)
        neither = sum(1 for a, b in zip(s, q) if not a and not b)
        d = [a - b for a, b in zip(s, q)]
        lo, hi = boot_mean(d)
        paired[cond] = dict(n=len(people), stand_rate=float(np.mean(s)), condition_rate=float(np.mean(q)),
                            both=both, stand_only=stand_only, condition_only=cond_only, neither=neither,
                            drop_points=float(np.mean(d) * 100), ci_points=[lo * 100, hi * 100])

    # The graded comparison, on the people who have both motion conditions. The second
    # addendum fixes this on the 140 with both, because HM1 and HM2 are 141 and 147 over
    # disjoint missing sets and comparing the two aggregate drops would confound the
    # condition with who is in each panel.
    both_people = [p for p in panel if "headmotion1" in by_person[p] and "headmotion2" in by_person[p]]
    c1 = {p: next(x["correct_knn1"] for x in rows if x["person"] == p and x["condition"] == "headmotion1") for p in both_people}
    c2 = {p: next(x["correct_knn1"] for x in rows if x["person"] == p and x["condition"] == "headmotion2") for p in both_people}
    hm2_below = sum(1 for p in both_people if c2[p] < c1[p])
    opposite = sum(1 for p in both_people if c2[p] > c1[p])
    identical = sum(1 for p in both_people if c2[p] == c1[p])
    diff = [c1[p] - c2[p] for p in both_people]
    glo, ghi = boot_mean(diff)
    graded = dict(n=len(both_people), hm1_rate=float(np.mean([c1[p] for p in both_people])),
                  hm2_rate=float(np.mean([c2[p] for p in both_people])),
                  hm2_below_hm1=hm2_below, hm2_above_hm1=opposite, identical=identical,
                  mean_extra_drop_points=float(np.mean(diff) * 100), ci_points=[glo * 100, ghi * 100],
                  reading="HM2 recovery below HM1 recovery per person; a positive number means HM2 is worse on that person")

    out = dict(
        panel=dict(participants=len(panel),
                   volumes=len(keys),
                   with_standard=sum(1 for p in panel if "standard" in by_person[p]),
                   with_headmotion1=sum(1 for p in panel if "headmotion1" in by_person[p]),
                   with_headmotion2=sum(1 for p in panel if "headmotion2" in by_person[p])),
        readout="frozen 08/17 readout: PCA 120 fitted on the gallery rows of the registered 4 mm volumes, 1-NN primary",
        gallery="closed-set over the STAND acquisition of every panel member, the person's own included as the target and everyone else's as distractors, held fixed across conditions",
        rates={c: dict(knn1=rate(c), knn5=rate(c, "correct_knn5"), centroid=rate(c, "correct_centroid"))
               for c in CONDITIONS},
        paired=paired,
        graded=graded,
        rows=rows,
    )
    os.makedirs(HERE, exist_ok=True)
    with open(os.path.join(HERE, "results.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    with open(os.path.join(HERE, "predictions.csv"), "w") as fh:
        w = "person,condition,correct_knn1,correct_knn5,correct_centroid,rank_true,n_gallery,cos_to_own_standard\n"
        for x in rows:
            w += "%s,%s,%d,%d,%d,%d,%d,%s\n" % (x["person"], x["condition"], x["correct_knn1"],
                                                x["correct_knn5"], x["correct_centroid"], x["rank_true"],
                                                x["n_gallery"],
                                                "" if x["cos_to_own_standard"] is None else "%.6f" % x["cos_to_own_standard"])
        fh.write(w)
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"prepare": prepare, "patch": patch, "register": register,
     "score": score, "check-copy": check_copy}.get(cmd, lambda: sys.exit(__doc__))()
