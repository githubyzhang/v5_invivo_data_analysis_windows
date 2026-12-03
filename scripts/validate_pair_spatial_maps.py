"""Independent raw readback and coverage checks for the spatial supplement."""
import csv,json,re
from pathlib import Path
import numpy as np
from review_pilot_round1 import sha
from review_pair_spatial_maps import ROOT,OUT,RUNS,FOLDERS

def main():
    checks=OUT.parent/'pair-spatial-validation01.json'
    assert not checks.exists()
    for name,digest in json.loads((OUT/'manifest.json').read_text()).items():
        assert sha(OUT/name)==digest,name
    expected=set()
    for s,folders in enumerate(FOLDERS):
        for folder in folders:
            for p in (ROOT/f'results/extra4_shank{s}'/folder).glob('*.npz'):
                m=re.fullmatch(r'(?:pair|overlap)_(\d+)_(\d+)\.npz',p.name)
                if m:expected.add((s,*sorted(map(int,m.groups()))))
    pairs=list(csv.DictReader((OUT/'pairs.csv').open()))
    assert expected=={tuple(int(r[k]) for k in ['shank','cluster_a','cluster_b']) for r in pairs}
    counts=0;units=0
    for s,run in enumerate(RUNS):
        src=ROOT/f'results/extra4_shank{s}'/run
        binary=ROOT/('data/extra4_shank0_float32.bin' if s==0 else json.loads((src/'config.json').read_text())['binary_path'])
        raw=np.memmap(binary,mode='r',dtype='<f4',shape=(3000000,512))
        times=np.load(src/'kilosort4/spike_times.npy').ravel();labels=np.load(src/'kilosort4/spike_clusters.npy').ravel()
        channels=np.load(src/'kilosort4/channel_map.npy').ravel();positions=np.load(src/'kilosort4/channel_positions.npy')
        for p in OUT.glob(f's{s}_c*.npz'):
            cid=int(p.stem.split('_c')[1]);d=np.load(p);units+=1
            assert np.array_equal(d['channels'],channels) and np.array_equal(d['positions'],positions)
            for q in range(-1,4):
                ids=d['selected' if q==-1 else f'q{q}_selected']
                eligible=np.flatnonzero((labels==cid)&(times>=100)&(times<2999900))
                eligible=eligible[np.argsort(times[eligible],kind='stable')]
                if q>=0:eligible=eligible[times[eligible]//750000==q]
                limit=128 if q==-1 else 32
                expected_ids=eligible if len(eligible)<=limit else eligible[np.linspace(0,len(eligible)-1,limit,dtype=int)]
                assert np.array_equal(ids,expected_ids),(p,q)
                expected_mean=d['mean' if q==-1 else 'quarter_means'] if q==-1 else d['quarter_means'][q]
                if not len(ids):assert np.isnan(expected_mean).all();continue
                # Independent channel-wise extraction of each contiguous event window.
                total=np.zeros((201,len(channels)),np.float32)
                for i in ids:
                    x=np.stack([raw[int(times[i])-100:int(times[i])+101,int(c)] for c in channels],axis=1).copy()*np.float32(1e6)
                    x-=np.median(x[:70],axis=0)
                    total+=x
                mean=total/len(ids);counts+=len(ids)
                np.testing.assert_allclose(mean,expected_mean,rtol=2e-5,atol=2e-5)
                amplitude=d['amplitude'] if q==-1 else d['quarter_amplitude'][q]
                np.testing.assert_allclose(np.max(mean[80:141],axis=0)-np.min(mean[80:141],axis=0),amplitude,rtol=2e-5,atol=2e-5)
    for r in pairs:
        assert (OUT/r['figure']).exists()
        for p in r['prior_evidence'].split(';'):assert (ROOT/p).exists()
        a=np.load(OUT/f"s{r['shank']}_c{r['cluster_a']}.npz")
        b=np.load(OUT/f"s{r['shank']}_c{r['cluster_b']}.npz")
        if len(a['selected']) and len(b['selected']):
            pa=int(np.argmax(a['amplitude']));pb=int(np.argmax(b['amplitude']))
            assert int(r['peak_binary_a'])==a['channels'][pa]
            assert int(r['peak_binary_b'])==b['channels'][pb]
            assert np.isclose(float(r['peak_separation_um']),np.linalg.norm(a['positions'][pa]-b['positions'][pb]))
    checks.write_text(json.dumps(dict(status='passed',pairs=len(pairs),units=units,raw_windows_including_pooled_quarter_reuse=counts,report_manifest_sha256=sha(OUT/'manifest.json')),indent=2))
    print(checks.read_text())
if __name__=='__main__':main()
