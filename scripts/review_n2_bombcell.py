"""Audit official Bombcell outputs and compare with frozen N2 proposals."""
from pathlib import Path
import json,csv,hashlib,html,copy
import numpy as np
from scipy.signal import detrend
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import bombcell as bc
R=Path(__file__).resolve().parents[1];O=R/'results/extra4_shank0/n2-bombcell02';D=O/'comparison02';D.mkdir(exist_ok=False)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,v):p.write_text(json.dumps(v,indent=2,default=lambda x:x.tolist() if isinstance(x,np.ndarray) else x.item())+'\n',encoding='utf-8')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def table(p,rows):
 with p.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
p=read(O/'parameters-resolved.json');q={k:np.array(v) for k,v in read(O/'metrics.json').items()};labels=np.array(read(O/'labels.json')['labels']);baseline=read(O.parent/'n2-bombcell01/labels.json')['labels']
ks=O/'input-sort-copy';t=np.load(ks/'spike_times.npy').ravel();cl=np.load(ks/'spike_clusters.npy').ravel();cm=np.load(ks/'channel_map.npy').ravel();tw=np.load(ks/'templates.npy')@np.load(ks/'whitening_mat_inv.npy');rawmeans=np.load(O/'official/templates._bc_rawWaveforms.npy')
actual=np.bincount(cl,minlength=56);prior=list(csv.DictReader((R/'docs/reviews/2026-12-08-n2-shank0-proposals.csv').open(encoding='utf-8-sig')))
assert len(prior)==56 and actual.sum()==39325 and np.array_equal(cm,np.delete(np.arange(512),481))
assert np.array_equal(np.load(ks/'templates.npy'),-np.load(R/'results/extra4_shank0/n2-native-10080-01/kilosort4/templates.npy'))
# Independent reconstruction of all raw template-peak means, amplitude calibration and SNR.
raw=np.memmap(R/'data/conversion-v2-extra4-01/kilosort-int16/shank-1.bin',dtype='<i2',mode='r',shape=(3000000,512));checks=[];polarity=[]
for k in range(56):
 tt=t[cl==k];tt=tt[(tt>20)&(tt<3000000-41)];tt=tt[np.linspace(0,len(tt)-1,100,dtype=int)] if len(tt)>100 else tt
 ch=int(q['maxChannels'][k]);a=tw[k,:,ch]
 if len(tt):
  w=np.stack([raw[int(v)-21:int(v)+40,int(cm[ch])] for v in tt]).astype(float);w=detrend(w,axis=1);m=w.mean(0);m-=m[:10].mean()
  np.testing.assert_allclose(m,rawmeans[k,ch],atol=1e-8,rtol=0)
  noise=np.median(np.abs(w[:,:10].mean(0)-np.median(w[:,:10].mean(0))));snr=np.max(np.abs(m))/noise
  if actual[k]>=50:np.testing.assert_allclose(snr,q['signalToNoiseRatio'][k],rtol=1e-8)
  if actual[k]>=50:np.testing.assert_allclose(abs((m*-.6103515625).max())+abs((m*-.6103515625).min()),q['rawAmplitude'][k],rtol=1e-8)
  r=float(np.corrcoef(a,m*-.6103515625)[0,1]);polarity.append(dict(cluster=k,aligned_correlation=r,as_exported_correlation=-r,sampled_spikes=len(tt),binary_peak=int(cm[ch])));assert r>0
  checks.append(k)
# Replay classification; missing values are explicitly documented below.
_,replay=bc.get_quality_unit_type(p,q);assert np.array_equal(replay,labels)
noise_specs=[('nPeaks','>',p['maxNPeaks']),('nTroughs','>',p['maxNTroughs']),('waveformDuration_peakTrough','<',p['minWvDuration']),('waveformDuration_peakTrough','>',p['maxWvDuration']),('waveformBaselineFlatness','>',p['maxWvBaselineFraction']),('scndPeakToTroughRatio','>',p['maxScndPeakToTroughRatio_noise'])]
mua_specs=[('percentageSpikesMissing_gaussian','>',p['maxPercSpikesMissing']),('nSpikes','<',p['minNumSpikes']),('fractionRPVs_estimatedTauR','>',p['maxRPVviolations']),('presenceRatio','<',p['minPresenceRatio']),('rawAmplitude','<',p['minAmplitude']),('signalToNoiseRatio','<',p['minSNR'])]
def failures(k,specs):
 out=[]
 for name,op,limit in specs:
  v=q[name][k]
  if (op=='>' and v>limit) or (op=='<' and v<limit):out.append(f'{name}={v:.4g} {op} {limit:.4g}')
 return out
