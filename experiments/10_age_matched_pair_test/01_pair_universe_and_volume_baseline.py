#!/usr/bin/env python3
"""Pair universe, and the whole-brain-volume baseline on the identical pairs.

Question: within pairs of subjects identical in age and sex, one with documented CDR 0 and
one with documented CDR >= 0.5, does a score rank the impaired member higher than chance?
Age and sex are held fixed by construction, so a ranking above 0.5 cannot come from them.

Produces: the pair count at four age tolerances with the disjoint (maximum-matching) count,
the pair-multiplicity table, the fraction of pairs ranked correctly for nWBV (atrophy,
lower volume first), eTIV and ASF (head size, the null channel) and age (the control, which
must be exactly 0.500 with every pair tied), each with a Clopper-Pearson interval, a
within-pair permutation p-value, and a cluster bootstrap over healthy subjects; the measured
null at tolerance > 0 where a pure age model can separate; and unmatched AUCs for contrast.

Inputs
  $1  clinical table, oasis_cross-sectional.csv (OASIS-1, Washington University; official CSV
      from the OASIS Brains site, mirrored at
      https://github.com/jddunn/dementia-progression-analysis/blob/master/oasis_cross-sectional.csv)
  $2  output directory (default: .)

Usage
  python3 01_pair_universe_and_volume_baseline.py oasis_cross-sectional.csv outputs
"""

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
# --- end shim ---

import csv, itertools, json, math, random, statistics
from collections import Counter, defaultdict

import os
import sys

SRC = sys.argv[1] if len(sys.argv) > 1 else (_root("oasis_release")+"/oasis_cs.txt")
OUT = sys.argv[2] if len(sys.argv) > 2 else "."
os.makedirs(OUT, exist_ok=True)

rows = []
with open(SRC) as f:
    lines = f.read().splitlines()
# first two lines are fetch provenance, third blank
start = next(i for i, l in enumerate(lines) if l.startswith("ID,"))
r = csv.DictReader(lines[start:])
for row in r:
    rows.append(row)

def num(x):
    x = (x or "").strip()
    if x in ("", "N/A", "NA", "nan"):
        return None
    try:
        return float(x)
    except ValueError:
        return None

subs = []
for row in rows:
    sid = row["ID"].strip()
    subj = sid.split("_MR")[0]
    subs.append(dict(
        sid=sid, subj=subj, session="MR" + sid.split("_MR")[1],
        sex=row["M/F"].strip(), age=num(row["Age"]), educ=num(row["Educ"]),
        ses=num(row["SES"]), mmse=num(row["MMSE"]), cdr=num(row["CDR"]),
        etiv=num(row["eTIV"]), nwbv=num(row["nWBV"]), asf=num(row["ASF"]),
    ))

print("=== FILE ACCOUNTING ===")
print("rows in csv:", len(subs), "| distinct subjects:", len({s['subj'] for s in subs}))
print("sessions:", Counter(s["session"] for s in subs))
print("CDR present:", sum(1 for s in subs if s["cdr"] is not None),
      "| CDR blank:", sum(1 for s in subs if s["cdr"] is None))
print("CDR distribution (all rows):", sorted(Counter(s["cdr"] for s in subs if s["cdr"] is not None).items()))
print("CDR distribution among CDR-present rows by session:",
      {ses: sorted(Counter(s["cdr"] for s in subs if s["cdr"] is not None and s["session"] == ses).items())
       for ses in ("MR1", "MR2")})
print("sex:", Counter(s["sex"] for s in subs if s["cdr"] is not None))
print("nWBV missing among CDR-present:", sum(1 for s in subs if s["cdr"] is not None and s["nwbv"] is None))

# one row per subject: prefer MR1 (first acquisition); MR2 is the 90-day rescan
by_subj = {}
for s in subs:
    cur = by_subj.get(s["subj"])
    if cur is None or (cur["session"] != "MR1" and s["session"] == "MR1"):
        by_subj[s["subj"]] = s
uniq = list(by_subj.values())

lab = [s for s in uniq if s["cdr"] is not None]
print("\n=== LABELLED COHORT (one row per subject, MR1 preferred) ===")
print("n labelled subjects:", len(lab))
cls = Counter("CDR0" if s["cdr"] == 0 else "CDR>=0.5" for s in lab)
print("healthy/impaired:", dict(cls), "| by rating:",
      sorted(Counter(s["cdr"] for s in lab).items()))
for grp, sel in (("healthy CDR=0", [s for s in lab if s["cdr"] == 0]),
                 ("impaired CDR>=0.5", [s for s in lab if s["cdr"] >= 0.5])):
    ages = [s["age"] for s in sel]
    print(f"  {grp}: n={len(sel)} age mean={statistics.mean(ages):.1f} sd={statistics.pstdev(ages):.1f} "
          f"min={min(ages):.0f} max={max(ages):.0f} | sex={dict(Counter(s['sex'] for s in sel))}")
