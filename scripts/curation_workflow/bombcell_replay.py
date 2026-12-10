"""Run inside pinned Bombcell environment; independently replay raw means and labels."""
from pathlib import Path
import argparse, json
import numpy as np
from scipy.signal import detrend
import bombcell as bc

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--config',required=True);ap.add_argument('--output',required=True);a=ap.parse_args()
    root=Path(__file__).resolve().parents[2];read=lambda p:json.loads(p.read_text())
    config=read(Path(a.config));run=root/config['run'];out=Path(a.output)
    if out.exists(): raise ValueError('Fresh replay output required')
    if bc.__version__!='0.94': raise ValueError('Revalidate changed Bombcell version')
    folder=root/config['bombcell'];p=read(folder/'parameters-resolved.json');q={k:np.array(v) for k,v in read(folder/'metrics.json').items()}
    saved=read(folder/'labels.json');codes,labels=bc.get_quality_unit_type(p,q)
    np.testing.assert_array_equal(labels,saved['labels']);np.testing.assert_array_equal(codes,saved['codes'])
    ks=folder/'input-sort-copy'
    for name in ['spike_times','spike_clusters','templates','channel_map','channel_positions']:
        np.testing.assert_array_equal(np.load(ks/(name+'.npy')),np.load(run/'kilosort4'/(name+'.npy')))
    cfg=read(run/'config.json');N=cfg['samples'];raw=np.memmap(root/cfg['binary_path'],mode='r',dtype='<i2',shape=(N,512))
    t=np.load(ks/'spike_times.npy').ravel();cl=np.load(ks/'spike_clusters.npy').ravel();cm=np.load(ks/'channel_map.npy').ravel()
    means=np.load(folder/'official/templates._bc_rawWaveforms.npy');replayed=amplitudes=0
    for k in saved['cluster_ids']:
        tt=t[cl==k];n=len(tt);tt=tt[(tt>20)&(tt<N-41)]
        if not len(tt): continue
        if len(tt)>100: tt=tt[np.linspace(0,len(tt)-1,100,dtype=int)]
        ch=int(q['maxChannels'][k]);w=np.stack([raw[int(x)-21:int(x)+40,cm[ch]] for x in tt]).astype(float)
        w=detrend(w,axis=1);m=w.mean(0);m-=m[:10].mean()
        np.testing.assert_allclose(m,means[k,ch],rtol=0,atol=1e-8);replayed+=1
        # Bombcell 0.94 skips metric computation below 50 events, independently of minNumSpikes classification threshold.
        if n>=50:
            np.testing.assert_allclose(np.ptp(m*p['gain_to_uV']),q['rawAmplitude'][k],rtol=1e-8)
            noise=np.median(np.abs(w[:,:10].mean(0)-np.median(w[:,:10].mean(0))))
            np.testing.assert_allclose(np.max(np.abs(m))/noise,q['signalToNoiseRatio'][k],rtol=1e-8);amplitudes+=1
    out.write_text(json.dumps(dict(state='passed',classifications=len(labels),raw_means=replayed,amplitude_and_snr=amplitudes,template_sign_matches_selected_run=True),indent=2)+'\n')

if __name__=='__main__': main()
