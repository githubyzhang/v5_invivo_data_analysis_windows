"""Compare declared shared-core/padding domains without editing events or adopting a policy."""
import argparse
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from curation_workflow.core import read, save, local, fresh, validate, manifest, sha
from curation_workflow.evidence import select, correlation, table
from native_production import FS, waveforms, padded_intervals


def intervals(mask):
    edges = np.diff(np.r_[False, mask, False].astype(np.int8))
    return np.c_[np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config', required=True)
    p.add_argument('--output', required=True)
    p.add_argument('--padding-samples', type=int, required=True)
    a = p.parse_args()
    if a.padding_samples < 0:
        raise ValueError('Nonnegative padding required')
    cfg = read(local(a.config)); c, _ = validate(cfg)
    out = fresh(a.output); n = c['samples']
    core = np.load(local(cfg['quality']))['shared_core']
    assert core.shape == (n,) and core.dtype == np.bool_
    spans = intervals(core)
    padded = np.zeros(n, bool)
    for lo, hi in padded_intervals(spans, n, a.padding_samples):
        padded[lo:hi] = True
    interior = np.zeros(n, bool); interior[100:n-100] = True
    domains = {'interior': interior, 'core': interior & core,
               'shoulder': interior & padded & ~core, 'away': interior & ~padded,
               'core_only_clear': interior & ~core}
    assert not np.any(domains['core'] & domains['shoulder'])
    assert np.array_equal(domains['core'] | domains['shoulder'] | domains['away'], interior)
    run = local(cfg['run']); ev = local(cfg['evidence'])
    t = np.load(run/'kilosort4/spike_times.npy').ravel()
    cl = np.load(run/'kilosort4/spike_clusters.npy').ravel()
    raw = np.memmap(local(c['binary_path']), mode='r', dtype='<i2', shape=(n,512))
    rows = []; means = {}; selected = {}
    for k in np.unique(cl):
        k = int(k); tt = t[cl == k]; unit = np.load(ev/f'unit_{k}.npz')
        chs = unit['binary_channels']
        for name, mask in domains.items():
            ss = select(tt[mask[tt]], 128); eligible, w = waveforms(raw, ss, chs)
            mean = w.mean(0) if len(w) else np.full((201,len(chs)), np.nan)
            means[k,name] = mean; selected[k,name] = eligible
            corr = correlation(mean[80:141], unit['mean'][80:141]) if len(w)>1 else None
            rows.append(dict(cluster=k,domain=name,events=int(mask[tt].sum()),
                             exposure_samples=int(mask.sum()),seconds=float(mask.sum()/FS),
                             rate_hz=float(mask[tt].sum()*FS/mask.sum()) if mask.any() else None,
                             raw_samples=len(w),centered_r_to_full=corr))
        np.savez_compressed(out/f'c{k}_domains.npz', channels=chs,
                            **{name+'_mean':means[k,name] for name in domains},
                            **{name+'_samples':selected[k,name] for name in domains})
    table(out/'domains.csv',rows)
    ids=np.unique(cl)
    for start in range(0,len(ids),6):
        block=ids[start:start+6];fig,axs=plt.subplots(len(block),2,figsize=(13,2.5*len(block)),squeeze=False,layout='constrained')
        for j,k in enumerate(block):
            for name in ['interior','away','core','shoulder']:
                rr=next(r for r in rows if r['cluster']==k and r['domain']==name)
                if rr['raw_samples']:
                    axs[j,0].plot(np.arange(-100,101)/10.08,means[k,name][:,0],label=f'{name} n={rr["events"]}')
            axs[j,0].set(title=f'C{k}: fixed peak-electrode raw means',xlabel='ms',ylabel='input uV')
            if axs[j,0].lines:
                axs[j,0].legend(fontsize=7)
            else:
                axs[j,0].text(.1,.5,'No complete interior event context')
            names=['core','shoulder','away'];axs[j,1].bar(names,[next(r['rate_hz'] for r in rows if r['cluster']==k and r['domain']==name) for name in names])
            axs[j,1].set(title='Observed event rate, matching exposure',ylabel='events/s')
        fig.savefig(out/f'domains_{start//6}.png',dpi=110);plt.close(fig)
    np.savez_compressed(out/'domains.npz',**domains,core_intervals=spans,padded_intervals=intervals(padded))
    save(out/'summary.json',dict(run_id=c['run_id'],state='diagnostic_not_adopted',padding_samples=a.padding_samples,
         domain_samples={name:int(mask.sum()) for name,mask in domains.items()},
         domain_events={name:int(mask[t].sum()) for name,mask in domains.items()},
         core_intervals=spans.tolist(),padded_intervals=intervals(padded).tolist(),
         limitation='Event-center domains; raw windows can cross boundaries. Away is not guaranteed clean. Rate differences are descriptive, not corrected biological rates.'))
    pages=''.join(f'<p><img src="domains_{j}.png" style="max-width:100%" alt="Cluster domain waveforms and rates, page {j}"></p>' for j in range((len(ids)+5)//6))
    (out/'index.html').write_text('<!doctype html><meta charset="utf-8"><title>Shared-exposure review</title><style>body{font:16px system-ui;margin:32px}</style><h1>Shared-exposure sensitivity</h1><p>Diagnostic only; no policy adopted. Core is the pinned simultaneous-flat mask. Shoulder expands its intervals by '+str(a.padding_samples)+' samples each side, merging overlaps; away excludes both. All domains exclude incomplete boundary context. Event centers determine membership; raw windows may cross domain boundaries. Away is not guaranteed clean. Zero observed events is not a missing-exposure estimate.</p><p><a href="summary.json">Exact intervals and totals</a> · <a href="domains.csv">All cluster counts, rates and correlations</a> · <a href="domains.npz">Sample masks</a></p>'+pages,encoding='utf-8')
    validate(cfg)
    save(out/'provenance.json',{str(path):sha(path) for path in [local(a.config),local(cfg['quality']),ev/'manifest.json',run/'output-manifest.json',local('scripts/review_shared_exposure.py')]})
    manifest(out)


if __name__ == '__main__':
    main()
