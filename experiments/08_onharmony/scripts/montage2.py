
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../../..", "src")))
from oasis_audit.paths import root as _root
ONH = _root("onharmony")
# --- end shim ---

import numpy as np, glob, os, json, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
def key(sub,ses):
    g=glob.glob(f'reg3/{sub}__ses-{ses}~*.npz'); return g[0]
fig,axs=plt.subplots(len(sys.argv)-1,3,figsize=(7,2.2*(len(sys.argv)-1)))
for i,se in enumerate(sys.argv[1:]):
    sub=se.split(':')[0]; ses=se.split(':')[1]
    v=np.load(key(sub,ses))['vol']
    axs[i,0].imshow(v[:,:,v.shape[2]//2].T,cmap='gray',origin='lower'); axs[i,0].set_title(f'{sub} {ses} ax',fontsize=7)
    axs[i,1].imshow(v[:,v.shape[1]//2,:].T,cmap='gray',origin='lower'); axs[i,1].set_title('cor',fontsize=7)
    axs[i,2].imshow(v[v.shape[0]//2,:,:].T,cmap='gray',origin='lower'); axs[i,2].set_title('sag',fontsize=7)
    for a in axs[i]: a.set_xticks([]); a.set_yticks([])
plt.tight_layout(); plt.savefig(ONH+'/reg2_check.png',dpi=85); print('ok')
