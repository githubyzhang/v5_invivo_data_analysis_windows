"""Native event-level and subgroup diagnostics; no edits or accepted split rules."""
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from review_n2_native import OUT,RUN,ROOT,read,save,table
from native_production import FS,waveforms
from compare_sorting_runs import matches
from curation_review import criteria
from review_pilot_round2 import pca_projection

def main():
    dest=OUT/'focused';assert not dest.exists();dest.mkdir()
    c=read(RUN/'config.json');N=c['samples'];raw=np.memmap(ROOT/c['binary_path'],dtype='<i2',mode='r',shape=(N,512));pre=np.memmap(RUN/'kilosort4/temp_wh.dat',dtype='<i2',mode='r').reshape(-1,512)
    src=RUN/'kilosort4';t=np.load(src/'spike_times.npy').ravel();cl=np.load(src/'spike_clusters.npy').ravel();pcs=np.load(src/'pc_features.npy');pcind=np.load(src/'pc_feature_ind.npy');cm=np.load(src/'channel_map.npy').ravel()
    mapping=np.genfromtxt(ROOT/c['mapping_path'],delimiter=',',names=True,dtype=int);sources=mapping['original_channel_id']
    metrics={int(r['cluster']):r for r in csv.DictReader((OUT/'clusters.csv').open())}
    targets=[1,6,7,11,18,32,33,38,41,45,48,49];rows=[]
    guards=np.load(ROOT/'results/extra4/n1-production-preflight01/shank0_quality.npz')['guard_source_start_stop']
    for k in targets:
        tt=t[cl==k];channels=np.load(OUT/f'unit_{k}.npz')['binary_channels'][:3];peak=int(channels[0]);events=[]
        for i in np.flatnonzero(np.diff(tt)<FS*.002):events.append(('short',int(tt[i]),int(tt[i+1])))
        for _,a,b in guards[guards[:,0]==sources[peak]]:
            for x in tt[(tt>=a)&(tt<b)]:events.append(('peak_guard',int(x),int(x)))
        for start in range(0,len(events),4):
            block=events[start:start+4];fig,axes=plt.subplots(len(block),2,figsize=(14,3*len(block)),squeeze=False,layout='constrained')
            for j,(kind,a,b) in enumerate(block):
                lo=max(0,a-60);hi=min(N,b+100);x=np.asarray(raw[lo:hi][:,channels],dtype='f4')*np.float32(-.6103515625);x-=np.median(x[:30],axis=0);y=np.asarray(pre[lo:hi][:,channels],dtype='f4')/200
                for n,ch in enumerate(channels):
                    axes[j,0].plot((np.arange(lo,hi)-a)/FS*1000,x[:,n]+n*200,label=f'src{sources[ch]}');axes[j,1].plot((np.arange(lo,hi)-a)/FS*1000,y[:,n]+n*5,label=f'src{sources[ch]}')
                for ax in axes[j]:
                    ax.axvline(0,c='red');ax.axvline((b-a)/FS*1000,c='orange');ax.set(xlabel='Physical ms from first event');ax.legend(fontsize=8)
                axes[j,0].set(title=f'C{k} {kind}: {a}/{b}; raw uV +200 offsets',ylabel='uV');axes[j,1].set(title='Saved preprocessing /200 +5 offsets',ylabel='Diagnostic units')
                rows.append(dict(cluster=k,kind=kind,sample_a=a,sample_b=b,evidence=f'focused/c{k}_exceptions_{start//4}.png'))
            fig.suptitle('Event attribution evidence; saved preprocessing is quantized, not calibrated voltage');fig.savefig(dest/f'c{k}_exceptions_{start//4}.png',dpi=110);plt.close(fig)
    table(dest/'events.csv',rows)
    # Current whole-cluster PC structure for held-good candidates and CP4 split target.
    groups=[13,29,30,39,40,45,46,52];structure=[]
    for start in range(0,len(groups),4):
        block=groups[start:start+4];fig,axes=plt.subplots(len(block),2,figsize=(12,3*len(block)),squeeze=False,layout='constrained')
        for j,k in enumerate(block):
            ii=np.flatnonzero(cl==k);f=pcs[ii].reshape(len(ii),-1).astype('f8');proj,center,basis,var=pca_projection([f]);z=proj[0]
            axes[j,0].scatter(z[:,0],z[:,1],c=t[ii]/FS,s=6,cmap='viridis');axes[j,0].set(title=f'C{k} saved-PC structure; {var.sum():.1%} variance',xlabel='PC1',ylabel='PC2')
            axes[j,1].scatter(t[ii]/FS,z[:,0],s=5);axes[j,1].set(xlabel='Physical seconds',ylabel='PC1',title='Feature variation through recording')
            np.savez_compressed(dest/f'c{k}_pc.npz',indices=ii,features=f,projection=z,basis=basis,center=center,physical_sources=sources[cm[pcind[k]]]);structure.append(k)
        fig.savefig(dest/f'internal_pc_{start//4}.png',dpi=110);plt.close(fig)
    # Cross-run lineage diagnostic, separately from native unsupervised structure.
    subrows=[]
    for k,oldrun,oldids in [(18,'cp2-native-int16-01',[18,20]),(45,'w7b-exclude248-01',[46,47])]:
        p=ROOT/'results/extra4_shank0'/oldrun/'kilosort4';ot=np.load(p/'spike_times.npy').ravel();oc=np.load(p/'spike_clusters.npy').ravel();ii=np.flatnonzero(cl==k);tt=t[ii]
        flags=np.zeros((len(tt),len(oldids)),bool)
        for j,a in enumerate(oldids):flags[matches(ot[oc==a],tt,2)[:,1],j]=True
        sets=[(f'old{a}_only',flags[:,j]&(flags.sum(1)==1)) for j,a in enumerate(oldids)]+[('ambiguous',flags.sum(1)>1),('unmatched',flags.sum(1)==0)]
        sets=[(label,m) for label,m in sets if m.any()];channels=np.load(OUT/f'unit_{k}.npz')['binary_channels'];feat=pcs[ii].reshape(len(ii),-1).astype('f8');proj,_,_,var=pca_projection([feat])
        fig,ax=plt.subplots(2,2,figsize=(12,8),layout='constrained');payload={}
        for label,mask in sets:
            rr=tt[mask];chosen,w=waveforms(raw,rr,channels);mean=w.mean(0);R,Q,good=criteria(rr,FS)
            subrows.append(dict(cluster=k,reference=oldrun,group=label,events=len(rr),R=R,Q=Q,auto_screen=good,short_isi_2ms=int((np.diff(rr)<FS*.002).sum())))
            ax[0,0].plot(np.arange(-20,41)/FS*1000,mean[80:141,0],label=label);z=proj[0][mask];ax[0,1].scatter(z[:,0],z[:,1],s=6,alpha=.4,label=label)
            ptp=np.ptp(w[:,80:141,0],axis=1);ax[1,0].scatter(chosen/FS,ptp,s=5,label=label);ax[1,1].hist(ptp,bins=30,histtype='step',density=True,label=label)
            payload[label+'_times']=rr;payload[label+'_indices']=ii[mask];payload[label+'_mean']=mean
        ax[0,0].set(title='All-event subgroup mean on anchor electrode',xlabel='Physical ms',ylabel='Input uV');ax[0,1].set(title='Unsupervised native PC projection; lineage colors',xlabel='PC1',ylabel='PC2');ax[1,0].set(xlabel='Physical seconds',ylabel='Raw peak PTP uV');ax[1,1].set(xlabel='Raw peak PTP uV',ylabel='Density')
        for a in ax.ravel():a.legend(fontsize=8)
        fig.suptitle(f'C{k} lineage from {oldrun}: diagnostic, not a split rule');fig.savefig(dest/f'c{k}_lineage.png',dpi=115);plt.close(fig);np.savez_compressed(dest/f'c{k}_lineage.npz',**payload)
    table(dest/'subgroups.csv',subrows)
    save(dest/'summary.json',dict(exception_events=len(rows),targets=targets,internal_structure_clusters=structure,subgroups=subrows,no_labels_changed=True))
    print('Focused N2 evidence complete',flush=True)

if __name__=='__main__':main()
