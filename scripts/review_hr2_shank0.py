"""HR2 raw-context reassessment; diagnostics only, no sorting/label/event edits."""
from pathlib import Path
import json,csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from review_w9_good import ROOT,RUN,W8,verify,rows
from review_pilot_round1 import sha,RAW_SHA,selection,write_csv
W10=ROOT/'results/extra4_shank0/w10-population-review01'
W11=ROOT/'results/extra4_shank0/w11-exposure-review01'
OUT=ROOT/'results/extra4_shank0/hr2-review01'
def corr(a,b):
    return float(np.corrcoef(a.ravel(),b.ravel())[0,1]) if np.isfinite(a).all() and np.isfinite(b).all() else float('nan')
def main():
    assert not OUT.exists()
    pins={}
    for folder,m in [(RUN,'output-manifest.json'),(W10,'report-manifest.json'),(W11,'report-manifest.json'),(W8,'report-manifest.json')]:
        verify(folder,m);pins[str((folder/m).relative_to(ROOT))]=sha(folder/m)
    binary=ROOT/'data/extra4_shank0_float32.bin';assert sha(binary)==RAW_SHA
    load=lambda n:np.load(RUN/'kilosort4'/f'{n}.npy',allow_pickle=False)
    t,cl,amp=[load(n).ravel() for n in ['spike_times','spike_clusters','amplitudes']]
    cmap,pos,templates=load('channel_map').ravel(),load('channel_positions'),load('templates')
    peaks=np.ptp(templates,axis=1).argmax(1)
    flags=np.load(W11/'event_annotations.npz');assert np.array_equal(flags['sample_index'],t) and np.array_equal(flags['event_indices'],np.arange(len(t)))
    criteria={int(r['cluster_id']):r for r in rows(W8/'label_criteria.csv') if r['run']=='exclude248'}
    held=[int(r['cluster_id']) for r in rows(ROOT/'docs/reviews/2026-12-02-hr1-held-review-plan.csv') if r['shank']=='0'];assert len(held)==38
    raw=np.memmap(binary,mode='r',dtype='<f4',shape=(3000000,512));rel=np.arange(-100,101)
    OUT.mkdir(parents=True)
    def channels(cid):return cmap[np.argsort(np.linalg.norm(pos-pos[peaks[cid]],axis=1),kind='stable')[:8]]
    def extract(ids,ch):
        ids=np.array(ids,dtype=int);ids=ids[(t[ids]>=100)&(t[ids]<2999900)]
        # Channel-wise gather avoids a temporary full-512-channel cube.
        w=np.stack([np.array(raw[t[ids,None]+rel[None,:],b]) for b in ch],axis=2)*1e6
        w-=np.median(w[:,:70],axis=1)[:,None,:]
        return ids,w
    metrics=[];quarters=[];exceptions=[];sampled_exception_ids=[];packets={}
    for cid in held:
        ids=np.flatnonzero(cl==cid);ids=ids[np.argsort(t[ids],kind='stable')];ch=channels(cid)
        complete,w=extract(ids,ch);reference=w.mean(0)
        ptp=np.ptp(w[:,80:141,0],axis=1);background=np.std(w[:,:70,0],axis=1)
        qm=[]
        for q in range(4):
            mask=t[complete]//750000==q;mean=w[mask].mean(0) if mask.any() else np.full_like(reference,np.nan);qm.append(mean)
            quarters.append(dict(cluster_id=cid,quarter=q+1,original_events=int(sum(t[ids]//750000==q)),complete_events=int(mask.sum()),raw_correlation=corr(mean[80:141],reference[80:141])))
        ix=np.flatnonzero(np.diff(t[ids])<20)
        # Every short interval is inventoried and saved; display up to four shortest.
        chosen=ix[np.argsort(np.diff(t[ids])[ix],kind='stable')[:4]]
        saved={}
        for j in ix:
            a,b=int(ids[j]),int(ids[j+1]);start=max(0,int(t[a])-100);stop=min(3000000,int(t[b])+101)
            segment=np.column_stack([np.array(raw[start:stop,int(channel)]) for channel in ch[:3]])*1e6
            full=(t[a]>=100 and t[b]<2999900)
            if full:segment-=np.median(segment[:70],axis=0)
            k=len(exceptions); saved[f'exception_{k}']=segment
            exceptions.append(dict(exception_id=k,cluster_id=cid,event_a=a,event_b=b,sample_a=int(t[a]),sample_b=int(t[b]),lag_samples=int(t[b]-t[a]),start_sample=start,stop_sample=stop,complete=bool(full),channels=';'.join(map(str,ch[:3])),broad_warning_either=bool(flags['broad_warning'][a] or flags['broad_warning'][b]),peak_guard_either=bool(flags['peak_guard'][a] or flags['peak_guard'][b]),displayed=bool(j in chosen)))
            if j in chosen:sampled_exception_ids.append(k)
        np.savez_compressed(OUT/f'unit_{cid}.npz',event_indices=ids,complete_events=complete,channels=ch,reference=reference,quarter_means=np.array(qm),raw_ptp=ptp,background_std=background,**saved)
        packets[cid]=(complete,w,reference,np.array(qm),ch)
        metrics.append(dict(cluster_id=cid,events=len(ids),complete_events=len(complete),boundary_events=len(ids)-len(complete),peak_binary=int(ch[0]),R=float(criteria[cid]['R']),Q=float(criteria[cid]['Q']),short_intervals=len(ix),intervals_le2=int(sum(np.diff(t[ids])<=2)),intervals_le5=int(sum(np.diff(t[ids])<=5)),quarter_min_events=int(min(sum(t[ids]//750000==q) for q in range(4))),quarter_min_correlation=float(np.nanmin([corr(m[80:141],reference[80:141]) for m in qm])),raw_ptp_median=float(np.median(ptp)),peak_guard_events=int(flags['peak_guard'][ids].sum()),broad_warning_events=int(flags['broad_warning'][ids].sum()),broad_unassessed_events=int((~flags['broad_available'][ids]).sum())))
        print(f'Raw reassessment c{cid}: {len(ids)} events / {len(ix)} short intervals',flush=True)
    write_csv(OUT/'unit_metrics.csv',metrics);write_csv(OUT/'quarters.csv',quarters);write_csv(OUT/'short_intervals.csv',exceptions)
    for start in range(0,len(held),4):
        block=held[start:start+4];fig,axes=plt.subplots(len(block),3,figsize=(16,3.2*len(block)),squeeze=False,layout='constrained')
        for n,cid in enumerate(block):
            ids,w,ref,qm,ch=packets[cid];m=next(x for x in metrics if x['cluster_id']==cid)
            for q in range(4):axes[n,0].plot(rel/10,qm[q,:,0],label=f'Q{q+1} n={sum(t[ids]//750000==q)}')
            axes[n,0].set(title=f"c{cid} raw b{ch[0]} | R={m['R']:.3g}, Q={m['Q']:.3g}",xlabel='Nominal ms',ylabel='Centered source x1e6');axes[n,0].legend(fontsize=6)
            axes[n,1].scatter(t[ids]/10000,np.ptp(w[:,80:141,0],axis=1),s=4,c='steelblue')
            hit=flags['broad_warning'][ids]|flags['peak_guard'][ids]
            axes[n,1].scatter(t[ids[hit]]/10000,np.ptp(w[hit,80:141,0],axis=1),c='red',s=20,marker='x')
            axes[n,1].set(title='Raw central peak-to-peak; red = broad/peak flag',xlabel='Original nominal seconds',ylabel='Source x1e6',xlim=(0,300))
            examples=[x for x in exceptions if x['cluster_id']==cid and x['displayed']]
            z=np.load(OUT/f'unit_{cid}.npz')
            for i,x in enumerate(examples):
                wave=z[f"exception_{x['exception_id']}"];span=max(np.ptp(wave[:,0]),1)
                axes[n,2].plot((np.arange(len(wave))+x['start_sample']-x['sample_a'])/10,wave[:,0]/span+i*1.5,label=f"idx{x['event_a']}/{x['event_b']} d={x['lag_samples']}")
                axes[n,2].axvline(x['lag_samples']/10,lw=.5,alpha=.4)
            axes[n,2].axvline(0,color='k',lw=.6)
            axes[n,2].set(title=f"{m['short_intervals']} intervals <20 samples; shortest <=4 shown",xlabel='Nominal ms relative to first event',ylabel='Normalized/offset raw peak')
            if examples:axes[n,2].legend(fontsize=5)
            else:axes[n,2].text(.1,.5,'No adjacent interval below 20 samples',transform=axes[n,2].transAxes)
        fig.savefig(OUT/f'screen_{start//4+1}.png',dpi=115);plt.close(fig)
    subgroup=[];pair_quarters=[]
    for cid in [12,29,31,40,45]:
        z=np.load(W10/f'population_{cid}.npz');ch=z['channels'];means=[];saved={}
        fig,ax=plt.subplots(2,2,figsize=(13,8),layout='constrained')
        for group in z['groups']:
            original=z[f'group_{group}_events'];ids,w=extract(original,ch);mean=w.mean(0);means.append(mean)
            saved[f'g{group}_ids']=ids;saved[f'g{group}_mean']=mean
            ax[0,0].plot(rel/10,mean[:,0],label=f'g{group} n={len(ids)}')
            ax[0,1].scatter(t[ids]/10000,np.ptp(w[:,80:141,0],axis=1),s=5,label=f'g{group}')
            ax[1,0].scatter(np.ptp(w[:,80:141,0],axis=1),np.std(w[:,:70,0],axis=1),s=5,label=f'g{group}',alpha=.5)
            for q in range(4):
                mask=t[ids]//750000==q;qm=w[mask].mean(0) if mask.any() else np.full_like(mean,np.nan);saved[f'g{group}_q{q}_mean']=qm
                subgroup.append(dict(cluster_id=cid,group=int(group),quarter=q+1,events=int(mask.sum()),mean_to_group_correlation=corr(qm[80:141],mean[80:141]),raw_ptp_median=float(np.median(np.ptp(w[mask,80:141,0],axis=1))) if mask.any() else None,broad_warning_events=int(flags['broad_warning'][ids[mask]].sum()),peak_guard_events=int(flags['peak_guard'][ids[mask]].sum())))
                ax[1,1].scatter([q+1],[corr(qm[80:141],mean[80:141])],c=f'C{int(group)}')
        for q in range(4):
            pair_quarters.append(dict(cluster_id=cid,quarter=q+1,group0_events=int(sum(t[z['group_0_events']]//750000==q)),group1_events=int(sum(t[z['group_1_events']]//750000==q)),raw_group_correlation=corr(saved[f'g0_q{q}_mean'][80:141],saved[f'g1_q{q}_mean'][80:141])))
        ax[0,0].set(title=f'c{cid}: saved diagnostic group raw means',xlabel='Nominal ms',ylabel='Centered source x1e6');ax[0,0].legend()
        ax[0,1].set(xlabel='Original nominal seconds',ylabel='Raw central peak-to-peak');ax[0,1].legend()
        ax[1,0].set(xlabel='Raw central peak-to-peak',ylabel='Pre-event background SD');ax[1,0].legend()
        ax[1,1].set(xlabel='Original quarter',ylabel='Quarter-to-group raw correlation',ylim=(-1.05,1.05))
        fig.suptitle('Diagnostic partitions retained from W10; no new split or deletion')
        fig.savefig(OUT/f'population_{cid}.png',dpi=120);plt.close(fig)
        np.savez_compressed(OUT/f'population_{cid}.npz',channels=ch,**saved)
    write_csv(OUT/'subgroup_quarters.csv',subgroup);write_csv(OUT/'subgroup_between_quarters.csv',pair_quarters)
    # Every c43/c44 near-coincidence is displayed as one shared window.
    z=np.load(W10/'overlap_43_44.npz');pairs=np.column_stack([z['ids_a'][z['matches'][:,0]],z['ids_b'][z['matches'][:,1]]]);ch=np.unique(np.r_[channels(43)[:3],channels(44)[:3]])
    cross=[];saved={}
    for i,(a,b) in enumerate(pairs):
        start=max(0,int(min(t[a],t[b]))-100);stop=min(3000000,int(max(t[a],t[b]))+101)
        w=np.column_stack([np.array(raw[start:stop,int(c)]) for c in ch])*1e6
        w-=np.median(w[:70],axis=0);saved[f'pair_{i}']=w
        cross.append(dict(pair_index=i,event43=int(a),event44=int(b),sample43=int(t[a]),sample44=int(t[b]),lag=int(t[b]-t[a]),start_sample=start,stop_sample=stop,broad_warning_either=bool(flags['broad_warning'][a] or flags['broad_warning'][b]),peak_guard_either=bool(flags['peak_guard'][a] or flags['peak_guard'][b])))
    for start in range(0,len(cross),8):
        fig,axes=plt.subplots(4,2,figsize=(14,12),layout='constrained')
        for ax,r in zip(axes.flat,cross[start:start+8]):
            w=saved[f"pair_{r['pair_index']}"];offset=max(np.max(np.ptp(w,axis=0)),1)*1.15
            for j,c in enumerate(ch):ax.plot((np.arange(len(w))+r['start_sample']-r['sample43'])/10,w[:,j]+j*offset,label=f'b{c}',lw=.9)
            ax.axvline(0,color='k',ls='--');ax.axvline(r['lag']/10,color='r',ls=':')
            ax.set(title=f"pair{r['pair_index']} | sample{r['sample43']} | lag{r['lag']}",xlabel='Nominal ms from c43');ax.legend(fontsize=6,ncol=3)
        for ax in list(axes.flat)[len(cross[start:start+8]):]:ax.axis('off')
        fig.suptitle('c43/c44: shared raw context; markers are detections, not proven distinct spikes')
        fig.savefig(OUT/f'cross43_44_{start//8+1}.png',dpi=110);plt.close(fig)
    np.savez_compressed(OUT/'cross43_44.npz',channels=ch,**saved);write_csv(OUT/'cross43_44.csv',cross)
    assert sha(binary)==RAW_SHA
    for folder,m in [(RUN,'output-manifest.json'),(W10,'report-manifest.json'),(W11,'report-manifest.json'),(W8,'report-manifest.json')]:verify(folder,m)
    summary=dict(held_clusters=38,events=sum(m['events'] for m in metrics),complete_raw_windows=sum(m['complete_events'] for m in metrics),short_intervals=len(exceptions),short_intervals_displayed=len(sampled_exception_ids),cross_pairs=len(cross),diagnostic_groups=[12,29,31,40,45],binary_sha256=RAW_SHA,input_manifests=pins,script_sha256=sha(Path(__file__)),scientific_decisions_changed=False)
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2));(OUT/'manifest.json').write_text(json.dumps({p.name:sha(p) for p in OUT.iterdir() if p.is_file()},indent=2));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
