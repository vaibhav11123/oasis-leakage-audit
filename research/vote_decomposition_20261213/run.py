#!/usr/bin/env python3
"""Where the 5-NN vote moves: the person's own acquisitions against the rest of the gallery.

The retained artefacts do not carry neighbour identities or ranks, so this cannot be a
re-reading of a saved contrast: it recomputes the 140-swap arm's 5-NN neighbour lists with the
tree's own code on the public mirror, exactly as research/donor_140swap_20261213 does, and the
decomposition is labelled recomputed everywhere it appears.

For a targeted subject the 5-NN score is the share of its five nearest training rows that carry
the impaired class. Flipping the 140 evaluation subjects' labels changes that score by the net
change in flipped-class votes divided by five, and each of those votes can be attributed to a
row from the subject's own acquisitions or to a row from the rest of the gallery.

    OASIS_AUDIT_DATA_ROOT=... python3 run.py [--out outputs/vote_decomposition.json]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = Path(_os.path.dirname(_os.path.abspath(__file__)))
_sys.path.insert(0, _os.path.normpath(_os.path.join(str(_HERE), "../..", "src")))
from oasis_audit.paths import root as _root
OAS = _root("wrong_label")
# --- end shim ---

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
V = {b: np.load(F + b + ".npy").astype(np.float32).ravel() for _, r in doc.iterrows() for b in r.v}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(_HERE) / "outputs" / "vote_decomposition.json"))
    a = ap.parse_args()
    rows = []
    for _, r in doc.iterrows():
        for b in r.v[:2]:
            rows.append((r.subject_id, b))
    X = np.stack([V[b] for _, b in rows])
    src = np.array([s for s, _ in rows])
    y = np.array([idx.loc[s, "y"] for s, _ in rows], float)
    Xe = np.stack([V[idx.loc[s, "v"][-1]] for s in pset])
    yt = np.array([idx.loc[s, "y"] for s in pset], float)
    mu = X.mean(0); sd = X.std(0) + 1e-6
    Z = (X - mu) / sd
    Zn = Z / (np.linalg.norm(Z, axis=1, keepdims=True) + 1e-9)
    Ze = (Xe - mu) / sd
    Zne = Ze / (np.linalg.norm(Ze, axis=1, keepdims=True) + 1e-9)
    sim = Zne @ Zn.T
    top = np.argsort(-sim, axis=1)[:, :5]
    pset_set = set(pset)
    # labels under the two arms
    y_rec = y.copy()
    y_sw = y.copy()
    for i, s in enumerate(src):
        if s in pset_set:
            y_sw[i] = 1 - idx.loc[s, "y"]
    own_votes = {"recorded": [], "swapped": []}
    other_votes = {"recorded": [], "swapped": []}
    move = []
    for j, s in enumerate(pset):
        nb = top[j]
        wrong = 1 - yt[j]           # the label the swap pushes toward
        rec_wrong = int((y_rec[nb] == wrong).sum())
        swp_wrong = int((y_sw[nb] == wrong).sum())
        own = src[nb] == s
        own_votes["recorded"].append(int((y_rec[nb][own] == wrong).sum()))
        own_votes["swapped"].append(int((y_sw[nb][own] == wrong).sum()))
        other_votes["recorded"].append(int((y_rec[nb][~own] == wrong).sum()))
        other_votes["swapped"].append(int((y_sw[nb][~own] == wrong).sum()))
        move.append((swp_wrong - rec_wrong) / 5.0)
    move = np.array(move)
    own_delta = np.array(own_votes["swapped"]) - np.array(own_votes["recorded"])
    other_delta = np.array(other_votes["swapped"]) - np.array(other_votes["recorded"])
    assert np.allclose(own_delta + other_delta, np.round(move * 5))
    SET3M = set(np.random.default_rng(7).choice(pset, 65, replace=False))
    sub = np.array([s in SET3M for s in pset])
    out65 = {"movement_mean_65": float(move[sub].mean()),
             "own_vote_share_65": float(own_delta[sub].mean() / max(move[sub].mean() * 5, 1e-9)),
             "own_votes_mean_65": float(own_delta[sub].mean()),
             "other_votes_mean_65": float(other_delta[sub].mean())}
    out = {"recomputed": True,
           "why_recomputed": "the retained artefacts in the 12 December wronglabel tarballs carry per-subject scores and cumulative vote counts but no neighbour identities or ranks, so this is a recomputation with the tree's own code, not a re-reading of a saved contrast",
           "n_targeted": int(len(pset)),
           "movement_mean": float(move.mean()),
           "own_vote_share_of_movement": float(own_delta.mean() / max(move.mean() * 5, 1e-9)),
           "own_votes_mean": float(own_delta.mean()),
           "other_votes_mean": float(other_delta.mean()),
           "subjects_whose_own_rows_voted": int((own_delta > 0).sum()),
           "subjects_with_no_own_vote": int((own_delta == 0).sum()),
           "targeted_65": out65}
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(out, open(a.out, "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
