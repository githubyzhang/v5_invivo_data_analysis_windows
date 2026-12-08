"""Focused native population review; diagnostic subgroups never modify labels."""
from pathlib import Path
import csv,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from kilosort.CCG import compute_CCG,CCG_metrics
from compare_sorting_runs import matches
from review_pilot_round2 import cross_lags
from run_sorting import ROOT,read,save,sha,verify_manifest
OUT=ROOT/'results/extra4_shank0/cp4-focused01';N=3000000
def table(p,rows):
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def rq(t):
    t=np.sort(t)
    if len(t)<=10 or t[-1]==t[0]:return dict(R=None,Q=None,refractory=False)
    k,T=compute_CCG(t/10000,t/10000);r,q,_=CCG_metrics(t/10000,t/10000,k.copy(),T,nbins=500,tbin=.001)
    return dict(R=float(r),Q=float(q),refractory=bool(r<.2 and q<.2))
def project(groups,normalize=False):
    groups=[x.copy() for x in groups]
    if normalize:groups=[x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12) for x in groups]
    count=min(256,min(len(x) for x in groups));train=np.concatenate([x[np.linspace(0,len(x)-1,count).astype(int)] for x in groups]);center=train.mean(0)
    _,sv,vt=np.linalg.svd(train-center,full_matrices=False);return [(x-center)@vt[:2].T for x in groups],float((sv[:2]**2).sum()/(sv**2).sum())
