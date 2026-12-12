
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
EXP = _root("exposure")
KG = _root("kaggle")
# --- end shim ---

import argparse, json, os, time, numpy as np, torch, torch.nn as nn
torch.set_num_threads(1)

p = argparse.ArgumentParser()
p.add_argument('--fold', type=int, required=True)
p.add_argument('--arm', required=True)
p.add_argument('--budget', type=float, default=95.0)
a = p.parse_args()
F, ARM = a.fold, a.arm

X = np.load(EXP+'/work/X.npy')
d = np.load(EXP+'/work/idx.npz', allow_pickle=True)
subj, y = d['subj'], d['y']
fo = np.load(EXP+'/work/folds.npz', allow_pickle=True)
train_idx = fo['%s_%d' % (ARM, F)]
eval_idx = fo['eval_%d' % F]

class Net(nn.Module):
    def __init__(s):
        super().__init__()
        s.b1 = nn.Sequential(nn.Conv2d(1,16,3,padding=1), nn.BatchNorm2d(16), nn.ReLU(), nn.MaxPool2d(2))
        s.b2 = nn.Sequential(nn.Conv2d(16,32,3,padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2))
        s.b3 = nn.Sequential(nn.Conv2d(32,64,3,padding=1), nn.BatchNorm2d(64), nn.ReLU(), nn.MaxPool2d(2))
        s.head = nn.Linear(64,4)
    def forward(s,x):
        h = s.b3(s.b2(s.b1(x)))
        return s.head(h.mean(dim=(2,3)))

torch.manual_seed(1234)
net = Net(); opt = torch.optim.Adam(net.parameters(), lr=1e-3)
lossf = nn.CrossEntropyLoss()
perm = np.random.RandomState(1000+F).permutation(len(train_idx))
n = len(train_idx); B = 64; EPOCHS = 3
st = EXP+'/work/state/%s_%d.pt' % (ARM, F)
pos, ep = 0, 0
if os.path.exists(st):
    ck = torch.load(st, weights_only=False)
    net.load_state_dict(ck['model']); opt.load_state_dict(ck['opt'])
    pos, ep = ck['pos'], ck['epoch']
t0 = time.time(); done = False
net.train()
while time.time() - t0 < a.budget:
    if pos >= n * EPOCHS:
        done = True; break
    i = pos % n
    if i == 0 and pos > 0: ep += 1
    bidx = perm[i:i+B] if i+B <= n else np.concatenate([perm[i:], perm[:(i+B)-n]])
    xb = torch.from_numpy(X[train_idx[bidx]].astype(np.float32)/255.0).unsqueeze(1)
    yb = torch.from_numpy(y[train_idx[bidx]])
    opt.zero_grad(); loss = lossf(net(xb), yb); loss.backward(); opt.step()
    pos += len(bidx)
    if pos % (B*20) < B:
        torch.save({'model':net.state_dict(),'opt':opt.state_dict(),'pos':pos,'epoch':pos//n}, st)
if pos >= n*EPOCHS: done = True
torch.save({'model':net.state_dict(),'opt':opt.state_dict(),'pos':pos,'epoch':pos//n}, st)
print('fold %d %s pos=%d/%d (%.1f%%) elapsed=%.0fs' % (F, ARM, pos, n*EPOCHS, 100.0*pos/(n*EPOCHS), time.time()-t0), flush=True)
if done:
    net.eval(); preds = {}
    with torch.no_grad():
        for s in range(0, len(eval_idx), 512):
            ii = eval_idx[s:s+512]
            xb = torch.from_numpy(X[ii].astype(np.float32)/255.0).unsqueeze(1)
            pr = torch.softmax(net(xb), dim=1).numpy()
            for k, idx in enumerate(ii):
                preds.setdefault(str(subj[idx]), []).append(pr[k])
    out = {k: {'probs': np.mean(v, axis=0).tolist(), 'label': int(y[np.where(subj == k)[0][0]]), 'n': len(v)}
           for k, v in preds.items()}
    json.dump(out, open(EXP+'/work/state/pred_%s_%d.json' % (ARM, F), 'w'))
    print('DONE fold %d %s: %d subjects scored' % (F, ARM, len(out)), flush=True)
