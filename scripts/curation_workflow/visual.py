from pathlib import Path
"""Exact v1 twenty-event sample, distinct from the128-event mean estimator."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from run_sorting import ROOT,read
from .evidence import table,select
from native_production import waveforms,FS
def run(config, output):
    RUN=ROOT/config["run"]; OUT=Path(output)
    dest=OUT/'visual20';dest.mkdir(exist_ok=False)
    c=read(RUN/'config.json');raw=np.memmap(ROOT/c['binary_path'],mode='r',dtype='<i2',shape=(c['samples'],512));ks=RUN/'kilosort4'
    t=np.load(ks/'spike_times.npy').ravel();cl=np.load(ks/'spike_clusters.npy').ravel();ids=np.unique(cl);rows=[]
    for start in range(0,len(ids),6):
        block=ids[start:start+6];fig,axes=plt.subplots(len(block),2,figsize=(13,2.6*len(block)),squeeze=False,layout='constrained')
        for j,k in enumerate(block):
            tt=t[cl==k];ss=select(tt[(tt>=100)&(tt<c['samples']-100)],20);d=np.load(OUT/f'unit_{k}.npz');ch=d['binary_channels'][:4]
            _,w=waveforms(raw,ss,ch)
            if len(w):
                axes[j,0].plot(np.arange(-100,101)/10.08,w[:,:,0].T,alpha=.4,lw=.7)
                for i,col in enumerate(ch):axes[j,1].plot(np.arange(-20,41)/10.08,w[:,80:141,i].mean(0)+i*120,label=f'source{d["source_channels"][i]}')
                axes[j,1].legend(fontsize=6)
            else:axes[j,0].text(.1,.5,'No complete context; no fabricated raw mean')
            axes[j,0].set(title=f'C{k}: {len(ss)} time-spaced raw events',xlabel='ms',ylabel='input uV');axes[j,1].set(title='Same selected events: fixed four-electrode mean',xlabel='ms',ylabel='input uV +120 offsets')
            rows.extend(dict(cluster=int(k),sample=int(s),original_event_index=int(np.flatnonzero((cl==k)&(t==s))[0])) for s in ss)
            np.savez_compressed(dest/f'c{k}.npz',samples=ss,channels=ch,waves=w)
        fig.savefig(dest/f'page_{start//6}.png',dpi=110);plt.close(fig)
    table(dest/'samples.csv',rows);print(f'{len(rows)} selected source events, no assignment changes')