def main():
    assert not OUT.exists();OUT.mkdir(parents=True)
    folders=[ROOT/'results/extra4_shank0'/r for r in ['w7b-exclude248-01','cp2-native-int16-01']]
    d=[]
    for p in folders:
        verify_manifest(p/'output-manifest.json');t=np.load(p/'kilosort4/spike_times.npy').ravel();cl=np.load(p/'kilosort4/spike_clusters.npy').ravel();d.append(dict(t=t,cl=cl,times={int(k):t[cl==k] for k in np.unique(cl)}))
    old,new=d;meta=read(ROOT/'data/conversion-v2-extra4-01/kilosort-int16/export.json');sources=np.array(meta['contract']['bundles'][0]['source_channel_indices']);probe=meta['contract']['bundles'][0]['probe'];pos=np.column_stack([probe['xc'],probe['yc']]);active=np.delete(np.arange(512),481)
    binary=ROOT/'data/conversion-v2-extra4-01/kilosort-int16/shank-1.bin';raw=np.memmap(binary,dtype='<i2',mode='r',shape=(N,512));before=sha(binary)
    inv={int(r['cluster_id']):r for r in csv.DictReader((ROOT/'results/extra4_shank0/cp3-comparison02/clusters.csv').open()) if r['run']=='native'}
    targets=[0,1,2,3,10,18,19,20,21,30,47,48];metrics=[];shorts=[];cards=[]
    for k in targets:
        tt=new['times'][k];r=rq(tt);label=inv[k]['automated_label'];assert r['refractory']==(label=='good')
        metrics.append(dict(cluster=k,events=len(tt),label=label,**r,short_isi_lt20=int((np.diff(tt)<20).sum()),peak_source=int(inv[k]['peak_source']),min_quarter_correlation=float(inv[k]['min_quarter_correlation'])))
        for i in np.flatnonzero(np.diff(tt)<20):shorts.append(dict(cluster=k,event_index_in_cluster=int(i),sample_a=int(tt[i]),sample_b=int(tt[i+1]),gap_samples=int(tt[i+1]-tt[i])))
    def lineage(k,olds):
        tt=new['times'][k];membership=np.zeros((len(tt),len(olds)),bool)
        for j,a in enumerate(olds):membership[matches(old['times'][a],tt,2)[:,1],j]=True
        groups=[]
        for j,a in enumerate(olds):groups.append((f'old{a}_only',tt[membership[:,j]&(membership.sum(1)==1)]))
        if len(olds)>1:groups.append(('ambiguous_multiple_old',tt[membership.sum(1)>1]))
        groups.append(('unmatched',tt[membership.sum(1)==0]));return [(name,t) for name,t in groups if len(t)]
    groupspec=[('c3_changed',3,lineage(3,[1])+[('old1_lost',np.delete(old['times'][1],matches(old['times'][1],new['times'][3],2)[:,0]))]),
        ('c47_subgroups',47,lineage(47,[46,47])),('tip_c0_c1_c2_c3',0,[(f'native{k}',new['times'][k]) for k in [0,1,2,3]]),
        ('c18_c20_split',18,[(f'native{k}',new['times'][k]) for k in [18,20]]),('c21_subgroups',21,lineage(21,[19,20])),('c48_subgroups',48,lineage(48,[45,48]))]
    for k,a in [(10,9),(19,16),(30,30)]:groupspec.append((f'c{k}_changed',k,lineage(k,[a])))
    grouprows=[];pairrows=[];eventrows=[]
    for name,anchor,groups in groupspec:
        peak=int(np.flatnonzero(sources==int(inv[anchor]['peak_source']))[0]);channels=active[np.argsort(np.linalg.norm(pos[active]-pos[peak],axis=1),kind='stable')[:8]]
        waves=[];times=[];names=[];features=[];amplitudes=[];means=[]
        for label,tt in groups:
            tt=tt[(tt>=100)&(tt<N-100)]
            if len(tt)==0:continue
            w=np.asarray(raw[tt[:,None]+np.arange(-100,101)][:,:,channels],dtype='f4')*np.float32(-.6103515625);w-=np.median(w[:,:70],axis=1)[:,None,:]
            feat=w[:,80:141].reshape(len(tt),-1).astype('f8');amp=np.ptp(w[:,80:141,0],axis=1)
            waves.append(w);features.append(feat);amplitudes.append(amp);times.append(tt);names.append(label);means.append(w.mean(0));q=rq(tt)
            grouprows.append(dict(group=name,subgroup=label,events=len(tt),peak_source=int(sources[peak]),median_ptp_uv=float(np.median(amp)),p10_ptp_uv=float(np.percentile(amp,10)),p90_ptp_uv=float(np.percentile(amp,90)),**q,quarter_counts=';'.join(map(str,np.histogram(tt,np.linspace(0,N,5))[0]))))
            for i,t in enumerate(tt):eventrows.append(dict(group=name,subgroup=label,sample=int(t),peak_ptp_uv=float(amp[i])))
        projections,var=project(features);shapes,shapevar=project(features,True)
        payload=dict(channels=channels,source_channels=sources[channels],positions_um=pos[channels],names=np.array(names))
        for j,(label,w,tt,feat,amp,proj,shape) in enumerate(zip(names,waves,times,features,amplitudes,projections,shapes)):
            payload[f'g{j}_times']=tt;payload[f'g{j}_mean']=w.mean(0);payload[f'g{j}_raw_features']=feat;payload[f'g{j}_projection']=proj;payload[f'g{j}_shape_projection']=shape;payload[f'g{j}_ptp']=amp
        np.savez_compressed(OUT/f'{name}.npz',**payload)
        fig,ax=plt.subplots(2,3,figsize=(16,9),layout='constrained');colors=plt.cm.tab10(np.arange(len(names)));rel=np.arange(-20,41)/10080*1000
        for j,(label,m,tt,amp,proj,shape,col) in enumerate(zip(names,means,times,amplitudes,projections,shapes,colors)):
            ax[0,0].plot(rel,m[80:141,0],label=f'{label} n={len(tt)}',color=col)
            ax[0,1].scatter(proj[:,0],proj[:,1],s=4,alpha=.3,color=col,label=label);ax[0,2].scatter(shape[:,0],shape[:,1],s=4,alpha=.3,color=col)
            ax[1,0].scatter(tt/10080,amp,s=4,alpha=.3,color=col);ax[1,1].hist(amp,bins=40,histtype='step',density=True,color=col,label=label)
            ax[1,2].plot(np.arange(8),np.ptp(m[80:141],axis=0),'o-',color=col,label=label)
        ax[0,0].set(title=f'All complete-event means: source{sources[peak]}',xlabel='Physical ms',ylabel='Input µV');ax[0,0].legend(fontsize=7)
        ax[0,1].set(title=f'Balanced raw-feature PCA ({var:.1%} variance)',xlabel='PC1',ylabel='PC2');ax[0,1].legend(fontsize=7)
        ax[0,2].set(title=f'Unit-norm waveform PCA ({shapevar:.1%})',xlabel='Shape PC1',ylabel='Shape PC2')
        ax[1,0].set(title='Per-event amplitude through recording',xlabel='Physical seconds',ylabel='Peak-electrode PTP µV');ax[1,1].set(title='Amplitude density (not event counts)',xlabel='PTP µV',ylabel='Density')
        ax[1,2].set(title='Common-electrode mean footprint',xlabel='Source electrode ID',ylabel='Mean PTP µV');ax[1,2].set_xticks(np.arange(8),sources[channels],rotation=45)
        fig.suptitle(name+': descriptive event features, not an automatic split/merge classifier');fig.savefig(OUT/f'{name}.png',dpi=125);plt.close(fig)
        for i in range(len(names)):
            for j in range(i+1,len(names)):
                lag=cross_lags(times[i],times[j],500);union=np.sort(np.r_[times[i],times[j]])
                pairrows.append(dict(group=name,a=names[i],b=names[j],cross_pairs_abs_le2=int((abs(lag)<=2).sum()),cross_pairs_abs_lt20=int((abs(lag)<20).sum()),union_short_isi=int((np.diff(union)<20).sum()),mean_correlation=float(np.corrcoef(means[i][80:141].ravel(),means[j][80:141].ravel())[0,1]),**rq(union)))
        cards.append(name);print(name,'complete',flush=True)
    # Native C47 saved PC features: one cluster, hence common physical feature channels for every event.
    p=folders[1]/'kilosort4';pc=np.load(p/'pc_features.npy');ind=np.load(p/'pc_feature_ind.npy');cm=np.load(p/'channel_map.npy').ravel();indices=np.flatnonzero(new['cl']==47);tt=new['t'][indices]
    feat=pc[indices].reshape(len(indices),-1).astype('f8');gr=lineage(47,[46,47]);sets=[np.isin(tt,t) for _,t in gr];pr,var=project([feat[m] for m in sets])
    fig,ax=plt.subplots(figsize=(9,6),layout='constrained')
    for (label,_),v in zip(gr,pr):ax.scatter(v[:,0],v[:,1],s=8,alpha=.4,label=label)
    ax.set(title=f'Native C47 saved-PC feature projection ({var:.1%} variance)',xlabel='Balanced PC1',ylabel='Balanced PC2');ax.legend();fig.savefig(OUT/'c47_saved_pc.png',dpi=140);plt.close(fig)
    np.savez_compressed(OUT/'c47_saved_pc.npz',event_indices=indices,features=feat,physical_sources=sources[cm[ind[47]]],names=np.array([x[0] for x in gr]),**{f'group{i}_indices':indices[m] for i,m in enumerate(sets)})
    # Every short-ISI endpoint in each target: inspect actual raw trace around both events.
    pages=[]
    for k in targets:
        rr=[r for r in shorts if r['cluster']==k]
        for start in range(0,len(rr),12):
            subset=rr[start:start+12];fig,axes=plt.subplots(4,3,figsize=(15,10),layout='constrained');peak=int(np.flatnonzero(sources==int(inv[k]['peak_source']))[0])
            for ax,r in zip(axes.ravel(),subset):
                a=max(0,r['sample_a']-40);b=min(N,r['sample_b']+61);x=raw[a:b,peak].astype('f8')*-.6103515625;x-=np.median(x[:20]);ax.plot(np.arange(a,b)-r['sample_a'],x,lw=.8);ax.axvline(0,color='red');ax.axvline(r['gap_samples'],color='orange');ax.set(title=f"{r['sample_a']} / {r['sample_b']} ({r['gap_samples']} samples)",ylabel='Input µV')
            for ax in axes.ravel()[len(subset):]:ax.axis('off')
            fig.suptitle(f'Native C{k}: every short-ISI pair, source{sources[peak]}; raw trace, no filter');fn=f'c{k}_short_{start//12}.png';fig.savefig(OUT/fn,dpi=115);plt.close(fig);pages.append(fn)
    table(OUT/'cluster_metrics.csv',metrics);table(OUT/'subgroups.csv',grouprows);table(OUT/'group_pairs.csv',pairrows);table(OUT/'event_features.csv',eventrows);table(OUT/'short_intervals.csv',shorts)
    assert sha(binary)==before
    for p in folders:verify_manifest(p/'output-manifest.json')
    save(OUT/'summary.json',dict(state='focused_evidence_complete_no_adoption',targets=targets,groups=cards,short_interval_pages=pages,native_cluster_count_reviewed=len(targets),all_short_interval_pairs=len(shorts),raw_hash_unchanged=before,script_sha256=sha(Path(__file__)),R_Q_definition='Installed Kilosort CCG_metrics at nominal fs10000; refractory iff R<0.2 and Q<0.2. R is contamination proxy, Q central-depletion significance proxy; neither proves neuron identity.',raw_feature_method='All complete selected-population events; same 8 active source electrodes near anchor peak; [-100,+100], first70 median baseline; PCA on [-20,+40], balanced up to256 per group; unit-norm PCA removes overall amplitude scale. No filtering/CAR. Descriptive only.',membership='Historical lineage assigned by within2-sample one-to-one matching per old cluster; ambiguous multiple-old matches separate; old1_lost are historical timestamps, not new detections.',sorter_outputs_unchanged=True))
if __name__=='__main__':main()
