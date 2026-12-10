from pathlib import Path
"""One bounded v1 diagnostic packet: all-parent structure and flagged raw events."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from run_sorting import ROOT,read,save
from .evidence import table
from review_pilot_round2 import pca_projection
from native_production import FS

def run(config, output):
    RUN=ROOT/config["run"]; OUT=Path(output)
    dest=OUT/'focused';dest.mkdir(exist_ok=False)
    cfg=read(RUN/'config.json');N=cfg['samples'];ks=RUN/'kilosort4'
    t=np.load(ks/'spike_times.npy').ravel();cl=np.load(ks/'spike_clusters.npy').ravel();pcs=np.load(ks/'pc_features.npy')
    raw=np.memmap(ROOT/cfg['binary_path'],mode='r',dtype='<i2',shape=(N,512))
    q=np.load(ROOT/config["quality"]);guards=q['guard_source_start_stop'];sources=np.load(OUT/'means.npz')['source_channels']
    ids=np.unique(cl);record=[]
    for start in range(0,len(ids),6):
        block=ids[start:start+6];fig,axes=plt.subplots(len(block),2,figsize=(12,2.4*len(block)),squeeze=False,layout='constrained')
        for j,k in enumerate(block):
            ii=np.flatnonzero(cl==k);f=pcs[ii].reshape(len(ii),-1)
            if len(ii)>2:
                projections,center,basis,var=pca_projection([f]);z=projections[0]
                axes[j,0].scatter(z[:,0],z[:,1],s=5,c=t[ii]/FS,cmap='viridis');axes[j,1].scatter(t[ii]/FS,z[:,0],s=5)
                np.savez_compressed(dest/f'c{k}_pc.npz',original_event_indices=ii,projection=z,center=center,basis=basis)
            else:axes[j,0].text(.1,.5,'Too few events for structural assessment')
            axes[j,0].set(title=f'C{k} n={len(ii)} saved-PC structure',xlabel='PC1',ylabel='PC2');axes[j,1].set(xlim=(0,N/FS),xlabel='seconds',ylabel='PC1')
        fig.savefig(dest/f'structure_{start//6}.png',dpi=110);plt.close(fig)
    for k in ids:
        tt=t[cl==k];d=np.load(OUT/f'unit_{k}.npz');chs=d['binary_channels'];masks=[]
        for ch in chs:
            m=np.zeros(N,bool)
            for src,a,b in guards:
                if src==sources[ch]:m[a:b]=True
            masks.append(m)
        events=[];short=np.flatnonzero(np.diff(tt)<FS*.002)
        categories={'short':[(int(tt[i]),int(tt[i+1])) for i in short],
                    'boundary':[(int(x),int(x)) for x in tt[(tt<100)|(tt>=N-100)]],
                    'shared_core':[(int(x),int(x)) for x in tt[q['shared_core'][tt]]],
                    'peak_guard':[(int(x),int(x)) for x in tt[masks[0][tt]]],
                    'near8_guard':[(int(x),int(x)) for x in tt[np.any(masks,axis=0)[tt]]]}
        for cat,items in categories.items():
            for i in np.linspace(0,len(items)-1,min(8,len(items))).astype(int):events.append((cat,*items[i],len(items)))
        for start in range(0,len(events),4):
            block=events[start:start+4];fig,axes=plt.subplots(len(block),1,figsize=(12,2.8*len(block)),squeeze=False,layout='constrained')
            for axis,(kind,a,b,total) in zip(axes[:,0],block):
                lo=max(0,a-60);hi=min(N,b+100);w=np.asarray(raw[lo:hi][:,chs[:3]],dtype='f4')*np.float32(-.6103515625);w-=np.median(w[:min(30,len(w))],axis=0)
                for j,ch in enumerate(chs[:3]):axis.plot((np.arange(lo,hi)-a)/FS*1000,w[:,j]+j*150,label=f'source{sources[ch]}')
                axis.axvline(0,color='k',ls=':');axis.axvline((b-a)/FS*1000,color='red',ls='--');axis.legend(fontsize=7)
                axis.set(title=f'C{k} {kind} @{a}/{b}; {total} total flags',xlabel='ms from first event',ylabel='input uV +150 offsets')
                record.append(dict(cluster=int(k),category=kind,sample_a=a,sample_b=b,total_category=total,evidence=f'focused/c{k}_flags_{start//4}.png'))
            fig.savefig(dest/f'c{k}_flags_{start//4}.png',dpi=110);plt.close(fig)
    if record:table(dest/'events.csv',record)
    save(dest/'summary.json',dict(question='Assess internal feature structure, short-event attribution and all recording-quality flag categories under v1; no membership changes.',parents=len(ids),sampled_flag_examples=len(record),rule='Up to8 uniformly indexed events per flagged category; categories may overlap.'))
    print(f'Focused packet: {len(ids)} parents, {len(record)} sampled flags')
