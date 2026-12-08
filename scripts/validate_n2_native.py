"""Independent production evidence replay against raw HDF5 and sorter outputs."""
import csv
import numpy as np,h5py,torch
from kilosort.CCG import refract
from kilosort.io import load_ops
from review_n2_native import OUT,RUN,ROOT,read,save,sha,verify_manifest
from native_production import FS

def main():
    verify_manifest(RUN/'output-manifest.json');c=read(RUN/'config.json');p=RUN/'kilosort4'
    t=np.load(p/'spike_times.npy').ravel();cl=np.load(p/'spike_clusters.npy').ravel();cmap=np.load(p/'channel_map.npy').ravel()
    ops=load_ops(p/'ops.npy',device=torch.device('cpu'));assert ops['settings']['fs']==FS and c['physical_fs_hz']==FS
    np.testing.assert_array_equal(cmap,np.delete(np.arange(512),481))
    rows=list(csv.DictReader((OUT/'clusters.csv').open()));assert len(rows)==56 and sum(int(r['events']) for r in rows)==len(t)==39325
    good,R=refract(cl,t/FS);checks=0
    rawpath=read(ROOT/c['export_metadata_path'])['contract']['source']
    with h5py.File(rawpath,'r') as h:
        for r in rows:
            k=int(r['cluster']);tt=t[cl==k];z=np.load(OUT/f'unit_{k}.npz')
            assert (r['auto_label']=='good')==bool(good[k]);assert int(r['short_isi_2ms'])==sum(np.diff(tt)*1000<2*FS)
            if r['R']:np.testing.assert_allclose(float(r['R']),R[k],rtol=1e-12)
            assert int(r['complete_events'])==sum((tt>=100)&(tt<3000000-100))
            np.testing.assert_allclose(z['waves'].mean(0,dtype='f8'),z['mean'],atol=1e-10,rtol=0) if len(z['waves']) else None
            for i in np.unique(np.linspace(0,len(z['sample_indices'])-1,min(2,len(z['sample_indices']))).astype(int)):
                a=int(z['sample_indices'][i]);w=np.stack([h['signals'][int(ch),a-100:a+101] for ch in z['source_channels']],axis=1).astype('f4')*np.float32(-.6103515625);w-=np.median(w[:70],axis=0)
                np.testing.assert_array_equal(w,z['waves'][i]);checks+=1
            assert all(x in set(tt.tolist()) for x in z['sample_indices'])
    # All reported within-run cross-pair counts independently by bounded search.
    pairrows=list(csv.DictReader((OUT/'pair_metrics.csv').open()))
    for r in pairrows:
        a=t[cl==int(r['a'])];b=t[cl==int(r['b'])];two=0;short=0
        for v in a:
            two+=np.searchsorted(b,v+2,side='right')-np.searchsorted(b,v-2,side='left')
            short+=np.searchsorted(b,v+20,side='right')-np.searchsorted(b,v-20,side='left')
        assert two==int(r['cross_abs_le2']) and short==int(r['cross_abs_lt2ms'])
    # Corrected sample-domain guard membership, not old detector timestamps.
    guards=np.load(ROOT/'results/extra4/n1-production-preflight01/shank0_quality.npz');g=guards['guard_source_start_stop'];core=guards['shared_core']
    for r in rows:
        tt=t[cl==int(r['cluster'])];assert int(r['core_events'])==int(core[tt].sum())
        if r['raw_peak_source']:
            spans=g[g[:,0]==int(r['raw_peak_source']),1:];expected=np.array([any(a<=x<b for a,b in spans) for x in tt]);assert expected.sum()==int(r['peak_guard_events'])
    assert sha(ROOT/c['binary_path'])==c['pinned_files'][c['binary_path']]
    for r in ['w7b-exclude248-01','cp2-native-int16-01']:verify_manifest(ROOT/'results/extra4_shank0'/r/'output-manifest.json')
    save(OUT/'validation.json',dict(state='passed',all_clusters_accounted=56,all_events_accounted=39325,labels_R_and_physical_ISI_replayed=56,independent_raw_HDF5_windows=checks,
        independent_pair_counts=len(pairrows),core_and_peak_guard_membership_replayed=56,sorter_fs=FS,source1921_excluded_native481=True,original_and_comparison_run_manifests_verified=True,
        native_binary_hash_unchanged=True,script_sha256=sha(__file__)))
    print(read(OUT/'validation.json'))

if __name__=='__main__':main()