young_unassessed = [s for s in uniq if s["cdr"] is None]
if young_unassessed:
    ages = [s["age"] for s in young_unassessed]
    print(f"  unassessed (CDR blank): n={len(young_unassessed)} age {min(ages):.0f}-{max(ages):.0f}, "
          f"mean {statistics.mean(ages):.1f}")

# ---------------- pairing ----------------
def make_pairs(tol):
    """All (healthy, impaired) pairs with same sex and |age difference| <= tol."""
    strata = defaultdict(lambda: {"h": [], "i": []})
    for s in lab:
        key = (s["sex"], s["age"] if tol == 0 else None)
        if tol == 0:
            strata[(s["sex"], s["age"])]["h" if s["cdr"] == 0 else "i"].append(s)
        else:
            strata[s["sex"]]["h" if s["cdr"] == 0 else "i"].append(s)
    out = []
    if tol == 0:
        for (sex, age), g in strata.items():
            for h in g["h"]:
                for i in g["i"]:
                    out.append((h, i))
    else:
        for sex, g in strata.items():
            for h in g["h"]:
                for i in g["i"]:
                    if abs(h["age"] - i["age"]) <= tol:
                        out.append((h, i))
    return out

CHANNELS = {
    "nWBV (atrophy: lower = worse)": lambda s: -s["nwbv"],
    "eTIV (head size)": lambda s: s["etiv"],
    "ASF (inverse head size)": lambda s: s["asf"],
    "age alone (control)": lambda s: s["age"],
}

def clopper_pearson(k, n, alpha=0.05):
    from scipy.stats import beta
    if n == 0:
        return (float("nan"), float("nan"))
    lo = 0.0 if k == 0 else beta.ppf(alpha / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - alpha / 2, k + 1, n - k)
    return (lo, hi)

def pair_fraction(pairs, fn):
    """Fraction of pairs where the impaired member scores higher; ties count 0.5."""
    w = 0.0; n = 0; ties = 0
    for h, i in pairs:
        a, b = fn(h), fn(i)
        if a is None or b is None:
            continue
        n += 1
        if b > a: w += 1.0
        elif b == a: w += 0.5; ties += 1
    return w, n, ties

def perm_null(pairs, fn, n_rep=20000, seed=20261212):
    """Shuffle which member of each pair is called impaired; exact within-pair null.
    Under exchangeability E = 0.5; this measures the realised null spread."""
    rng = random.Random(seed)
    usable = [(fn(h), fn(i)) for h, i in pairs if fn(h) is not None and fn(i) is not None]
    obs = sum(1.0 if b > a else 0.5 if a == b else 0.0 for a, b in usable) / len(usable)
    cnt = 0; vals = []
    for _ in range(n_rep):
        tot = 0.0
        for a, b in usable:
            if rng.random() < 0.5:
                a, b = b, a
            tot += 1.0 if b > a else 0.5 if a == b else 0.0
        v = tot / len(usable)
        vals.append(v)
        if abs(v - 0.5) >= abs(obs - 0.5):
            cnt += 1
    vals.sort()
    return obs, cnt / n_rep, (vals[int(0.025 * n_rep)], vals[int(0.975 * n_rep) - 1])

def cluster_boot(pairs, fn, n_rep=5000, seed=20261212):
    """Resample healthy subjects with replacement (pairs of one healthy subject are
    correlated, so the pair count is not the sample size)."""
    rng = random.Random(seed)
    groups = defaultdict(list)
    for h, i in pairs:
        if fn(h) is None or fn(i) is None:
            continue
        groups[h["subj"]].append((fn(h), fn(i)))
    keys = list(groups)
    out = []
    for _ in range(n_rep):
        tot = 0.0; n = 0
        for _ in range(len(keys)):
            k = keys[rng.randrange(len(keys))]
            for a, b in groups[k]:
                n += 1
                tot += 1.0 if b > a else 0.5 if a == b else 0.0
        out.append(tot / n)
    out.sort()
    return out[int(0.025 * n_rep)], out[int(0.975 * n_rep) - 1], len(keys)

def max_matching(pairs):
    """Greedy maximum-cardinality matching of disjoint healthy-impaired pairs."""
    used_h, used_i, got = set(), set(), []
    for h, i in pairs:
        if h["subj"] in used_h or i["subj"] in used_i:
            continue
        used_h.add(h["subj"]); used_i.add(i["subj"]); got.append((h, i))
    return got

