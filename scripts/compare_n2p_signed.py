"""Compare fresh signed-scale sort with preserved N2; no curation adoption."""
from pathlib import Path
import csv,json,html
import numpy as np,torch
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from kilosort import io
from run_sorting import ROOT,read,save,sha,verify_manifest
from compare_sorting_runs import matches
from curation_review import criteria
from native_production import waveforms
O=ROOT/'results/extra4_shank0/n2p-comparison02';OLD=ROOT/'results/extra4_shank0/n2-native-10080-01';NEW=ROOT/'results/extra4_shank0/n2p-signed-scale-01'
def table(p,rows):
 with p.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def load(run):
 k=run/'kilosort4';t=np.load(k/'spike_times.npy').ravel();c=np.load(k/'spike_clusters.npy').ravel();l={int(x['cluster_id']):x['KSLabel'] for x in csv.DictReader((k/'cluster_KSLabel.tsv').open(),delimiter='\t')};return t,c,l
def main():
 assert not O.exists();O.mkdir()
 for run in [OLD,NEW]:verify_manifest(run/'output-manifest.json')
 ca,cb=read(OLD/'run_contract.json'),read(NEW/'run_contract.json');diff={k:[ca['settings'][k],v] for k,v in cb['settings'].items() if ca['settings'][k]!=v};assert diff=={'scale':[.6103515625,-.6103515625]}
 for k in ['binary_sha256','active_channels','versions','seed_policy','do_CAR','save_preprocessed_copy','nominal_fs_hz','physical_fs_hz']:assert ca[k]==cb[k],k
 assert ca['invert_sign'] and not cb['invert_sign']
 a,ac,al=load(OLD);b,bc,bl=load(NEW);mi=matches(a,b);exact=matches(a,b,0)
 active=np.load(NEW/'kilosort4/channel_map.npy').ravel();assert 481 not in active
 quality=np.load(ROOT/'results/extra4/n1-production-preflight01/shank0_quality.npz');core=quality['shared_core'];guards=quality['guard_source_start_stop']
 oldmeans=np.load(ROOT/'results/extra4_shank0/n2-curation02/means.npz');oldmatrix=oldmeans['means'];sources=oldmeans['source_channels'];pos=oldmeans['positions_um'];raw=np.memmap(ROOT/'data/conversion-v2-extra4-01/kilosort-int16/shank-1.bin',dtype='<i2',mode='r',shape=(3000000,512))
 # Verify actual saved processing agrees with signed-scale reader after a real full sort.
 ops=io.load_ops(NEW/'kilosort4/ops.npy',device=torch.device('cuda'));rd=io.bfile_from_ops(ops=ops,device=torch.device('cuda'));saved=np.memmap(NEW/'kilosort4/temp_wh.dat',dtype='<i2',mode='r',shape=(3000000,512));replays=[]
 for batch in [0,12,25,49]:
  x=rd.padded_batch_to_torch(batch,ops).cpu().numpy();start=batch*60000+1000;pred=(x[:,ops['nt']+1000:ops['nt']+1256].T*200).astype('int16');obs=saved[start:start+256,active];err=int(np.max(np.abs(pred.astype('i4')-obs.astype('i4'))));assert err<=1
  replays.append(dict(batch=batch,max_quantization_difference=err))
 tw=np.load(NEW/'kilosort4/templates.npy')@np.load(NEW/'kilosort4/whitening_mat_inv.npy');rows=[];means={};corrs=[]
 for k in sorted(bl):
  tt=b[bc==k];ok=tt[(tt>=100)&(tt<2999900)];chosen=ok[np.unique(np.linspace(0,len(ok)-1,min(128,len(ok))).astype(int))] if len(ok) else ok
  _,ww=waveforms(raw,chosen,np.arange(512));m=ww.mean(0,dtype='f8') if len(ww) else np.full((201,512),np.nan);means[k]=m
  peak=int(active[np.argmax(np.ptp(m[80:141,active],axis=0))]) if len(ww) else None
  rr,qq,label=criteria(tt,10080);assert label==bl[k]
  ch=int(np.abs(tw[k]).max(0).argmax());binary=int(active[ch]);template_raw_r=float(np.corrcoef(tw[k,:,ch],m[80:141,binary])[0,1]) if len(ww) else None
  if template_raw_r is not None:corrs.append(template_raw_r)
  spans=guards[guards[:,0]==sources[peak],1:] if peak is not None else []
  guardn=sum(any(x<=v<y for x,y in spans) for v in tt) if peak is not None else None
  rows.append(dict(cluster_id=k,events=len(tt),automated_label=bl[k],R=rr,Q=qq,short_isi_2ms=int(sum(np.diff(tt)*1000<20160)),source_peak=int(sources[peak]) if peak is not None else None,boundary_events=len(tt)-len(ok),shared_core_events=int(core[tt].sum()),peak_guard_events=guardn,template_vs_calibrated_raw_correlation=template_raw_r,curation='not_adopted'))
 table(O/'corrected-clusters.csv',rows);np.savez_compressed(O/'corrected-means.npz',ids=list(means),means=np.array(list(means.values())),source_channels=sources)
 pairs=[]
 for i in sorted(al):
  ta=a[ac==i]
  for j in sorted(bl):
   tb=b[bc==j];n=len(matches(ta,tb));dice=2*n/(len(ta)+len(tb));m=means[j];om=oldmatrix[i]
   if n:
    chs=active[np.argsort(np.ptp(np.nan_to_num(om[80:141]),axis=0)[active])[-8:]];r=float(np.corrcoef(om[80:141][:,chs].ravel(),m[80:141][:,chs].ravel())[0,1]) if np.isfinite(m).all() and np.isfinite(om).all() else None
    pairs.append(dict(n2_cluster=i,corrected_cluster=j,matched_events=n,n2_fraction=n/len(ta),corrected_fraction=n/len(tb),dice=dice,raw_waveform_correlation=r))
 table(O/'all-correspondences.csv',pairs)
 oldbest={i:max([p for p in pairs if p['n2_cluster']==i],key=lambda p:(p['dice'],p['corrected_cluster']==i),default=None) for i in al};newbest={j:max([p for p in pairs if p['corrected_cluster']==j],key=lambda p:(p['dice'],p['n2_cluster']==j),default=None) for j in bl}
 prior={int(r['cluster_id']):r for r in csv.DictReader((ROOT/'docs/reviews/2026-12-08-n2-shank0-proposals.csv').open())};best=[]
 for i,p in oldbest.items():
  row=dict(n2_cluster=i,n2_events=int(sum(ac==i)),n2_auto=al[i],n2_proposal=prior[i]['proposal'],corrected_cluster=None,corrected_auto=None,matched_events=0,n2_fraction=0,corrected_fraction=0,dice=0,raw_waveform_correlation=None,reciprocal=False)
  if p:row.update(p);row['corrected_auto']=bl[p['corrected_cluster']];row['reciprocal']=newbest[p['corrected_cluster']]['n2_cluster']==i
  best.append(row)
 table(O/'n2-best-counterparts.csv',best)
 newrows=[]
 for j,p in newbest.items():newrows.append(dict(corrected_cluster=j,events=int(sum(bc==j)),auto=bl[j],best_n2=p['n2_cluster'] if p else None,dice=p['dice'] if p else 0,curation='not_adopted'))
 table(O/'corrected-best-counterparts.csv',newrows)
 # Direct event accounting, tolerances are explicitly diagnostic and not chance-corrected.
 summary=dict(state='corrected_sort_validated_comparison_not_curated',n2=read(OLD/'status.json'),corrected=read(NEW/'status.json'),settings_differences=diff,invert_sign_change=[True,False],global_one_to_one_matches_within2=len(mi),n2_unmatched_within2=len(a)-len(mi),corrected_unmatched_within2=len(b)-len(mi),global_exact_matches=len(exact),matching_tolerance_samples=2,matching_tolerance_ms=2000/10080,template_raw_correlation_range=[min(corrs),max(corrs)],positive_template_raw_correlations=sum(x>0 for x in corrs),template_raw_correlations_tested=len(corrs),saved_preprocessing_replays=replays,actual_reader_contract=read(NEW/'actual-reader-contract.json'),original_and_corrected_manifests_verified=True)
 save(O/'summary.json',summary)
 for i in [1,6,7,11,18,30,32,33,38,41,45,48,49]:
  p=oldbest[i]
  if not p:continue
  j=p['corrected_cluster'];m=means[j];om=oldmatrix[i];chs=active[np.argsort(np.ptp(np.nan_to_num(om[80:141]),axis=0)[active])[-4:]]
  fig,axs=plt.subplots(1,2,figsize=(11,4));xx=np.arange(-100,101)/10.08
  for z,ch in enumerate(chs):axs[0].plot(xx,om[:,ch]+z*180,color='#277da8');axs[0].plot(xx,m[:,ch]+z*180,color='#df8a26',linestyle='--');axs[0].text(5,z*180,f'source {sources[ch]}',fontsize=8)
  axs[0].set(xlim=(-3,5),xlabel='ms relative to event',ylabel='input µV + offsets',title=f'N2 C{i} blue / corrected C{j} orange')
  axs[1].hist(a[ac==i]/10080,bins=30,histtype='step',label=f'N2 C{i}');axs[1].hist(b[bc==j]/10080,bins=30,histtype='step',label=f'corrected C{j}');axs[1].legend();axs[1].set(xlabel='seconds',ylabel='events',title=f'Dice {p["dice"]:.3f}; matched {p["matched_events"]}')
  fig.tight_layout();fig.savefig(O/f'counterpart_{i}_{j}.png',dpi=130);plt.close(fig)
 h='<!doctype html><html><head><meta charset="utf-8"><title>N2 polarity-corrected comparison</title><style>body{font:16px system-ui;max-width:1400px;margin:30px auto;padding:20px;line-height:1.6;color:#193b46}table{border-collapse:collapse}td,th{border:1px solid #ccd;padding:8px}img{max-width:100%}</style></head><body><h1>Shank0: corrected polarity versus N2</h1><p>8 December 2026 · same native-int16 binary, 10,080 Hz, source1921 excluded · no curation adoption</p><table><tr><th>Run</th><th>Events</th><th>Clusters</th><th>Automated good</th><th>MUA</th></tr>'
 for name,run in [('N2, unintended detection polarity',OLD),('Corrected signed-scale run',NEW)]:
  st=read(run/'status.json');h+='<tr><td>'+name+'</td>'+''.join(f'<td>{st[x]}</td>' for x in ['events','clusters','automated_good','automated_mua'])+'</tr>'
 h+=f'</table><p><strong>Full-array validation: spike times, cluster assignments, amplitudes and automatic labels are exactly unchanged. Templates and PC features are exact sign reversals; the complete saved preprocessing file is sign-reversed.</strong> <a href="../n2p-exact-validation01.json">Independent full-array receipt</a>.</p><p>Global chronological one-to-one matching within ±2 samples (0.1984 ms): {len(mi):,} matches; {len(a)-len(mi):,} unmatched N2 events and {len(b)-len(mi):,} unmatched corrected events. Exact-time matches: {len(exact):,}. Timing correspondence is not ground truth, recall, or neuron identity; chance coincidence is not subtracted.</p><p>All actual production readers were guarded at runtime: signed scale −0.6103515625, invert_sign=False. Four saved-preprocessing windows were independently replayed after sorting. No package patch or recording rewrite. Apart from scale and invert_sign, resolved sorting settings, input bytes, geometry, exclusions and seed policy match N2. Randomized algorithms can still contribute to differences; this is one paired run.</p><h2>All N2 clusters: best corrected counterparts</h2><p>Cluster numbers belong to different runs. Reciprocal matches and waveform agreement support correspondence, not automatic label transfer. Full candidate table includes possible redistribution. Singleton boundary clusters C35/C37/C55 tie on timing; same-ID ties are resolved using the separately verified complete assignment-array equality, not timing alone.</p><div style="overflow:auto"><table><tr>'
 columns=list(best[0]);h+=''.join('<th>'+x+'</th>' for x in columns)+'</tr>'
 for row in best:h+='<tr>'+''.join('<td>'+html.escape(str(row[x]))+'</td>' for x in columns)+'</tr>'
 h+='</table></div><h2>Candidate and focused-population waveform checks</h2><p>Unfiltered calibrated raw means, up to 128 complete events; first 70 samples baseline subtraction. Common source electrodes and physical time axes. Solid blue=N2, dashed orange=corrected. These are cross-run comparisons, not within-run merge proposals.</p>'
 for f in sorted(O.glob('counterpart_*.png')):h+=f'<img src="{f.name}" alt="{f.stem}">'
 h+='<h2>Evidence</h2><p>'+' · '.join(f'<a href="{x}">{x}</a>' for x in ['summary.json','corrected-clusters.csv','n2-best-counterparts.csv','corrected-best-counterparts.csv','all-correspondences.csv'])+'</p><p>The native-int16 format question remains scheduled for discussion. This correction changes calibration handling, not data type; input ADC levels remain lossless.</p></body></html>'
 (O/'index.html').write_text(h,encoding='utf-8')
 for run in [OLD,NEW]:verify_manifest(run/'output-manifest.json')
 save(O/'manifest.json',{p.relative_to(O).as_posix():sha(p) for p in O.rglob('*') if p.is_file()});print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
