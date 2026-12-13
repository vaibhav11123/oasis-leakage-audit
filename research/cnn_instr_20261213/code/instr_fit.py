#!/usr/bin/env python3
"""One fit of the pinned from-scratch CNN for one (arm, fold), instrumented.

The training loop is byte-for-byte the pinned recipe (run1_fit.py in
experiments/16_cnn_reconstruction_sweep): 64x64 grayscale, conv 16/32/64 with BN+ReLU+maxpool,
global average pool, linear 4, Adam 1e-3, batch 64, 3 epochs, unweighted cross-entropy, no
pretraining, torch seed 1234, batch order seed 1000+fold, mean-of-softmax aggregation.
Nothing in the optimisation path is changed. What is added is capture:

  init state hash, batch order, first loss and first update, final checkpoint,
  per-slice logits and probabilities with slice keys, native attribution maps
  (HiResCAM and Grad-CAM on the last conv activation), and the preprocessing record.

Outputs under work/run/<arm>_<fold>/ and artifacts/.
"""
import argparse, hashlib, json, os, time
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn

torch.set_num_threads(1)
RUN = Path(__file__).resolve().parents[1]
WORK = RUN / "work"
OUT = RUN / "artifacts"
LAYER = ("b3.2, the ReLU output of conv block 3 (Conv2d 32->64, 3x3, pad 1; BatchNorm; ReLU). "
         "Native activation grid 16x16 at 64x64 input (the block's MaxPool2d then takes it to 8x8, "
         "which global average pooling reduces to the 64-dim head input).")

class Net(nn.Module):
    def __init__(s):
        super().__init__()
        s.b1 = nn.Sequential(nn.Conv2d(1, 16, 3, padding=1), nn.BatchNorm2d(16), nn.ReLU(), nn.MaxPool2d(2))
        s.b2 = nn.Sequential(nn.Conv2d(16, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2))
        s.b3 = nn.Sequential(nn.Conv2d(32, 64, 3, padding=1), nn.BatchNorm2d(64), nn.ReLU(), nn.MaxPool2d(2))
        s.head = nn.Linear(64, 4)
    def forward(s, x):
        h = s.b3(s.b2(s.b1(x)))
        return s.head(h.mean(dim=(2, 3)))

