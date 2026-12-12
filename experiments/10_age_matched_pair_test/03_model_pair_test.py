#!/usr/bin/env python3
"""Matched-pair test on the pipeline's own subject scores.

Pairs: same sex, same exact age, one subject with documented CDR 0 and one with CDR >= 0.5.
Statistic: fraction of pairs where the impaired member gets the higher p_impaired. Ties count
0.5. Cluster bootstrap resamples healthy subjects (pairs of one healthy subject are not
independent). Permutation swaps the two members inside each pair (exact null, mean 0.5).

Produces: the export accounting and the CDR-to-class cross-tab, the MR2 contamination check,
the intersection pair count, the matched-pair fraction for the linear arm, the CNN arm, nWBV,
eTIV and the age control on the identical pairs, the same-fold sensitivity, unmatched AUCs,
mean p_impaired by documented CDR, the within-pair rank agreement between each arm and atrophy,
and the pair table with every score.

Inputs
  $1  clinical table, oasis_cross-sectional.csv (OASIS-1)
  $2  per-subject scores, oasis_subject_scores_kaggle.csv (columns subject_id, class, fold,
      p_impaired_linear, p_impaired_cnn; produced by the four-class pipeline arms, not by this
      repository)
  $3  output directory (default: .)

Usage
  python3 03_model_pair_test.py oasis_cross-sectional.csv oasis_subject_scores_kaggle.csv outputs
"""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
# --- end shim ---

import csv, json, os, random, statistics, sys
from collections import Counter, defaultdict

SRC = sys.argv[1] if len(sys.argv) > 1 else (_root("oasis_release")+"/oasis_cs.txt")
SCORES = sys.argv[2] if len(sys.argv) > 2 else (_root("predictions")+"/oasis_subject_scores_kaggle-9d892b4f.csv")
OUT = sys.argv[3] if len(sys.argv) > 3 else "."
os.makedirs(OUT, exist_ok=True)

# ---------- clinical table ----------
lines = open(SRC).read().splitlines()
s = next(i for i, l in enumerate(lines) if l.startswith("ID,"))
def num(x):
    x = (x or "").strip()
    return None if x in ("", "N/A", "NA") else float(x)
clin = {}
for r in csv.DictReader(lines[s:]):
    sid = r["ID"].strip(); subj = sid.split("_MR")[0]; ses = sid.split("_MR")[1]
    rec = dict(subj=subj, ses=ses, age=num(r["Age"]), sex=r["M/F"].strip(),
               cdr=num(r["CDR"]), nwbv=num(r["nWBV"]), etiv=num(r["eTIV"]), mmse=num(r["MMSE"]))
    if subj not in clin or (clin[subj]["ses"] != "MR1" and ses == "MR1"):
        clin[subj] = rec

# ---------- scores ----------
sc = {}
dups = Counter()
for r in csv.DictReader(open(SCORES)):
    sid = r["subject_id"].strip()
    dups[sid] += 1
    sc[sid] = dict(subj=sid, cls=r["class"], fold=int(r["fold"]), nsl=int(r["n_slices_linear"]),
                   lin=float(r["p_impaired_linear"]), cnn=float(r["p_impaired_cnn"]))
print("=== EXPORT ACCOUNTING ===")
print("rows:", len(sc), "| duplicate subject_ids:", {k: v for k, v in dups.items() if v > 1} or "none")
print("export class counts:", dict(Counter(v["cls"] for v in sc.values())))
print("export subjects with a CDR row:", sum(1 for k in sc if k in clin and clin[k]["cdr"] is not None))
print("export subjects with NO CDR (unassessed young):", sum(1 for k in sc if k in clin and clin[k]["cdr"] is None))
print("export subjects absent from the clinical table:", [k for k in sc if k not in clin][:5])

xt = Counter()
for k, v in sc.items():
    if k in clin and clin[k]["cdr"] is not None:
        xt[(clin[k]["cdr"], v["cls"])] += 1