# Sensitivities are diagnostic only, not threshold optimization toward our proposals.
sens={}
for name,updates in [('retain_uncertain_rpv',{'keepUncertainRPVUnits':True}),('split_nonsomatic_quality',{'splitGoodAndMua_NonSomatic':True}),('duration_plus_one_sample',{'maxWvDuration':p['maxWvDuration']+1e6/10080})]:
 pp=dict(p);pp.update(updates);_,ll=bc.get_quality_unit_type(pp,q);sens[name]=dict(changes=updates,labels=ll,changed_cluster_ids=np.flatnonzero(ll!=labels))
save(D/'classification-sensitivity.json',sens)
rows=[]
for k in range(56):
 noise=failures(k,noise_specs);mua=failures(k,mua_specs)
 if np.isnan(q['nPeaks'][k]):noise.insert(0,'waveform metrics unavailable: package skips units with fewer than 50 spikes')
 rp={-1:'evidence above contamination limit',0:'uncertain: insufficient refractory evidence',1:'passes refractory confidence test'}.get(q['RPV_status'][k],'not computed')
 missing=[n for n in ['nPeaks','percentageSpikesMissing_gaussian','rawAmplitude','signalToNoiseRatio','fractionRPVs_estimatedTauR'] if not np.isfinite(q[n][k])]
 note='Retain existing proposal pending reconciliation.'
 if labels[k]=='GOOD' and prior[k]['proposal']=='propose_putative':note='Concordant candidate evidence; no adoption yet.'
 if k==30:note='Bombcell GOOD does not resolve our within-cluster feature subpopulation; retain hold.'
 if k in [6,38,48]:note='MUA driven by uncertain refractory confidence, not demonstrated contamination; do not automatically reject.'
 if k==41:note='Duration 1190.48 us exceeds 1150-us rule by less than one sample; sensitivity changes NOISE to MUA; refractory evidence remains uncertain.'
 if k==49:note='NON-SOMA is waveform classification, not noise; split-quality sensitivity gives NON-SOMA MUA due uncertain refractory confidence.'
 if actual[k]<50:note='Package NOISE is low-count/metrics-unavailable fallback; not demonstrated waveform artifact.'
 if k==1:note='Two-trough morphology fails the noise rule; prior raw close-event ambiguity remains unresolved.'
 if k==18:note='MUA includes uncertain refractory evidence; already-combined population still requires event attribution.'
 if k==45:note='MUA with evidence above refractory limit supports retaining hold and feature-defined split investigation.'
 rows.append(dict(cluster_id=k,events=int(actual[k]),kilosort_label=prior[k]['automated_label'],our_proposal=prior[k]['proposal'],bombcell_as_exported=baseline[k],bombcell_polarity_aligned=labels[k],noise_failures='; '.join(noise),mua_failures='; '.join(mua),rpv_interpretation=rp,missing_metrics='; '.join(missing),interpretation=note,evidence=f'../../n2-curation02/index.html#c{k}'))
table(D/'all-cluster-comparison.csv',rows);table(D/'polarity-validation.csv',polarity)
# Optional native PC isolation metrics are supplementary and do not override default labels.
pcs=np.load(ks/'pc_features.npy');pci=np.load(ks/'pc_feature_ind.npy');iso=[]
for k in range(56):
 if actual[k]>=50:
  try:
   a,b,c=bc.quality_metrics.get_distance_metrics(pcs,pci,k,cl,p);iso.append(dict(cluster_id=k,isolation_distance=float(a),l_ratio=float(b),status='computed; supplementary'))
  except Exception as e:iso.append(dict(cluster_id=k,isolation_distance=float('nan'),l_ratio=float('nan'),status=repr(e)))
 else:iso.append(dict(cluster_id=k,isolation_distance=float('nan'),l_ratio=float('nan'),status='not attempted: fewer than 50 spikes'))
