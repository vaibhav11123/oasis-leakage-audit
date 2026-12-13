#!/usr/bin/env python3
"""Rebuild attr_up64.npz from the stored native maps with the recorded quantisation.
(The first version paired the list by key-then-index, which misaligned the two methods.)"""
from pathlib import Path
import numpy as np, torch
ART = Path(__file__).resolve().parents[1] / "artifacts"
def quant(m):
    up = torch.nn.functional.interpolate(torch.from_numpy(m)[None, None], size=(64, 64),
                                         mode="bilinear", align_corners=False)[0, 0]
    lo, hi = float(up.min()), float(up.max())
    q = ((up - lo) / (hi - lo) * 255.0) if hi > lo else torch.zeros_like(up)
    return q.clamp(0, 255).to(torch.uint8).numpy()
for d in sorted(ART.glob("*_?")):
    a = np.load(d/"attr_native.npz")
    H = np.stack([quant(m) for m in a["hires"]]); G = np.stack([quant(m) for m in a["gradcam"]])
    np.savez_compressed(d/"attr_up64.npz", idx=a["idx"], hires=H, gradcam=G)
    print(d.name, H.shape, G.shape)