print("cross-tab CDR -> export class:")
for cdr in (0.0, 0.5, 1.0, 2.0):
    row = {c: xt[(cdr, c)] for c in ("non_demented", "very_mild", "mild", "moderate") if xt[(cdr, c)]}
    tot = sum(1 for k in sc if k in clin and clin[k]["cdr"] == cdr)
    print(f"  CDR {cdr}: export rows {tot} -> {row}")

lab = [v for k, v in clin.items() if v["cdr"] is not None]
print("\nlabelled cohort:", len(lab))

# ---------- pairs ----------
def make_pairs(tol=0):
    strata = defaultdict(lambda: {"h": [], "i": []})
    for v in lab:
        k = (v["sex"], v["age"]) if tol == 0 else (v["sex"],)
        strata[k]["h" if v["cdr"] == 0 else "i"].append(v)
    out = []
    for k, g in strata.items():
        for h in g["h"]:
            for i in g["i"]:
                if tol == 0 or abs(h["age"] - i["age"]) <= tol:
                    out.append((h, i))
    return out

allpairs = make_pairs(0)
pairs = [(h, i) for h, i in allpairs if h["subj"] in sc and i["subj"] in sc]
print("\n=== PAIR UNIVERSE ===")
print(f"exact-age exact-sex pairs over the 235 labelled subjects: {len(allpairs)}")
print(f"pairs where BOTH members are in the 347-subject export: {len(pairs)}")
print("  (healthy members dropped for absence from export:",
      len({h['subj'] for h, i in allpairs}) - len({h['subj'] for h, i in pairs}),
      "| impaired members dropped:",
      len({i['subj'] for h, i in allpairs}) - len({i['subj'] for h, i in pairs}), ")")
print("by impaired rating:", dict(sorted(Counter(i["cdr"] for h, i in pairs).items())))
print("healthy subjects:", len({h["subj"] for h, i in pairs}), "| impaired subjects:", len({i["subj"] for h, i in pairs}))
def max_matching(ps):
    uh, ui, got = set(), set(), []
    for h, i in ps:
        if h["subj"] in uh or i["subj"] in ui:
            continue
        uh.add(h["subj"]); ui.add(i["subj"]); got.append((h, i))
    return got
print("disjoint (max matching):", len(max_matching(pairs)))

# MR2 check
mr2 = [k for k, v in clin.items() if v["ses"] == "MR2"]
print("\nMR2 rescan subjects:", len(mr2), "| of those present in the export:", sum(1 for k in mr2 if k in sc),
      "| of those with a CDR row:", sum(1 for k in mr2 if clin[k]["cdr"] is not None),
      "| of those in any pair:", sum(1 for k in mr2 if any(k in (h["subj"], i["subj"]) for h, i in pairs)))
same_fold = sum(1 for h, i in pairs if sc[h["subj"]]["fold"] == sc[i["subj"]]["fold"])
print("pairs whose two members sit in the same evaluation fold:", same_fold, "of", len(pairs))

# ---------- statistics ----------
def frac(ps, fn):
    w = n = t = 0.0
    for h, i in ps:
        a, b = fn(h), fn(i)
        if a is None or b is None:
            continue
        n += 1
        if b > a: w += 1
        elif b == a: w += 0.5; t += 1
    return (w / n if n else float("nan")), int(n), int(t)

def clopper(k, n, a=0.05):
    from scipy.stats import beta
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return lo, hi

def perm(ps, fn, n_rep=20000, seed=20261212):
    rng = random.Random(seed)
    u = [(fn(h), fn(i)) for h, i in ps if fn(h) is not None and fn(i) is not None]
    obs = sum(1.0 if b > a else 0.5 if a == b else 0.0 for a, b in u) / len(u)
    c = 0
    for _ in range(n_rep):
        tot = 0.0
        for a, b in u:
            if rng.random() < 0.5: a, b = b, a
            tot += 1.0 if b > a else 0.5 if a == b else 0.0
        if abs(tot / len(u) - 0.5) >= abs(obs - 0.5): c += 1
    return obs, c / n_rep

