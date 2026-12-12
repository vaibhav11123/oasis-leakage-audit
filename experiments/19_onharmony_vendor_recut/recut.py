#!/usr/bin/env python3
"""ON-Harmony: does rank-1 recovery depend on the vendor changing, not the scanner?

This is a re-cut of the identity arm already reported in `17_onharmony_cross_scanner`, on the
same run's own per-query predictions. It fixes one reference scanner, keeps one gallery of
20 STAND-equivalent reference images, and asks the same person's query to be recovered twice:
once from another scanner of the same vendor, once from a scanner of a different vendor. The
interval is paired by person, because the two queries are the same people.

It is a different question from both directories it sits between. `08_onharmony` reports the
four-shared-scanner arm as a single mean over all twelve ordered pairs; `17` adds the pair-level
cosine readout. Neither separates a vendor change from a scanner change, which is what this does.

The input is the run's own `predictions.csv`, held in the run archive rather than shipped: one
row per arm, gallery scanner, query scanner and person, with whether 1-NN recovered the person.
Its sha256 in that archive is 1e0e69c1953a415fa1f3ea2c3346d85362a70c68500dae87d6cfad0d93343669.

    python3 recut.py --predictions /path/to/predictions.csv [--out results.json]
"""
import argparse
import collections
import csv
import json
import os

import numpy as np

ARM = "cross-scanner, 4 shared scanners, n=20"
VENDOR = {"NOT1ACH": "Philips", "NOT2ING": "Philips", "OXF1PRI": "Siemens", "OXF2PRI": "Siemens"}
MODEL = {"NOT1ACH": "Achieva", "NOT2ING": "Ingenia", "OXF1PRI": "Prisma", "OXF2PRI": "Prisma"}
SITE = {"NOT1ACH": "Nottingham", "NOT2ING": "Nottingham", "OXF1PRI": "Oxford", "OXF2PRI": "Oxford"}


def boot_paired(a, b, B=10000, seed=7):
    """The frozen analysis.py's own paired bootstrap, unchanged."""
    r = np.random.RandomState(seed)
    d = np.array(a, float) - np.array(b, float)
    bs = [r.choice(d, len(d), replace=True).mean() for _ in range(B)]
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--predictions", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json"))
    a = ap.parse_args()

    rows = [r for r in csv.DictReader(open(a.predictions, encoding="utf-8")) if r["arm"] == ARM]
    if not rows:
        raise SystemExit("no rows for arm %r: is this the right predictions.csv?" % ARM)
    cell = {(r["gallery"], r["query"], r["person"]): int(r["correct_knn1"]) for r in rows}
    people = sorted({r["person"] for r in rows})
    scanners = sorted({r["gallery"] for r in rows} | {r["query"] for r in rows})

    triples = []
    for ref in scanners:
        same = [s for s in scanners if s != ref and VENDOR[s] == VENDOR[ref]]
        diff = [s for s in scanners if VENDOR[s] != VENDOR[ref]]
        for s in same:
            for d in diff:
                triples.append((ref, s, d))

    out = []
    for ref, s, d in triples:
        cs = [cell[(ref, s, p)] for p in people]
        cd = [cell[(ref, d, p)] for p in people]
        both = sum(1 for x, y in zip(cs, cd) if x and y)
        same_only = sum(1 for x, y in zip(cs, cd) if x and not y)
        diff_only = sum(1 for x, y in zip(cs, cd) if y and not x)
        neither = sum(1 for x, y in zip(cs, cd) if not x and not y)
        m, lo, hi = boot_paired(cs, cd)
        out.append(dict(reference=ref, same_vendor=s, different_vendor=d, n=len(people),
                        rate_same=float(np.mean(cs)), rate_different=float(np.mean(cd)),
                        both=both, same_only=same_only, different_only=diff_only, neither=neither,
                        gap_points=m * 100, ci_points=[lo * 100, hi * 100],
                        same_vendor_pair=dict(same_vendor=True, same_model=MODEL[ref] == MODEL[s],
                                              same_site=SITE[ref] == SITE[s]),
                        different_vendor_pair=dict(same_vendor=False, same_model=MODEL[ref] == MODEL[d],
                                                   same_site=SITE[ref] == SITE[d])))

    res = dict(
        question="does rank-1 recovery fall when the vendor changes, holding the reference scanner and the gallery fixed",
        arm=ARM,
        scanners={k: dict(vendor=VENDOR[k], model=MODEL[k], site=SITE[k]) for k in scanners},
        people=len(people),
        chance=1.0 / 20,
        triples=out,
        summary=dict(
            mean_rate_same=float(np.mean([t["rate_same"] for t in out])),
            mean_rate_different=float(np.mean([t["rate_different"] for t in out])),
            mean_gap_points=float(np.mean([t["gap_points"] for t in out])),
            positive=sum(1 for t in out if t["gap_points"] > 0),
            of=len(out),
            intervals_excluding_zero=sum(1 for t in out if t["ci_points"][0] > 0),
        ),
        caveat=("Vendor is not isolated. The Nottingham pair is the same vendor and a different "
                "model, Achieva against Ingenia; the Oxford pair is the same vendor and the same "
                "model, Prisma against Prisma, differing in site only. So the same-vendor arm "
                "holds vendor fixed and lets model or site vary, and the different-vendor arm "
                "varies vendor as well."),
    )
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1)

    print("%-9s %-10s %-10s %4s %9s %9s %4s %4s %4s %4s %9s" %
          ("reference", "same", "different", "n", "rate_same", "rate_diff", "both", "s_only", "d_only", "none", "gap[95%]"))
    for t in out:
        print("%-9s %-10s %-10s %4d %9.3f %9.3f %4d %4d %4d %4d %+6.1f [%+.1f, %+.1f]" %
              (t["reference"], t["same_vendor"], t["different_vendor"], t["n"], t["rate_same"],
               t["rate_different"], t["both"], t["same_only"], t["different_only"], t["neither"],
               t["gap_points"], t["ci_points"][0], t["ci_points"][1]))
    s = res["summary"]
    print("\nmean same-vendor %.3f, different-vendor %.3f, gap %+.1f points, positive in %d of %d, "
          "intervals excluding zero in %d" % (s["mean_rate_same"], s["mean_rate_different"],
                                              s["mean_gap_points"], s["positive"], s["of"],
                                              s["intervals_excluding_zero"]))


if __name__ == "__main__":
    main()
