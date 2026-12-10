"""Independent native raw replay and official classification replay for N3."""
from pathlib import Path
import json,csv
import numpy as np
from scipy.signal import detrend
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import bombcell as bc
R=Path(__file__).resolve().parents[1];O=R/'results/extra4_shank1/n3-bombcell01';D=O/'validation';D.mkdir(exist_ok=False)
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def save(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
p=read(O/'parameters-resolved.json');q={k:np.array(v) for k,v in read(O/'metrics.json').items()};labels=read(O/'labels.json')['labels']
ks=O/'input-sort-copy';run=R/'results/extra4_shank1/n3-signed-scale-01/kilosort4'
t=np.load(ks/'spike_times.npy').ravel();cl=np.load(ks/'spike_clusters.npy').ravel();cm=np.load(ks/'channel_map.npy').ravel();tw=np.load(ks/'templates.npy')@np.load(ks/'whitening_mat_inv.npy');rawmeans=np.load(O/'official/templates._bc_rawWaveforms.npy')
for name in ['spike_times','spike_clusters','templates','channel_map','channel_positions']:assert np.array_equal(np.load(ks/(name+'.npy')),np.load(run/(name+'.npy')))
np.testing.assert_array_equal(cm,np.arange(512));_,replay=bc.get_quality_unit_type(p,q);assert list(replay)==labels
raw=np.memmap(R/'data/conversion-v2-extra4-01/kilosort-int16/shank-2.bin',mode='r',dtype='<i2',shape=(3000000,512));rr=[];plotted=[]
for k in range(33):
    tt=t[cl==k];n=len(tt);tt=tt[(tt>20)&(tt<3000000-41)];tt=tt[np.linspace(0,len(tt)-1,100,dtype=int)] if len(tt)>100 else tt
    ch=int(q['maxChannels'][k]);r=None
    if len(tt):
        w=np.stack([raw[int(x)-21:int(x)+40,cm[ch]] for x in tt]).astype(float);w=detrend(w,axis=1);m=w.mean(0);m-=m[:10].mean()
        np.testing.assert_allclose(m,rawmeans[k,ch],atol=1e-8,rtol=0)
        r=float(np.corrcoef(tw[k,:,ch],m*-.6103515625)[0,1])
        if n>=50:
            noise=np.median(np.abs(w[:,:10].mean(0)-np.median(w[:,:10].mean(0))));snr=np.max(np.abs(m))/noise
            np.testing.assert_allclose(snr,q['signalToNoiseRatio'][k],rtol=1e-8)
            np.testing.assert_allclose(np.ptp(m*-.6103515625),q['rawAmplitude'][k],rtol=1e-8)
            assert r>0;plotted.append((k,m*-.6103515625,tw[k,:,ch]))
    rr.append(dict(cluster=k,events=n,label=labels[k],raw_mean_replayed=bool(len(tt)),shape_raw_correlation=r,metrics_replayed=bool(n>=50)))
with (D/'raw-replay.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
fig,axes=plt.subplots(5,2,figsize=(13,14),layout='constrained')
for ax,(k,m,temp) in zip(axes.ravel(),plotted):
    x=np.arange(-20,41)/10.08;ax.plot(x,m/max(abs(m)),label='calibrated raw');ax.plot(x,temp/max(abs(temp)),label='unwhitened template')
    ax.set(title=f'C{k} {labels[k]}: peaks={q["nPeaks"][k]}, troughs={q["nTroughs"][k]}',xlabel='ms; normalized amplitude');ax.legend(fontsize=8)
fig.savefig(D/'polarity-shape.png',dpi=120);plt.close(fig)
save(D/'validation.json',dict(state='passed',clusters=33,events=11365,raw_means_replayed=sum(r['raw_mean_replayed'] for r in rr),metrics_replayed=len(plotted),classifications_replayed=True,templates_copied_without_sign_change=True,all_metric_eligible_raw_template_correlations_positive=True,parameters_equal_shank0_scientific_defaults=all(p.get(k)==v for k,v in read(R/'results/extra4_shank0/n2-bombcell02/parameters-resolved.json').items() if k in ['minAmplitude','minSNR','maxRPVviolations','confidenceLevel','minWvDuration','maxWvDuration','minNumSpikes','ephys_sample_rate','gain_to_uV','computeSpatialDecay','removeDuplicateSpikes'])))
print((D/'validation.json').read_text())
