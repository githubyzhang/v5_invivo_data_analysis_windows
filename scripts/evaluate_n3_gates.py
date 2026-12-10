"""Prospective frozen-v1 numerical screens for N3; manual decisions remain separate."""
from pathlib import Path
import csv,json,hashlib
from collections import Counter
import numpy as np
from sklearn.metrics import silhouette_score
from threadpoolctl import threadpool_limits
from run_sorting import verify_manifest

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/extra4_shank1/n3-gates02'
RUN=ROOT/'results/extra4_shank1/n3-signed-scale-01'
REVIEW=ROOT/'results/extra4_shank1/n3-curation01'
SUB=ROOT/'results/extra4_shank0/n2p-subgroups01'
BC=ROOT/'results/extra4_shank1/n3-bombcell01'

def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist())+'\n',encoding='utf-8')
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def table(p,rr):
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
def corr(a,b):
    a=a-a.mean(0);b=b-b.mean(0)
    return float(np.corrcoef(a.ravel(),b.ravel())[0,1])

def main():
    assert not OUT.exists();OUT.mkdir()
    verify_manifest(RUN/'output-manifest.json')
    freeze=read(ROOT/'configs/manual_curation_protocol.v1.json')
    for name,digest in freeze['files'].items():assert hashlib.sha256((ROOT/name).read_text(encoding='utf-8').encode()).hexdigest()==digest
    approved=read(ROOT/'configs/manual_curation_thresholds.v1.json'); evaluated=read(ROOT/'configs/extra4_shank0_gate_thresholds.proposed.json')
    for g in ['G1','G4','G5','G6','G7']:assert approved[g]==evaluated[g]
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
            left=np.searchsorted(bb,aa-2);right=np.searchsorted(bb,aa+2,side='right')
            na=int(sum(right>left));nb=len(set(j for lo,hi in zip(left,right) for j in range(lo,hi)))
            fraction=max(na/len(aa),nb/len(bb));near_pairs=int(sum(right-left))
            distance=float(np.linalg.norm(pos[peaks[a]]-pos[peaks[b]])) if peaks[a] is not None and peaks[b] is not None else None
            r=corr(means[a,80:141][:,cm],means[b,80:141][:,cm]) if np.isfinite(means[[a,b]]).all() else None
            pairrows.append(dict(a=a,b=b,distance_um=distance,centered_raw_r=r,near2_pairs=near_pairs,near2_unique_a=na,near2_unique_b=nb,near2_fraction=fraction,coincidence_trigger=na>=3 and nb>=3 and fraction>=.05,selected=False,selection_reason='',common_pc_channels=0,balanced_silhouette=None,separation_screen='not_selected'))
    chosen={}
    for k in range(n_clusters):
        local=[r for r in pairrows if k in [r['a'],r['b']] and r['distance_um'] is not None and r['distance_um']<=150 and r['centered_raw_r'] is not None]
        local.sort(key=lambda r:(-r['centered_raw_r'],r['a'],r['b']))
        for r in local[:3]:chosen.setdefault((r['a'],r['b']),[]).append(f'C{k}:top3_within150um')
    # Include all strong shape matches and all coincidence warnings, even outside radius.
    for r in pairrows:
        key=r['a'],r['b'];reasons=chosen.get(key,[])
        if r['centered_raw_r'] is not None and r['centered_raw_r']>=.8:reasons.append('raw_r>=0.8')
        if r['coincidence_trigger']:reasons.append('>=3_unique_each_and>=5percent')
        if not reasons:continue
        a,b=key;r['selected']=True;r['selection_reason']=';'.join(reasons)
        common=np.intersect1d(pch[a],pch[b]);r['common_pc_channels']=len(common)
        if len(common)<3 or min(len(times[a]),len(times[b]))<50:
            r['separation_screen']='unavailable';continue
        group=[]
        for k in [a,b]:
            ii=np.flatnonzero(cl==k);cols=[int(np.flatnonzero(pch[k]==ch)[0]) for ch in common]
            f=pcs[ii][:,:,cols].reshape(len(ii),-1);n=min(len(times[a]),len(times[b]),256)
            group.append(f[np.linspace(0,len(f)-1,n).astype(int)])
        x=np.concatenate(group);labels=np.repeat([0,1],n)
        value=float(silhouette_score(x,labels));r['balanced_silhouette']=value
        r['separation_screen']='support' if value>=.25 else 'uncertain' if value>=.1 else 'review'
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
        g4='uncertain' if min(counts)<20 or not valid or ratio is None else 'pass' if minr>=.9 and ratio<=2 and shift<=30 else 'review'
        amp=q['rawAmplitude'][k];width=q['waveformDuration_peakTrough'][k]
        fields=['rawAmplitude','waveformDuration_peakTrough','nPeaks','nTroughs','waveformBaselineFlatness','scndPeakToTroughRatio','mainPeakToTroughRatio']
        finite=all(np.isfinite(q[f][k]) for f in fields)
        failures=[]
        if finite:
            for fail,why in [(amp<40,'amplitude<40uV'),(q['nPeaks'][k]>2,'peaks>2'),(q['nTroughs'][k]>1,'troughs>1'),(q['waveformBaselineFlatness'][k]>.3,'baseline>0.3'),(q['scndPeakToTroughRatio'][k]>.8,'second_peak/trough>0.8')]:
                if fail:failures.append(why)
            if width<100 or width>1150:failures.append('duration_outside100to1150us')
            nonsoma=q['mainPeakToTroughRatio'][k]>.8
            if nonsoma:failures.append('main_peak/trough>0.8')
            border=(100-1e6/10080<=width<100) or (1150<width<=1150+1e6/10080)
            g1='pass' if not failures else 'uncertain' if failures==['duration_outside100to1150us'] and border else 'review'
        else:g1='unavailable'
        R=float(r['R']) if r['R'] else np.nan;Q=float(r['Q']) if r['Q'] else np.nan
        g2='unavailable' if not np.isfinite(R+Q) else 'pass' if R<.2 and Q<.2 else 'fail'
        status=q['RPV_status'][k];g3={1:'pass',0:'uncertain',-1:'fail'}.get(status,'unavailable')
        pp=[a for a in pairrows if a['selected'] and k in [a['a'],a['b']]]
        internal=False # Manual internal-structure review is recorded separately, not inferred from IDs.
        g5='review' if internal or any(a['coincidence_trigger'] or a['separation_screen']=='review' for a in pp) else 'uncertain' if not pp or any(a['separation_screen'] in ['unavailable','uncertain'] for a in pp) else 'support'
        count=int(r['events']);peak=int(r['peak_guard_events']) if r['peak_guard_events'] else None;near=int(r['near8_guard_events']) if r['near8_guard_events'] else None;boundary=int(r['boundary_events']);core=int(r['core_events'])
        priority=(peak is not None and (peak>=5 or peak/count>=.01)) or core>0 or boundary>0
        g6='priority_review' if priority else 'unavailable' if peak is None or near is None else 'annotation_review' if peak or near else 'pass'
        whole.append(dict(cluster=k,events=count,prior_proposal=manual[k]['proposed_disposition'],kilosort_label=r['auto_label'],bombcell_label=manual[k]['bombcell_label'],G0='verified',G1=g1,G1_triggers=';'.join(failures),raw_amplitude_uv=amp,waveform_duration_us=width,G2=g2,R=R,Q=Q,G3=g3,G4=g4,min_quarter_count=min(counts),min_centered_quarter_r=minr,quarter_amplitude_ratio=ratio,max_local_centroid_shift_um=shift,G5=g5,selected_competitors=len(pp),prior_internal_structure_flag=internal,coincidence_pairs=';'.join(str(a['b'] if a['a']==k else a['a']) for a in pp if a['coincidence_trigger']),G6=g6,peak_guard_events=peak,peak_guard_fraction=None if peak is None else peak/count,near8_guard_events=near,boundary_events=boundary,shared_core_events=core,G7='not_applicable_to_unchanged_parent',disposition='not_reassigned'))
    table(OUT/'whole-cluster-gates.csv',whole);table(OUT/'quarter-measurements.csv',quarterrows)
    save(OUT/'summary.json',dict(state='prospective_numerical_screens_not_decisions',clusters=n_clusters,events=sum(r['events'] for r in whole),gates={g:dict(Counter(r[g] for r in whole)) for g in ['G0','G1','G2','G3','G4','G5','G6']},selected_pairs=sum(r['selected'] for r in pairrows),protocol='v1'))
    verify_manifest(RUN/'output-manifest.json')
    print(json.dumps(read(OUT/'summary.json'),indent=2))

if __name__=='__main__':
    with threadpool_limits(limits=2):main()
