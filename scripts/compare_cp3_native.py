"""Source-aligned historical/native comparison; diagnostics, never label transfer."""
from pathlib import Path
import csv,json
import numpy as np
from run_sorting import ROOT,read,save,sha,verify_manifest
from compare_sorting_runs import matches
from pair_decision_assessments import GROUPS
OUT=ROOT/'results/extra4_shank0/cp3-comparison02';N=3000000
RUNS=[ROOT/'results/extra4_shank0/w7b-exclude248-01',ROOT/'results/extra4_shank0/cp2-native-int16-01']
def table(p,rows):
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def spans_mask(sp,pad=0):
    m=np.zeros(N,bool)
    for a,b in sp:m[max(0,a-pad):min(N,b+pad)]=True
    return m
def select(t,limit=128):
    t=t[(t>=100)&(t<N-100)]
    return t[np.unique(np.linspace(0,len(t)-1,min(limit,len(t))).astype(int))] if len(t) else t
def main():
    assert not OUT.exists();OUT.mkdir(parents=True)
    for r in RUNS:verify_manifest(r/'output-manifest.json')
    binary=ROOT/'data/conversion-v2-extra4-01/kilosort-int16/shank-1.bin'
    assert sha(binary)==read(ROOT/'results/extra4/conversion-v2-audit01/output-hashes.json')[binary.relative_to(ROOT).as_posix()]
    raw=np.memmap(binary,mode='r',dtype='<i2',shape=(N,512))
    cross=list(csv.DictReader((ROOT/'results/extra4/conversion-v2-audit01/channel-order-crosswalk.csv').open()))
    cross=sorted([r for r in cross if int(r['shank_zero_based'])==0],key=lambda r:int(r['new_binary_channel']))
    sources=np.array([int(r['source_channel']) for r in cross]);positions=np.array([[float(r['local_x_um']),float(r['y_um'])] for r in cross]);active=np.delete(np.arange(512),481)
    def mean(t):
        tt=select(t)
        if not len(tt):return np.full((201,512),np.nan),tt
        w=np.asarray(raw[tt[:,None]+np.arange(-100,101)],dtype='f4')*np.float32(-.6103515625)
        w-=np.median(w[:,:70],axis=1)[:,None,:]
        return w.mean(0,dtype='f8'),tt
    intervals=list(csv.DictReader((ROOT/'results/extra4/corrected-quality01/flat_intervals.csv').open()))
    guard={}
    for b,g in enumerate(sources):
        sp=np.array([(int(r['start']),int(r['stop'])) for r in intervals if int(r['shank'])==0 and int(r['source_channel'])==g and r['representation']=='raw']).reshape(-1,2)
        guard[b]=spans_mask(sp,500)
    core=np.load(ROOT/'results/extra4/corrected-quality01/concurrency.npz')['shank0_raw_flat']>=256
    # Historical and corrected shank0 masks were identical in the prior full audit.
    domain=np.zeros(N,bool);domain[100:N-100]=True
    ledger={int(r['cluster_id']):r for r in csv.DictReader((ROOT/'docs/reviews/2026-11-24-w17-four-shank-ledger.csv').open()) if r['shank']=='0'}
    inventories=[];data=[];selections=[];population=[]
    for name,run in zip(['old','native'],RUNS):
        src=run/'kilosort4';t=np.load(src/'spike_times.npy').ravel();cl=np.load(src/'spike_clusters.npy').ravel();ids=np.unique(cl)
        labels={int(r['cluster_id']):r['KSLabel'] for r in csv.DictReader((src/'cluster_KSLabel.tsv').open(),delimiter='\t')}
        contam={int(r['cluster_id']):float(r['ContamPct']) for r in csv.DictReader((src/'cluster_ContamPct.tsv').open(),delimiter='\t')}
        times={};means={};quarters={};peaks={};stats={}
        for k in ids:
            k=int(k);tt=t[cl==k];times[k]=tt;m,chosen=mean(tt);means[k]=m
            amp=np.ptp(m[80:141],axis=0);peak=int(active[np.argmax(amp[active])]);peaks[k]=peak
            qm=[];qn=[]
            for q in range(4):
                qt=tt[(tt>=q*N//4)&(tt<(q+1)*N//4)];z,sel=mean(select(qt,32));qm.append(z);qn.append(len(qt))
            quarters[k]=np.array(qm)
            near=active[np.argsort(np.linalg.norm(positions[active]-positions[peak],axis=1),kind='stable')[:8]]
            qcorr=[]
            for z in qm:
                a=z[80:141,near].ravel();b=m[80:141,near].ravel();qcorr.append(float(np.corrcoef(a,b)[0,1]) if np.isfinite(a).all() and a.std()>0 else None)
            support=np.zeros(N,bool)
            for ch in near:support|=guard[int(ch)]
            # Full-context support overlap by interval prefix sums: [-20,+40] inclusive.
            prefix=np.r_[0,np.cumsum(support,dtype='i8')];left=np.maximum(0,tt-20);right=np.minimum(N,tt+41)
            row=dict(run=name,cluster_id=k,automated_label=labels[k],events=len(tt),interior_events=int(domain[tt].sum()),
                historical_decision=ledger[k]['disposition'] if name=='old' else 'not_reviewed',historical_reason=ledger[k]['reason'] if name=='old' else '',
                ks_contamination_percent=contam[k],isi_lt20samples=int((np.diff(tt)<20).sum()),isi_pairs=max(0,len(tt)-1),
                peak_source=int(sources[peak]),peak_new_binary=peak,raw_peak_to_peak_uv=float(amp[peak]),
                quarter_counts=';'.join(map(str,qn)),min_quarter_correlation=min([v for v in qcorr if v is not None],default=None),
                core_center_events=int(core[tt].sum()),core_exposure_samples=int(core.sum()),
                excluded_guard_center_events=int(guard[481][tt].sum()),excluded_guard_exposure_samples=int(guard[481].sum()),
                peak_guard_center_events=int(guard[peak][tt].sum()),peak_guard_exposure_samples=int(guard[peak].sum()),
                support8_guard_center_events=int(support[tt].sum()),support8_guard_exposure_samples=int(support.sum()),support8_window_overlap_events=int((prefix[right]-prefix[left]>0).sum()))
            row['raw_waveform_available']=bool(len(chosen))
            if not len(chosen):
                for key in ['peak_source','peak_new_binary','raw_peak_to_peak_uv','peak_guard_center_events','peak_guard_exposure_samples','support8_guard_center_events','support8_guard_exposure_samples','support8_window_overlap_events']:row[key]=None
            stats[k]=row;inventories.append(row)
            for sample in chosen:selections.append(dict(run=name,cluster=k,sample=int(sample),kind='all_mean'))
        np.savez_compressed(OUT/f'{name}_means.npz',ids=ids,means=np.array([means[int(k)] for k in ids]),quarters=np.array([quarters[int(k)] for k in ids]),source_channels=sources,positions_um=positions)
        data.append(dict(t=t,cl=cl,times=times,means=means,peaks=peaks,stats=stats))
        population.append(dict(run=name,events=len(t),clusters=len(ids),interior_events=int(domain[t].sum()),boundary_events=int((~domain[t]).sum()),core_events=int(core[t].sum()),core_exposure_samples=int(core.sum()),interior_exposure_samples=int(domain.sum()),physical_fs=10080))
        print(name,'waveforms complete',flush=True)
    pairrows=[]
    for a,ta in data[0]['times'].items():
        for b,tb in data[1]['times'].items():
            p=data[0]['peaks'][a];q=data[1]['peaks'][b];dist=np.minimum(np.linalg.norm(positions-positions[p],axis=1),np.linalg.norm(positions-positions[q],axis=1));near=active[np.argsort(dist[active],kind='stable')[:12]]
            x=data[0]['means'][a][80:141,near].ravel();y=data[1]['means'][b][80:141,near].ravel();corr=float(np.corrcoef(x,y)[0,1]) if x.std()>0 and y.std()>0 else None
            counts=[len(matches(ta,tb,tol)) for tol in [0,1,2,3]];ni=len(matches(ta[domain[ta]],tb[domain[tb]],2))
            pairrows.append(dict(old_cluster=a,native_cluster=b,old_events=len(ta),native_events=len(tb),matched_exact=counts[0],matched_1=counts[1],matched_2=counts[2],matched_3=counts[3],old_fraction=counts[2]/len(ta),native_fraction=counts[2]/len(tb),dice=2*counts[2]/(len(ta)+len(tb)),interior_matches_2=ni,raw_correlation=corr,peak_distance_um=float(np.linalg.norm(positions[p]-positions[q])) if corr is not None else None))
    table(OUT/'all_pairs.csv',pairrows)
    bestold={a:max([r for r in pairrows if r['old_cluster']==a],key=lambda r:r['dice']) for a in data[0]['times']}
    bestnew={b:max([r for r in pairrows if r['native_cluster']==b],key=lambda r:r['dice']) for b in data[1]['times']}
    selected={(r['old_cluster'],r['native_cluster']) for r in list(bestold.values())+list(bestnew.values())}
    correspondence=[]
    for side,best in [('old',bestold),('native',bestnew)]:
        for k,r in best.items():
            a,b=r['old_cluster'],r['native_cluster'];reciprocal=bestold[a]['native_cluster']==b and bestnew[b]['old_cluster']==a
            strength='strong_correspondence' if reciprocal and min(r['old_fraction'],r['native_fraction'])>=.8 and (r['raw_correlation'] or 0)>=.9 else 'partial_or_ambiguous'
            if r['matched_2']==0:strength='no_timing_counterpart'
            elif r['raw_correlation'] is None:strength='boundary_waveform_unavailable'
            correspondence.append(dict(side=side,cluster=k,**r,reciprocal_best=reciprocal,screen=strength,evidence=f'pair_{a}_{b}.png'))
    table(OUT/'correspondence.csv',correspondence);table(OUT/'clusters.csv',inventories);table(OUT/'population.csv',population);table(OUT/'waveform_selections.csv',selections)
    # Distinct matched/unmatched event means for each primary candidate; pair-local matching.
    pairmeans={};detail=[]
    for a,b in sorted(selected):
        ta=data[0]['times'][a];tb=data[1]['times'][b];mt=matches(ta,tb,2);ma=np.zeros(len(ta),bool);mb=np.zeros(len(tb),bool);ma[mt[:,0]]=True;mb[mt[:,1]]=True
        payload={}
        for label,times in [('old_matched',ta[ma]),('native_matched',tb[mb]),('old_unmatched',ta[~ma]),('native_unmatched',tb[~mb])]:
            m,ch=mean(times);payload[label]=m;payload[label+'_samples']=ch
        np.savez_compressed(OUT/f'pair_{a}_{b}_means.npz',**payload)
        detail.append(dict(old_cluster=a,native_cluster=b,old_unmatched=int((~ma).sum()),native_unmatched=int((~mb).sum()),matched=int(ma.sum())))
    table(OUT/'pair_event_groups.csv',detail)
    temporal=[]
    for scope in ['all','interior']:
        a=data[0]['t'];b=data[1]['t']
        if scope=='interior':a=a[domain[a]];b=b[domain[b]]
        for tol in [0,1,2,3]:
            n=len(matches(a,b,tol));temporal.append(dict(scope=scope,tolerance_samples=tol,matches=n,old_events=len(a),native_events=len(b),old_fraction=n/len(a),native_fraction=n/len(b)))
    table(OUT/'population_timing.csv',temporal)
    priorpairs=[]
    for category,pairs in GROUPS[0].items():
        for pair in pairs.split():
            a,b=map(int,pair.split('/'));x=bestold[a];y=bestold[b]
            priorpairs.append(dict(old_a=a,old_b=b,prior_review_category=category,native_candidate_a=x['native_cluster'],native_candidate_b=y['native_cluster'],same_native_candidate=x['native_cluster']==y['native_cluster'],a_dice=x['dice'],b_dice=y['dice']))
    table(OUT/'historical_pairs.csv',priorpairs)
    save(OUT/'summary.json',dict(state='comparison_computed_not_adopted',population=population,total_pairs=len(pairrows),primary_pairs=len(selected),
        reciprocal_strong_pairs=sum(r['screen']=='strong_correspondence' for r in correspondence if r['side']=='old'),
        temporal_match_warning='Population timing ignores cluster/spatial identity; pairwise matches are one-to-one within a pair but are not additive across pairs.',
        strength_rule='Screen only: reciprocal best Dice, >=80% event overlap in both directions, raw waveform correlation >=0.9; not a neuron acceptance criterion.',
        waveform_method='Common corrected ADC calibration; up to128 chronological-rank complete windows per mean, [-100,+100] samples, baseline median[-100,-31]; up to32 per quarter; compare [-20,+40] on nearest12 union-peak channels. No filtering/CAR; excluded source1921 omitted from peaks and compared channels.',
        isi_definition='Adjacent sorted event differences <20 samples (2 nominal ms, 1.984 physical ms); descriptive count, not an inferred contamination estimator.',
        quality_definition='Same fixed corrected/raw shank0 guards, proven identical to historical masks. Shared core>=256/512 unpadded flat channels; per-peak/nearest8 padded guards; annotation only. Generic 2048-channel coincidence assessment not recomputed.',
        input_hashes={str(r.relative_to(ROOT))+'/output-manifest.json':sha(r/'output-manifest.json') for r in RUNS},binary_sha256=sha(binary),script_sha256=sha(Path(__file__))))
    print('Computed',len(pairrows),'pairs and',len(selected),'primary evidence groups',flush=True)
if __name__=='__main__':main()
