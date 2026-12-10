"""Independent sample-mask and event-lineage audit of an assembled native release."""
import argparse
from collections import Counter
import csv
import html
from pathlib import Path
import re
from urllib.parse import unquote
import numpy as np
from curation_workflow.core import ROOT, read, save, rows, local, sha, verify_manifest, freeze_check


def check(result_name, receipt_name):
    result=local(result_name);receipt=local(receipt_name)
    if receipt.exists() or not receipt.is_relative_to(ROOT/'results'):
        raise ValueError('Use a fresh results receipt')
    freeze_check();verify_manifest(result/'manifest.json')
    for name,digest in read(result/'provenance.json')['source_sha256'].items():
        assert sha(local(name))==digest, name
    config=read(result/'release-config.snapshot.json');summary=read(result/'summary.json')
    clusters=read(result/'clusters.json');units=read(result/'units.json');checked=[]
    assert len({r['unit_id'] for r in clusters})==len(clusters)
    assert all(set(r)==set(units[0]) for r in units), 'Nonuniform unit fields'
    assert units==[r for r in clusters if r['decision']=='accepted']
    for entry in config['shanks']:
        s=entry['shank'];w=read(local(entry['workflow']));a=read(local(entry['acceptance']))
        ledger=read(local(w['manual_ledger']));run=local(w['run']);cfg=read(run/'config.json')
        verify_manifest(run/'output-manifest.json')
        original_t=np.load(run/'kilosort4/spike_times.npy').ravel();original_c=np.load(run/'kilosort4/spike_clusters.npy').ravel()
        accepted=a['accepted_cluster_ids'];policy=a['exposure_policy'];lo,hi=policy['retained_half_open_samples']
        # Independent oracle: a recording-length mask, not builder interval membership.
        mask=np.zeros(cfg['samples'],dtype=bool);mask[lo:hi]=True
        for left,right in policy.get('additional_excluded_intervals',[]):mask[left:right]=False
        indices=original_t.astype(np.int64);eligible=mask[indices]
        selected=np.array([int(k) in accepted for k in original_c],dtype=bool)
        retain=selected&eligible;duration=np.count_nonzero(mask)/cfg['physical_fs_hz']
        d=result/f'shank{s}'
        assert read(d/'acceptance.snapshot.json')==a
        assert read(d/'manual-ledger.snapshot.json')==ledger
        assert read(d/'workflow.snapshot.json')==w
        reconstructed=np.zeros(len(mask),dtype=bool)
        for l,h in read(d/'retained-intervals.json'):reconstructed[l:h]=True
        np.testing.assert_array_equal(mask,reconstructed)
        state={r['cluster_id']:('accepted' if r['cluster_id'] in accepted else r['decision']) for r in ledger['decisions']}
        with np.load(d/'all-event-lineage.npz') as lineage:
            for key,expected in dict(original_event_index=np.arange(len(original_t)),original_sample=original_t,original_cluster=original_c,manual_decision_code=np.array([{'accepted':0,'hold':1,'withhold':2}[state[int(k)]] for k in original_c]),policy_eligible=eligible,accepted_retained=retain).items():
                np.testing.assert_array_equal(lineage[key],expected)
        with np.load(d/'accepted-events.npz') as events:
            for key,expected in dict(original_event_index=np.flatnonzero(retain),original_sample=original_t[retain],original_cluster=original_c[retain],time_seconds=original_t[retain]/cfg['physical_fs_hz']).items():
                np.testing.assert_array_equal(events[key],expected)
            assert len(np.unique(events['original_event_index']))==int(retain.sum())
            if s==0:
                previous=local(a['derived_output']);verify_manifest(previous/'manifest.json')
                with np.load(previous/'accepted-events.npz') as old:
                    for key in old.files:np.testing.assert_array_equal(old[key],events[key])
        bc=read(local(w['bombcell'])/'labels.json');bmap=dict(zip(bc['cluster_ids'],bc['labels']))
        with (run/'kilosort4/cluster_KSLabel.tsv').open(encoding='utf-8',newline='') as f:
            kmap={int(r['cluster_id']):r['KSLabel'] for r in csv.DictReader(f,delimiter='\t')}
        gates={int(r['cluster']):r for r in rows(local(entry['review'])/'gates/whole-cluster-gates.csv')}
        metrics={int(r['cluster']):r for r in rows(local(w['evidence'])/'clusters.csv')}
        shankrows=[r for r in clusters if r['shank']==s]
        assert len(shankrows)==len(ledger['decisions'])
        for decision in ledger['decisions']:
            k=decision['cluster_id'];r=next(r for r in shankrows if r['cluster_id']==k)
            assert r['run_id']==cfg['run_id'] and r['decision']==state[k]
            assert r['original_events']==decision['events']==int(np.count_nonzero(original_c==k))
            n=int(np.count_nonzero((original_c==k)&eligible))
            assert r['policy_eligible_events']==n
            assert r['retained_events']==(n if k in accepted else None)
            assert r['exposure_seconds']==(duration if k in accepted else None)
            assert r['observed_rate_hz']==(n/duration if k in accepted else None)
            assert r['kilosort_label']==kmap[k] and r['bombcell_label']==bmap[k]
            assert r['gates']==gates[k]
            for field in ['reason','exceptions','reviewer']:assert r[field]==decision[field]
            peak=metrics[k]['raw_peak_source'];assert r['peak_source_id']==(int(peak) if peak else None)
        ss=summary['shanks'][s]
        assert ss['manual']==dict(Counter(state.values()))
        for key in ['accepted','hold','withhold']:
            assert ss['decision_ids'][key]==sorted(k for k,v in state.items() if v==key)
        assert ss['kilosort']==dict(Counter(kmap.values())) and ss['bombcell']==dict(Counter(bmap.values()))
        assert ss['events']==len(original_t) and ss['clusters']==len(state)
        assert ss['retained_events']==a['retained_events']==int(retain.sum())
        assert abs(ss['exposure_seconds']-a['retained_duration_seconds'])<1e-10 and ss['exposure_seconds']==duration
        assert ss['candidate_original_events']==int(selected.sum())
        boundary=(indices<lo)|(indices>=hi)
        with np.load(local(w['quality'])) as q:core=q['shared_core'][indices]
        lost=selected&~eligible&~boundary
        expected_counts={'candidate_boundary_excluded':int(np.sum(selected&boundary)), 'candidate_core_excluded':int(np.sum(lost&core)), 'candidate_shoulder_excluded':int(np.sum(lost&~core))}
        for k,n in expected_counts.items():assert ss[k]==n
        assert sum(expected_counts.values())==int(selected.sum()-retain.sum())
        checked.append(dict(shank=s,all_events=len(original_t),accepted_events=int(retain.sum()),duration_seconds=duration,original_arrays_equal=True))
    assert summary['clusters']==len(clusters)
    assert summary['original_events']==sum(r['original_events'] for r in clusters)
    assert summary['accepted_units']==len(units)
    assert summary['retained_events']==sum(r['retained_events'] for r in units)
    for state,key in [('hold','holds'),('withhold','withholds')]:assert summary[key]==sum(r['decision']==state for r in clusters)
    assert summary['accepted_with_exceptions']==sum(bool(r['exceptions']) for r in units)
    assert summary['accepted_not_bombcell_good']==sum(r['bombcell_label']!='GOOD' for r in units)
    links=0
    for path in result.glob('*.html'):
        text=path.read_text(encoding='utf-8')
        for ref in re.findall(r'(?:href|src)=[\'"]([^\'"]+)',text):
            ref=html.unescape(ref);file,_,anchor=ref.partition('#');target=(path.parent/unquote(file)).resolve() if file else path
            assert target.exists(),str(target)
            if anchor and target.suffix=='.html':
                assert re.search(r'id=[\'"]'+re.escape(anchor)+r'[\'"]',target.read_text(encoding='utf-8')),ref
            links+=1
    save(receipt,dict(state='passed',release_manifest_sha256=sha(result/'manifest.json'),validator_sha256=sha(Path(__file__)),shanks=checked,clusters_checked=len(clusters),units_checked=len(units),html_links_checked=links,shank0_prior_export_equal=True,assignment_changes=False))
    print(read(receipt))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--result',required=True);parser.add_argument('--output',required=True)
    args=parser.parse_args();check(args.result,args.output)