def cboot(ps, fn, n_rep=20000, seed=20261212):
    rng = random.Random(seed)
    g = defaultdict(list)
    for h, i in ps:
        a, b = fn(h), fn(i)
        if a is None or b is None: continue
        g[h["subj"]].append((a, b))
    keys = list(g); out = []
    for _ in range(n_rep):
        tot = n = 0.0
        for _ in range(len(keys)):
            for a, b in g[keys[rng.randrange(len(keys))]]:
                n += 1
                tot += 1.0 if b > a else 0.5 if a == b else 0.0
        out.append(tot / n)
    out.sort()
    return out[int(.025 * n_rep)], out[int(.975 * n_rep) - 1]

def auc(pos, neg):
    w = 0.0
    for p in pos:
        for q in neg:
            w += 1.0 if p > q else 0.5 if p == q else 0.0
    return w / (len(pos) * len(neg))

CH = {
    "linear arm p_impaired": lambda v: sc[v["subj"]]["lin"],
    "CNN arm p_impaired": lambda v: sc[v["subj"]]["cnn"],
    "nWBV (atrophy, lower=worse)": lambda v: -v["nwbv"],
    "eTIV (head size)": lambda v: v["etiv"],
    "age (control)": lambda v: v["age"],
}

res = {}
print("\n=== MATCHED-PAIR STATISTIC, identical pairs for every channel ===")
for name, fn in CH.items():
    f, n, t = frac(pairs, fn)
    lo, hi = clopper(round(f * n - 0.5 * t), n) if t == 0 else (float("nan"), float("nan"))
    obs, p = perm(pairs, fn)
    blo, bhi = cboot(pairs, fn)
    res[name] = dict(frac=f, n=n, ties=t, cp=[lo, hi], p=p, cluster=[blo, bhi])
    print(f"  {name:30s} frac={f:.3f} n={n} ties={t} | binomial {lo:.3f}-{hi:.3f} | "
          f"cluster 95% {blo:.3f}-{bhi:.3f} | permutation p={p:.4f}")

print("\n=== sensitivity: pairs within one fold only (both members scored by the same fitted model) ===")
sf = [(h, i) for h, i in pairs if sc[h["subj"]]["fold"] == sc[i["subj"]]["fold"]]
for name in ("linear arm p_impaired", "CNN arm p_impaired", "nWBV (atrophy, lower=worse)"):
    fn = CH[name]
    f, n, t = frac(sf, fn)
    obs, p = perm(sf, fn, n_rep=10000)
    print(f"  {name:30s} frac={f:.3f} n={n} ties={t} permutation p={p:.4f}")

print("\n=== unmatched reference (export subjects with a CDR row) ===")
h_lab = [v for v in lab if v["subj"] in sc and v["cdr"] == 0]
i_lab = [v for v in lab if v["subj"] in sc and v["cdr"] >= 0.5]
print(f"  n healthy {len(h_lab)}, n impaired {len(i_lab)}")
for name, fn in CH.items():
    print(f"  {name:30s} AUC={auc([fn(v) for v in i_lab], [fn(v) for v in h_lab]):.3f}")
print("  mean p_impaired by documented CDR:",
      {c: round(statistics.mean([sc[v['subj']]['lin'] for v in lab if v['subj'] in sc and v['cdr'] == c]), 3)
       for c in (0.0, 0.5, 1.0, 2.0)})
print("  mean p_impaired_cnn by documented CDR:",
      {c: round(statistics.mean([sc[v['subj']]['cnn'] for v in lab if v['subj'] in sc and v['cdr'] == c]), 3)
       for c in (0.0, 0.5, 1.0, 2.0)})

