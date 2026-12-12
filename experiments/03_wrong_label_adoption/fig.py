
# --- path shim: added for the public tree, see CHANGES.md ---
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_sys.path.insert(0, _os.path.normpath(_os.path.join(_HERE, "../..", "src")))
from oasis_audit.paths import root as _root
OAS = _root("wrong_label")
EXP = OAS + "/export"
# --- end shim ---

import json, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
R={'1-NN':'1nn','5-NN':'5nn','nearest centroid':'centroid','logistic':'logistic','MLP':'mlp'}
pt=json.load(open(OAS+'/out/results_paired_targ.json'))
pa=json.load(open(OAS+'/out/results_paired.json'))
names=list(R); x=np.arange(len(names))
diff=[pt[R[n]]['diff'] for n in names]; lo=[pt[R[n]]['ci'][0] for n in names]; hi=[pt[R[n]]['ci'][1] for n in names]
ad_t=[pa[R[n]]['adopt_targ'] for n in names]; ad_c=[pa[R[n]]['adopt_ctl'] for n in names]; ad_u=[pa[R[n]]['adopt_unt'] for n in names]
fig=plt.figure(figsize=(16,9),dpi=120)
gs=GridSpec(1,2,width_ratios=[2.1,1],wspace=0.28)
ax=fig.add_subplot(gs[0,0])
ax.axhline(0,color='0.35',lw=1.2)
for i in range(len(names)):
    ax.errorbar(x[i]-0.16,diff[i],yerr=[[diff[i]-lo[i]],[hi[i]-diff[i]]],fmt='o',ms=11,color='#1f4e79',capsize=6,lw=2.2,zorder=5)
    ax.plot(x[i]+0.08,ad_t[i],marker='D',ms=9,color='#c0504d',zorder=5)
    ax.plot(x[i]+0.08,ad_u[i],marker='s',ms=8,mfc='none',mew=1.6,color='#2e75b6',zorder=5)
    ax.plot(x[i]+0.08,ad_c[i],marker='_',ms=14,mew=2.6,color='#7f7f7f',zorder=4)
ax.set_xticks(x); ax.set_xticklabels(names,fontsize=13)
ax.set_ylabel('Movement toward the deliberately wrong label\n(probability points, 0 to 1)',fontsize=13)
ax.set_ylim(-0.08,1.14); ax.tick_params(labelsize=12)
ax.grid(axis='y',color='0.9'); ax.set_axisbelow(True)
ax.set_title('Same-person swap minus unrelated-person swap: score movement (blue, 95% CI)\nand wrong-label adoption rate (red diamond = targeted people, grey dash = unrelated-swap control)',fontsize=12,loc='left')
from matplotlib.lines import Line2D
h=[Line2D([],[],color='0.35',lw=1.2,label='no effect'),
   Line2D([],[],marker='o',color='#1f4e79',ls='',ms=10,label='score movement toward wrong label, 95% paired interval'),
   Line2D([],[],marker='D',color='#c0504d',ls='',ms=9,label='wrong-label adoption, targeted 65'),
   Line2D([],[],marker='s',mfc='none',mec='#2e75b6',ls='',ms=8,mew=1.6,label='wrong-label adoption, untouched 75'),
   Line2D([],[],marker='_',color='#7f7f7f',ls='',ms=12,mew=2.6,label='wrong-label adoption, unrelated-swap control')]
ax.legend(handles=h,fontsize=9,ncol=2,loc='upper center',bbox_to_anchor=(0.5,0.995),frameon=True,framealpha=0.95,edgecolor='0.85')
ax2=fig.add_subplot(gs[0,1])
lab=['1-NN','5-NN']; same=[1.0,0.400]; other=[0.0,-0.0246]
y=np.arange(2)
ax2.barh(y,same,color='#1f4e79',label='same-person neighbour votes')
ax2.barh(y,other,left=same,color='#c0504d',label='unrelated neighbour votes')
for i in range(2):
    ax2.text(0.03,y[i]-0.26,f'same person {same[i]:.3f}',va='center',fontsize=10,color='white')
    ax2.text(0.05,y[i]+0.30,f'net {same[i]+other[i]:+.3f}',va='center',fontsize=11,color='0.15')
ax2.set_yticks(y); ax2.set_yticklabels(lab,fontsize=13); ax2.invert_yaxis()
ax2.axvline(0,color='0.35',lw=1)
ax2.set_xlim(-0.02,1.12); ax2.set_xlabel('Contribution to movement toward the wrong label',fontsize=12)
ax2.set_title('Vote decomposition\n1-NN: 1 of 1 vote is the person; 5-NN: 2 of 5',fontsize=12,loc='left')
ax2.legend(fontsize=9,frameon=False,loc='lower right'); ax2.tick_params(labelsize=11)
fig.suptitle('A deliberately wrong training label on one acquisition transfers to that person\'s untouched second acquisition',fontsize=15,x=0.012,ha='left',y=1.0)
fig.text(0.012,0.925,'205 documented participants (135 CDR 0, 70 CDR 0.5), 70 same-sex nearest-age disjoint pairs, 140 held-out scans, 65 targeted by the magnitude-matched swap.\nIntervals: 2000 bootstrap draws resampling matched pairs, unit of uncertainty = pair. Movement and adoption are different quantities; both are shown.',fontsize=10.5,color='0.3')
fig.text(0.012,0.015,'OASIS-1 official release, individual raw MPRAGE acquisitions processed independently; no averaged volume used. Values for the same fixed representation; only the readout varies.',fontsize=9,color='0.45')
fig.subplots_adjust(top=0.75,bottom=0.10,left=0.075,right=0.985)
fig.savefig(OAS+'/wrong_label_transfer.png',dpi=120)
pd.DataFrame({'readout':names,'movement':diff,'ci_low':lo,'ci_high':hi,'adoption_targeted':ad_t,'adoption_untouched':ad_u,'adoption_control':ad_c}).to_csv(OAS+'/figure_series.csv',index=False)
print('saved')
