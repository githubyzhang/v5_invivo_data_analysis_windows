"""Independent pair-report accounting, timing and source integrity checks."""
from pathlib import Path
import json,csv
import numpy as np
from review_pilot_round1 import sha
from review_pair_spatial_maps import RUNS
ROOT=Path(__file__).resolve().parents[1]
def main():
    out=ROOT/'results/extra4/pair-decisions01';d=json.loads((out/'evidence.json').read_text())
    for name,digest in json.loads((out/'manifest.json').read_text()).items():assert sha(out/name)==digest
    for name,digest in d['source_pins'].items():assert sha(ROOT/name)==digest,name
    pairs=d['pairs'];units=d['units'];assert len({p['id'] for p in pairs})==113 and len({u['id'] for u in units})==133
    original=list(csv.DictReader((ROOT/'results/extra4/pair-spatial-review03/pairs.csv').open()))
    assert {(p['shank'],p['a'],p['b']) for p in pairs}=={(int(p['shank']),int(p['cluster_a']),int(p['cluster_b'])) for p in original}
    ledger={(int(r['shank']),int(r['cluster_id'])):r for r in csv.DictReader((ROOT/'docs/reviews/2026-11-24-w17-four-shank-ledger.csv').open())}
    for u in units:
        assert u['current']==ledger[u['shank'],u['cluster_id']]['disposition']
        for p in u['evidence']:assert (out/p).exists(),p
    holds={(s,c) for (s,c),u in ledger.items() if u['disposition']=='hold_deferred'}
    covered={(u['shank'],u['cluster_id']) for u in units if u['current']=='hold_deferred'}
    other={(u['shank'],u['cluster_id']) for u in d['other_holds']}
    assert not covered&other and covered|other==holds and len(holds)==89
    for s,run in enumerate(RUNS):
        base=ROOT/f'results/extra4_shank{s}/{run}/kilosort4';t=np.load(base/'spike_times.npy').ravel();c=np.load(base/'spike_clusters.npy').ravel()
        for p in pairs:
            if p['shank']!=s:continue
            a=np.sort(t[c==p['a']].astype(np.int64));b=np.sort(t[c==p['b']].astype(np.int64))
            diff=(b[None,:]-a[:,None]).ravel();lags=diff[np.abs(diff)<=500]
            hist,_=np.histogram(lags,bins=np.arange(-505,506,10));assert hist.tolist()==p['ccg']
            assert int((np.abs(diff)<=2).sum())==p['near_pairs'] and int((np.abs(diff)<20).sum())==p['short_cross_pairs']
            union=sorted(a.tolist()+b.tolist());assert sum(y-x<20 for x,y in zip(union,union[1:]))==p['union_short_intervals']
            assert p['events_a']==len(a) and p['events_b']==len(b)
            for path in [p['spatial']]+p['prior']:assert (out/path).exists(),path
    result=dict(status='passed',pairs=113,units=133,paired_holds=len(covered),other_holds=len(other),all_histograms_and_near_counts='brute-force reproduced',source_hashes='unchanged',report_manifest_sha256=sha(out/'manifest.json'))
    p=ROOT/'results/extra4/pair-decisions-validation01.json';assert not p.exists();p.write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