report = {}
for tol in (0, 1, 2, 3):
    pairs = make_pairs(tol)
    mm = max_matching(pairs)
    print(f"\n=== PAIRS, exact-age tolerance = {tol} year(s) ===")
    print(f"pairs: {len(pairs)} | disjoint (max matching): {len(mm)}")
    print("by impaired rating:", dict(sorted(Counter(i['cdr'] for h, i in pairs).items())))
    print("healthy subjects used:", len({h['subj'] for h, i in pairs}),
          "| impaired subjects used:", len({i['subj'] for h, i in pairs}))
    print("pair multiplicity (pairs per healthy subject):",
          dict(sorted(Counter(Counter(h['subj'] for h, i in pairs).values()).items())))
    print("pair multiplicity (pairs per impaired subject):",
          dict(sorted(Counter(Counter(i['subj'] for h, i in pairs).values()).items())))
    if tol == 0:
        print("age strata used:", dict(sorted(Counter(h['age'] for h, i in pairs).items())))
    report[tol] = {}
    for name, fn in CHANNELS.items():
        w, n, ties = pair_fraction(pairs, fn)
        if n == 0:
            continue
        frac = w / n
        lo, hi = clopper_pearson(int(round(w)), n) if ties == 0 else (None, None)
        obs, p, nullci = perm_null(pairs, fn, n_rep=5000)
        blo, bhi, nclust = cluster_boot(pairs, fn, n_rep=2000)
        print(f"  {name:34s} frac={frac:.3f} n={n} ties={ties} "
              f"| binomial 95% CI={lo if lo is None else round(lo,3)}-{hi if hi is None else round(hi,3)} "
              f"| permutation p={p:.4f} null95={round(nullci[0],3)}-{round(nullci[1],3)} "
              f"| cluster 95% CI={round(blo,3)}-{round(bhi,3)} (n_clusters={nclust})")
        report[tol][name] = dict(frac=frac, n=n, ties=ties, cp=[lo, hi], p=p, null95=list(nullci),
                                 cluster=[blo, bhi], n_clusters=nclust)

# ---- pure-age model on the tolerance>0 pairs: the null there is NOT 0.5 ----
print("\n=== NULL WHEN TOLERANCE > 0 (a pure age model, no disease information) ===")
for tol in (1, 2, 3):
    pairs = make_pairs(tol)
    fn = lambda s: s["age"]
    w, n, ties = pair_fraction(pairs, fn)
    print(f"  tol={tol}: pure-age model ranks the impaired higher in {w/n:.3f} of {n} pairs "
          f"(ties {ties}); this is the null a demographic model gets at that tolerance, not 0.5")

# ---- unmatched AUC for reference: how much of it is age ----
def auc(pos, neg):
    pos = [p for p in pos if p is not None]; neg = [n for n in neg if n is not None]
    if not pos or not neg:
        return float("nan")
    w = 0.0
    for p in pos:
        for q in neg:
            w += 1.0 if p > q else 0.5 if p == q else 0.0
    return w / (len(pos) * len(neg))

print("\n=== UNMATCHED (whole cohort) AUC, for contrast with the matched statistic ===")
h = [s for s in lab if s["cdr"] == 0]; im = [s for s in lab if s["cdr"] >= 0.5]
for name, fn in (("age", lambda s: s["age"]), ("nWBV as atrophy", lambda s: -s["nwbv"]),
                 ("eTIV", lambda s: s["etiv"])):
    print(f"  {name:20s} AUC={auc([fn(s) for s in im], [fn(s) for s in h]):.3f}")

json.dump({str(k): v for k, v in report.items()}, open(os.path.join(OUT, "pair_stats.json"), "w"), indent=1)

# ---- write the exact-age pair table ----
pairs = make_pairs(0)
with open(os.path.join(OUT, "pair_table.csv"), "w", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(["healthy_id", "healthy_age", "healthy_sex", "healthy_nWBV", "healthy_eTIV",
                 "impaired_id", "impaired_age", "impaired_sex", "impaired_cdr", "impaired_nWBV",
                 "impaired_eTIV", "nwbv_impaired_lower", "etiv_impaired_higher"])
    for hh, ii in sorted(pairs, key=lambda p: (p[0]["age"], p[0]["sex"], p[0]["subj"], p[1]["subj"])):
        wr.writerow([hh["sid"], hh["age"], hh["sex"], hh["nwbv"], hh["etiv"],
                     ii["sid"], ii["age"], ii["sex"], ii["cdr"], ii["nwbv"], ii["etiv"],
                     int(ii["nwbv"] < hh["nwbv"]), int(ii["etiv"] > hh["etiv"])])
print("\npair table written:", len(pairs), "rows")
