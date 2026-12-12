#!/usr/bin/env python3
"""Run two (matched-exposure control): score the 30 fits and rebuild E01-E04.

The delivered analyze3.py already scores the seeded predictions and was used
unmodified for the pooled and per-fold readouts. This script adds the two rows it
does not compute - the same-basin fold-seed accounting behind E02 and E03 - and
writes everything as JSON.

Reads  /downloads/exposure-root/exposure/work/state/pred_<ARM>_<fold>_s<seed>.json
Writes results/run2_cells.json and results/run2_comparison.md

Class index order in the exposure run is alphabetical, as its prep.py built it:
0 Mild, 1 Moderate, 2 Non Demented, 3 Very mild.
"""
import json
from pathlib import Path

import numpy as np
from scipy import stats as sps

RUN = Path(__file__).resolve().parents[1]
STATE = Path("/downloads/exposure-root/exposure/work/state")
RES = RUN / "results"
RES.mkdir(exist_ok=True)
NAMES = ["Mild", "Moderate", "NonDemented", "VeryMild"]
SEEDS = (0, 1, 2)
FOLDS = range(5)


def load(S):
    P = {"A": {}, "B": {}}
    for ARM in "AB":
        for F in FOLDS:
            for k, v in json.loads((STATE / f"pred_{ARM}_{F}_s{S}.json").read_text()).items():
                P[ARM][k] = v
    return P


def stats(P, ARM, subs=None):
    subs = sorted(P[ARM]) if subs is None else subs
    lab = np.array([P[ARM][s]["label"] for s in subs])
    pr = np.array([P[ARM][s]["probs"] for s in subs])
    pred = pr.argmax(1)
    rec = [float((pred[lab == c] == c).mean()) if (lab == c).sum() else np.nan for c in range(4)]
    return float((pred == lab).mean()), float(np.nanmean(rec)), rec, lab, pred


out, coll, pair = {}, {}, {}
for S in SEEDS:
    P = load(S)
    for ARM in "AB":
        acc, bal, rec, lab, pred = stats(P, ARM)
        out.setdefault(str(S), {})[ARM] = dict(acc=acc, bal=bal, rec=[float(x) for x in rec],
                                               pred=np.bincount(pred, minlength=4).tolist())
    for F in FOLDS:
        for ARM in "AB":
            p = json.loads((STATE / f"pred_{ARM}_{F}_s{S}.json").read_text())
            pred = np.array([p[s]["probs"] for s in sorted(p)]).argmax(1)
            cnt = np.bincount(pred, minlength=4)
            coll[f"{S}_{F}_{ARM}"] = [NAMES[int(cnt.argmax())], float(cnt.max() / len(pred)),
                                      cnt.tolist()]
        sub = sorted(json.loads((STATE / f"pred_A_{F}_s{S}.json").read_text()))
        a = stats(P, "A", sub)
        b = stats(P, "B", sub)
        pair[f"{S}_{F}"] = dict(dacc=a[0] - b[0], dbal=a[1] - b[1],
                                same_basin=coll[f"{S}_{F}_A"][0] == coll[f"{S}_{F}_B"][0],
                                modal_A=coll[f"{S}_{F}_A"][0], modal_B=coll[f"{S}_{F}_B"][0])

# E01: seed-averaged paired movement, subjects resampled, seeds averaged
Ps = [load(S) for S in SEEDS]
subs = sorted(Ps[0]["A"])
lab = np.array([Ps[0]["A"][s]["label"] for s in subs])
pA = np.array([[Ps[S]["A"][s]["probs"] for s in subs] for S in SEEDS]).argmax(2)
pB = np.array([[Ps[S]["B"][s]["probs"] for s in subs] for S in SEEDS]).argmax(2)
rng = np.random.RandomState(7)
da, db = [], []
for _ in range(1000):
    idx = rng.randint(0, len(subs), len(subs))
    l = lab[idx]
    da.append(np.mean([(pA[s][idx] == l).mean() - (pB[s][idx] == l).mean() for s in range(3)]))
    bald = []
    for s in range(3):
        ra = [(pA[s][idx][l == c] == c).mean() for c in range(4) if (l == c).sum()]
        rb = [(pB[s][idx][l == c] == c).mean() for c in range(4) if (l == c).sum()]
        bald.append(np.mean(ra) - np.mean(rb))
    db.append(np.mean(bald))

# E02/E03: the ten same-basin fold-seed pairs
sb = [v for v in pair.values() if v["same_basin"]]
dacc = np.array([v["dacc"] for v in sb])
dbal = np.array([v["dbal"] for v in sb])


def t95(x):
    n = len(x)
    h = sps.t.ppf(0.975, n - 1) * x.std(ddof=1) / np.sqrt(n)
    return float(x.mean() - h), float(x.mean() + h)


