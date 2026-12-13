#!/usr/bin/env python3
"""ROW 9 check: regenerate one held-out slice's attribution map from the saved checkpoint and
compare it to the stored map, then render input + map aligned for visual inspection."""
import json
from pathlib import Path
import numpy as np, torch, torch.nn as nn
from PIL import Image

RUN = Path(__file__).resolve().parents[1]; ART = RUN / "artifacts"
class Net(nn.Module):
    def __init__(s):
        super().__init__()
        s.b1 = nn.Sequential(nn.Conv2d(1,16,3,padding=1), nn.BatchNorm2d(16), nn.ReLU(), nn.MaxPool2d(2))
        s.b2 = nn.Sequential(nn.Conv2d(16,32,3,padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2))
        s.b3 = nn.Sequential(nn.Conv2d(32,64,3,padding=1), nn.BatchNorm2d(64), nn.ReLU(), nn.MaxPool2d(2))
        s.head = nn.Linear(64,4)
    def forward(s,x):
        h = s.b3(s.b2(s.b1(x))); return s.head(h.mean(dim=(2,3)))

arm, fold = "grouped", 0
d = ART / f"{arm}_{fold}"
X = np.load(RUN/"work"/"X.npy", mmap_mode="r")
z = np.load(d/"slices.npz", allow_pickle=True); a = np.load(d/"attr_native.npz"); u = np.load(d/"attr_up64.npz")
net = Net(); ck = torch.load(d/"checkpoint.pt", weights_only=False); net.load_state_dict(ck["model"]); net.eval()
acts = {}
net.b3[2].register_forward_hook(lambda m,i,o: acts.__setitem__("a", o))
i = 137   # a held-out slice, chosen by index only
row = int(z["idx"][i]); x = X[row].astype(np.float32)/255.0
xb = torch.from_numpy(x)[None,None]
o = net(xb); c = int(o.argmax(1)); g = torch.autograd.grad(o[0,c], acts["a"])[0]
hires = (g*acts["a"]).sum(1)[0]; w = g.mean(dim=(2,3), keepdim=True); gcam = torch.relu((w*acts["a"]).sum(1))[0]
dh = float(np.abs(hires.detach().numpy() - a["hires"][i]).max())
dg = float(np.abs(gcam.detach().numpy() - a["gradcam"][i]).max())
up = torch.nn.functional.interpolate(hires[None,None], size=(64,64), mode="bilinear", align_corners=False)[0,0]
lo, hi = float(up.min()), float(up.max()); q = ((up-lo)/(hi-lo)*255).clamp(0,255).to(torch.uint8).numpy()
du = int(np.abs(q.astype(int) - u["hires"][i].astype(int)).max())
rec = {"arm": arm, "fold": fold, "slice_index_in_eval": i, "dataset_row": row,
       "path": str(z["keys_path"][i]), "subject": str(z["keys_subject"][i]), "predicted_class": c,
       "max_abs_diff_hirescam_native": dh, "max_abs_diff_gradcam_native": dg,
       "max_abs_diff_hirescam_up64_uint8": du, "native_grid": list(hires.shape), "up64_grid": list(q.shape),
       "alignment": "each native cell is 4x4 pixels of the 64x64 input; the upsampled map is bilinear to 64x64 and is displayed at the input's own scale"}
# render: input | native map (x4 nearest) | up64 map, side by side, plus a 50% overlay
inp = Image.fromarray(X[row]).convert("L")
n16 = Image.fromarray(((a["hires"][i]-a["hires"][i].min())/(np.ptp(a["hires"][i]) or 1)*255).astype(np.uint8)).resize((256,256), Image.NEAREST)
upimg = Image.fromarray(q).resize((256,256), Image.NEAREST)
ov = Image.blend(inp.convert("RGB").resize((256,256), Image.NEAREST), upimg.convert("RGB"), 0.5)
canvas = Image.new("L", (256*4+30, 256), 0)
for k, im in enumerate((inp.resize((256,256), Image.NEAREST), n16, upimg)):
    canvas.paste(im, (k*(256+10), 0))
canvas.paste(ov.convert("L"), (3*(256+10), 0))
canvas.save(ART/"verify_attr_slice.png")
(ART/"verify_attr.json").write_text(json.dumps(rec, indent=1)+"\n")
print(json.dumps(rec, indent=1))
