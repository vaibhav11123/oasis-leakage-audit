#!/usr/bin/env python3
"""Re-pair the sealed control at the participant level, which is the unit the seal names.

The first execution paired per slice. Slices of one subject are not independent, so this
recomputes the same effects with the subject as the resampling unit: every slice of a chosen
subject stays together, 1,000 resamples, seed 20261212. Nothing about the masks, fills or
attributions changes; only the unit of the interval.
"""
import json
from pathlib import Path
import numpy as np

SEED = 20261212
z = np.load("dump258.npz", allow_pickle=True)
subject = z["subject"].astype(str)
subs = sorted(set(subject.tolist()))
pos_subj = []
for s in subs:                      # same ordering the probe built `rows` in
    pos_subj.extend([s] * int((subject == s).sum()))
pos_subj = np.array(pos_subj)
p = np.load("partial.npz")
assert len(pos_subj) == len(p["zero_own"]), (len(pos_subj), len(p["zero_own"]))

out = {"unit": "participant", "n_subjects": len(subs), "resamples": 1000, "seed": SEED, "fill": {}}
rng = np.random.default_rng(SEED)
for fill in ("zero", "blur"):
    own = p[fill + "_own"]; don = p[fill + "_donor"]; rnd = p[fill + "_random"].reshape(-1, 100)
    s_own, s_don, s_rnd = [], [], []
    for s in subs:
        m = pos_subj == s
        s_own.append(own[m].mean()); s_don.append(don[m].mean()); s_rnd.append(rnd[m].mean(axis=0).mean())
    s_own = np.array(s_own); s_don = np.array(s_don); s_rnd = np.array(s_rnd)
    d = s_own - s_don
    bs = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(1000)])
    out["fill"][fill] = {
        "own_mean_subject_level": round(float(s_own.mean()), 6),
        "donor_mean_subject_level": round(float(s_don.mean()), 6),
        "own_minus_donor": round(float(d.mean()), 6),
        "own_minus_donor_ci": [round(float(np.percentile(bs, 2.5)), 6), round(float(np.percentile(bs, 97.5)), 6)],
        "excludes_zero": bool(np.percentile(bs, 2.5) > 0 or np.percentile(bs, 97.5) < 0),
        "random_null_subject_p2_5": round(float(np.percentile(s_rnd, 2.5)), 6),
        "random_null_subject_p97_5": round(float(np.percentile(s_rnd, 97.5)), 6),
        "own_exceeds_null_p97_5": bool(s_own.mean() > np.percentile(s_rnd, 97.5)),
    }
f0, f1 = out["fill"]["zero"], out["fill"]["blur"]
if all(f["excludes_zero"] and f["own_minus_donor"] > 0 and f["own_exceeds_null_p97_5"] for f in (f0, f1)):
    v = "own mask consistently larger in both fills and clearing the null floor: supports sensitivity to the highlighted locations, limited to these two edits on this instrument"
elif all((not f["excludes_zero"]) and (not f["own_exceeds_null_p97_5"]) for f in (f0, f1)):
    v = "similar effects: the pattern of removed cells alone can produce the change"
else:
    v = "mixed: both numbers reported, no claim either way"
out["verdict"] = v
Path("sealed_out_participant.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
