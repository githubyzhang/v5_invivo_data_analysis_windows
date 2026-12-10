"""Full native production inventory and curation evidence; no label mutations."""
import csv,itertools
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from run_sorting import ROOT,read,save,sha,verify_manifest
from native_production import FS,waveforms,short_isi,second_edges,rate
from curation_review import criteria,acg
from review_pilot_round2 import cross_lags,features,pca_projection
from compare_sorting_runs import matches

def table(path,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def select(t,limit=128):
    return t[np.unique(np.linspace(0,len(t)-1,min(limit,len(t))).astype(int))] if len(t) else t

def correlation(a,b):
    if not np.isfinite(a).all() or not np.isfinite(b).all():return None
    a=a-a.mean(0);b=b-b.mean(0)
    return float(np.corrcoef(a.ravel(),b.ravel())[0,1]) if a.std()>0 and b.std()>0 else None

def pair_rank(row):
    return (-row['raw_correlation'],row['a'],row['b'])

def run(config, output):
    RUN=ROOT/config["run"]; OUT=Path(output)
    threshold=read(ROOT/"configs/manual_curation_thresholds.v1.json")["G5"]
    assert not OUT.exists();verify_manifest(RUN/'output-manifest.json')
    c=read(RUN/'config.json');contract=read(RUN/'run_contract.json');assert c['polarity_contract']=='signed-scale-v1' and c['invert_sign'] is False and contract['settings']['scale']==-.6103515625 and contract['settings']['fs']==FS
    assert read(RUN/'status.json')['state']=='complete_review_pending'
    binary=ROOT/c['binary_path'];assert sha(binary)==c['pinned_files'][c['binary_path']]
    OUT.mkdir(parents=True);src=RUN/'kilosort4';load=lambda n:np.load(src/f'{n}.npy',allow_pickle=False)
    t,cl,amp=[load(n).ravel() for n in ['spike_times','spike_clusters','amplitudes']];ids=np.unique(cl);N=c['samples']
    cmap=load('channel_map').ravel();pos=load('channel_positions');templates=load('templates');pcs=load('pc_features');pcchannels=cmap[load('pc_feature_ind')]
    probe=read(ROOT/c['probe_path']);allpos=np.column_stack((probe['xc'],probe['yc']))
    mapping=np.genfromtxt(ROOT/c['mapping_path'],delimiter=',',names=True,dtype=int);sources=mapping['original_channel_id']
    labels={int(r['cluster_id']):r['KSLabel'] for r in csv.DictReader((src/'cluster_KSLabel.tsv').open(),delimiter='\t')}
    contam={int(r['cluster_id']):float(r['ContamPct']) for r in csv.DictReader((src/'cluster_ContamPct.tsv').open(),delimiter='\t')}
    raw=np.memmap(binary,dtype='<i2',mode='r',shape=(N,512));q=np.load(ROOT/config["quality"])
    guards=q['guard_source_start_stop'];core=q['shared_core'];masks={}
    def guard(b):
        if b not in masks:
            m=np.zeros(N,bool)
            for _,a,z in guards[guards[:,0]==sources[b]]:m[a:z]=True
            masks[b]=m
        return masks[b]
    rows=[];quarters=[];shorts=[];selected=[];means={};times={};peaks={};near={};summ={};quartermeans={}
    edges=second_edges(N);qedges=np.linspace(0,N,5,dtype=int)
    for k in ids:
        k=int(k);tt=t[cl==k];times[k]=tt;complete=tt[(tt>=100)&(tt<N-100)];chosen=select(complete)
        _,w=waveforms(raw,chosen,np.arange(512));m=w.mean(0,dtype='f8') if len(w) else np.full((201,512),np.nan);means[k]=m
        peak=int(cmap[np.argmax(np.ptp(m[80:141,cmap],axis=0))]) if len(w) else None;peaks[k]=peak
        channels=cmap[np.argsort(np.linalg.norm(allpos[cmap]-allpos[peak],axis=1),kind='stable')[:8]] if peak is not None else cmap[:8];near[k]=channels
        R,Q,label=criteria(tt,FS);assert label==labels[k]
        if R is not None:np.testing.assert_allclose(round(R*100,1),contam[k],rtol=0,atol=.00001)
        qm=[];qc=[]
        for j,(a,b) in enumerate(zip(qedges[:-1],qedges[1:])):
            qt=tt[(tt>=a)&(tt<b)&(tt>=100)&(tt<N-100)];qs=select(qt,32);_,qw=waveforms(raw,qs,channels);mean=qw.mean(0) if len(qw) else np.full((201,8),np.nan);qm.append(mean)
            cr=correlation(mean[80:141],m[80:141][:,channels]) if len(qw)>1 else None;qc.append(cr)
            quarters.append(dict(cluster=k,quarter=j+1,events=int(((tt>=a)&(tt<b)).sum()),selected=len(qs),correlation=cr))
        quartermeans[k]=qm
        anymask=np.logical_or.reduce([guard(int(b)) for b in channels]) if peak is not None else None
        r=dict(cluster=k,events=len(tt),auto_label=label,complete_events=len(complete),R=R,Q=Q,short_isi_2ms=int(short_isi(tt,2).sum()),short_isi_1ms=int(short_isi(tt,1).sum()),
            raw_peak_source=int(sources[peak]) if peak is not None else None,raw_peak_binary=peak,raw_peak_ptp_uv=float(np.ptp(m[80:141,peak])) if peak is not None else None,
            min_quarter_r=min([x for x in qc if x is not None],default=None),quarters_available=sum(x is not None for x in qc),boundary_events=len(tt)-len(complete),
            core_events=int(core[tt].sum()),peak_guard_events=int(guard(peak)[tt].sum()) if peak is not None else None,near8_guard_events=int(anymask[tt].sum()) if peak is not None else None,
            near8_guard_exposure_samples=int(anymask[100:N-100].sum()) if peak is not None else None,physical_rate=rate(len(tt),N))
        rows.append(r);summ[k]=r
        for i in np.flatnonzero(short_isi(tt,2)):shorts.append(dict(cluster=k,sample_a=int(tt[i]),sample_b=int(tt[i+1]),gap_samples=int(tt[i+1]-tt[i])))
        selected.extend(dict(cluster=k,sample=int(x)) for x in chosen)
        np.savez_compressed(OUT/f'unit_{k}.npz',sample_indices=chosen,binary_channels=channels,source_channels=sources[channels],waves=w[:,:,channels],mean=m[:,channels],quarter_means=qm)
        fig,ax=plt.subplots(2,3,figsize=(14,8),layout='constrained')
        if len(w):
            rel=np.arange(-100,101)/FS*1000
            ax[0,0].plot(rel,w[np.linspace(0,len(w)-1,min(20,len(w))).astype(int),:,channels[0]].T,color='gray',alpha=.12,lw=.5)
            for j,v in enumerate(qm):ax[0,0].plot(rel,v[:,0],label=f'Q{j+1}')
            ax[0,0].plot(rel,m[:,channels[0]],'k--',label='pooled');ax[0,0].legend(fontsize=7)
            ax[0,1].plot(np.arange(-20,41)/FS*1000,m[80:141][:,channels[:4]]);ax[0,1].legend([f'src{sources[b]}' for b in channels[:4]],fontsize=7)
            local=cmap[np.linalg.norm(allpos[cmap]-allpos[peak],axis=1)<=150];v=np.ptp(m[80:141][:,local],axis=0)
            im=ax[0,2].scatter(allpos[local,0],allpos[local,1],c=v,cmap='viridis',s=45);ax[0,2].scatter(*allpos[peak],marker='x',c='red');ax[0,2].set_aspect('equal');fig.colorbar(im,ax=ax[0,2],label='Mean PTP uV')
        else:ax[0,0].text(.1,.5,'No complete raw context')
        ax[0,0].set(title='Quarter means + sampled raw events',xlabel='Physical ms',ylabel='Input uV');ax[0,1].set(title='Four source-electrode means',xlabel='Physical ms',ylabel='Input uV');ax[0,2].set(title='Raw amplitude spatial map',xlabel='x um',ylabel='y um')
        lag=acg(tt);ax[1,0].hist(lag/FS*1000,bins=np.arange(-505,506,10)/FS*1000);ax[1,0].set(title=f'ACG R={R:.3g}, Q={Q:.3g}' if R is not None else 'ACG: refractory untested',xlabel='Physical lag ms',ylabel='Pairs excluding self')
        ax[1,1].scatter(tt/FS,amp[cl==k],s=4);ax[1,1].set(xlim=(0,N/FS),xlabel='Physical seconds',ylabel='Sorter amplitude')
        ax[1,2].stairs(np.histogram(tt,edges)[0]/(np.diff(edges)/FS),edges/FS);ax[1,2].set(xlabel='Physical seconds',ylabel='Events / second',title='Full-domain rate, no censoring')
        fig.suptitle(f'Native v1 C{k}: {label}, {len(tt)} events; source{r["raw_peak_source"]}; {r["short_isi_2ms"]} gaps <2ms');fig.savefig(OUT/f'unit_{k}.png',dpi=115);plt.close(fig)
    table(OUT/'clusters.csv',rows);table(OUT/'quarters.csv',quarters);table(OUT/'waveform_samples.csv',selected)
    if shorts:table(OUT/'short_intervals.csv',shorts)
    np.savez_compressed(OUT/'means.npz',ids=ids,means=np.array([means[int(k)] for k in ids]),source_channels=sources,positions_um=allpos)
    # Compact complete-inventory sheets for visual review.
    for start in range(0,len(ids),6):
        block=ids[start:start+6];fig,axes=plt.subplots(len(block),3,figsize=(13,2.3*len(block)),squeeze=False,layout='constrained')
        for j,k in enumerate(block):
            r=summ[k];pk=peaks[k];a=axes[j]
            if pk is not None:
                for n,v in enumerate(quartermeans[k]):a[0].plot(np.arange(-20,41)/FS*1000,v[80:141,0],label=f'Q{n+1}')
                a[0].plot(np.arange(-20,41)/FS*1000,means[k][80:141,pk],'k--')
            a[0].set(title=f'C{k} {r["auto_label"]} n={r["events"]} src{r["raw_peak_source"]}',ylabel='uV')
            a[1].hist(acg(times[k])/FS*1000,bins=np.arange(-505,506,10)/FS*1000);a[1].set(title=f'R={r["R"]:.3g},Q={r["Q"]:.3g}' if r['R'] is not None else 'Untested',xlabel='Lag ms')
            a[2].scatter(times[k]/FS,amp[cl==k],s=3);a[2].set(xlim=(0,N/FS),title=f'ISI<2ms {r["short_isi_2ms"]}; near-guard {r["near8_guard_events"]}',xlabel='Physical s')
        fig.savefig(OUT/f'inventory_{start//6}.png',dpi=110);plt.close(fig)
    # Source-aligned pair screen, then explicit saved common-PC and timing evidence.
    pairrows=[]
    for a,b in itertools.combinations(map(int,ids),2):
        if peaks[a] is None or peaks[b] is None:continue
        channels=cmap;corr=correlation(means[a][80:141][:,channels],means[b][80:141][:,channels]);dist=float(np.linalg.norm(allpos[peaks[a]]-allpos[peaks[b]]))
        pairrows.append(dict(a=a,b=b,raw_correlation=corr,peak_distance_um=dist))
    table(OUT/'all_pairs.csv',pairrows)
    chosen=set()
    for k in ids:
        candidates=[r for r in pairrows if k in [r['a'],r['b']] and r['peak_distance_um']<=threshold['local_radius_um'] and r['raw_correlation'] is not None]
        for r in sorted(candidates,key=pair_rank)[:threshold["top_neighbors"]]:chosen.add((r['a'],r['b']))
    chosen.update((r['a'],r['b']) for r in pairrows if r['raw_correlation'] is not None and r['raw_correlation']>=threshold['additional_centered_raw_correlation'])
    for a,b in itertools.combinations(map(int,ids),2):
        aa,bb=times[a],times[b];left=np.searchsorted(bb,aa-threshold["coincidence_tolerance_samples"]);right=np.searchsorted(bb,aa+threshold["coincidence_tolerance_samples"],side='right')
        na=int(sum(right>left));nb=len(set(j for lo,hi in zip(left,right) for j in range(lo,hi)))
        if min(na,nb)>=threshold["min_unique_coincident_events_each"] and max(na/len(aa),nb/len(bb))>=threshold["min_coincidence_fraction_either"] and peaks[a] is not None and peaks[b] is not None:chosen.add((a,b))
    pairmetrics=[]
    for a,b in sorted(chosen):
        pr=next(r for r in pairrows if r['a']==a and r['b']==b);common=np.intersect1d(pcchannels[a],pcchannels[b]);lag=cross_lags(times[a],times[b],504);union=np.sort(np.r_[times[a],times[b]]);R,Q,label=criteria(union,FS)
        r=dict(pr,common_pc_channels=len(common),cross_abs_le2=int((abs(lag)<=2).sum()),cross_abs_lt2ms=int((abs(lag)<FS*.002).sum()),union_R=R,union_Q=Q,union_label=label);pairmetrics.append(r)
        fig,ax=plt.subplots(2,3,figsize=(14,8),layout='constrained');channels=np.unique(np.r_[near[a][:4],near[b][:4]])[:4]
        for k,col in [(a,'tab:blue'),(b,'tab:orange')]:
            for j,ch in enumerate(channels):ax[0,0].plot(np.arange(-20,41)/FS*1000,means[k][80:141,ch]+j*150,color=col,label=f'C{k}' if j==0 else None)
            pk=peaks[k];local=cmap[np.linalg.norm(allpos[cmap]-allpos[pk],axis=1)<=150];v=np.ptp(means[k][80:141][:,local],axis=0)
            ax[0,1].scatter(allpos[local,0],allpos[local,1],s=np.maximum(3,v),facecolors='none',edgecolors=col,label=f'C{k}');ax[0,1].scatter(*allpos[pk],marker='x',c=col)
            ax[1,1].scatter(times[k]/FS,amp[cl==k],s=3,color=col,label=f'C{k}')
        ax[0,0].legend();ax[0,0].set(title='Common-electrode means; 150uV offsets',xlabel='Physical ms');ax[0,1].legend();ax[0,1].set_aspect('equal');ax[0,1].set(title='Footprint sizes reflect mean PTP',xlabel='x um',ylabel='y um')
        if len(common) and min(len(times[a]),len(times[b]))>=2:
            ia,fa=features(pcs,pcchannels,cl,a,common);ib,fb=features(pcs,pcchannels,cl,b,common);projections,center,basis,var=pca_projection([fa,fb])
            for k,z,col in zip([a,b],projections,['tab:blue','tab:orange']):ax[0,2].scatter(z[:,0],z[:,1],s=4,alpha=.3,c=col,label=f'C{k}')
            ax[0,2].set(title=f'Common saved PC projection ({var.sum():.1%})')
        else:ax[0,2].text(.1,.5,'No common PC evidence')
        ax[1,0].hist(lag/FS*1000,bins=np.arange(-509,510,10)/FS*1000);ax[1,0].set(title='All cross-event pairs; no chance correction',xlabel='Physical lag ms')
        ax[1,1].set(xlim=(0,N/FS),xlabel='Physical seconds',ylabel='Sorter amplitude');ax[1,1].legend()
        ax[1,2].axis('off');ax[1,2].text(0,.95,'\n'.join(f'{k}: {v}' for k,v in r.items()),va='top',fontsize=10)
        fig.suptitle(f'Native v1 within-run pair C{a}/C{b}: diagnostic only');fig.savefig(OUT/f'pair_{a}_{b}.png',dpi=115);plt.close(fig)
    table(OUT/'pair_metrics.csv',pairmetrics)
    save(OUT/'summary.json',dict(state='evidence_complete_not_curated',run=RUN.relative_to(ROOT).as_posix(),clusters=len(ids),events=len(t),good=sum(labels[k]=='good' for k in ids),mua=sum(labels[k]=='mua' for k in ids),fs=FS,
        pair_figures=len(pairmetrics),pair_screen='Frozen v1: top3 centered raw correlations within150um; all r>=.8; >=3 unique coincident events each and >=5% participation either; diagnostic screen, not all possible competitors.',raw_mean='Up to128 rank-selected complete events; per-quarter32; 201-sample windows; median first70; calibrated input microvolts; no filtering/CAR.',
        generic_coincidence_available=False,quality='N1 corrected raw source-keyed guards and shared core; annotation only',input_sha256=sha(binary),run_manifest_sha256=sha(RUN/'output-manifest.json'),script_sha256=sha(Path(__file__))))
    verify_manifest(RUN/'output-manifest.json');assert sha(binary)==c['pinned_files'][c['binary_path']]
    print(f'Native v1 evidence complete: {len(ids)} clusters, {len(pairmetrics)} pair panels',flush=True)
