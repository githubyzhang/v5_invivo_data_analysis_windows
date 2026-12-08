"""Replay event accounting, native saved features and raw-HDF5 waveform samples."""
import csv,json,re
from pathlib import Path
import numpy as np
import h5py
from kilosort.CCG import refract
from run_sorting import ROOT,read,save,sha,verify_manifest
from review_cp4_native import OUT

def main():
    summary=read(OUT/'summary.json');p=ROOT/'results/extra4_shank0/cp2-native-int16-01/kilosort4'
    t=np.load(p/'spike_times.npy').ravel();cl=np.load(p/'spike_clusters.npy').ravel()
    good,R=refract(cl,t/10000);rows=list(csv.DictReader((OUT/'cluster_metrics.csv').open()));shorts=list(csv.DictReader((OUT/'short_intervals.csv').open()));count=0
    for r in rows:
        k=int(r['cluster']);tt=t[cl==k];assert len(tt)==int(r['events']);assert bool(good[k])==(r['label']=='good')
        if r['R']:np.testing.assert_allclose(float(r['R']),R[k],rtol=1e-12)
        ii=np.flatnonzero(np.diff(tt)<20);actual=[(int(x['sample_a']),int(x['sample_b'])) for x in shorts if int(x['cluster'])==k]
        assert actual==[(int(tt[i]),int(tt[i+1])) for i in ii]
    assert len(shorts)==119 and len(rows)==12
    sub=list(csv.DictReader((OUT/'subgroups.csv').open()));mapping={'c3_changed':[3],'c47_subgroups':[47],'tip_c0_c1_c2_c3':[0,1,2,3],'c18_c20_split':[18,20],'c21_subgroups':[21],'c48_subgroups':[48],'c10_changed':[10],'c19_changed':[19],'c30_changed':[30]}
    with h5py.File('C:/DATA/cnea_data/invivo/26-11-06/0192/extra_4.h5','r') as h:
        for g in summary['groups']:
            z=np.load(OUT/f'{g}.npz');alltimes=[]
            for j,name in enumerate(z['names']):
                tt=z[f'g{j}_times'];rr=next(x for x in sub if x['group']==g and x['subgroup']==name);assert len(tt)==int(rr['events'])
                if name!='old1_lost':alltimes.extend(tt)
                for i in np.unique(np.linspace(0,len(tt)-1,min(3,len(tt))).astype(int)):
                    s=int(tt[i]);w=np.stack([h['signals'][int(ch),s-100:s+101] for ch in z['source_channels']],axis=1).astype('f4')*np.float32(-.6103515625);w-=np.median(w[:70],axis=0)
                    np.testing.assert_array_equal(w[80:141].reshape(-1),z[f'g{j}_raw_features'][i]);np.testing.assert_equal(np.ptp(w[80:141,0]),z[f'g{j}_ptp'][i]);count+=1
            expected=t[np.isin(cl,mapping[g])];expected=expected[(expected>=100)&(expected<2999900)]
            np.testing.assert_array_equal(np.sort(alltimes),np.sort(expected))
    z=np.load(OUT/'c47_saved_pc.npz');idx=np.flatnonzero(cl==47);np.testing.assert_array_equal(z['event_indices'],idx)
    np.testing.assert_array_equal(z['features'],np.load(p/'pc_features.npy')[idx].reshape(len(idx),-1))
    cm=np.load(p/'channel_map.npy').ravel();ind=np.load(p/'pc_feature_ind.npy');src=np.array(read(ROOT/'data/conversion-v2-extra4-01/kilosort-int16/export.json')['contract']['bundles'][0]['source_channel_indices'])
    np.testing.assert_array_equal(z['physical_sources'],src[cm[ind[47]]]);assert 1921 not in z['physical_sources']
    for r in ['w7b-exclude248-01','cp2-native-int16-01']:verify_manifest(ROOT/'results/extra4_shank0'/r/'output-manifest.json')
    assert sha(ROOT/'data/conversion-v2-extra4-01/kilosort-int16/shank-1.bin')==summary['raw_hash_unchanged']
    proposals=list(csv.DictReader((OUT/'proposals.csv').open()));assert sorted(int(x['cluster']) for x in proposals)==summary['targets'];assert all(x['adoption']=='not_adopted' for x in proposals)
    save(OUT/'validation.json',dict(state='passed',cluster_labels_and_R_replayed_with_installed_refract=12,short_interval_pairs_replayed=119,group_event_accounting_checks=9,raw_HDF5_independent_event_feature_replays=count,saved_PC_values_and_physical_channel_mapping_verified=True,input_and_both_sort_manifests_unchanged=True,proposal_rows=12,script_sha256=sha(Path(__file__))))
    save(OUT/'manifest.json',dict(files=[dict(path=f.name,bytes=f.stat().st_size,sha256=sha(f)) for f in sorted(OUT.iterdir()) if f.is_file() and f.name!='manifest.json']))
    for ref in re.findall(r'(?:href|src)="([^"]+)"',(OUT/'index.html').read_text(encoding='utf-8')):
        if not ref.startswith('#'):assert (OUT/ref.split('#')[0]).exists(),ref
    scripts=['review_cp4_native.py','report_cp4_native.py','validate_cp4_native.py']
    save(ROOT/'configs/extra4_cp4_focused_review.v1.json',dict(date='2026-12-08',state='review_complete_no_adoption',report=OUT.relative_to(ROOT).as_posix()+'/index.html',native_run='cp2-native-int16-01',historical_run='w7b-exclude248-01',targets=summary['targets'],proposals='docs/reviews/2026-12-08-cp4-native-proposals.csv',proposal_sha256=sha(ROOT/'docs/reviews/2026-12-08-cp4-native-proposals.csv'),manifest_sha256=sha(OUT/'manifest.json'),validation=read(OUT/'validation.json'),scripts_sha256={f:sha(ROOT/'scripts'/f) for f in scripts},next_proposed='Bounded native C47 split assessment, C18/C20 merge assessment and C3 short-event attribution before subset proposal; no intervention adopted.'))
    print(json.dumps(read(OUT/'validation.json'),indent=2))
if __name__=='__main__':main()