res = {
    "run": "rebuild-run2-matched-exposure",
    "fits": 30, "seeds": list(SEEDS), "folds": 5,
    "per_seed": {S: {ARM: {k: (round(v, 4) if isinstance(v, float) else v)
                           for k, v in out[S][ARM].items()} for ARM in "AB"} for S in out},
    "seed_averaged": {
        "accuracy": round(float(np.mean(da)), 4),
        "accuracy_t95": [round(float(x), 4) for x in np.percentile(da, [2.5, 97.5])],
        "balanced_accuracy": round(float(np.mean(db)), 4),
        "balanced_accuracy_t95": [round(float(x), 4) for x in np.percentile(db, [2.5, 97.5])],
    },
    "fold_seed_pairs": pair,
    "same_basin": {
        "n": int(len(sb)),
        "balanced_accuracy_mean": round(float(dbal.mean()), 4),
        "balanced_accuracy_sd": round(float(dbal.std(ddof=1)), 4),
        "balanced_accuracy_t95": [round(x, 4) for x in t95(dbal)],
        "balanced_accuracy_positive": int((dbal > 0).sum()),
        "accuracy_mean": round(float(dacc.mean()), 4),
        "accuracy_sd": round(float(dacc.std(ddof=1)), 4),
        "accuracy_t95": [round(x, 4) for x in t95(dacc)],
        "difference_mean": round(float((dbal - dacc).mean()), 4),
        "difference_t95": [round(x, 4) for x in t95(dbal - dacc)],
    },
    "collapse": {
        "modal_class_counts": {c: sum(1 for v in coll.values() if v[0] == c)
                               for c in set(v[0] for v in coll.values())},
        "fits_collapsing_to_non_demented": sum(1 for v in coll.values() if v[0] == "NonDemented"),
        "fits": len(coll),
        "modal_class_agrees_between_arms": sum(1 for v in pair.values() if v["same_basin"]),
        "fold_seed_pairs": 15,
        "per_fit": coll,
    },
    "per_class_recall_change": {
        "seed_averaged": [round(float(x), 4) for x in
                          np.mean([[out[str(S)]["A"]["rec"][c] - out[str(S)]["B"]["rec"][c]
                                    for c in range(4)] for S in SEEDS], axis=0)],
        "audit_image_random_minus_grouped": [0.762, 0.0, -0.184, 0.551],
        "class_order": NAMES,
        "pearson_r": round(float(np.corrcoef(
            np.mean([[out[str(S)]["A"]["rec"][c] - out[str(S)]["B"]["rec"][c] for c in range(4)]
                     for S in SEEDS], axis=0), [0.762, 0.0, -0.184, 0.551])[0, 1]), 3),
    },
}
RES.joinpath("run2_cells.json").write_text(json.dumps(res, indent=2) + "\n")

pub = {"accuracy": 0.0041, "accuracy_t95": [-0.017, 0.026],
       "balanced_accuracy": 0.0560, "balanced_accuracy_t95": [0.030, 0.088]}
s = res["seed_averaged"]
b = res["same_basin"]
lines = ["# Run two rebuild against the published control rows", "",
         "| quantity | published | rebuilt |", "| --- | --- | --- |",
         f"| seed-averaged accuracy (E01) | +0.0041 [-0.017, +0.026] | "
         f"{s['accuracy']:+.4f} [{s['accuracy_t95'][0]:+.4f}, {s['accuracy_t95'][1]:+.4f}] |",
         f"| seed-averaged balanced accuracy (E01) | +0.0560 [+0.030, +0.088] | "
         f"{s['balanced_accuracy']:+.4f} [{s['balanced_accuracy_t95'][0]:+.4f}, "
         f"{s['balanced_accuracy_t95'][1]:+.4f}] |",
         f"| same-basin balanced accuracy, 10 pairs (E02) | +0.0747, t95 [-0.0214, +0.1709] | "
         f"{b['balanced_accuracy_mean']:+.4f}, t95 [{b['balanced_accuracy_t95'][0]:+.4f}, "
         f"{b['balanced_accuracy_t95'][1]:+.4f}] |",
         f"| same-basin accuracy, 10 pairs (E02) | +0.0115, t95 [-0.0211, +0.0440] | "
         f"{b['accuracy_mean']:+.4f}, t95 [{b['accuracy_t95'][0]:+.4f}, "
         f"{b['accuracy_t95'][1]:+.4f}] |",
         f"| paired difference of the two movements (E03) | +0.0633, t95 [-0.0321, +0.1586] | "
         f"{b['difference_mean']:+.4f}, t95 [{b['difference_t95'][0]:+.4f}, "
         f"{b['difference_t95'][1]:+.4f}] |",
         f"| per-class direction agreement (E04) | Pearson r 0.81 | "
         f"Pearson r {res['per_class_recall_change']['pearson_r']:.3f} |",
         f"| fits collapsing to Non Demented | 25 of 30 | "
         f"{res['collapse']['fits_collapsing_to_non_demented']} of "
         f"{res['collapse']['fits']} |",
         f"| fold-seed pairs whose modal class agrees between arms | 10 of 15 | "
         f"{res['collapse']['modal_class_agrees_between_arms']} of 15 |"]
RES.joinpath("run2_comparison.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
print("\nper-class A-B:", res["per_class_recall_change"]["seed_averaged"],
      "r =", res["per_class_recall_change"]["pearson_r"])
print("positive in", b["balanced_accuracy_positive"], "of", b["n"], "same-basin pairs")
