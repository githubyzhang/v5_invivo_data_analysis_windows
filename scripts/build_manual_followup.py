"""Render declared PC contrasts and all saved flag examples; never alter assignments."""
import argparse
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from run_sorting import ROOT, read, save
from native_production import FS, waveforms
from curation_workflow.core import validate, fresh, sha, manifest


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--config', required=True)
    p.add_argument('--plan', required=True)
    p.add_argument('--output', required=True)
    args = p.parse_args()
    cfg = read(ROOT / args.config)
    validate(cfg)
    plan = read(ROOT / args.plan)
    run = ROOT / cfg['run']
    ev = ROOT / cfg['evidence']
    dest = fresh(args.output)
    c = read(run / 'config.json')
    assert plan['run_id'] == c['run_id']
    assert c['polarity_contract'] == 'signed-scale-v1'
    raw = np.memmap(ROOT / c['binary_path'], mode='r', dtype='<i2', shape=(c['samples'],512))
    times = np.load(run / 'kilosort4/spike_times.npy').ravel()
    geom = np.load(ev / 'means.npz')
    sources, pos = geom['source_channels'], geom['positions_um']
    flags = list(csv.DictReader((ev / 'focused/events.csv').open()))
    for start in range(0, len(flags), 18):
        block = flags[start:start+18]
        fig, axes = plt.subplots(6, 3, figsize=(16,18), layout='constrained')
        for ax, row in zip(axes.ravel(), block):
            k, a, b = (int(row[x]) for x in ['cluster','sample_a','sample_b'])
            chs = np.load(ev / f'unit_{k}.npz')['binary_channels'][:3]
            lo, hi = max(0,a-60), min(c['samples'],b+100)
            w = np.asarray(raw[lo:hi][:,chs], dtype='f4') * np.float32(-.6103515625)
            w -= np.median(w[:min(30,len(w))], axis=0)
            for j in range(3):
                ax.plot((np.arange(lo,hi)-a)/FS*1000,w[:,j]+j*150,lw=.7)
            ax.axvline(0,color='black',ls=':',lw=.7)
            ax.axvline((b-a)/FS*1000,color='red',ls='--',lw=.7)
            ax.set_title(f'C{k} {row["category"]} {a}/{b}\nsrc '+','.join(map(str,sources[chs])),fontsize=8)
            ax.tick_params(labelsize=7)
        for ax in axes.ravel()[len(block):]: ax.axis('off')
        fig.suptitle('All saved flag examples: input uV +150 offsets; x = physical ms. No censoring.')
        fig.savefig(dest / f'flags_{start//18}.png', dpi=110)
        plt.close(fig)
    stats = []
    for key, (lower, upper) in plan['pc1_contrasts'].items():
        k = int(key)
        pc = np.load(ev / f'focused/c{k}_pc.npz')
        ii, z = pc['original_event_indices'], pc['projection']
        chs = np.load(ev / f'unit_{k}.npz')['binary_channels'][:4]
        fig, axes = plt.subplots(1,3,figsize=(14,4),layout='constrained')
        groups = []
        for j, mask in enumerate([z[:,0] < lower, z[:,0] >= upper]):
            selected = ii[mask]
            tt = times[selected]
            chosen = tt[np.linspace(0,len(tt)-1,min(128,len(tt))).astype(int)]
            eligible, w = waveforms(raw,chosen,np.arange(512))
            mean = w.mean(0)
            ptp = np.ptp(mean[80:141],axis=0)
            label = f'PC1 {"<" if j==0 else ">="} {lower if j==0 else upper}: n={len(tt)}'
            axes[0].scatter(z[mask,0],z[mask,1],s=3,label=label)
            for h,ch in enumerate(chs): axes[1].plot(np.arange(-20,41)/10.08,mean[80:141,ch]+h*150,color=f'C{j}')
            axes[2].scatter(pos[:,0],pos[:,1],s=np.maximum(1,ptp),facecolors='none',edgecolors=f'C{j}')
            peak = int(ptp.argmax())
            groups.append(dict(label=label,events=len(tt),raw_samples=len(w),peak_source=int(sources[peak]),ptp_uv=float(ptp[peak])))
            np.savez_compressed(dest/f'c{k}_contrast{j}.npz',original_event_indices=selected,sample_indices=eligible,mean=mean)
        axes[0].legend(fontsize=8)
        axes[0].set(xlabel='PC1',ylabel='PC2')
        axes[1].set(title='Four fixed electrodes; input uV +150',xlabel='ms')
        axes[2].set(title='PTP spatial footprint',ylim=(pos[chs[0],1]-180,pos[chs[0],1]+180),aspect='equal')
        fig.suptitle(f'C{k}: declared diagnostic contrast, not a proposed split')
        fig.savefig(dest/f'c{k}_contrast.png',dpi=110)
        plt.close(fig)
        stats.append(dict(cluster=k,groups=groups,omitted_middle=int(((z[:,0]>=lower)&(z[:,0]<upper)).sum())))
    save(dest/'summary.json',dict(run_id=c['run_id'],plan=args.plan,flag_examples=len(flags),contrasts=stats,assignment_changes=False))
    validate(cfg)
    save(dest/'provenance.json', {str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in [ROOT/args.config, ROOT/args.plan, ROOT/'scripts/build_manual_followup.py', ev/'manifest.json', run/'output-manifest.json']})
    manifest(dest)


if __name__ == '__main__': main()
