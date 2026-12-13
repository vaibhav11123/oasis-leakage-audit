#!/usr/bin/env python3
"""Reference distributions for the direction-matched 0.200, and why none of them is a label permutation.

Reads scores_per_subject.csv (the retained per-subject vote fractions) and writes
permutation_reference.json. No input other than the CSV, no state carried in.

The four schemes differ only in which subjects are eligible to be drawn. They exist to
show that the eligible population, not the data, is what moves the p-value.

    python3 permutation_reference.py scores_per_subject.csv permutation_reference.json
"""
import json
import sys

import numpy as np
import pandas as pd

SEED = 20261213
DRAWS = 20000
OBSERVED = 0.2


def main(csv_path, out_path):
    d = pd.read_csv(csv_path)
    eff = (d.v_own - d.v_unrelated).to_numpy()
    pid = d.pair_index.to_numpy()
    targeted = d.targeted.to_numpy().astype(bool)
    matched = d.direction_matched.to_numpy().astype(bool)
    label = d.label.to_numpy()
    by_pair = [np.where(pid == p)[0] for p in range(pid.max() + 1)]
    cdr0 = np.where(label == 0)[0]          # one per pair: the member eligible for a 0->1 flip
    rng = np.random.default_rng(SEED)

    def summarise(draws):
        v = np.asarray(draws)
        hits = int((v >= OBSERVED).sum())
        return {
            "null_mean": round(float(v.mean()), 4),
            "null_sd": round(float(v.std(ddof=1)), 4),
            "null_p95": round(float(np.percentile(v, 95)), 4),
            "p_one_sided": float((hits + 1) / (len(v) + 1)),
            "hits": hits,
            "draws": len(v),
        }

    schemes = []

    a = [eff[rng.choice(cdr0, 33, replace=False)].mean() for _ in range(DRAWS)]
    schemes.append(dict(
        id="A",
        drawn="33 of the 70 CDR 0 pair members, one per pair",
        eligible_population="the 70 paired subjects eligible for a 0->1 flip",
        flips_preserved="33 subjects, two training scans each, all 0->1",
        preserves_observed_structure=True,
        **summarise(a)))

    b = []
    for _ in range(DRAWS):
        ii = np.concatenate([by_pair[p] for p in rng.choice(len(by_pair), 33, replace=False)])
        b.append(eff[ii].mean())
    schemes.append(dict(
        id="B",
        drawn="33 of the 70 pairs, both members pooled, about 66 subjects",
        eligible_population="all 140 paired subjects, both flip directions",
        flips_preserved="no: the CDR 0.5 members bring 1->0 flips into the drawn set",
        preserves_observed_structure=False,
        **summarise(b)))

    tgt = np.where(targeted)[0]
    c = [eff[rng.choice(tgt, 33, replace=False)].mean() for _ in range(DRAWS)]
    schemes.append(dict(
        id="C",
        drawn="33 of the 65 targeted subjects",
        eligible_population="the targeted 65, both flip directions",
        flips_preserved="no: the drawn set mixes 0->1 and 1->0 corruption",
        preserves_observed_structure=False,
        **summarise(c)))

    dsub = [eff[rng.choice(len(eff), 33, replace=False)].mean() for _ in range(DRAWS)]
    schemes.append(dict(
        id="D",
        drawn="33 of the 140 paired subjects",
        eligible_population="all 140 paired subjects, targeted or not",
        flips_preserved="no: draws subjects whose own record was never corrupted",
        preserves_observed_structure=False,
        **summarise(dsub)))

    out = {
        "test": "reference distributions for the direction-matched effect of 0.200",
        "observed": OBSERVED,
        "observed_n": int(matched.sum()),
        "seed": SEED,
        "source": "scores_per_subject.csv",
        "effect": "v_own - v_unrelated, per subject, changed-class 5-NN vote fraction",
        "not_a_label_permutation": (
            "None of these is a label permutation. A label permutation at pair level would "
            "recompute each subject's score under a corruption assignment that was never run; "
            "the retained scores hold only the three conditions that were. Every scheme here "
            "substitutes an observed score from a different configuration, so each is a "
            "reference distribution for a subset of the panel, not a permutation test of the "
            "contrast."),
        "what_moves_the_p": (
            "Only the eligible population. A, which keeps the observed structure (33 subjects, "
            "one per pair, two 0->1 flips each), puts the null at 0.003 and the observed 0.200 "
            "far outside it. B and D admit the CDR 0.5 subjects, whose own corruption flips "
            "1->0, and the null centre moves to 0.196, where 0.200 is unremarkable. C draws "
            "from the targeted subjects only, whose mean is the observed 0.391, and the null "
            "sits on the observation."),
        "withdrawn": {
            "reported": "null mean 0.134, sd 0.033, 95th percentile 0.188, one-sided p 0.033, 300 draws",
            "status": "withdrawn",
            "why": (
                "It does not reproduce from this CSV under any pair-level scheme. 0.134 is "
                "0.062 below the pooled mean of the panel and 0.131 above the eligible-subject "
                "null, and no scheme A-D centres there; with 300 draws the Monte Carlo error on "
                "the centre is 0.0019, so the gap is about 32 standard errors, not noise. The "
                "derived claim that the own-record component was about 0.066 is withdrawn with "
                "it. Do not quote either number."),
        },
        "schemes": schemes,
    }
    with open(out_path, "w") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    for s in schemes:
        print("%s  %-52s centre %6.4f sd %6.4f p95 %6.4f p %.5f" % (
            s["id"], s["drawn"], s["null_mean"], s["null_sd"], s["null_p95"], s["p_one_sided"]))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "scores_per_subject.csv",
         sys.argv[2] if len(sys.argv) > 2 else "permutation_reference.json")
