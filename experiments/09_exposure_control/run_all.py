
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
EXP = _root("exposure")
KG = _root("kaggle")
# --- end shim ---

if '--print-paths' in _sys.argv:
    for name, path in [('root', _os.environ.get('OASIS_AUDIT_DATA_ROOT') or _os.path.expanduser('~/oasis-audit-data')), ('work', EXP + '/work'), ('images', EXP + '/work/X.npy'), ('index', EXP + '/work/idx.npz'), ('folds', EXP + '/work/folds.npz'), ('output', EXP + '/work/state')]:
        print(f'{name}: {path}')
    _sys.exit(0)

import argparse, json, os, time, numpy as np, torch, torch.nn as nn
torch.set_num_threads(1)
p = argparse.ArgumentParser()
p.add_argument('--budget', type=float, default=100.0)
p.add_argument('--tasks', default='A0,B0,A1,B1,A2,B2,A3,B3,A4,B4')
p.add_argument('--seed', type=int, default=0)
a = p.parse_args()

X = np.load(EXP+'/work/X.npy')
d = np.load(EXP+'/work/idx.npz', allow_pickle=True)
subj, y = d['subj'], d['y']
fo = np.load(EXP+'/work/folds.npz', allow_pickle=True)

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

def run_task(task, budget):
    ARM, F = task[0], int(task[1])
    train_idx = fo['%s_%d' % (ARM, F)]; eval_idx = fo['eval_%d' % F]
    torch.manual_seed(1234 + 7777*a.seed)
    net = Net(); opt = torch.optim.Adam(net.parameters(), lr=1e-3); lossf = nn.CrossEntropyLoss()
    perm = np.random.RandomState(1000+F+333*a.seed).permutation(len(train_idx))
    n = len(train_idx); B = 64; EPOCHS = 3
    st = EXP+'/work/state/%s_%d_s%d.pt' % (ARM, F, a.seed)
    pos = 0
    if os.path.exists(st):
        ck = torch.load(st, weights_only=False)
        net.load_state_dict(ck['model']); opt.load_state_dict(ck['opt']); pos = ck['pos']
    t0 = time.time(); net.train()
    while time.time() - t0 < budget and pos < n*EPOCHS:
        i = pos % n
        bidx = perm[i:i+B] if i+B <= n else np.concatenate([perm[i:], perm[:(i+B)-n]])
        xb = torch.from_numpy(X[train_idx[bidx]].astype(np.float32)/255.0).unsqueeze(1)
        yb = torch.from_numpy(y[train_idx[bidx]])
        opt.zero_grad(); loss = lossf(net(xb), yb); loss.backward(); opt.step()
        pos += len(bidx)
        if pos % (B*20) < B:
            torch.save({'model':net.state_dict(),'opt':opt.state_dict(),'pos':pos}, st)
    torch.save({'model':net.state_dict(),'opt':opt.state_dict(),'pos':pos}, st)
    done = pos >= n*EPOCHS
    print('%s pos=%d/%d (%.0f%%) elapsed=%.0fs done=%s' % (task, pos, n*EPOCHS, 100.0*pos/(n*EPOCHS), time.time()-t0, done), flush=True)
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
        json.dump(out, open(EXP+'/work/state/pred_%s_%d_s%d.json' % (ARM, F, a.seed), 'w'))
        print('DONE %s: %d subjects scored' % (task, len(out)), flush=True)
    return done

t_all = time.time()
for task in a.tasks.split(','):
    ARM, F = task[0], int(task[1])
    if os.path.exists(EXP+'/work/state/pred_%s_%d_s%d.json' % (ARM, F, a.seed)):
        print('skip', task, '(done)'); continue
    left = a.budget - (time.time() - t_all)
    if left < 15: print('budget exhausted'); break
    run_task(task, left)
