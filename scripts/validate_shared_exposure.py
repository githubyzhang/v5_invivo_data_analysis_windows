"""Independently verify shared-exposure masks, counts and saved raw-domain means."""
import argparse
import csv
import numpy as np
from curation_workflow.core import local, read, save, validate, sha
from run_sorting import verify_manifest


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config',required=True);p.add_argument('--report',required=True)
    p.add_argument('--output',required=True)
    a=p.parse_args();cfg=read(local(a.config));c,_=validate(cfg)
    dest=local(a.output)
    if dest.exists() or not dest.is_relative_to(local('results')):
        raise ValueError('Fresh project results file required')
    report=local(a.report);verify_manifest(report/'manifest.json')
    s=read(report/'summary.json');assert s['run_id']==c['run_id']
    n=c['samples'];pad=s['padding_samples'];assert type(pad) is int and pad>=0
    core=np.load(local(cfg['quality']))['shared_core'];i=np.arange(n)
    prefix=np.r_[0,np.cumsum(core,dtype=np.int64)]
    expanded=prefix[np.minimum(n,i+pad+1)]-prefix[np.maximum(0,i-pad)]>0
    interior=(i>=100)&(i<n-100)
    masks=dict(interior=interior,core=core&interior,shoulder=expanded&~core&interior,
               away=~expanded&interior,core_only_clear=~core&interior)
    saved=np.load(report/'domains.npz')
    for name,m in masks.items():np.testing.assert_array_equal(saved[name],m)
    for field,mask in [('core_intervals',core),('padded_intervals',expanded)]:
        reconstructed=np.zeros(n,bool)
        for lo,hi in s[field]:
            assert 0<=lo<hi<=n and not reconstructed[lo:hi].any()
            reconstructed[lo:hi]=True
        np.testing.assert_array_equal(reconstructed,mask)
        np.testing.assert_array_equal(saved[field],s[field])
    run=local(cfg['run']);t=np.load(run/'kilosort4/spike_times.npy').ravel()
    cl=np.load(run/'kilosort4/spike_clusters.npy').ravel()
    raw=np.memmap(local(c['binary_path']),mode='r',dtype='<i2',shape=(n,512))
    rows=list(csv.DictReader((report/'domains.csv').open()))
    assert len(rows)==len(np.unique(cl))*len(masks)
    assert len({(int(r['cluster']),r['domain']) for r in rows})==len(rows)
    count=0
    for k in np.unique(cl):
        unit=np.load(local(cfg['evidence'])/f'unit_{k}.npz');d=np.load(report/f'c{k}_domains.npz')
        np.testing.assert_array_equal(d['channels'],unit['binary_channels'])
        tt=t[cl==k]
        for name,mask in masks.items():
            r=next(r for r in rows if int(r['cluster'])==k and r['domain']==name)
            candidates=tt[mask[tt]]
            chosen=candidates[np.unique(np.linspace(0,len(candidates)-1,min(128,len(candidates))).astype(int))] if len(candidates) else candidates
            np.testing.assert_array_equal(d[name+'_samples'],chosen)
            assert int(r['events'])==len(candidates) and int(r['exposure_samples'])==int(mask.sum())
            np.testing.assert_allclose(float(r['seconds']),mask.sum()/10080,rtol=0,atol=1e-12)
            if mask.any():np.testing.assert_allclose(float(r['rate_hz']),len(candidates)*10080/mask.sum(),rtol=0,atol=1e-12)
            if len(chosen):
                w=np.stack([raw[int(x)-100:int(x)+101,d['channels']] for x in chosen]).astype('float32')
                w*=np.float32(-.6103515625);w-=np.median(w[:,:70],axis=1)[:,None,:]
                mean=w.mean(0)
                np.testing.assert_array_equal(mean,d[name+'_mean'])
                count+=len(chosen)
                if len(chosen)>1:
                    x=mean[80:141];y=unit['mean'][80:141]
                    x=(x-x.mean(0)).ravel();y=(y-y.mean(0)).ravel()
                    value=float(np.corrcoef(x,y)[0,1])
                    np.testing.assert_allclose(float(r['centered_r_to_full']),value,rtol=0,atol=1e-12)
            else:assert np.isnan(d[name+'_mean']).all()
    for name,mask in masks.items():
        assert s['domain_samples'][name]==int(mask.sum()) and s['domain_events'][name]==int(mask[t].sum())
    validate(cfg)
    save(dest,dict(state='passed',clusters=len(np.unique(cl)),domains=len(masks),raw_windows_replayed=count,
                   expanded_mask_method='Direct per-sample prefix-sum membership, independent of interval merging',
                   report_manifest_sha256=sha(report/'manifest.json'),script_sha256=sha(local('scripts/validate_shared_exposure.py')),
                   scientific_acceptance=False))
    print('PASS',dest)


if __name__=='__main__':main()
