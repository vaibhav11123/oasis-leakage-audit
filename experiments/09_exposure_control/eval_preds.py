
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
EXP = _root("exposure")
KG = _root("kaggle")
# --- end shim ---

import json, os, numpy as np, torch, torch.nn as nn
torch.set_num_threads(1)
X = np.load(EXP+'/work/X.npy')
d = np.load(EXP+'/work/idx.npz', allow_pickle=True); subj, y = d['subj'], d['y']
fo = np.load(EXP+'/work/folds.npz', allow_pickle=True)
class Net(nn.Module):
    def __init__(s):
        super().__init__()
        s.b1 = nn.Sequential(nn.Conv2d(1,16,3,padding=1), nn.BatchNorm2d(16), nn.ReLU(), nn.MaxPool2d(2))
        s.b2 = nn.Sequential(nn.Conv2d(16,32,3,padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2))
        s.b3 = nn.Sequential(nn.Conv2d(32,64,3,padding=1), nn.BatchNorm2d(64), nn.ReLU(), nn.MaxPool2d(2))
        s.head = nn.Linear(64,4)
    def forward(s,x):
        h = s.b3(s.b2(s.b1(x))); return s.head(h.mean(dim=(2,3)))
for F in range(5):
    for ARM in 'AB':
        st = EXP+'/work/state/%s_%d.pt' % (ARM, F)
        if not os.path.exists(st): print('missing', ARM, F); continue
        ck = torch.load(st, weights_only=False)
        net = Net(); net.load_state_dict(ck['model']); net.eval()
        eval_idx = fo['eval_%d' % F]
        preds = {}
        with torch.no_grad():
            for s in range(0, len(eval_idx), 512):
                ii = eval_idx[s:s+512]
                xb = torch.from_numpy(X[ii].astype(np.float32)/255.0).unsqueeze(1)
                pr = torch.softmax(net(xb), dim=1).numpy()
                for k, idx in enumerate(ii):
                    preds.setdefault(str(subj[idx]), []).append(pr[k])
        out = {}
        for k, v in preds.items():
            v = np.array(v)
            out[k] = {'probs': v.mean(axis=0).tolist(),
                      'slice_counts': np.bincount(v.argmax(1), minlength=4).tolist(),
                      'label': int(y[np.where(subj == k)[0][0]]), 'n': int(len(v))}
        json.dump(out, open(EXP+'/work/state/pred_%s_%d.json' % (ARM, F), 'w'))
        print('scored', ARM, F, len(out), 'pos', ck['pos'])