# ---------- is the model's score a re-expression of atrophy? ----------
print("\n=== does p_impaired track nWBV inside the pairs? ===")
def spearman(x, y):
    def rank(a):
        o = sorted(range(len(a)), key=lambda i: a[i]); r = [0.0] * len(a)
        i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and a[o[j + 1]] == a[o[i]]: j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1): r[o[k]] = avg
            i = j + 1
        return r
    rx, ry = rank(x), rank(y)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    num_ = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num_ / den if den else float("nan")

dp, dn = [], []
agree_lin = agree_cnn = 0
for h, i in pairs:
    pi, ph = sc[i["subj"]]["lin"], sc[h["subj"]]["lin"]
    ci, ch_ = sc[i["subj"]]["cnn"], sc[h["subj"]]["cnn"]
    nv = i["nwbv"] - h["nwbv"]
    dp.append(pi - ph); dn.append(nv)
    agree_lin += 1 if ((pi - ph) > 0) == (nv < 0) else 0
    agree_cnn += 1 if ((ci - ch_) > 0) == (nv < 0) else 0
print(f"  Spearman(within-pair delta p_impaired_linear, delta nWBV) = {spearman(dp, dn):.3f} over {len(dp)} pairs")
print(f"  pairs where the linear arm's ranking agrees with the atrophy ranking: {agree_lin}/{len(pairs)} = {agree_lin/len(pairs):.3f}")
print(f"  pairs where the CNN arm's ranking agrees with the atrophy ranking: {agree_cnn}/{len(pairs)} = {agree_cnn/len(pairs):.3f}")

# correlation of the two arms and of each arm with nWBV across the whole export
ex = [v for v in lab if v["subj"] in sc]
print(f"  across {len(ex)} labelled export subjects: Spearman(linear, cnn) = "
      f"{spearman([sc[v['subj']]['lin'] for v in ex], [sc[v['subj']]['cnn'] for v in ex]):.3f}; "
      f"Spearman(linear, -nWBV) = {spearman([sc[v['subj']]['lin'] for v in ex], [-v['nwbv'] for v in ex]):.3f}; "
      f"Spearman(cnn, -nWBV) = {spearman([sc[v['subj']]['cnn'] for v in ex], [-v['nwbv'] for v in ex]):.3f}")

json.dump({k: {kk: (vv if not isinstance(vv, list) else vv) for kk, vv in v.items()} for k, v in res.items()},
          open(os.path.join(OUT, "model_pair_stats.json"), "w"), indent=1)

# pair table with scores
with open(os.path.join(OUT, "pair_table_scores.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["healthy_id", "age", "sex", "healthy_cdr", "healthy_nwbv", "healthy_p_imp_linear",
                "healthy_p_imp_cnn", "healthy_fold", "impaired_id", "impaired_cdr", "impaired_nwbv",
                "impaired_p_imp_linear", "impaired_p_imp_cnn", "impaired_fold",
                "linear_ranks_impaired_higher", "cnn_ranks_impaired_higher", "nwbv_ranks_impaired_higher"])
    for h, i in sorted(pairs, key=lambda p: (p[0]["age"], p[0]["sex"], p[0]["subj"], p[1]["subj"])):
        w.writerow([h["subj"], h["age"], h["sex"], h["cdr"], h["nwbv"], round(sc[h["subj"]]["lin"], 4),
                    round(sc[h["subj"]]["cnn"], 4), sc[h["subj"]]["fold"],
                    i["subj"], i["cdr"], i["nwbv"], round(sc[i["subj"]]["lin"], 4),
                    round(sc[i["subj"]]["cnn"], 4), sc[i["subj"]]["fold"],
                    int(sc[i["subj"]]["lin"] > sc[h["subj"]]["lin"]),
                    int(sc[i["subj"]]["cnn"] > sc[h["subj"]]["cnn"]),
                    int(i["nwbv"] < h["nwbv"])])
print("\npair table with scores written:", len(pairs), "rows")
