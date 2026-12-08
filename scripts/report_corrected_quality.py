"""Figures and auditable report for corrected-data quality review."""
from pathlib import Path
import json,csv,hashlib,html
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/extra4/corrected-quality01';N=3000000
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def tab(rows,keys):
    return '<table><tr>'+''.join('<th>'+html.escape(k)+'</th>' for k in keys)+'</tr>'+''.join('<tr>'+''.join('<td>'+html.escape(str(r[k]))+'</td>' for k in keys)+'</tr>' for r in rows)+'</table>'
def main():
    assert not (OUT/'index.html').exists()
    summary=json.loads((OUT/'summary.json').read_text());rows=list(csv.DictReader((OUT/'channels.csv').open()))
    for r in rows:
        for k in r:r[k]=int(r[k])
    conc=np.load(OUT/'concurrency.npz');tot=summary['totals'];shanks=[]
    fig,axes=plt.subplots(4,2,figsize=(14,12),layout='constrained')
    for s in range(4):
        rr=[r for r in rows if r['shank']==s];rr.sort(key=lambda r:r['old_binary'])
        old=np.array([r['old_guard_samples'] for r in rr])/N*100;raw=np.array([r['raw_guard_samples'] for r in rr])/N*100
        axes[s,0].plot(old,label='Old float16',lw=1);axes[s,0].plot(raw,label='Corrected / raw',lw=.8,ls='--')
        axes[s,0].set(title=f'Shank{s}: diagnostic guard coverage',ylabel='% channel recording',xlabel='Historical binary column (spatial order)');axes[s,0].legend(fontsize=8)
        # Per 1000-sample bin maxima show brief episodes without plotting 3 million points.
        t=np.arange(N//1000)*1000/10080
        for label,key,style in [('Old float16','old_flat','-'),('Corrected / raw','raw_flat','--')]:
            axes[s,1].plot(t,conc[f'shank{s}_{key}'].reshape(-1,1000).max(1),style,label=label,lw=.8)
        axes[s,1].axhline(256,color='gray',ls=':');axes[s,1].set(title=f'Shank{s}: simultaneous flat channels (bin maxima)',ylabel='Channels / 512',xlabel='Physical seconds');axes[s,1].legend(fontsize=8)
        q=summary['shanks'][s]
        shanks.append(dict(shank=s,old_core_seconds=round(q['old_core_samples']/10080,6),raw_core_seconds=round(q['raw_core_samples']/10080,6),changed_core_samples=q['old_only_core_samples']+q['raw_only_core_samples'],raw_peak_flat=q['raw_peak_flat_channels'],raw_guard_over_1pct=int((raw>1).sum()),raw_guard_over_10pct=int((raw>10).sum())))
    fig.savefig(OUT/'all-shank-quality.png',dpi=140);plt.close(fig)
    targets=[1921,353,872,2045];focus=[]
    fig,axes=plt.subplots(4,1,figsize=(13,10),layout='constrained')
    intervals=list(csv.DictReader((OUT/'flat_intervals.csv').open()))
    for ax,g in zip(axes,targets):
        r=next(r for r in rows if r['source_channel']==g);s=r['shank'];b=r['new_binary']
        sp=[r for r in intervals if int(r['source_channel'])==g and r['representation']=='raw'];longest=max(sp,key=lambda r:int(r['stop'])-int(r['start']))
        a=int(longest['start']);z=int(longest['stop']);left=max(0,a-1000);right=min(N,z+1000)
        mm=np.memmap(ROOT/f'data/conversion-v2-extra4-01/kilosort-int16/shank-{s+1}.bin',mode='r',dtype='<i2',shape=(N,512))
        # Uniform downsampling for context plot only; interval calculations use every sample.
        idx=np.unique(np.linspace(left,right-1,min(6000,right-left)).astype(int));x=np.asarray(mm[idx,b],dtype='f8')
        ax.plot(idx/10080,x,lw=.7);ax.axvspan(a/10080,z/10080,color='red',alpha=.12)
        ax.set(title=f'Shank{s} source {g}: longest raw plateau; old b{r["old_binary"]}, new b{b}',ylabel='Raw ADC code',xlabel='Physical seconds')
        focus.append(dict(shank=s,source_channel=g,old_binary=r['old_binary'],new_binary=b,zero_percent=round(r['zero_samples']/N*100,4),old_guard_percent=round(r['old_guard_samples']/N*100,4),raw_guard_percent=round(r['raw_guard_samples']/N*100,4),longest_raw_plateau_seconds=round(r['raw_longest_flat']/10080,6)))
        del mm
    fig.savefig(OUT/'persistent-channel-plateaus.png',dpi=135);plt.close(fig)
    # Zoom into the first nonzero old plateau with genuine variation in raw codes.
    example=None
    for r in intervals:
        if r['representation']!='old' or float(r['old_input_volts_at_start'])==0:continue
        g=int(r['source_channel']);ch=next(z for z in rows if z['source_channel']==g);s=ch['shank'];a=int(r['start']);z=int(r['stop'])
        mm=np.memmap(ROOT/f'data/conversion-v2-extra4-01/kilosort-int16/shank-{s+1}.bin',mode='r',dtype='<i2',shape=(N,512))
        x=np.asarray(mm[a:z,ch['new_binary']])
        if np.ptp(x)>0:
            left=max(0,a-20);right=min(N,z+20);idx=np.arange(left,right);x=np.asarray(mm[left:right,ch['new_binary']],dtype='f8')
            exact=x/4096/-400*1e6;old=(x/4096/-400).astype('f2').astype('f8')*1e6
            fig,ax=plt.subplots(figsize=(11,4),layout='constrained');ax.plot(idx-a,exact,'o-',ms=3,label='Corrected / raw-calibrated');ax.plot(idx-a,old,'s--',ms=3,label='Old float16');ax.axvspan(0,z-a-1,color='red',alpha=.1)
            ax.set(title=f'Float16-only plateau example: source {g}, shank{s}',xlabel=f'Samples relative to {a}',ylabel='Input-referred µV');ax.legend();fig.savefig(OUT/'rounding-plateau.png',dpi=150);plt.close(fig)
            example=dict(shank=s,source_channel=g,start=a,stop=z,raw_unique_codes=int(len(np.unique(x[(idx>=a)&(idx<z)]))))
            break
        del mm
    assert example is not None
    results=dict(focus_channels=focus,shank_summary=shanks,rounding_example=example)
    (OUT/'review-summary.json').write_text(json.dumps(results,indent=2))
    body=f'''<!doctype html><meta charset="utf-8"><title>Corrected extra_4 recording quality</title><style>body{{font:17px system-ui;line-height:1.5;color:#153c46;max-width:1200px;margin:35px auto;padding:20px}}table{{border-collapse:collapse;width:100%;font-size:14px}}td,th{{padding:8px;border:1px solid #c7d5da}}img{{width:100%}}.note{{background:#e9f2ef;padding:18px}}</style>
<h1>Corrected extra_4: what quality issues remain?</h1><p>8 December 2026 · All 2048 active channels × 3,000,000 samples · Diagnostic review only.</p>
<p class="note">Precision correction removes some rounding-induced flatness. Long zero plateaus already exist in the raw recording and survive unchanged. These findings do not adopt channel exclusions, temporal masks, or new unit decisions.</p>
<h2>Method and validation</h2><p>Use the lossless int16 ADC exports from the accepted conversion audit, with all four hashes verified before and after this scan. The prior audit checked every exported count against raw HDF5, every float32 voltage against calibration, and every historical value against float16(raw/4096/−400). Thus old values can be reconstructed exactly, and exact-run masks in raw codes equal corrected float32 masks. Each channel is scanned as a complete vector, preserving runs across I/O boundaries. All prior zero/flat totals agree with the historical 2048-channel audit; all remaining-shank padded guards agree with W14; the original shank3 core is reproduced exactly.</p>
<p>Same diagnostic rule: ≥10 identical samples, ±500 samples padding. Shared core: ≥256 of a shank's 512 channels simultaneously in unpadded flat runs. Physical timing uses 10,080 Hz; historical nominal seconds used 10,000 Hz. Comparisons below use identical sample indices. Guard coverage is not a validated unusable-time estimate. No full-population oscillation/coincidence detector was rerun.</p>
<h2>Recording-wide changes</h2>{tab([dict(metric=k,value=v) for k,v in tot.items()],['metric','value'])}
<p>Counts above are channel-samples or runs, not spike counts. Zero-code occupancy and ADC endpoint occupancy are separate from sustained runs. No 4095 endpoint hits were found. Zero plateaus are compatible with lower-rail saturation or upstream acquisition loss, but these files alone cannot establish the mechanism. Absence of 4095 hits does not rule out analog clipping at another level.</p>
<h2>Previously excluded electrodes</h2>{tab(focus,list(focus[0]))}<img src="persistent-channel-plateaus.png"><p>Red shading marks the longest raw plateau per channel. Context traces are uniformly downsampled for display; calculations used every sample. These four channels are historical targets, not an exhaustive list of compromised channels.</p>
<h2>Shared signal loss across all shanks</h2>{tab(shanks,list(shanks[0]))}<img src="all-shank-quality.png"><p>Concurrency curves show maxima in 1000-sample bins; core durations use sample-resolution concurrency. The half-population threshold does not detect every shared disturbance.</p>
<h2>Why old and new traces can look so similar</h2><p>The prior full-recording comparison measured old storage error of 0.272446 µV RMS and 0.915527 µV maximum, versus an input-referred ADC step of 0.610352 µV. Those errors can be visually hidden when plots cover tens or hundreds of µV. Float16 cannot represent all possible calibrated ADC levels, but this does not erase every step everywhere: its spacing depends on the absolute voltage level. The large DC offset consumes precision before the sorter removes the baseline; later centering cannot recover lost distinctions.</p><p>Only 0.285060% of changing adjacent raw sample pairs became equal after float16 conversion. This is not a lost-spike percentage. A tiny rounding-induced plateau can trigger a much longer diagnostic guard because each side is padded by 500 samples. This distinction helps explain why a small trace difference can matter to annotations. Sorting impact remains unmeasured.</p><img src="rounding-plateau.png">
<h2>Interpretation and next step</h2><p>Retain the four historically problematic electrode identities as candidates for controlled exclusion comparisons, with fresh source-ID-to-binary translation. Do not assume corrected precision repairs existing zero/signal-loss periods, or that every old unit is invalid. Define a matched corrected-input sorting contract next, holding channel selection, time axis, geometry and polarity/scale explicit. Keep previous outputs immutable and use new paths.</p>
<p><a href="channels.csv">All-channel measurements</a> · <a href="flat_intervals.csv">Every old/raw flat interval</a> · <a href="shared_intervals.csv">Every shared core interval</a> · <a href="summary.json">Validation and provenance</a> · <a href="review-summary.json">Review tables</a></p>'''
    (OUT/'index.html').write_text(body,encoding='utf-8')
    manifest={p.name:sha(p) for p in OUT.iterdir() if p.is_file()}
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2))
    config=dict(date='2026-12-08',state='diagnostic_only_no_adoption',report=OUT.relative_to(ROOT).as_posix()+'/index.html',summary=summary,review=results,manifest_sha256=sha(OUT/'manifest.json'),report_script_sha256=sha(Path(__file__)))
    p=ROOT/'configs/extra4_corrected_quality.v1.json';assert not p.exists();p.write_text(json.dumps(config,indent=2))
    print(json.dumps(results,indent=2))
if __name__=='__main__':main()
