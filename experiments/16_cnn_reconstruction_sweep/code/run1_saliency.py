#!/usr/bin/env python3
"""Gradient attribution by slice position for the rebuilt CNN, and the LOPO beside it.

For every held-out slice of every fold of one arm: the gradient of the true-class logit
with respect to the 64x64 input, summed absolute value, which is the slice's attribution
mass. Aggregated by slice position into the eight bands the linear arm's page uses and into
deciles, then the same leave-one-position-out sensitivity scripts/slice_position.py reports:
the subject-level decision margin recomputed with that position's slices removed from the
subject's average.

    python3 run1_saliency.py --arm random|grouped --out ../work/run1/saliency_<arm>.json
"""
import argparse
import json
from pathlib import Path

import numpy as np
import torch

RUN = Path(__file__).resolve().parents[1]
WORK = RUN / "work"
STATE = WORK / "run1/state"


class Net(torch.nn.Module):
    def __init__(s):
        super().__init__()
        s.b1 = torch.nn.Sequential(torch.nn.Conv2d(1, 16, 3, padding=1), torch.nn.BatchNorm2d(16), torch.nn.ReLU(), torch.nn.MaxPool2d(2))
        s.b2 = torch.nn.Sequential(torch.nn.Conv2d(16, 32, 3, padding=1), torch.nn.BatchNorm2d(32), torch.nn.ReLU(), torch.nn.MaxPool2d(2))
        s.b3 = torch.nn.Sequential(torch.nn.Conv2d(32, 64, 3, padding=1), torch.nn.BatchNorm2d(64), torch.nn.ReLU(), torch.nn.MaxPool2d(2))
        s.head = torch.nn.Linear(64, 4)

    def forward(s, x):
        h = s.b3(s.b2(s.b1(x)))
        return s.head(h.mean(dim=(2, 3)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    idx = np.load(WORK / "idx.npz", allow_pickle=True)
    X = np.load(WORK / "X.npy", mmap_mode="r")
    y = idx["y"]; sl = idx["sl"]; subj = idx["subj"]
    fold = idx["fold_random"] if a.arm == "random" else idx["fold_grouped"]
    n = len(X)
    gmass = np.zeros(n, dtype=np.float32)
    prob = np.zeros((n, 4), dtype=np.float32)
    prob_occ = np.zeros((n, 4), dtype=np.float32)
    for f in range(5):
        ck = torch.load(STATE / ("%s_%d.pt" % (a.arm, f)), map_location="cpu", weights_only=False)
        net = Net(); net.load_state_dict(ck["model"]); net.eval()
        ev = np.where(fold == f)[0]
        for s in range(0, len(ev), 64):
            ii = ev[s:s + 64]
            xb = torch.from_numpy(X[ii].astype(np.float32) / 255.0).unsqueeze(1)
            yt = torch.from_numpy(y[ii])
            xg = xb.clone().requires_grad_(True)
            out = net(xg)
            out.gather(1, yt[:, None]).sum().backward()
            gmass[ii] = xg.grad.abs().sum(dim=(1, 2, 3)).detach().numpy()
            with torch.no_grad():
                prob[ii] = torch.softmax(out.detach(), 1).numpy()
                # occlusion: the slice is zeroed, which is the whole 64x64 field
                prob_occ[ii] = torch.softmax(net(torch.zeros_like(xb)), 1).numpy()
    np.savez_compressed(WORK / ("saliency_%s.npz" % a.arm), mass=gmass, prob=prob, prob_occ=prob_occ)
    positions = sorted(set(int(v) for v in sl))
    subjects = np.unique(subj)
    onehot = np.zeros((n, 4), dtype=np.float32)
    onehot[np.arange(n), y] = 1.0
    imp_occ = (prob - prob_occ)[np.arange(n), y]
    imp_g = gmass
    def profile(vals):
        per = {p: float(vals[sl == p].mean()) for p in positions}
        total = sum(abs(v) for v in per.values())
        share = {p: abs(per[p]) / total for p in positions}
        nb = len(positions)
        edges = [round(i * nb / 8) for i in range(9)]
        bands = []
        for i in range(8):
            chunk = positions[edges[i]:edges[i + 1]]
            if chunk:
                bands.append({"band": "%d-%d" % (chunk[0], chunk[-1]),
                              "share": float(sum(share[p] for p in chunk))})
        return per, share, bands
    per_g, share_g, bands_g = profile(imp_g)
    per_o, share_o, bands_o = profile(imp_occ)
    def lopo(probs_at_position, base_prob):
        out = []
        full = {}
        for s in subjects:
            q = base_prob[subj == s].mean(0); pq = np.sort(q)[::-1]
            full[s] = float(pq[0] - pq[1])
        for p in positions:
            delta = []
            for s in subjects:
                m = subj == s
                if m.sum() == 0:
                    continue
                q = base_prob[m].copy()
                at = (subj == s) & (sl == p)
                if at.sum():
                    q[at - np.where(m)[0][0]] = probs_at_position[at].mean(0)
                q = q.mean(0); pq = np.sort(q)[::-1]
                delta.append(float((pq[0] - pq[1]) - full[s]))
            out.append({"position": p, "mean_margin_delta": float(np.mean(delta))})
        return out
    # LOPO for occlusion: replace the position's slices with their occluded probabilities
    lopo_occ = []
    full = {}
    for s in subjects:
        q = prob[subj == s].mean(0); pq = np.sort(q)[::-1]
        full[s] = float(pq[0] - pq[1])
    for p in positions:
        delta = []
        for s in subjects:
            m = subj == s
            q = prob[m].copy()
            at = (subj == s) & (sl == p)
            if at.sum():
                q[np.where(at)[0] - np.where(m)[0][0]] = prob_occ[at].mean(0)
            q = q.mean(0); pq = np.sort(q)[::-1]
            delta.append(float((pq[0] - pq[1]) - full[s]))
        lopo_occ.append({"position": p, "mean_margin_delta": float(np.mean(delta))})
    lopo_grad = []
    for p in positions:
        delta = []
        for s in subjects:
            m = subj == s
            at = (subj == s) & (sl == p)
            if not at.sum():
                continue
            q = prob[m].copy()
            q[np.where(at)[0] - np.where(m)[0][0]] = prob_occ[at].mean(0)
            q = q.mean(0); pq = np.sort(q)[::-1]
            delta.append(float((pq[0] - pq[1]) - full[s]))
        lopo_grad.append({"position": p, "mean_margin_delta": float(np.mean(delta))})
    r = float(np.corrcoef([share_g[p] for p in positions], [share_o[p] for p in positions])[0, 1])
    out = {"arm": a.arm, "slices": int(n), "subjects": int(len(subjects)),
           "positions": positions,
           "gradient": {"per_position_mass": per_g, "share": share_g, "bands": bands_g,
                        "lopo": lopo_grad,
                        "band_range": [min(b["share"] for b in bands_g), max(b["share"] for b in bands_g)]},
           "occlusion": {"per_position_importance": per_o, "share": share_o, "bands": bands_o,
                         "lopo": lopo_occ,
                         "band_range": [min(b["share"] for b in bands_o), max(b["share"] for b in bands_o)],
                         "mean_true_prob": float(prob[np.arange(n), y].mean()),
                         "mean_occluded_true_prob": float(prob_occ[np.arange(n), y].mean())},
           "band_share_correlation": r,
           "saturation": {"mean_max_prob": float(prob.max(1).mean()),
                          "median_max_prob": float(np.median(prob.max(1))),
                          "p5_max_prob": float(np.percentile(prob.max(1), 5)),
                          "p95_max_prob": float(np.percentile(prob.max(1), 95)),
                          "frac_above_0_99": float((prob.max(1) > 0.99).mean())},
           "occlusion_peak_band": max(bands_o, key=lambda b: b["share"])["band"],
           "note": "our model, the audit's rebuild; not the published CNN. 16 sampled positions, so eight bands rather than deciles."}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1))
    print("arm", a.arm, "slices", n, "subjects", len(subjects), "band-share r %.3f" % r)
    for name, bl in (("gradient", bands_g), ("occlusion", bands_o)):
        print("  %-9s" % name, " ".join("%s:%.3f" % (b["band"], b["share"]) for b in bl))
    print("  occluded true prob %.4f against %.4f" % (out["occlusion"]["mean_occluded_true_prob"], out["occlusion"]["mean_true_prob"]))
    print("  wrote", a.out)


if __name__ == "__main__":
    main()
