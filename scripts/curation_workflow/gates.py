"""Frozen-v1 numerical screens; manual decisions remain separate."""
from pathlib import Path
import csv,json,hashlib
from collections import Counter
import numpy as np
from sklearn.metrics import silhouette_score
from threadpoolctl import threadpool_limits
from run_sorting import verify_manifest

ROOT=Path(__file__).resolve().parents[2]

def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist())+'\n',encoding='utf-8')
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def table(p,rr):
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
def corr(a,b):
    a=a-a.mean(0);b=b-b.mean(0)
    return float(np.corrcoef(a.ravel(),b.ravel())[0,1]) if a.std()>0 and b.std()>0 else None

def run(config, output):
    OUT=Path(output); RUN=ROOT/config["run"]; REVIEW=ROOT/config["evidence"]; BC=ROOT/config["bombcell"]
    ledger=read(ROOT/config["manual_ledger"])
    observations={v["cluster_id"]:v.get("internal_structure_review",False) for v in ledger["decisions"]}
    assert not OUT.exists();OUT.mkdir()
    verify_manifest(RUN/'output-manifest.json')
    freeze=read(ROOT/'configs/manual_curation_protocol.v1.json')
    for name,digest in freeze['files'].items():assert hashlib.sha256((ROOT/name).read_text(encoding='utf-8').encode()).hexdigest()==digest
    approved=read(ROOT/"configs/manual_curation_thresholds.v1.json")
    t1,t2,t4,t5,t6=[approved[g] for g in ["G1","G2","G4","G5","G6"]]
    cfg=read(RUN/'config.json');probe=read(ROOT/cfg['probe_path']);pos=np.c_[probe['xc'],probe['yc']]
    metrics=rows(REVIEW/'clusters.csv');quarters=rows(REVIEW/'quarters.csv');q=read(BC/'metrics.json')
    n_clusters=len(metrics); labels=read(BC/'labels.json'); assert labels['cluster_ids']==list(range(n_clusters)); manual={k:dict(proposed_disposition='not_yet_reviewed',bombcell_label=labels['labels'][k]) for k in range(n_clusters)}
    assert [int(r['cluster']) for r in metrics]==list(range(n_clusters))
    means=np.load(REVIEW/'means.npz')['means'];ks=RUN/'kilosort4';load=lambda x:np.load(ks/(x+'.npy'),allow_pickle=False)
    t=load('spike_times').ravel();cl=load('spike_clusters').ravel();pcs=load('pc_features');cm=load('channel_map').ravel();pch=cm[load('pc_feature_ind')]
    times={k:t[cl==k] for k in range(n_clusters)};peaks={k:int(r['raw_peak_binary']) if r['raw_peak_binary'] else None for k,r in enumerate(metrics)}
    pairrows=[]
    for a in range(n_clusters):
        for b in range(a+1,n_clusters):
            aa,bb=times[a],times[b]
            # Unique a/b event participation, not all-pair count, for duplicate screen.
            left=np.searchsorted(bb,aa-t5["coincidence_tolerance_samples"]);right=np.searchsorted(bb,aa+t5["coincidence_tolerance_samples"],side='right')
            na=int(sum(right>left));nb=len(set(j for lo,hi in zip(left,right) for j in range(lo,hi)))
            fraction=max(na/len(aa),nb/len(bb));near_pairs=int(sum(right-left))
            distance=float(np.linalg.norm(pos[peaks[a]]-pos[peaks[b]])) if peaks[a] is not None and peaks[b] is not None else None
            r=corr(means[a,80:141][:,cm],means[b,80:141][:,cm]) if np.isfinite(means[[a,b]]).all() else None
            pairrows.append(dict(a=a,b=b,distance_um=distance,centered_raw_r=r,near2_pairs=near_pairs,near2_unique_a=na,near2_unique_b=nb,near2_fraction=fraction,coincidence_trigger=min(na,nb)>=t5["min_unique_coincident_events_each"] and fraction>=t5["min_coincidence_fraction_either"],selected=False,selection_reason='',common_pc_channels=0,balanced_silhouette=None,separation_screen='not_selected'))
    chosen={}
    for k in range(n_clusters):
        local=[r for r in pairrows if k in [r['a'],r['b']] and r['distance_um'] is not None and r['distance_um']<=t5['local_radius_um'] and r['centered_raw_r'] is not None]
        local.sort(key=lambda r:(-r['centered_raw_r'],r['a'],r['b']))
        for r in local[:t5['top_neighbors']]:chosen.setdefault((r['a'],r['b']),[]).append(f'C{k}:top3_within150um')
    # Include all strong shape matches and all coincidence warnings, even outside radius.
    for r in pairrows:
        key=r['a'],r['b'];reasons=chosen.get(key,[])
        if r['centered_raw_r'] is not None and r['centered_raw_r']>=t5['additional_centered_raw_correlation']:reasons.append('raw_r>=0.8')
        if r['coincidence_trigger']:reasons.append('>=3_unique_each_and>=5percent')
        if not reasons:continue
        a,b=key;r['selected']=True;r['selection_reason']=';'.join(reasons)
        common=np.intersect1d(pch[a],pch[b]);r['common_pc_channels']=len(common)
        if len(common)<t5['min_common_pc_channels'] or min(len(times[a]),len(times[b]))<t5['min_events_each_for_silhouette']:
            r['separation_screen']='unavailable';continue
        group=[]
        for k in [a,b]:
            ii=np.flatnonzero(cl==k);cols=[int(np.flatnonzero(pch[k]==ch)[0]) for ch in common]
            f=pcs[ii][:,:,cols].reshape(len(ii),-1);n=min(len(times[a]),len(times[b]),t5['max_balanced_events_each'])
            group.append(f[np.linspace(0,len(f)-1,n).astype(int)])
        x=np.concatenate(group);labels=np.repeat([0,1],n)
        value=float(silhouette_score(x,labels));r['balanced_silhouette']=value
        r['separation_screen']='support' if value>=t5['silhouette_support'] else 'uncertain' if value>=t5['silhouette_review_below'] else 'review'
    table(OUT/'all-pairs.csv',pairrows)
    whole=[];quarterrows=[]
    for k,r in enumerate(metrics):
        d=np.load(REVIEW/f'unit_{k}.npz');m=d['mean'];qm=d['quarter_means'];channels=d['binary_channels']
        qq=[v for v in quarters if int(v['cluster'])==k];qr=[];amps=[];centroids=[]
        for j in range(4):
            count=int(qq[j]['events']);a=qm[j,80:141];b=m[80:141]
            cr=corr(a,b) if np.isfinite(a).all() and np.isfinite(b).all() else None
            ptp=np.ptp(a,axis=0);amp=float(ptp[0]) if np.isfinite(ptp).all() else None
            centroid=np.average(pos[channels],axis=0,weights=ptp**2) if np.isfinite(ptp).all() and sum(ptp**2)>0 else None
            qr.append(cr);amps.append(amp);centroids.append(centroid)
            quarterrows.append(dict(cluster=k,quarter=j+1,events=count,selected_examples=int(qq[j]['selected']),centered_correlation=cr,anchor_ptp_uv=amp,centroid_x=None if centroid is None else centroid[0],centroid_y=None if centroid is None else centroid[1]))
        counts=[int(v['events']) for v in qq];valid=all(x is not None and np.isfinite(x) for x in qr+amps) and all(x is not None for x in centroids)
        minr=min(qr) if valid else None
        ratio=max(amps)/min(amps) if valid and min(amps)>0 else None
        shift=max(np.linalg.norm(a-b) for a in centroids for b in centroids) if valid else None
        g4='uncertain' if min(counts)<t4['min_events_each_quarter'] or not valid or ratio is None else 'pass' if minr>=t4['min_centered_waveform_correlation'] and ratio<=t4['max_anchor_amplitude_ratio'] and shift<=t4['max_local_centroid_separation_um'] else 'review'
        amp=q['rawAmplitude'][k];width=q['waveformDuration_peakTrough'][k]
        fields=['rawAmplitude','waveformDuration_peakTrough','nPeaks','nTroughs','waveformBaselineFlatness','scndPeakToTroughRatio','mainPeakToTroughRatio']
        finite=all(np.isfinite(q[f][k]) for f in fields)
        failures=[]
        if finite:
            for fail,why in [(amp<t1['raw_amplitude_min_uv'],'amplitude<40uV'),(q['nPeaks'][k]>t1['max_peaks'],'peaks>2'),(q['nTroughs'][k]>t1['max_troughs'],'troughs>1'),(q['waveformBaselineFlatness'][k]>t1['max_baseline_fraction'],'baseline>0.3'),(q['scndPeakToTroughRatio'][k]>t1['max_second_peak_trough_ratio'],'second_peak/trough>0.8')]:
                if fail:failures.append(why)
            if width<t1['duration_us'][0] or width>t1['duration_us'][1]:failures.append('duration_outside100to1150us')
            nonsoma=q['mainPeakToTroughRatio'][k]>t1['non_somatic_review_ratio']
            if nonsoma:failures.append('main_peak/trough>0.8')
            border=(t1['duration_us'][0]-t1['duration_uncertain_margin_samples']*1e6/cfg['physical_fs_hz']<=width<t1['duration_us'][0]) or (t1['duration_us'][1]<width<=t1['duration_us'][1]+t1['duration_uncertain_margin_samples']*1e6/cfg['physical_fs_hz'])
            g1='pass' if not failures else 'uncertain' if failures==['duration_outside100to1150us'] and border else 'review'
        else:g1='unavailable'
        R=float(r['R']) if r['R'] else np.nan;Q=float(r['Q']) if r['Q'] else np.nan
        g2='unavailable' if not np.isfinite(R+Q) else 'pass' if R<t2['R_less_than'] and Q<t2['Q_less_than'] else 'fail'
        status=q['RPV_status'][k];g3=approved['G3']['status_values'].get(str(int(status)),'unavailable') if np.isfinite(status) else 'unavailable'
        pp=[a for a in pairrows if a['selected'] and k in [a['a'],a['b']]]
        internal=observations.get(k,False) # Explicit review observation, never inferred from cluster ID.
        g5='review' if internal or any(a['coincidence_trigger'] or a['separation_screen']=='review' for a in pp) else 'uncertain' if not pp or any(a['separation_screen'] in ['unavailable','uncertain'] for a in pp) else 'support'
        count=int(r['events']);peak=int(r['peak_guard_events']) if r['peak_guard_events'] else None;near=int(r['near8_guard_events']) if r['near8_guard_events'] else None;boundary=int(r['boundary_events']);core=int(r['core_events'])
        priority=(peak is not None and (peak>=t6['priority_peak_guard_events'] or peak/count>=t6['priority_peak_guard_fraction'])) or (t6['any_boundary_or_shared_core_is_priority'] and (core>0 or boundary>0))
        g6='priority_review' if priority else 'unavailable' if peak is None or near is None else 'annotation_review' if peak or near else 'pass'
        whole.append(dict(cluster=k,events=count,prior_proposal=manual[k]['proposed_disposition'],kilosort_label=r['auto_label'],bombcell_label=manual[k]['bombcell_label'],G0='verified',G1=g1,G1_triggers=';'.join(failures),raw_amplitude_uv=amp,waveform_duration_us=width,G2=g2,R=R,Q=Q,G3=g3,G4=g4,min_quarter_count=min(counts),min_centered_quarter_r=minr,quarter_amplitude_ratio=ratio,max_local_centroid_shift_um=shift,G5=g5,selected_competitors=len(pp),prior_internal_structure_flag=internal,coincidence_pairs=';'.join(str(a['b'] if a['a']==k else a['a']) for a in pp if a['coincidence_trigger']),G6=g6,peak_guard_events=peak,peak_guard_fraction=None if peak is None else peak/count,near8_guard_events=near,boundary_events=boundary,shared_core_events=core,G7='not_applicable_to_unchanged_parent',disposition='not_reassigned'))
    table(OUT/'whole-cluster-gates.csv',whole);table(OUT/'quarter-measurements.csv',quarterrows)
    save(OUT/'summary.json',dict(state='prospective_numerical_screens_not_decisions',clusters=n_clusters,events=sum(r['events'] for r in whole),gates={g:dict(Counter(r[g] for r in whole)) for g in ['G0','G1','G2','G3','G4','G5','G6']},selected_pairs=sum(r['selected'] for r in pairrows),protocol='v1'))
    verify_manifest(RUN/'output-manifest.json')
    print(json.dumps(read(OUT/'summary.json'),indent=2))