table(D/'supplementary-isolation.csv',iso)
qiso={k:v.copy() for k,v in q.items()};qiso['isolationDistance']=np.array([r['isolation_distance'] for r in iso]);qiso['Lratio']=np.array([r['l_ratio'] for r in iso]);pp=dict(p,computeDistanceMetrics=True);_,ll=bc.get_quality_unit_type(pp,qiso)
save(D/'isolation-sensitivity.json',dict(labels=ll,changed_cluster_ids=np.flatnonzero(ll!=labels),missing_values_are_not_passes=True))
# One readable matrix and calibrated waveform comparison.
proposals=['propose_putative','hold','withhold'];cats=['GOOD','MUA','NOISE','NON-SOMA'];matrix=np.array([[sum(r['our_proposal']==a and r['bombcell_polarity_aligned']==b for r in rows) for b in cats] for a in proposals])
fig,ax=plt.subplots(figsize=(7,3));ax.imshow(matrix,cmap='Blues');ax.set_xticks(range(4),cats);ax.set_yticks(range(3),proposals)
for i in range(3):
 for j in range(4):ax.text(j,i,str(matrix[i,j]),ha='center',va='center',color='black')
fig.tight_layout();fig.savefig(D/'comparison-matrix.png',dpi=150);plt.close(fig)
fig,axs=plt.subplots(3,3,figsize=(12,9))
for ax,k in zip(axs.ravel(),[6,7,11,32,33,38,41,48,49]):
 ch=int(q['maxChannels'][k]);a=tw[k,:,ch];b=rawmeans[k,ch]*-.6103515625;ax.plot(np.arange(61)/10.08,a/max(abs(a)),label='aligned template');ax.plot(np.arange(61)/10.08,b/max(abs(b)),label='calibrated raw');ax.set_title(f'C{k}: {labels[k]}');ax.set_xlabel('ms within snippet')
