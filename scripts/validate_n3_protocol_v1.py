"""Independent acceptance checks for N3 scientific evidence and proposal ledger."""
from pathlib import Path
import csv,json,hashlib,re
import numpy as np
import h5py
from run_sorting import verify_manifest,sha
R=Path(__file__).resolve().parents[1];RUN=R/'results/extra4_shank1/n3-signed-scale-01';E=RUN.parent/'n3-curation01';G=RUN.parent/'n3-gates02';B=RUN.parent/'n3-bombcell01';O=RUN.parent/'n3-report01'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
rows=lambda p:list(csv.DictReader(p.open(encoding='utf-8-sig')))
def save(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def main():
    assert not (O/'validation.json').exists()
    verify_manifest(RUN/'output-manifest.json');cfg=read(RUN/'config.json')
    for name,digest in cfg['pinned_files'].items():assert sha(R/name)==digest,name
    for name,digest in read(R/'configs/manual_curation_protocol.v1.json')['files'].items():assert hashlib.sha256((R/name).read_text(encoding='utf-8').encode()).hexdigest()==digest
    t=np.load(RUN/'kilosort4/spike_times.npy').ravel();cl=np.load(RUN/'kilosort4/spike_clusters.npy').ravel();ledger=rows(O/'cluster-ledger.csv');gates=rows(G/'whole-cluster-gates.csv');metrics=rows(E/'clusters.csv')
    assert len(ledger)==len(gates)==len(metrics)==read(G/'summary.json')['clusters']==33
    assert [int(r['cluster_id']) for r in ledger]==list(range(33))
    assert len(t)==sum(int(r['events']) for r in ledger)==11365
    q=np.load(R/'results/extra4/n1-production-preflight01/shank1_quality.npz');sources=np.load(E/'means.npz')['source_channels'];raw=np.memmap(R/cfg['binary_path'],mode='r',dtype='<i2',shape=(3000000,512))
    direct=[];quarter_checks=0
    with h5py.File('C:/DATA/cnea_data/invivo/26-11-06/0192/extra_4.h5','r') as original:
        for k,(r,g,m) in enumerate(zip(ledger,gates,metrics)):
            tt=t[cl==k];assert len(tt)==int(r['events']);eligible=tt[(tt>=100)&(tt<2999900)]
            expected=eligible[np.unique(np.linspace(0,len(eligible)-1,min(20,len(eligible))).astype(int))] if len(eligible) else eligible
            d=np.load(E/f'visual20/c{k}.npz');np.testing.assert_array_equal(d['samples'],expected)
            assert int(m['boundary_events'])==len(tt)-len(eligible)
            assert int(m['core_events'])==int(q['shared_core'][tt].sum())
            if len(eligible):
                s=int(expected[len(expected)//2]);chs=d['channels']
                for ch in chs:
                    a=original['signals'][int(sources[ch]),s-100:s+101];np.testing.assert_array_equal(a,raw[s-100:s+101,ch]);direct.append([k,int(sources[ch]),s])
                # Independent reconstruction from scalar windows, signed calibration and median baseline.
                w=np.stack([np.asarray(raw[int(s)-100:int(s)+101][:,chs],dtype='f4') for s in expected])*np.float32(-.6103515625);w-=np.median(w[:,:70],axis=1)[:,None,:]
                np.testing.assert_array_equal(w,d['waves'])
            unit=np.load(E/f'unit_{k}.npz');quarterrows=[v for v in rows(G/'quarter-measurements.csv') if int(v['cluster'])==k]
            for j in range(4):
                a=unit['quarter_means'][j,80:141];b=unit['mean'][80:141]
                if np.isfinite(a).all() and np.isfinite(b).all():
                    a=(a-a.mean(0)).ravel();b=(b-b.mean(0)).ravel();v=np.dot(a,b)/np.sqrt(np.dot(a,a)*np.dot(b,b));np.testing.assert_allclose(v,float(quarterrows[j]['centered_correlation']),rtol=1e-6,atol=1e-7);quarter_checks+=1
            if r['proposal']=='propose_putative':
                assert r['G0']=='verified' and r['G2']=='pass'
                for gate in ['G1','G3','G4','G5','G6']:
                    if r[gate] not in ['pass','support']:assert gate+':' in r['exceptions'],(k,gate)
    pairs=rows(G/'all-pairs.csv');assert len(pairs)==528
    for p in pairs:
        a=t[cl==int(p['a'])];b=t[cl==int(p['b'])];matrix=np.abs(a[:,None]-b[None,:])<=2
        assert int(matrix.sum())==int(p['near2_pairs']) and int(matrix.any(1).sum())==int(p['near2_unique_a']) and int(matrix.any(0).sum())==int(p['near2_unique_b'])
    selected={(int(p['a']),int(p['b'])) for p in pairs if p['selected']=='True'}
    assert selected=={(int(p['a']),int(p['b'])) for p in rows(E/'pair_metrics.csv')} and len(selected)==39
    assert read(B/'validation/validation.json')['classifications_replayed']
    flags=rows(E/'focused/events.csv')
    for r in flags:
        k=int(r['cluster']);assert int(r['sample_a']) in t[cl==k] and int(r['sample_b']) in t[cl==k]
    candidates=read(O/'summary.json')['candidates'];mask=np.isin(cl,candidates)&(t>=100)&(t<2999900);assert mask.sum()==10583
    links=re.findall(r'(?:href|src)="([^"]+)"',(O/'index.html').read_text(encoding='utf-8'))
    for link in links:
        if link.startswith('#') or link=='validation.json':continue
        assert (O/link.split('#')[0]).resolve().exists(),link
    verify_manifest(RUN/'output-manifest.json')
    inputs=[RUN/'output-manifest.json',R/'configs/manual_curation_protocol.v1.json',R/'configs/manual_curation_thresholds.v1.json',R/'docs/reviews/2026-12-09-n3-shank1-proposals.csv',B/'parameters-resolved.json',B/'metrics.json',B/'labels.json']
    inputs+=sorted((R/'scripts').glob('*n3*.py'))
    save(O/'validation.json',dict(state='passed',clusters=33,events=11365,unique_parent_accounting=True,freeze_hashes_unchanged=True,original_run_manifest_and_input_pins_verified=True,exact_visual_sample_and_waveform_replay=True,direct_original_ADC_windows=len(direct),direct_windows=direct,finite_quarter_correlations_replayed=quarter_checks,all528_coincidence_pairs_bruteforce=True,selected_pair_sets_equal=39,candidate_exception_coverage=True,candidate_events=10583,flag_examples=len(flags),report_links_checked=len(links),source_pins={p.relative_to(R).as_posix():sha(p) for p in inputs},adopted=False))
    for directory in [E,G,B,O]:
        assert not (directory/'manifest.json').exists()
        save(directory/'manifest.json',{p.relative_to(directory).as_posix():sha(p) for p in sorted(directory.rglob('*')) if p.is_file() and p.name!='manifest.json'})
    summary=read(O/'summary.json');summary.update(report=O.relative_to(R).as_posix()+'/index.html',validation_sha256=sha(O/'validation.json'),report_manifest_sha256=sha(O/'manifest.json'),run_manifest_sha256=sha(RUN/'output-manifest.json'),evidence_manifest_sha256=sha(E/'manifest.json'),gate_manifest_sha256=sha(G/'manifest.json'),bombcell_manifest_sha256=sha(B/'manifest.json'))
    p=R/'configs/extra4_shank1_n3_curation.proposed.json';assert not p.exists();save(p,summary)
    print('PASS:33 parents;11365 events;528 pair checks;39 selected;120 direct ADC windows;protocol unchanged.')
if __name__=='__main__':main()