def state_hash(net):
    h = hashlib.sha256()
    for k, v in sorted(net.state_dict().items()):
        h.update(k.encode()); h.update(np.ascontiguousarray(v.detach().numpy()).tobytes())
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fold", type=int, required=True)
    ap.add_argument("--arm", required=True, choices=["grouped", "random"])
    ap.add_argument("--budget", type=float, default=600.0)
    a = ap.parse_args()
    F, ARM = a.fold, a.arm
    d = OUT / ("%s_%d" % (ARM, F)); d.mkdir(parents=True, exist_ok=True)

    X = np.load(WORK / "X.npy", mmap_mode="r")
    idx = np.load(WORK / "idx.npz", allow_pickle=True)
    fold = idx["fold_%s" % ARM]
    train_idx = np.where(fold != F)[0]; eval_idx = np.where(fold == F)[0]

    torch.manual_seed(1234)
    net = Net()
    init_hash = state_hash(net)
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    lossf = nn.CrossEntropyLoss()
    perm = np.random.RandomState(1000 + F).permutation(len(train_idx))
    n = len(train_idx); B, EPOCHS = 64, 3

    rec = {"arm": ARM, "fold": F, "train": int(n), "eval": int(len(eval_idx)), "epochs": EPOCHS,
           "batch": B, "lr": 1e-3, "torch_seed": 1234, "perm_seed": 1000 + F,
           "init_state_sha256": init_hash, "layer": LAYER,
           "preprocessing": {"decode": "PIL Image.open(...).convert('L')", "resize": "BILINEAR 64x64",
                             "dtype": "uint8", "train_scale": "float32 / 255.0",
                             "sample": "every 4th slice of each series, 16 of 61 per series, 22672 total"},
           "score_target": {"positive": "impaired = class 1 (very_mild) + 2 (mild) + 3 (moderate) summed",
                            "control": "class 0 (non_demented)",
                            "score": "P(impaired) - P(non_demented)",
                            "also": "per-class softmax and logits retained for every eval slice"}}

    t0 = time.time(); net.train(); pos = 0; nb = 0; first = None
    w0 = net.b1[0].weight.detach().clone()
    while time.time() - t0 < a.budget and pos < n * EPOCHS:
        i = pos % n
        bidx = perm[i:i + B] if i + B <= n else np.concatenate([perm[i:], perm[:(i + B) - n]])
        rows = train_idx[bidx]
        xb = torch.from_numpy(X[rows].astype(np.float32) / 255.0).unsqueeze(1)
        yb = torch.from_numpy(idx["y"][rows])
        opt.zero_grad(); loss = lossf(net(xb), yb); loss.backward(); opt.step()
        if first is None:
            upd = float((net.b1[0].weight.detach() - w0).norm())
            first = {"first_batch_rows": [int(r) for r in rows[:8]],
                     "first_batch_order_positions": [int(v) for v in bidx[:8]],
                     "first_loss": float(loss.item()), "first_update_l1_norm": upd}
        pos += len(bidx); nb += 1
    el = time.time() - t0
    done = pos >= n * EPOCHS
    rec.update({"pos": int(pos), "batches": nb, "secs": round(el, 1), "done": bool(done),
                "batch_order": {"perm_seed": 1000 + F, "perm_sha256": hashlib.sha256(perm.tobytes()).hexdigest(),
                                "first_batches": first}})
    torch.save({"model": net.state_dict(), "opt": opt.state_dict(), "pos": pos}, d / "checkpoint.pt")
    (d / "meta.json").write_text(json.dumps(rec, indent=1) + "\n")
    print("%s fold %d %d/%d %.0fs %d batches done=%s first_loss=%.4f" %
          (ARM, F, pos, n * EPOCHS, el, nb, done, first["first_loss"]), flush=True)
    if not done:
        return

    # ---- capture: logits, probabilities, attribution maps on every eval slice ----
    net.eval()
    acts = {}
    def hook(m, i, o): acts["a"] = o
    h = net.b3[2].register_forward_hook(hook)
    keys = {"path": idx["path"], "subject": idx["subj"], "y": idx["y"], "session": idx["session"],
            "series": idx["series"], "slice": idx["sl"], "row": np.arange(len(idx["y"]))}
    logits, probs, maps_native, maps_up, preds = [], [], [], [], []
    for s in range(0, len(eval_idx), 128):
        ii = eval_idx[s:s + 128]
        xb = torch.from_numpy(X[ii].astype(np.float32) / 255.0).unsqueeze(1)
        xb.requires_grad_(False)
        out = net(xb)
        p = torch.softmax(out, dim=1)
        pred = p.argmax(dim=1)
        logits.append(out.detach().numpy()); probs.append(p.detach().numpy()); preds.append(pred.numpy())
        # attribution of the predicted class, one slice at a time (batch grad on one target)
        for j in range(len(ii)):
            x1 = xb[j:j+1].clone().requires_grad_(False)
            net.zero_grad(set_to_none=True)
            o1 = net(x1)
            c = int(o1.argmax(dim=1))
            a1 = acts["a"]                        # (1,64,8,8)
            g = torch.autograd.grad(o1[0, c], a1)[0]  # (1,64,8,8)
            hires = (g * a1).sum(dim=1)[0]           # HiResCAM, no ReLU
            wts = g.mean(dim=(2, 3), keepdim=True)
            gradcam = torch.relu((wts * a1).sum(dim=1))[0]
            maps_native.append(np.stack([hires.detach().numpy(), gradcam.detach().numpy()]).astype(np.float32))
            for m in (hires, gradcam):
                up = torch.nn.functional.interpolate(m[None, None], size=(64, 64), mode="bilinear",
                                                     align_corners=False)[0, 0]
                lo, hi = float(up.min()), float(up.max())
                q = ((up - lo) / (hi - lo) * 255.0) if hi > lo else torch.zeros_like(up)
                maps_up.append(q.clamp(0, 255).to(torch.uint8).numpy())
    h.remove()
    np.savez_compressed(d / "slices.npz", idx=eval_idx,
                        logits=np.concatenate(logits).astype(np.float32),
                        probs=np.concatenate(probs).astype(np.float32),
                        pred=np.concatenate(preds).astype(np.int8),
                        keys_path=keys["path"][eval_idx], keys_subject=keys["subject"][eval_idx],
                        keys_y=keys["y"][eval_idx].astype(np.int8), keys_session=keys["session"][eval_idx],
                        keys_series=keys["series"][eval_idx], keys_slice=keys["slice"][eval_idx].astype(np.int64))
    np.savez_compressed(d / "attr_native.npz", idx=eval_idx,
                        hires=np.stack([m[0] for m in maps_native]), gradcam=np.stack([m[1] for m in maps_native]))
    U = np.stack(maps_up).reshape(-1, 2, 64, 64)
    np.savez_compressed(d / "attr_up64.npz", idx=eval_idx, hires=U[:, 0], gradcam=U[:, 1])
    print("captured %d eval slices; native %s, up64 %s" %
          (len(eval_idx), np.stack([m[0] for m in maps_native]).shape,
           np.stack([m[0] for m in maps_up]).shape), flush=True)

if __name__ == "__main__":
    main()