ax.legend(fontsize=8);fig.tight_layout();fig.savefig(D/'aligned-waveforms.png',dpi=130);plt.close(fig)
validation=dict(state='passed',clusters=56,events=int(actual.sum()),independent_raw_peak_waveform_replays=len(checks),independent_computed_SNR_and_amplitude_replays=int(sum(actual>=50)),all_finite_waveform_correlations_positive=True,classification_replay=56,excluded_binary481_absent=True,fs=10080,spatial_decay_disabled_by_package=True,low_count_metric_skips=int(sum(actual<50)),package_sources_unmodified=True)
for name,digest in read(O/'provenance.json')['package_source_hashes'].items():assert sha(Path(bc.__file__).parent/name)==digest
save(D/'validation.json',validation)
summary=dict(counts={x:int(sum(labels==x)) for x in cats},good_clusters=np.flatnonzero(labels=='GOOD'),comparison_matrix=matrix,proposal_order=proposals,label_order=cats,low_count_clusters=np.flatnonzero(actual<50),validation=validation)
save(D/'summary.json',summary)
esc=lambda x:html.escape(str(x))
h='''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>N2 Bombcell comparison</title><style>body{font:16px system-ui;line-height:1.55;max-width:1500px;margin:30px auto;padding:20px;color:#183942}table{border-collapse:collapse;font-size:13px}td,th{border:1px solid #ccd;padding:8px;vertical-align:top}img{max-width:100%}.note{background:#edf3e8;padding:20px}a{color:#167169}</style></head><body><h1>N2 Bombcell trial — all 56 clusters</h1><p>8 December 2026 · Official Python Bombcell 0.94 · 10,080 Hz · shank0 N2 · proposals unchanged</p><div class="note"><strong>Diagnostic comparison, not a replacement acceptance ledger.</strong> Polarity-aligned trial: 5 GOOD, 32 MUA, 18 NOISE, 1 NON-SOMA. As-exported control: 44 NOISE, 12 NON-SOMA. Only the disposable second input copy reverses template sign; original data, templates, events and labels remain unchanged.</div><h2>What this resolves—and what it does not</h2><p>GOOD: C7, C11, C30, C32, C33. Four agree with our nine candidates; C30 remains held because Bombcell's passing aggregate metrics do not resolve its internal feature subpopulation. C6/C38/C48 are MUA from insufficient refractory confidence. C41 has a near-threshold duration failure. C49 is non-somatic morphology with uncertain purity. No automatic promotions, rejections, merges or splits are justified by this trial alone.</p><img src="comparison-matrix.png" alt="Cross-tabulation of review proposals and Bombcell labels"><h2>Integration and limitations</h2><ul><li>Official direct Kilosort API, isolated environment; no SpikeInterface installation was necessary. Package defaults were retained except acquisition calibration, recording shape, execution/output settings and physical conversion of two sample-based width thresholds.</li><li>All 53 units with extractable raw snippets show the opposite polarity in exported templates versus calibrated raw. The second trial applies one global template sign inversion in its disposable copy. This is observed representation alignment, not a finding that the sorting itself is invalid. The underlying export/preprocessing sign mechanism remains a follow-up.</li><li>Spatial decay automatically disables at vertical pitch ≥30 um. Optional drift and PC-distance classification are off by default; supplementary PC metrics and label sensitivity are linked below. Missing metrics are not evidence of passing isolation.</li><li>Twelve clusters have fewer than 50 spikes: the package skips their shape metrics and labels them NOISE. This is a low-count fallback, not demonstrated artifact identity.</li><li>RPV uses the package's 90%-confidence sliding method, 1–10 ms search and 0.25-ms censor setting. RPV_status=0 means uncertain; an estimate of 1 in this branch must not be read as measured 100% contamination. These values are not Kilosort's R/Q.</li><li>Waveform width 61 and baseline 10 samples match this export's configured windows; physical time is 10,080 Hz. Extraction uses [spike−21, spike+40), the upstream indexing convention. Shape uses unwhitened templates; amplitude uses detrended raw averages. SNR uses MAD of the averaged baseline, not continuous-recording noise, and can appear high.</li><li>No time masking or duplicate removal. Metrics use first-to-last event time, not an adopted exposure policy. Raw quality guards are not automatically used by Bombcell.</li></ul><h2>Threshold sensitivity, not adopted tuning</h2>'''
for name,s in sens.items():h+=f'<p><strong>{esc(name)}</strong>: changed clusters {esc(s["changed_cluster_ids"].tolist())}; settings {esc(s["changes"])}.</p>'
h+='<p>Allowing uncertain RPV cases to pass is a sensitivity only, not evidence of purity. The one-sample duration sensitivity shows which decisions depend on temporal resolution.</p><h2>Calibrated waveform alignment</h2><img src="aligned-waveforms.png" alt="Nine candidates aligned templates and calibrated raw waveform averages"><h2>All-cluster comparison</h2><p>Scroll horizontally for reasons; prior evidence links refer to the frozen N2 report.</p><div style="overflow:auto"><table><tr>'
cols=['cluster_id','events','kilosort_label','our_proposal','bombcell_polarity_aligned','noise_failures','mua_failures','rpv_interpretation','interpretation']
h+=''.join('<th>'+esc(x)+'</th>' for x in cols)+'</tr>'
for r in rows:h+='<tr>'+''.join('<td>'+ (f'<a href="{r["evidence"]}">C{r[x]}</a>' if x=='cluster_id' else esc(r[x]))+'</td>' for x in cols)+'</tr>'
h+='</table></div><h2>Downloads and provenance</h2><p>'+' · '.join(f'<a href="{x}">{x}</a>' for x in ['all-cluster-comparison.csv','supplementary-isolation.csv','classification-sensitivity.json','isolation-sensitivity.json','polarity-validation.csv','validation.json','summary.json','../parameters-requested.json','../parameters-resolved.json','../provenance.json','../environment-lock.txt'])+'</p></body></html>'
(D/'index.html').write_text(h,encoding='utf-8');print(summary)
