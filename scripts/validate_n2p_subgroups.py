"""Independent membership/timing and raw HDF5 checks for exploratory subgroups."""
from pathlib import Path
import csv,json,hashlib
import numpy as np,h5py
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from investigate_n2p_subgroups import ROOT,RUN,OUT,TARGETS,FS,save

def main():
    dest=OUT/'independent-validation.json';assert not dest.exists()
    ks=RUN/'kilosort4';t=np.load(ks/'spike_times.npy').ravel();cl=np.load(ks/'spike_clusters.npy').ravel()
    metrics={(int(r['parent']),r['group']):r for r in csv.DictReader((OUT/'subgroup-metrics.csv').open())}
    guards=np.load(ROOT/'results/extra4/n1-production-preflight01/shank0_quality.npz')['guard_source_start_stop']
    cfg=json.loads((RUN/'config.json').read_text());raw=np.memmap(ROOT/cfg['binary_path'],dtype='<i2',mode='r',shape=(cfg['samples'],512))
    windows=0;event_count=0;warning_rows=[]
    with h5py.File('C:/DATA/cnea_data/invivo/26-11-06/0192/extra_4.h5','r') as f:
        ds=f['signals']
        for k in TARGETS:
            d=np.load(OUT/f'c{k}-evidence.npz');ii=d['indices'];lab=d['group'];tt=d['times'];chs=d['channels'];sources=d['source_ids']
            np.testing.assert_array_equal(ii,np.flatnonzero(cl==k));np.testing.assert_array_equal(tt,t[ii]);assert set(lab)=={0,1};event_count+=len(ii)
            for g in [0,1]:
                rr=metrics[k,'AB'[g]];gt=tt[lab==g];assert len(gt)==int(rr['events'])
                assert sum((b-a)<20.16 for a,b in zip(gt[:-1],gt[1:]))==int(rr['short_2ms'])
                idx=np.flatnonzero(lab==g)
                for j in idx[np.unique(np.linspace(0,len(idx)-1,4).astype(int))]:
                    sample=int(tt[j]);data=np.stack([ds[int(sources[ch]),sample-100:sample+101] for ch in chs[:3]],axis=1)
                    np.testing.assert_array_equal(data,raw[sample-100:sample+101][:,chs[:3]])
                    uv=data.astype('f4')*np.float32(-.6103515625);uv-=np.median(uv[:70],axis=0)
                    np.testing.assert_array_equal(uv,d['waves'][j,:,:3]);windows+=1
                if g==0 and k in [13,30,40]:
                    peak=int(rr['peak_binary'])
                    for _,a,b in guards[guards[:,0]==sources[peak]]:
                        for event in gt[(gt>=a)&(gt<b)]:warning_rows.append((k,int(event),peak,chs[:3],sources))
    if warning_rows:
        fig,ax=plt.subplots(len(warning_rows),1,figsize=(12,3*len(warning_rows)),squeeze=False,layout='constrained')
        for a,(k,event,peak,chs,sources) in zip(ax.ravel(),warning_rows):
            lo=event-100;hi=event+150;y=np.asarray(raw[lo:hi][:,chs],dtype='f4')*-.6103515625;y-=np.median(y[:50],axis=0)
            for j,ch in enumerate(chs):a.plot(np.arange(-100,150)/FS*1000,y[:,j]+200*j,label=f'src{sources[ch]}')
            a.axvline(0,c='red');a.set(title=f'C{k}A: peak-channel guard annotation at sample {event}',xlabel='ms',ylabel='input uV +200 offsets');a.legend()
        fig.savefig(OUT/'details/candidate-guards.png',dpi=120);plt.close(fig)
    # Count unique events as well as all-pair coincidences for the important C46B/C43 relation.
    d=np.load(OUT/'c46-evidence.npz');a=d['times'][d['group']==1];b=t[cl==43];pairs=[(int(x),int(y)) for x in a for y in b if abs(int(y)-int(x))<=2]
    assert len(pairs)==47
    save(dest,dict(state='passed',partition_events=event_count,raw_hdf5_windows_replayed=windows,channels_per_window=3,all_subgroup_short_intervals_replayed=True,C46B_C43_pairs=len(pairs),C46B_unique_events=len(set(x for x,y in pairs)),C43_unique_events=len(set(y for x,y in pairs)),candidate_guard_events=[dict(cluster=k,sample=e) for k,e,*_ in warning_rows],artifacts={p.relative_to(OUT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.rglob('*') if p.is_file()},no_adoption=True))
    print('PASS',event_count,'events;',windows,'raw HDF5 windows; C46B/C43 unique',len(set(x for x,y in pairs)),len(set(y for x,y in pairs)))

if __name__=='__main__':main()
