"""Synthesize authored recommendations and a local decision survey; never adopt."""
from pathlib import Path
import csv,json,os,hashlib
from collections import Counter
import numpy as np
from review_pilot_round1 import sha,write_csv
from review_w9_good import verify
from review_pair_spatial_maps import RUNS
from pair_decision_assessments import assessments,TITLES

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/extra4/pair-decisions01'
SPATIAL=ROOT/'results/extra4/pair-spatial-review03'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def link(p):return os.path.relpath(ROOT/p,OUT).replace('\\','/')
def main():
    assert not OUT.exists();OUT.mkdir(parents=True)
    pins={}
    def pin(p):
        p=Path(p);p=p if p.is_absolute() else ROOT/p
        pins[p.relative_to(ROOT).as_posix()]=sha(p)
    verify(SPATIAL,'manifest.json');pin(SPATIAL/'manifest.json')
    for p in json.loads((SPATIAL/'source_pins.json').read_text()):
        if p.endswith('.json'):pin(p)
    ledgerpath=ROOT/'docs/reviews/2026-11-24-w17-four-shank-ledger.csv';pin(ledgerpath)
    ledger={(int(r['shank']),int(r['cluster_id'])):r for r in read(ledgerpath)}
    hrpath=ROOT/'docs/reviews/2026-12-02-hr2-shank0-hold-reassessment.csv';pin(hrpath)
    hr={int(r['cluster_id']):r for r in read(hrpath)}
    planpath=ROOT/'docs/reviews/2026-12-02-hr1-held-review-plan.csv';pin(planpath)
    plan={(int(r['shank']),int(r['cluster_id'])):r for r in read(planpath)}
    metrics={};unitmetrics={};unitdetails={};arrays={};pmetrics={}
    for s,run in enumerate(RUNS):
        base=ROOT/f'results/extra4_shank{s}/{run}';verify(base,'output-manifest.json');pin(base/'output-manifest.json')
        t=np.load(base/'kilosort4/spike_times.npy').ravel();cl=np.load(base/'kilosort4/spike_clusters.npy').ravel()
        arrays[s]={int(c):np.sort(t[cl==c].astype(np.int64)) for c in np.unique(cl)}
        for name in ['spike_times.npy','spike_clusters.npy']:pin(base/'kilosort4'/name)
        fs=['w8-checkpoint01','w9-good-review01'] if s==0 else [f'w16{"abc"[s-1]}-review01']
        for folder in fs:
            p=ROOT/f'results/extra4_shank{s}/{folder}/pair_metrics.csv';pin(p)
            for r in read(p):pmetrics[(s,*sorted([int(r['cluster_a']),int(r['cluster_b'])]))]=r
        if s:
            p=ROOT/f'docs/reviews/2026-11-24-w16{"abc"[s-1]}-shank{s}-proposal-ledger.csv';pin(p)
            unitdetails.update({(s,int(r['cluster_id'])):r for r in read(p)})
        else:
            p=ROOT/'results/extra4_shank0/hr2-review01/unit_metrics.csv';pin(p)
            unitmetrics.update({(s,int(r['cluster_id'])):r for r in read(p)})
    authored=assessments();source=read(SPATIAL/'pairs.csv');assert len(authored)==len(source)==113
    footprints={(int(r['shank']),int(r['cluster_id'])):r for r in read(SPATIAL/'unit_footprints.csv')}
    pairs=[];used=set()
    for r in source:
        s,a,b=map(int,[r['shank'],r['cluster_a'],r['cluster_b']]);key=f'{s}:{a}/{b}';assessment=authored[key]
        ta,tb=arrays[s][a],arrays[s][b]
        # All cross-event differences within +/-500 samples, using sorted windows.
        lags=np.concatenate([tb[np.searchsorted(tb,x-500):np.searchsorted(tb,x+500,side='right')]-x for x in ta]) if len(ta) else np.array([],dtype=int)
        # Independently check near counts via a different, brute-force difference matrix.
        near=int(sum(np.count_nonzero(np.abs(tb-x)<=2) for x in ta));short=int(sum(np.count_nonzero(np.abs(tb-x)<20) for x in ta))
        assert near==np.count_nonzero(np.abs(lags)<=2) and short==np.count_nonzero(np.abs(lags)<20)
        m=pmetrics.get((s,a,b),{})
        if m:assert near==int(m['cross_pairs_abs_le2']) and short==int(m['cross_pairs_abs_lt20'])
        hist,edges=np.histogram(lags,bins=np.arange(-505,506,10))
        old=r['prior_evidence'].split(';')
        pair=dict(id=f's{s}:{RUNS[s]}:c{a}-c{b}',key=key,shank=s,run_id=RUNS[s],a=a,b=b,**assessment,
          events_a=len(ta),events_b=len(tb),near_pairs=near,short_cross_pairs=short,
          union_short_intervals=int(np.count_nonzero(np.diff(np.sort(np.r_[ta,tb]))<20)),
          raw_correlation=m.get('raw_correlation','unavailable'),shared_feature_channels=m.get('shared_feature_channels','see W10 overlap evidence'),
          distance_um=r['peak_separation_um'],amplitude_cosine=r['amplitude_vector_cosine'],
          quarter_peaks_a=footprints[s,a]['quarter_peak_binary'],quarter_peaks_b=footprints[s,b]['quarter_peak_binary'],
          spatial=link((SPATIAL/r['figure']).relative_to(ROOT)),prior=[link(p) for p in old],
          ccg=hist.tolist(),ccg_centers=((edges[:-1]+edges[1:])/20).tolist())
        pairs.append(pair);used.update([(s,a),(s,b)])
    units=[]
    for s,c in sorted(used):
        l=ledger[s,c];detail=unitdetails.get((s,c),{});h=hr.get(c,{}) if s==0 else {};m=unitmetrics.get((s,c),detail)
        evidence=[]
        if (s,c) in plan:
            evidence.extend(plan[s,c]['waveform_evidence'].split(';'))
        if h:evidence.extend(h['new_evidence'].split(';'))
        if s:evidence.append(f'results/extra4_shank{s}/w16{"abc"[s-1]}-review01/'+detail['screen_page'])
        if s==0 and not evidence:
            evidence.append('results/extra4_shank0/w12-curated-v1/index.html')
        evidence=[p for p in dict.fromkeys(evidence) if p and (ROOT/p).exists()]
        units.append(dict(id=f's{s}:{RUNS[s]}:c{c}',shank=s,run_id=RUNS[s],cluster_id=c,current=l['disposition'],reason=l['reason'],
          events=len(arrays[s][c]),R=m.get('R',''),Q=m.get('Q',''),short_intervals=m.get('short_intervals',m.get('isi_lt_2ms','')),
          peak_guard=m.get('peak_guard_events',m.get('peak_guard','')),broad_warning=m.get('broad_warning_events',m.get('broad_warning','')),
          latest_finding=h.get('hr2_finding',''),remaining=h.get('residual_evidence_needed',''),evidence=[link(p) for p in evidence],
          recommended_unit_action='retain_current',footprint=footprints[s,c]))
    otherholds=[dict(shank=s,cluster_id=c,reason=l['reason'],question=plan[s,c]['unresolved_question']) for (s,c),l in ledger.items() if l['disposition']=='hold_deferred' and (s,c) not in used]
    counts=Counter(p['category'] for p in pairs)
    summary=dict(pairs=len(pairs),units=len(units),recommendations=dict(counts),paired_holds=sum(u['current']=='hold_deferred' for u in units),holds_outside_pairs=len(otherholds),merge_recommendations_ready_for_adoption=0,scientific_adoption='none')
    for name in ['pair_decision_assessments.py','build_pair_decision_report.py','pair_decision_survey.html'] :pin(ROOT/'scripts'/name)
    for p,d in pins.items():assert sha(ROOT/p)==d
    report_id='extra4-pair-decisions-v1-'+hashlib.sha256(json.dumps([pairs,units,pins],sort_keys=True).encode()).hexdigest()[:16]
    data=dict(report_id=report_id,date='2026-12-03',summary=summary,pairs=pairs,units=units,other_holds=otherholds,titles=TITLES,source_pins=pins)
    (OUT/'evidence.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    template=(ROOT/'scripts/pair_decision_survey.html').read_text(encoding='utf-8')
    (OUT/'index.html').write_text(template.replace('/*REPORT_DATA*/',json.dumps(data).replace('<','\\u003c')),encoding='utf-8')
    write_csv(OUT/'recommendations.csv',[{k:v for k,v in p.items() if k not in ['prior','ccg','ccg_centers']} for p in pairs])
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2))
    (OUT/'manifest.json').write_text(json.dumps({p.name:sha(p) for p in OUT.iterdir() if p.is_file()},indent=2))
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
