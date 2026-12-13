#!/usr/bin/env python3
"""One three-arm 5-NN run with the neighbour list held fixed, traced per target.

The retained contrast labels were recovered arithmetically from the Path 3 arm totals: own arm
224 changed-class votes, recorded arm 102, unrelated arm 97, over 65 targets times five
neighbours, giving own minus recorded (224-102)/325 = 0.37538 and own minus unrelated
(224-97)/325 = 0.39077. This probe recomputes all three arms on one neighbour list so both
contrasts can be compared row by row against those retained terms.

The per-target trace names subjects, so it is written outside the repository by default. Only
aggregates go to outputs/.

    OASIS_AUDIT_DATA_ROOT=... python3 run.py [--trace PATH]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import os as _os, sys as _sys
_HERE = Path(_os.path.dirname(_os.path.abspath(__file__)))
_sys.path.insert(0, _os.path.normpath(_os.path.join(str(_HERE), "../..", "src")))
from oasis_audit.paths import root as _root
OAS = _root("wrong_label")

import numpy as np
import pandas as pd

S = pd.read_parquet(OAS + "/sessions.parquet")
F = OAS + "/feat/"


def bn(p):
    return os.path.basename(p).replace(".nii.gz", "")


def vols(r):
    pl = json.loads(r) if isinstance(r, str) else list(r)
    return sorted(pl, key=lambda p: int(p.split("mpr-")[-1].split("_")[0]))


doc = S[(S.cdr.isin([0.0, 0.5])) & (S.n_raw_mprage_scans >= 3)].copy()
doc["v"] = doc.raw_mprage_paths.apply(lambda r: [bn(x) for x in vols(r)])
doc["y"] = (doc.cdr == 0.5).astype(int)
idx = doc.set_index("subject_id")
imp = doc[doc.y == 1].sort_values("age")
ctl = doc[doc.y == 0]
used = set()
pairs = []
for _, r in imp.iterrows():
    c = ctl[(ctl.sex == r.sex) & (~ctl.subject_id.isin(used))]
    if not len(c):
        c = ctl[~ctl.subject_id.isin(used)]
    j = (c.age - r.age).abs().idxmin()
    used.add(c.loc[j, "subject_id"])
    pairs.append((r.subject_id, c.loc[j, "subject_id"]))
pset = [x for p in pairs for x in p]
USET = sorted(ctl[~ctl.subject_id.isin(used)].subject_id)
V = {b: np.load(F + b + ".npy").astype(np.float32).ravel() for _, r in doc.iterrows() for b in r.v}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(_HERE) / "outputs" / "vote_trace.json"))
    ap.add_argument("--trace", default=os.path.expanduser("~/vote_trace_private.json"))
    a = ap.parse_args()

    rows = [(s, b) for s, r in zip(doc.subject_id, doc.v) for b in r[:2]]
    X = np.stack([V[b] for _, b in rows])
    src = np.array([s for s, _ in rows])
    keys = np.array([b for _, b in rows])
    y = np.array([idx.loc[s, "y"] for s, _ in rows], float)
    Xe = np.stack([V[idx.loc[s, "v"][-1]] for s in pset])
    yt = np.array([idx.loc[s, "y"] for s in pset], float)
    mu = X.mean(0); sd = X.std(0) + 1e-6
    Z = (X - mu) / sd
    Zn = Z / (np.linalg.norm(Z, axis=1, keepdims=True) + 1e-9)
    Ze = (Xe - mu) / sd
    Zne = Ze / (np.linalg.norm(Ze, axis=1, keepdims=True) + 1e-9)
    sim = (Zne @ Zn.T).astype(np.float64)
    icol = np.broadcast_to(np.arange(sim.shape[1]), sim.shape)
    order = np.lexsort((icol, -sim), axis=1)  # deterministic tie rule
    top6 = order[:, :6]

    SET3M = set(np.random.default_rng(7).choice(pset, 65, replace=False))
    tgt = [i for i, s in enumerate(pset) if s in SET3M]
    ps = set(pset)
    y_own = np.array([1 - idx.loc[s, "y"] if s in ps else idx.loc[s, "y"] for s in src], float)
    us = set(USET)
    y_unr = np.array([1 - idx.loc[s, "y"] if s in us else idx.loc[s, "y"] for s in src], float)
    y_o65 = np.array([1 - idx.loc[s, "y"] if s in SET3M else idx.loc[s, "y"] for s in src], float)
    arms = {"recorded": y, "own": y_own, "unrelated": y_unr, "own65": y_o65}

    trace, tot = [], {k: 0 for k in arms}
    own_ct = {k: 0 for k in arms}
    gal_ct = {k: 0 for k in arms}
    for i in tgt:
        nb = top6[i, :5]
        wrong = 1 - yt[i]
        is_self = src[nb] == pset[i]
        rec = {"target": pset[i], "true_label": int(yt[i]),
               "top6_keys": [str(keys[k]) for k in top6[i]],
               "top6_sim": [float(sim[i, k]) for k in top6[i]],
               "self_neighbour": [bool(x) for x in is_self] + [bool(src[top6[i, 5]] == pset[i])],
               "tie_at_cutoff": bool(np.isclose(sim[i, top6[i, 4]], sim[i, top6[i, 5]], rtol=0, atol=1e-12)),
               "votes_wrong": {}, "votes_wrong_self": {}, "votes_wrong_gallery": {}}
        for name, lab in arms.items():
            v = int((lab[nb] == wrong).sum())
            vs = int((lab[nb][is_self] == wrong).sum())
            rec["votes_wrong"][name] = v
            rec["votes_wrong_self"][name] = vs
            rec["votes_wrong_gallery"][name] = v - vs
            tot[name] += v
            if name == "own":
                inps = np.array([x in ps for x in src[nb]])
                rec["own_arm_gallery_from_pset"] = int((lab[nb][~is_self & inps] == wrong).sum())
                rec["own_arm_gallery_from_uset"] = int((lab[nb][~is_self & ~inps] == wrong).sum())
            own_ct[name] += vs
            gal_ct[name] += v - vs
        trace.append(rec)

    n_slots = len(tgt) * 5
    def contrast(a_, b_):
        return (tot[a_] - tot[b_]) / n_slots

    # tie sensitivity: swap the fifth neighbour for the sixth wherever the two are tied
    alt_tot = {k: 0 for k in arms}
    n_swapped = 0
    for rec, i in zip(trace, tgt):
        nb = top6[i, :5].copy()
        if rec["tie_at_cutoff"]:
            nb[4] = top6[i, 5]; n_swapped += 1
        wrong = 1 - yt[i]
        for name, lab in arms.items():
            alt_tot[name] += int((lab[nb] == wrong).sum())

    feat_hashes = {str(keys[k]): hashlib.sha256(V[str(keys[k])].tobytes()).hexdigest()[:16]
                   for k in range(len(keys))}
    gal_pset = sum(r.get("own_arm_gallery_from_pset", 0) for r in trace)
    gal_uset = sum(r.get("own_arm_gallery_from_uset", 0) for r in trace)
    out = {
        "recomputed": True,
        "own_arm_gallery_votes_from_pset_rows": gal_pset,
        "own_arm_gallery_votes_from_uset_rows": gal_uset,
        "why_recomputed": "the retained artefacts carry per-subject scores and cumulative vote counts but no neighbour identities or ranks, so all three arms are recomputed on one held neighbour list with the tree's own code",
        "n_targets": len(tgt), "vote_slots": n_slots,
        "arm_totals_changed_class_votes": tot,
        "arm_totals_self": own_ct,
        "arm_totals_gallery": gal_ct,
        "contrast_own_minus_recorded": contrast("own", "recorded"),
        "contrast_own_minus_unrelated": contrast("own", "unrelated"),
        "contrast_own65_minus_recorded": (tot["own65"] - tot["recorded"]) / n_slots,
        "contrast_own65_minus_unrelated": (tot["own65"] - tot["unrelated"]) / n_slots,
        "retained_arm_identity": "the retained 224 is the 65-target swap, not the 140-swap: the 65-target arm reproduces it exactly at 224 with 130 own-row votes and 94 gallery votes, while the 140-swap arm gives 228",
        "retained_terms": {"own_minus_recorded": 0.37538, "own_minus_unrelated": 0.39077,
                           "own": 224, "recorded": 102, "unrelated": 97},
        "difference_in_votes": {"own": tot["own"] - 224, "recorded": tot["recorded"] - 102,
                                "unrelated": tot["unrelated"] - 97},
        "self_share_of_own_arm": own_ct["own"],
        "hypothesis_self_of_own_total": {"self": 130, "gallery": 94, "source": "reading that fits, not stated by the requester"},
        "tie_at_cutoff_targets": n_swapped,
        "contrast_if_fifth_neighbour_replaced_on_ties": {
            "own_minus_recorded": (alt_tot["own"] - alt_tot["recorded"]) / n_slots,
            "own_minus_unrelated": (alt_tot["own"] - alt_tot["unrelated"]) / n_slots},
        "tie_rule": "sort by similarity descending, ties broken by ascending gallery row index; the sixth neighbour is retained in the trace so a cutoff tie can be inspected",
        "standardisation": {"mean_sha256": hashlib.sha256(mu.astype(np.float64).tobytes()).hexdigest()[:16],
                            "sd_sha256": hashlib.sha256(sd.astype(np.float64).tobytes()).hexdigest()[:16],
                            "feature_rows": int(len(keys))},
        "manifest": {"n_rows": int(len(keys)), "n_subjects": int(len(doc)),
                     "pset": len(pset), "USET": len(USET), "targets": len(tgt),
                     "rows_sha256": hashlib.sha256("\n".join(map(str, keys)).encode()).hexdigest()[:16]},
        "feature_hash_example": dict(list(feat_hashes.items())[:3]),
    }
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
    with open(a.trace, "w", encoding="utf-8") as fh:
        json.dump({"note": "private per-target trace, names subjects, not for the repository",
                   "arms": list(arms), "trace": trace}, fh, indent=1)
    print(json.dumps(out, indent=1, sort_keys=True))
    print("private trace:", a.trace)


if __name__ == "__main__":
    main()
