"""Summarize and independently cross-check the full converted-data rail audit."""
import csv,json,hashlib,sys,html
from pathlib import Path
import numpy as np,h5py
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(r'C:\Projects\invivo_extracellular_data_analysis')
OUT=ROOT/'results/extra4/rail-audit-2026-11-30'
def readcsv(p):return list(csv.DictReader(p.open()))
def savecsv(name,rows):
 with (OUT/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=readcsv(OUT/'channels.csv');summary=json.loads((OUT/'summary.json').read_text())
assert len(rows)==2048 and {int(r['global_channel']) for r in rows}==set(range(2048))
archive=np.load(OUT/'value_counts_by_global_channel.npz')
h=archive['counts'];v=archive['values'];assert (h.sum(axis=1,dtype=np.uint64)==3000000).all()
# Independent historical inventory comparison: the earlier guard finder accepted all flat values.
old=readcsv(ROOT/'results/extra4_shank0/pilot01-w7a-reviewed/channel_coverage.csv')
old += readcsv(ROOT/'results/extra4/w14-quality01/channels.csv')
lookup={(int(r.get('shank',0)),int(r['binary_channel'])):r for r in old}
for r in rows:
 o=lookup[int(r['shank']),int(r['binary_channel'])]
 expected=int(r['zero_samples_ge10'])+int(r['negative_samples_ge10'])+int(r['positive_samples_ge10'])
 assert expected==int(o['flat_samples'])
 if 'zero_samples' in o: assert int(r['zero_samples'])==int(o['zero_samples'])
 else: assert abs(int(r['zero_samples'])/3000000-float(o['zero_fraction']))<1e-12
 g=int(r['global_channel']);hh=h[g]; occupied=hh>0
 assert float(v[occupied].min())==float(r['minimum'])
 assert int(hh[v==float(r['minimum'])].sum())==int(r['min_samples'])
# Enumerate every long negative run and locate its level within that channel's distribution.
allruns=[]
for sh in (2,3):
 raw=np.memmap(Path(summary['provenance'][sh]['path']),dtype='<f4',mode='r',shape=(3000000,512))
 block=np.array(raw.T,order='C');del raw
 for r in rows:
  if int(r['shank'])!=sh or not int(r['negative_runs_ge10']):continue
  b=int(r['binary_channel']);g=int(r['global_channel']);x=block[b]
  # Independent equal-adjacent-edge grouping, distinct from the primary run-boundary calculation.
  equal=(x[1:]==x[:-1])&(x[1:]<0)
  change=np.diff(np.r_[False,equal,False].astype(np.int8))
  starts=np.flatnonzero(change==1);ends=np.flatnonzero(change==-1)+1
  selected=(ends-starts)>=10
  assert int(selected.sum())==int(r['negative_runs_ge10'])
  for a,z in zip(starts[selected],ends[selected]):
   val=float(x[a]);below=int(h[g,v<val].sum(dtype=np.uint64))
   local=x[max(0,a-50):min(len(x),z+50)]
   allruns.append(dict(shank=sh,binary_channel=b,global_channel=g,start_sample=int(a),stop_sample=int(z),samples=int(z-a),value=val,samples_below_level=below,fraction_below_level=below/3000000,at_channel_min=below==0,local_minimum=float(local.min()),local_maximum=float(local.max())))
 del block
assert len(allruns)==summary['negative_ge10_runs']
savecsv('all_negative_runs_ge10.csv',allruns)
summary['long_negative_runs_at_channel_min']=sum(r['at_channel_min'] for r in allruns)
summary['long_negative_run_fraction_below_range']=[min(r['fraction_below_level'] for r in allruns),max(r['fraction_below_level'] for r in allruns)]
(OUT/'negative_level_check.json').write_text(json.dumps({k:summary[k] for k in ('long_negative_runs_at_channel_min','long_negative_run_fraction_below_range')},indent=2))
print('All long negative runs independently enumerated and checked against channel distributions',flush=True)
# Raw/source direct readback of longest negative-run examples on every shank plus four excluded channels.
ex=readcsv(OUT/'negative_run_examples.csv')
chosen=[]
for s in range(4):
 ee=[e for e in ex if int(e['shank'])==s]
 chosen.extend(sorted(ee,key=lambda e:int(e['samples']),reverse=True)[:3])
for s,b in [(0,248),(2,54),(2,148),(3,259)]:
 ee=[e for e in ex if int(e['shank'])==s and int(e['binary_channel'])==b]
 if ee:chosen.append(ee[0])
source=Path(r'C:\DATA\cnea_data\invivo\26-11-06\0192\extra_4_signals.h5')
fig,axes=plt.subplots(4,2,figsize=(13,11),layout='constrained')
verified=0; saved=[]
with h5py.File(source,'r') as f:
 for j,e in enumerate(chosen):
  s,b,g,a,z=[int(e[k]) for k in ('shank','binary_channel','global_channel','start_sample','stop_sample')]
  p=Path(summary['provenance'][s]['path']);raw=np.memmap(p,dtype='<f4',mode='r',shape=(3000000,512))
  lo=max(0,a-100);hi=min(3000000,z+100)
  x=np.array(raw[lo:hi,b]);orig=f['signals'][g,lo:hi].astype('f4');np.testing.assert_array_equal(x,orig)
  assert np.all(x[a-lo:z-lo]==float(e['value']))
  if a>0:assert raw[a-1,b]!=float(e['value'])
  if z<3000000:assert raw[z,b]!=float(e['value'])
  verified+=len(x);saved.append(dict(**e,window_start=lo,window_stop=hi))
  # First (longest) example for each shank.
  if e==next(q for q in chosen if int(q['shank'])==s):
   axes[s,0].plot(np.arange(lo,hi)/10000,x*1e6,lw=.9)
   axes[s,0].axvspan(a/10000,z/10000,color='orange',alpha=.4)
   axes[s,0].set(title=f'Shank {s}, b{b}: {z-a} identical negative samples',xlabel='Original nominal seconds',ylabel='Stored value x 1e6')
   # Whole-recording amplitude distribution for this same channel, stored exact values.
   hh=h[g];keep=(hh>0)&np.isfinite(v)
   order=np.argsort(v[keep]);axes[s,1].plot(v[keep][order]*1e6,hh[keep][order],lw=.8)
   axes[s,1].set(yscale='log',title=f'Whole-recording value counts: shank {s}, b{b}',xlabel='Stored value x 1e6',ylabel='Samples per exact value')
fig.suptitle('Longest negative repeats: source-verified excerpts and value distributions\nOrange = identical samples; short repeats alone do not establish clipping. Units are not calibrated microvolts.',fontsize=11)
fig.savefig(OUT/'negative_repeat_examples.png',dpi=140);plt.close(fig)
savecsv('source_readback_windows.csv',saved)
shanks=[]
for s in range(4):
 rr=[r for r in rows if int(r['shank'])==s]
 shanks.append(dict(shank=s,channels=len(rr),zero_samples=sum(int(r['zero_samples']) for r in rr),channels_touching_zero=sum(int(r['zero_samples'])>0 for r in rr),channels_zero_ge10=sum(int(r['zero_runs_ge10'])>0 for r in rr),channels_negative_ge10=sum(int(r['negative_runs_ge10'])>0 for r in rr),negative_runs_ge10=sum(int(r['negative_runs_ge10']) for r in rr),longest_negative_samples=max(int(r['longest_negative_run']) for r in rr),smallest_minimum=min(float(r['minimum']) for r in rr),largest_minimum=max(float(r['minimum']) for r in rr),maximum_samples_at_channel_min=max(int(r['min_samples']) for r in rr)))
savecsv('shank_summary.csv',shanks)
fig,axes=plt.subplots(2,2,figsize=(13,8),layout='constrained')
for s in range(4):
 rr=[r for r in rows if int(r['shank'])==s];b=[int(r['binary_channel']) for r in rr]
 axes[0,0].plot(b,[float(r['minimum'])*1e6 for r in rr],'.',ms=3,label=f'Shank {s}')
 axes[0,1].plot(b,[int(r['min_samples']) for r in rr],'.',ms=3)
 axes[1,0].plot(b,[int(r['zero_samples'])/30000 for r in rr],'.',ms=3)
 axes[1,1].plot(b,[int(r['longest_negative_run']) for r in rr],'.',ms=3)
axes[0,0].set(title='Each channel has its own observed minimum',ylabel='Minimum stored value x 1e6');axes[0,0].legend()
axes[0,1].set(title='Occupancy of each channel\'s exact minimum',ylabel='Samples out of 3,000,000')
axes[1,0].set(title='Samples at the shared upper boundary: zero',ylabel='Percent of channel samples')
axes[1,1].set(title='Longest identical negative run',ylabel='Consecutive samples')
axes[1,1].axhline(10,color='black',ls='--',lw=1,label='Historical flat-run criterion');axes[1,1].legend()
for ax in axes.flat:ax.set_xlabel('Binary channel within shank')
fig.suptitle('extra_4: complete scan of 2,048 channels and 6.144 billion stored values\nRead-only diagnostic; source was float16. Numerical scaling is not voltage calibration.',fontsize=12)
fig.savefig(OUT/'rail_overview.png',dpi=150);plt.close(fig)
# Shared frequent negative values: many channels can share quantization levels without sharing clipping.
tot=h.sum(axis=0,dtype=np.uint64);idx=np.flatnonzero((v<0)&(tot>0));idx=idx[np.argsort(tot[idx])[::-1]]
savecsv('frequent_negative_values.csv',[dict(value=float(v[i]),samples=int(tot[i]),channels=int((h[:,i]>0).sum())) for i in idx[:100]])
checks=dict(channels=2048,histogram_sample_total=int(h.sum(dtype=np.uint64)),historical_flat_sample_totals_matched=2048,long_negative_runs_independently_reenumerated=len(allruns),historical_zero_fractions_matched=2048,histogram_minima_matched=2048,source_readback_windows=len(chosen),source_readback_values=verified,all_checks_passed=True)
(OUT/'validation.json').write_text(json.dumps(checks,indent=2))
lines=['# extra_4 two-sided plateau and endpoint audit — 2026-11-30','',
'Scope: all 2,048 channels, 3,000,000 samples/channel (6.144 billion values), all four shanks. Read-only float32 exports verified against their pinned SHA256 before and after scanning. Every value round-trips exactly through float16, consistent with the supplied source.',
'',
'User clarified conversion as division by a negative gain. This reverses endpoint orientation; original positive saturation would appear at a negative lower limit. The gain magnitude/channel dependence and pre-conversion ADC samples are not provided by the HDF5 metadata.',
'',
'## Results','',
f'Positive samples: {summary["positive_samples"]:,}. Zero samples: {summary["zero_samples"]:,}. Negative runs >=10 samples: {summary["negative_ge10_runs"]:,} across {summary["channels_with_negative_ge10"]} channels. Maximum identical-negative run: {summary["maximum_negative_run"]} samples.',
'',
'| Shank | Channels touching zero | Channels with zero runs >=10 | Channels with negative runs >=10 | Longest negative run | Range of channel minima | Maximum samples at a channel minimum |',
'|---|---:|---:|---:|---:|---|---:|']
for r in shanks:lines.append(f'| {r["shank"]} | {r["channels_touching_zero"]} | {r["channels_zero_ge10"]} | {r["channels_negative_ge10"]} | {r["longest_negative_samples"]} | {r["smallest_minimum"]:.9g} to {r["largest_minimum"]:.9g} | {r["maximum_samples_at_channel_min"]} |')
lines+=['',
f'Observed channel minima take {summary["unique_channel_minima"]} distinct negative values. Shared minima and their occupancy are listed in shared_channel_minima.csv. Equal stored values across channels do not establish equal clipping rails, particularly with float16 quantization.',
'',
f'All {len(allruns):,} negative runs >=10 samples were independently re-enumerated. {summary["long_negative_runs_at_channel_min"]} occur at the channel\'s observed minimum. The fraction of that same channel\'s recording below each plateau level ranges from {100*summary["long_negative_run_fraction_below_range"][0]:.4f}% to {100*summary["long_negative_run_fraction_below_range"][1]:.4f}%. Full identities and counts are in all_negative_runs_ge10.csv.',
'',
'Interpretation: sustained exact zero plateaus are present. This audit does not establish a common negative hard-clipping level. Short negative repeats and isolated minima are insufficient evidence of clipping. Absence of long exact plateaus does not rule out brief, soft, time-varying, or processing-altered saturation; resolving original acquisition rails requires conversion/ADC metadata or pre-conversion data.',
'',
'## Definitions and limitations','',
'Exact runs use numerical equality, treating +0 and -0 identically. Thresholds 2, 3, 5 and 10 samples are diagnostic summaries, not adopted artifact criteria. All runs, including those crossing processing/read boundaries, are measured on complete channel vectors. A channel minimum is its observed minimum, not an assumed hardware rail. Stored units are uncalibrated; example times use nominal 10,000 Hz (physical rate 10,080 Hz).',
'',
'The existing flat-guard detector was already value-agnostic. Its >=10-sample flat totals and zero fractions agree with this scan on all 2,048 channels. The earlier exact-zero percentage was only one diagnostic, not a two-sided clipping percentage.',
'',
'## Evidence and verification','',
'- channels.csv: all channel metrics and original/global identities.',
'- value_counts_by_global_channel.npz: complete exact-value histograms, indexed by global channel and float16 code (zero signs merged).',
'- plateau_values_ge2/3/5/10.csv: plateau levels, run counts, sample counts and number of channels.',
'- shared_channel_minima.csv and frequent_negative_values.csv: cross-channel level comparisons.',
'- negative_run_examples.csv: up to three longest negative runs >=2 samples/channel; source_readback_windows.csv records independently checked excerpts.',
'- rail_overview.png and negative_repeat_examples.png: plotted evidence.',
'- validation.json: histogram totals, historical inventory agreement and direct source-HDF5 readback checks.',
'',
'No recordings, sorter outputs, curation membership, analysis masks or scientific release policies were changed. W18 preservation/handoff remains a separate task.']
(OUT/'REPORT.md').write_text('\n'.join(lines),encoding='utf-8')
body='<html><meta charset="utf-8"><title>extra_4 rail audit</title><style>body{font:16px system-ui;max-width:1250px;margin:30px auto}img{width:100%}pre{white-space:pre-wrap}</style><h1>extra_4: two-sided plateau and endpoint audit</h1><img src="rail_overview.png"><img src="negative_repeat_examples.png"><pre>'+html.escape('\n'.join(lines))+'</pre></html>'
(OUT/'index.html').write_text(body,encoding='utf-8')
# Project documentation: dated record + one tracker pointer; no change to scientific release.
record=ROOT/'docs/development/rounds/2026-11-30-01-extra4-rail-audit.md'
assert not record.exists()
record.write_text('# extra_4 two-sided plateau audit\n\nDate: 2026-11-30. Diagnostic follow-up requested in the learning chat; scientific release v1 unchanged.\n\nScanned all four shanks (6.144 billion stored values), quantified exact-value runs and endpoint occupancy, and compared levels across channels. User clarified that conversion divided by a negative gain. Full methods, findings, tables and validation are in the [audit report](../../../results/extra4/rail-audit-2026-11-30/REPORT.md); [visual report](../../../results/extra4/rail-audit-2026-11-30/index.html).\n\nThe original flat-guard criterion already covered nonzero repeated values. Full audit reconciles its flat sample totals and zero fractions across all 2,048 channels. All four input binary hashes matched before and after; selected excerpts matched source HDF5. No sorting, curation or exclusion policy changed.\n\nReproduce with scripts/audit_extra4_rails.py NEW_OUTPUT_PATH; the reporting script is bound to this dated output and refuses to overwrite the round record. Additional raw ADC/conversion metadata would be needed to establish pre-conversion hardware clipping rails. W18 remains separate and pending.\n',encoding='utf-8')
road=ROOT/'docs/development/roadmap.md'
txt=road.read_text(encoding='utf-8');txt=txt.replace('Updated: 2026-11-24.','Updated: 2026-11-30.',1)
txt=txt.replace('## Next work','## Latest diagnostic follow-up\n\n[2026-11-30 two-sided plateau audit](rounds/2026-11-30-01-extra4-rail-audit.md) scans all 2,048 extra_4 channels for zero and negative plateaus and compares channel minima. [Report and evidence](../../results/extra4/rail-audit-2026-11-30/index.html). Diagnostic only; accepted release v1 and its policies are unchanged.\n\n## Next work',1)
road.write_text(txt,encoding='utf-8')
manifest={str(p.relative_to(ROOT)):sha(p) for p in OUT.iterdir() if p.is_file() and p.name!='manifest.json'}
for p in [ROOT/'scripts/audit_extra4_rails.py',Path(__file__),record]:manifest[str(p.relative_to(ROOT))]=sha(p)
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2))
print(json.dumps(dict(summary=shanks,checks=checks),indent=2))

