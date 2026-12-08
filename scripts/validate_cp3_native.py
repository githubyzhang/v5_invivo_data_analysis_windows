"""Independent matching tests, ledger accounting, waveform replay and subgroup check."""
import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from run_sorting import ROOT,read,save,sha,verify_manifest
from compare_sorting_runs import matches
OUT=ROOT/'results/extra4_shank0/cp3-comparison02'
def main():
    rng=np.random.default_rng(52)
    for _ in range(100):
        a=np.sort(rng.integers(0,30,8));b=np.sort(rng.integers(0,30,9));tol=int(rng.integers(0,4));dp=np.zeros((len(a)+1,len(b)+1),int)
        for i in range(1,len(a)+1):
            for j in range(1,len(b)+1):dp[i,j]=max(dp[i-1,j],dp[i,j-1],dp[i-1,j-1]+1 if abs(a[i-1]-b[j-1])<=tol else 0)
        m=matches(a,b,tol);assert len(m)==dp[-1,-1];assert len(np.unique(m[:,0]))==len(m) and len(np.unique(m[:,1]))==len(m)
    rows=list(csv.DictReader((OUT/'clusters.csv').open()));pairs=list(csv.DictReader((OUT/'all_pairs.csv').open()));cor=list(csv.DictReader((OUT/'correspondence.csv').open()))
    assert len(rows)==117 and len(pairs)==3422 and len(cor)==117
    for name,n,total in [('old',58,38687),('native',59,39556)]:
        rr=[r for r in rows if r['run']==name];assert len(rr)==n and sum(int(r['events']) for r in rr)==total
    for r in pairs:
        counts=[int(r[k]) for k in ['matched_exact','matched_1','matched_2','matched_3']];assert counts==sorted(counts) and counts[-1]<=min(int(r['old_events']),int(r['native_events']))
    raw=np.memmap(ROOT/'data/conversion-v2-extra4-01/kilosort-int16/shank-1.bin',dtype='<i2',mode='r',shape=(3000000,512))
    sels=list(csv.DictReader((OUT/'waveform_selections.csv').open()))
    for name,k in [('old',1),('old',47),('native',47)]:
        tt=[int(r['sample']) for r in sels if r['run']==name and int(r['cluster'])==k];acc=np.zeros((201,512))
        for t in tt:
            x=np.array(raw[t-100:t+101],dtype='f4')*np.float32(-.6103515625);x-=np.median(x[:70],axis=0);acc+=x
        means=np.load(OUT/f'{name}_means.npz');np.testing.assert_allclose(acc/len(tt),means['means'][means['ids'].tolist().index(k)],rtol=0,atol=1e-10)
    def load(folder):
        p=ROOT/'results/extra4_shank0'/folder/'kilosort4';t=np.load(p/'spike_times.npy').ravel();c=np.load(p/'spike_clusters.npy').ravel();return {int(k):t[c==k] for k in np.unique(c)}
    old=load('w7b-exclude248-01');new=load('cp2-native-int16-01');t=new[47]
    m46=matches(old[46],t,2);m47=matches(old[47],t,2);a=set(map(int,m46[:,1]));b=set(map(int,m47[:,1]));allidx=set(range(len(t)))
    groups={'old46_only':sorted(a-b),'old47_only':sorted(b-a),'both':sorted(a&b),'neither':sorted(allidx-a-b)}
    save(OUT/'native47_subgroups.json',dict(native_cluster=47,events=len(t),counts={k:len(v) for k,v in groups.items()},native_event_indices=groups,definition='Native C47 events matched within2 samples to historical C46/C47; pair-local match sets intersected explicitly. Event indices refer to the sorted C47 vector. Diagnostic membership, not ground-truth identity.'))
    geometry=np.load(OUT/'old_means.npz');pos=geometry['positions_um'];src=geometry['source_channels'];peak=int(np.flatnonzero(src==1286)[0]);active=np.delete(np.arange(512),481);near=active[np.argsort(np.linalg.norm(pos[active]-pos[peak],axis=1))[:8]]
    fig,ax=plt.subplots(1,2,figsize=(12,5),layout='constrained');payload={}
    for label,ii in groups.items():
        if not ii:continue
        tt=t[ii];tt=tt[(tt>=100)&(tt<2999900)];tt=tt[np.unique(np.linspace(0,len(tt)-1,min(128,len(tt))).astype(int))]
        w=np.asarray(raw[tt[:,None]+np.arange(-100,101)],dtype='f4')*np.float32(-.6103515625);w-=np.median(w[:,:70],axis=1)[:,None,:];mean=w.mean(0);payload[label]=mean
        ax[0].plot(np.arange(-20,41)/10080*1000,mean[80:141,peak],label=f'{label}: {len(ii)} events')
        ax[1].plot(src[near],np.ptp(mean[80:141,near],axis=0),'o',label=label)
    ax[0].set(xlabel='Physical ms',ylabel='Input µV',title='Native C47: timing-defined subgroups on source1286');ax[0].legend(fontsize=8)
    ax[1].set(xlabel='Source electrode ID (not spatial distance)',ylabel='Raw peak-to-peak µV',title='Eight neighboring electrodes');ax[1].legend(fontsize=8);fig.savefig(OUT/'native47-subgroups.png',dpi=140);plt.close(fig);np.savez_compressed(OUT/'native47_subgroup_means.npz',**payload)
    for folder in ['w7b-exclude248-01','cp2-native-int16-01']:verify_manifest(ROOT/'results/extra4_shank0'/folder/'output-manifest.json')
    summary=read(OUT/'summary.json');assert sha(ROOT/'data/conversion-v2-extra4-01/kilosort-int16/shank-1.bin')==summary['binary_sha256']
    save(OUT/'validation.json',dict(random_matching_cases_vs_independent_dynamic_program=100,all_117_clusters_accounted=True,all_3422_pair_counts_bounded_and_monotone=True,independent_raw_mean_replays=3,input_and_both_sort_output_hashes_unchanged=True,native47_subgroups={k:len(v) for k,v in groups.items()},script_sha256=sha(Path(__file__))))
    print({k:len(v) for k,v in groups.items()})
if __name__=='__main__':main()
