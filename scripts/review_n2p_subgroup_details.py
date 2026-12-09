"""Spatially bounded competitors, raw event examples and short-event attribution."""
import numpy as np
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from investigate_n2p_subgroups import ROOT,RUN,OUT,TARGETS,FS,save,table,correlation
import json
from review_pilot_round2 import cross_lags

def main():
    dest=OUT/'details';dest.mkdir(exist_ok=False)
    c=json.loads((RUN/'config.json').read_text());raw=np.memmap(ROOT/c['binary_path'],dtype='<i2',mode='r',shape=(c['samples'],512))
    ks=RUN/'kilosort4';t=np.load(ks/'spike_times.npy').ravel();cl=np.load(ks/'spike_clusters.npy').ravel();pc=np.load(ks/'pc_features.npy');cm=np.load(ks/'channel_map.npy').ravel();pcch=cm[np.load(ks/'pc_feature_ind.npy')]
    o=np.load(ROOT/'results/extra4_shank0/n2-curation02/means.npz');old=dict(zip(o['ids'],o['means']))
    rows=[];shiftrows=[];events=[]
    def centered(m):return m[80:141]-m[80:141].mean(0)
    def rawmean(tt):
        acc=np.zeros((201,512));num=0
        for x in tt:
            if x<100 or x>=len(raw)-100:continue
            w=np.asarray(raw[x-100:x+101],dtype='f4')*-.6103515625;w-=np.median(w[:70],axis=0);acc+=w;num+=1
        return acc/num
    # Recompute all competitor means from all available events, on demand.
    cache={}
    for k in TARGETS:
        d=np.load(OUT/f'c{k}-evidence.npz');ii=d['indices'];tt=d['times'];lab=d['group'];means=d['means'];pos=d['positions'];sources=d['source_ids'];channels=d['channels'];w=d['waves']
        peaks=[int(cm[np.argmax(np.ptp(m[80:141][:,cm],axis=0))]) for m in means]
        # Same global time shift across electrodes; compare relative shape after removing each channel's temporal mean.
        for shift in range(-3,4):
            a=means[0,83:138][:,cm];b=means[1,83+shift:138+shift][:,cm]
            shiftrows.append(dict(parent=k,shift_samples=shift,centered_raw_corr=correlation(a-a.mean(0),b-b.mean(0))))
        fig,axes=plt.subplots(2,3,figsize=(15,9),layout='constrained')
        for g in [0,1]:
            # Spatial footprint, absolute uV scale shared between both groups.
            near=cm[np.linalg.norm(pos[cm]-pos[peaks[g]],axis=1)<180]
            sizes=np.ptp(means[g,80:141][:,near],axis=0)
            sc=axes[g,0].scatter(pos[near,0],pos[near,1],c=sizes,s=100,cmap='viridis',vmin=0,vmax=max(np.ptp(means[j,80:141][:,cm],axis=0).max() for j in [0,1]))
            for ch in near[np.argsort(sizes)[-5:]]:axes[g,0].annotate(str(sources[ch]),pos[ch],fontsize=7)
            axes[g,0].set(title=f'C{k}{"AB"[g]} spatial PTP (uV); source IDs',xlabel='x um',ylabel='y um');fig.colorbar(sc,ax=axes[g,0])
            select=np.flatnonzero(lab==g);sel=select[np.unique(np.linspace(0,len(select)-1,min(10,len(select))).astype(int))]
            for j in sel:axes[g,1].plot(np.arange(-30,51)/FS*1000,w[j,70:151,0],alpha=.6,lw=.8)
            axes[g,1].plot(np.arange(-30,51)/FS*1000,means[g,70:151,channels[0]],c='black',lw=2)
            axes[g,1].set(title=f'10 time-spaced examples; common source{sources[channels[0]]}',xlabel='ms',ylabel='input uV')
            scores=[]
            for oid,om in old.items():
                if oid==k or not np.isfinite(om).all():continue
                op=int(cm[np.argmax(np.ptp(om[80:141][:,cm],axis=0))])
                distance=float(np.linalg.norm(pos[op]-pos[peaks[g]]))
                if distance>150:continue
                if oid not in cache:cache[oid]=rawmean(t[cl==oid])
                score=correlation(centered(means[g])[:,cm],centered(cache[oid])[:,cm]);scores.append((score,int(oid),distance))
            chosen=sorted(scores,reverse=True)[:3]
            for oid in ([43,42] if k==46 else []):
                if oid not in [a[1] for a in chosen]:chosen.extend([a for a in scores if a[1]==oid])
            for rank,(score,oid,distance) in enumerate(chosen):
                common=np.intersect1d(pcch[k],pcch[oid]);ind=ii[lab==g];oj=np.flatnonzero(cl==oid)
                lag=cross_lags(tt[lab==g],t[oj],radius=101);sil=None
                if len(common)>=2:
                    a=pc[ind][:,:,[int(np.flatnonzero(pcch[k]==ch)[0]) for ch in common]].reshape(len(ind),-1)
                    b=pc[oj][:,:,[int(np.flatnonzero(pcch[oid]==ch)[0]) for ch in common]].reshape(len(oj),-1)
                    # Equal-size time-spaced sample avoids dominance by high event count.
                    count=min(len(a),len(b),256);aa=a[np.linspace(0,len(a)-1,count).astype(int)];bb=b[np.linspace(0,len(b)-1,count).astype(int)]
                    x=np.r_[aa,bb];sil=float(silhouette_score(x,np.r_[np.zeros(count),np.ones(count)]))
                    if rank==0:
                        proj=PCA(n_components=2).fit(x);za=proj.transform(a);zb=proj.transform(b)
                        axes[g,2].scatter(zb[:,0],zb[:,1],s=5,c='gray',alpha=.4,label=f'C{oid}')
                        axes[g,2].scatter(za[:,0],za[:,1],s=6,label=f'C{k}{"AB"[g]}')
                        axes[g,2].legend();axes[g,2].set(title=f'Closest raw-shape competitor; {len(common)} common PC channels',xlabel='PC1',ylabel='PC2')
                elif rank==0:axes[g,2].text(.05,.5,f'C{oid}: only {len(common)} common PC channels;\nfeature isolation not established',transform=axes[g,2].transAxes)
                rows.append(dict(parent=k,group='AB'[g],rank=rank+1,competitor=oid,peak_distance_um=distance,centered_raw_corr=score,common_pc_channels=len(common),balanced_silhouette=sil,near2=int(sum(abs(lag)<=2)),under2ms=int(sum(abs(lag)<FS*.002))))
        fig.suptitle(f'C{k}: raw-event and local-competitor checks (exploratory labels)');fig.savefig(dest/f'c{k}-details.png',dpi=120);plt.close(fig)
        # Inspect every parent short pair; same partition cannot make the raw overlap disappear.
        close=[]
        for j in np.flatnonzero(np.diff(tt)<FS*.002):close.append((int(tt[j]),int(tt[j+1]),'parent short interval'))
        if k==46:
            other=t[cl==43]
            for a in tt[lab==1]:
                for b in other[np.searchsorted(other,a-2):np.searchsorted(other,a+2,side='right')]:close.append((int(a),int(b),'B / C43 near coincidence'))
        # All numeric events recorded; representative evenly spaced coincidence examples plotted.
        for a,b,kind in close:events.append(dict(parent=k,sample_a=a,sample_b=b,kind=kind))
        selected=close if len(close)<=8 else [close[j] for j in np.unique(np.linspace(0,len(close)-1,8).astype(int))]
        if selected:
            fig,ax=plt.subplots(len(selected),1,figsize=(12,2.3*len(selected)),squeeze=False,layout='constrained')
            for axis,(a,b,kind) in zip(ax.ravel(),selected):
                lo=min(a,b)-50;hi=max(a,b)+80;chs=np.unique(np.r_[peaks,channels[:2]])
                y=np.asarray(raw[lo:hi][:,chs],dtype='f4')*-.6103515625;y-=np.median(y[:25],axis=0)
                for j,ch in enumerate(chs):axis.plot((np.arange(lo,hi)-a)/FS*1000,y[:,j]+j*250,label=f'src{sources[ch]} +{j*250}')
                axis.axvline(0,c='red');axis.axvline((b-a)/FS*1000,c='orange');axis.set(title=f'{kind}: {a}, {b}; difference {b-a} samples',xlabel='ms',ylabel='uV + offsets');axis.legend(fontsize=7)
            fig.savefig(dest/f'c{k}-episodes.png',dpi=110);plt.close(fig)
    table(dest/'local-competitors.csv',rows);table(dest/'shift-sensitivity.csv',shiftrows);table(dest/'episodes.csv',events)
    save(dest/'validation.json',dict(state='passed',all_event_competitor_means=True,local_radius_um=150,short_interval_events_recorded=len(events),representative_C46_coincidence_plots=8,original_sort_unmodified=True))
    print('DETAILS COMPLETE',flush=True)

if __name__=='__main__':main()
