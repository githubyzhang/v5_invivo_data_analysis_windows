"""Independent raw/quality/timing checks for a fresh native workflow (no baseline needed)."""
import argparse
from pathlib import Path
import numpy as np
import h5py
from curation_workflow.core import ROOT,read,rows,save,local,validate,sha
from run_sorting import verify_manifest

def check(config, workflow, source_h5):
    verify_manifest(workflow/'manifest.json')
    effective=read(workflow/'effective-config.json')
    for key in ('run','evidence','bombcell','quality','manual_ledger','sort_config'):
        if config.get(key)!=effective.get(key):raise ValueError('Workflow/config identity mismatch: '+key)
    cfg,ledger=validate(config)
    run=local(config['run']);evidence=local(config['evidence']);ks=run/'kilosort4'
    t=np.load(ks/'spike_times.npy').ravel();cl=np.load(ks/'spike_clusters.npy').ravel();ids=np.unique(cl)
    N=cfg['samples'];raw=np.memmap(local(cfg['binary_path']),mode='r',dtype='<i2',shape=(N,512))
    quality=np.load(local(config['quality']));sources=np.load(evidence/'means.npz')['source_channels']
    metrics=rows(evidence/'clusters.csv');quarters=rows(workflow/'gates/quarter-measurements.csv')
    direct=[];quarter_checks=0;visual_events=0
    with h5py.File(source_h5,'r') as original:
        if original['signals'].dtype!=np.dtype('uint16') or original['signals'].shape!=(4096,N):raise ValueError('Raw source schema mismatch')
        for k,m in zip(ids,metrics):
            tt=t[cl==k];eligible=tt[(tt>=100)&(tt<N-100)]
            expected=eligible[np.unique(np.linspace(0,len(eligible)-1,min(20,len(eligible))).astype(int))] if len(eligible) else eligible
            with np.load(evidence/f'visual20/c{k}.npz') as packet:
                np.testing.assert_array_equal(packet['samples'],expected);visual_events+=len(expected)
                chs=packet['channels']
                if len(expected):
                    # Scalar-window reconstruction deliberately does not call production waveforms().
                    w=np.stack([np.asarray(raw[int(s)-100:int(s)+101][:,chs],dtype='f4') for s in expected])*np.float32(-.6103515625)
                    w-=np.median(w[:,:70],axis=1)[:,None,:]
                    np.testing.assert_array_equal(w,packet['waves'])
                    s=int(expected[len(expected)//2])
                    for ch in chs:
                        np.testing.assert_array_equal(original['signals'][int(sources[ch]),s-100:s+101],raw[s-100:s+101,ch])
                        direct.append([int(k),int(sources[ch]),s])
            if int(m['boundary_events'])!=len(tt)-len(eligible) or int(m['core_events'])!=int(quality['shared_core'][tt].sum()):raise ValueError('Quality count mismatch')
            with np.load(evidence/f'unit_{k}.npz') as unit:
                channels=unit['binary_channels'];masks=[]
                for ch in channels:
                    mask=np.zeros(N,bool)
                    for _,start,stop in quality['guard_source_start_stop'][quality['guard_source_start_stop'][:,0]==sources[ch]]:mask[start:stop]=True
                    masks.append(mask)
                if m['peak_guard_events']:
                    if int(m['peak_guard_events'])!=int(masks[0][tt].sum()) or int(m['near8_guard_events'])!=int(np.any(masks,axis=0)[tt].sum()):raise ValueError('Source-keyed guard mismatch')
                for j,q in enumerate(v for v in quarters if int(v['cluster'])==k):
                    a=unit['quarter_means'][j,80:141];b=unit['mean'][80:141]
                    if np.isfinite(a).all() and np.isfinite(b).all():
                        a=(a-a.mean(0)).ravel();b=(b-b.mean(0)).ravel();denom=np.sqrt(np.dot(a,a)*np.dot(b,b))
                        if denom>0:
                            np.testing.assert_allclose(np.dot(a,b)/denom,float(q['centered_correlation']),rtol=1e-6,atol=1e-7);quarter_checks+=1
    pairs=rows(workflow/'gates/all-pairs.csv')
    if len(pairs)!=len(ids)*(len(ids)-1)//2:raise ValueError('Incomplete pair accounting')
    tolerance=read(ROOT/'configs/manual_curation_thresholds.v1.json')['G5']['coincidence_tolerance_samples']
    for p in pairs:
        a=t[cl==int(p['a'])];b=t[cl==int(p['b'])];n=ua=0;ub=np.zeros(len(b),bool)
        # Bounded brute-force blocks avoid a full population-pair matrix allocation.
        for start in range(0,len(a),128):
            match=np.abs(a[start:start+128,None]-b[None,:])<=tolerance
            n+=int(match.sum());ua+=int(match.any(1).sum());ub|=match.any(0)
        if [n,ua,int(ub.sum())]!=[int(p[x]) for x in ['near2_pairs','near2_unique_a','near2_unique_b']]:raise ValueError('Coincidence mismatch')
    selected={(int(p['a']),int(p['b'])) for p in pairs if p['selected']=='True'}
    if selected!={(int(p['a']),int(p['b'])) for p in rows(evidence/'pair_metrics.csv')}:raise ValueError('Evidence/gate selected pairs differ')
    flags=rows(evidence/'focused/events.csv') if (evidence/'focused/events.csv').exists() else []
    for p in flags:
        tt=t[cl==int(p['cluster'])]
        if int(p['sample_a']) not in tt or int(p['sample_b']) not in tt:raise ValueError('Flag identity mismatch')
    validate(config)
    return dict(state='passed',clusters=len(ids),events=len(t),visual_events_replayed=visual_events,direct_raw_adc_windows=direct,finite_quarter_correlations_replayed=quarter_checks,all_pair_coincidences_checked=len(pairs),selected_pairs=len(selected),flag_examples_checked=len(flags),quality_counts_verified=True,run_manifest_sha256=sha(run/'output-manifest.json'),script_sha256=sha(Path(__file__)),scientific_acceptance=False)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--config',required=True);p.add_argument('--workflow',required=True);p.add_argument('--source-h5',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    output=local(a.output)
    if output.exists():raise ValueError('Use fresh validation output')
    result=check(read(local(a.config)),local(a.workflow),Path(a.source_h5));save(output,result)
    print({k:v for k,v in result.items() if k!='direct_raw_adc_windows'})
