"""Independent raw readback and identity/count verification for HR2."""
from pathlib import Path
import json,csv
import numpy as np
from review_pilot_round1 import sha,RAW_SHA
ROOT=Path(__file__).resolve().parents[1]
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8')))
def main():
    report=ROOT/'results/extra4_shank0/hr2-review01';out=ROOT/'results/extra4_shank0/hr2-validation01';assert not out.exists()
    summary=json.loads((report/'summary.json').read_text())
    for n,h in json.loads((report/'manifest.json').read_text()).items():assert sha(report/n)==h
    for n,h in summary['input_manifests'].items():assert sha(ROOT/n)==h
    raw=np.memmap(ROOT/'data/extra4_shank0_float32.bin',dtype='<f4',mode='r',shape=(3000000,512))
    src=ROOT/'results/extra4_shank0/w7b-exclude248-01/kilosort4'
    t=np.load(src/'spike_times.npy').ravel();cl=np.load(src/'spike_clusters.npy').ravel()
    flags=np.load(ROOT/'results/extra4_shank0/w11-exposure-review01/event_annotations.npz')
    holds={int(r['cluster_id']) for r in rows(ROOT/'docs/reviews/2026-12-02-hr1-held-review-plan.csv') if r['shank']=='0'}
    metrics=rows(report/'unit_metrics.csv');assert {int(r['cluster_id']) for r in metrics}==holds
    total=0;expected_intervals=set();quarter_rows=rows(report/'quarters.csv')
    def read(ids,ch):
        # Independent contiguous per-event, per-channel reads (not indexed gather).
        a=[]
        for i in ids:
            w=np.column_stack([np.array(raw[int(t[i])-100:int(t[i])+101,int(c)]) for c in ch])*1e6
            w-=np.median(w[:70],axis=0);a.append(w)
        return np.array(a)
    for row in metrics:
        cid=int(row['cluster_id']);z=np.load(report/f'unit_{cid}.npz');ids=np.flatnonzero(cl==cid);ids=ids[np.argsort(t[ids],kind='stable')]
        np.testing.assert_array_equal(ids,z['event_indices']);assert int(row['events'])==len(ids)
        full=ids[(t[ids]>=100)&(t[ids]<2999900)];np.testing.assert_array_equal(full,z['complete_events'])
        w=read(full,z['channels']);total+=len(w)
        np.testing.assert_array_equal(w.mean(0),z['reference']);np.testing.assert_array_equal(np.ptp(w[:,80:141,0],axis=1),z['raw_ptp'])
        np.testing.assert_array_equal(np.std(w[:,:70,0],axis=1),z['background_std'])
        for q in range(4):
            mask=t[full]//750000==q;mean=w[mask].mean(0) if mask.any() else np.full_like(z['reference'],np.nan)
            np.testing.assert_array_equal(mean,z['quarter_means'][q]);qr=next(x for x in quarter_rows if int(x['cluster_id'])==cid and int(x['quarter'])==q+1)
            assert int(qr['original_events'])==sum(t[ids]//750000==q)
        for a,b in zip(ids[:-1],ids[1:]):
            if t[b]-t[a]<20:expected_intervals.add((cid,int(a),int(b)))
        for field,flag in [('peak_guard_events','peak_guard'),('broad_warning_events','broad_warning')]:assert int(row[field])==int(flags[flag][ids].sum())
    exceptions=rows(report/'short_intervals.csv');assert {(int(r['cluster_id']),int(r['event_a']),int(r['event_b'])) for r in exceptions}==expected_intervals
    for r in exceptions:
        cid=int(r['cluster_id']);z=np.load(report/f'unit_{cid}.npz');a,b=int(r['event_a']),int(r['event_b']);ch=list(map(int,r['channels'].split(';')))
        start=max(0,int(t[a])-100);stop=min(3000000,int(t[b])+101);w=np.column_stack([np.array(raw[start:stop,c]) for c in ch])*1e6
        if start==t[a]-100 and stop==t[b]+101:w-=np.median(w[:70],axis=0)
        np.testing.assert_array_equal(w,z[f"exception_{r['exception_id']}"]);assert int(r['lag_samples'])==t[b]-t[a]
    subgroup_windows=0
    for cid in [12,29,31,40,45]:
        old=np.load(ROOT/f'results/extra4_shank0/w10-population-review01/population_{cid}.npz');z=np.load(report/f'population_{cid}.npz')
        for g in old['groups']:
            ids=old[f'group_{g}_events'];ids=ids[(t[ids]>=100)&(t[ids]<2999900)]
            np.testing.assert_array_equal(ids,z[f'g{g}_ids']);w=read(ids,z['channels']);subgroup_windows+=len(w)
            np.testing.assert_array_equal(w.mean(0),z[f'g{g}_mean'])
            for q in range(4):
                mask=t[ids]//750000==q;mean=w[mask].mean(0) if mask.any() else np.full_like(z[f'g{g}_mean'],np.nan)
                np.testing.assert_array_equal(mean,z[f'g{g}_q{q}_mean'])
    cross=rows(report/'cross43_44.csv');z=np.load(report/'cross43_44.npz')
    ia=np.flatnonzero(cl==43);ib=np.flatnonzero(cl==44)
    pairs={(int(a),int(b)) for a in ia for b in ib if abs(int(t[a])-int(t[b]))<=2}
    assert {(int(r['event43']),int(r['event44'])) for r in cross}==pairs
    for r in cross:
        a,b=int(r['event43']),int(r['event44']);start=int(min(t[a],t[b]))-100;stop=int(max(t[a],t[b]))+101
        assert start>=0 and stop<=3000000
        w=np.column_stack([np.array(raw[start:stop,int(c)]) for c in z['channels']])*1e6;w-=np.median(w[:70],axis=0)
        np.testing.assert_array_equal(w,z[f"pair_{r['pair_index']}"])
    assert sha(ROOT/'data/extra4_shank0_float32.bin')==RAW_SHA
    checks=dict(state='passed',held_clusters=38,raw_windows=total,subgroup_raw_windows=subgroup_windows,short_interval_windows=len(exceptions),cross_pair_windows=len(cross),original_event_ids_verified=True,binary_sha256_verified=True,source_manifests_unchanged=True,scientific_acceptance=False)
    out.mkdir();(out/'checks.json').write_text(json.dumps(checks,indent=2));print(json.dumps(checks,indent=2))
if __name__=='__main__':main()
