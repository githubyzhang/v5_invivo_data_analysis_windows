"""Validate completed native-int16 sort and prepare CP2 inventory, not curation."""
from pathlib import Path
import csv,json,html
import numpy as np,torch
from kilosort.io import load_ops
from run_sorting import ROOT,read,save,sha,verify_manifest

def main():
    run=ROOT/'results/extra4_shank0/cp2-native-int16-01';out=ROOT/'results/extra4_shank0/cp2-validation01'
    assert not out.exists();status=read(run/'status.json');assert status['state']=='complete_review_pending'
    verify_manifest(run/'output-manifest.json');c=read(run/'config.json');contract=read(run/'run_contract.json')
    src=run/'kilosort4';load=lambda n:np.load(src/(n+'.npy'),allow_pickle=False)
    ops=load_ops(src/'ops.npy',device=torch.device('cpu'))
    assert ops['data_dtype']=='int16' and ops['invert_sign'] and ops['do_CAR']
    assert ops['settings']['scale']==.6103515625 and ops['settings']['fs']==10000
    active=load('channel_map').ravel();assert len(active)==511 and 481 not in active
    mapping=np.genfromtxt(ROOT/c['mapping_path'],delimiter=',',names=True,dtype=int)
    assert 1921 not in mapping['original_channel_id'][active]
    for n in ['templates','amplitudes','channel_positions','whitening_mat','whitening_mat_inv']:
        assert np.isfinite(load(n)).all(),n
    t=load('spike_times').ravel();cl=load('spike_clusters').ravel()
    labels={int(r['cluster_id']):r['KSLabel'] for r in csv.DictReader((src/'cluster_KSLabel.tsv').open(),delimiter='\t')}
    counts={int(k):int(v) for k,v in zip(*np.unique(cl,return_counts=True))}
    assert sum(counts.values())==status['events'] and len(counts)==status['clusters']
    assert t.min()>=0 and t.max()<c['samples'] and len(t)==len(cl)
    pre=src/'temp_wh.dat';saved=int(ops['batch_size']*ops['Nbatches']);assert pre.stat().st_size==saved*512*2 and saved>=c['samples']
    mm=np.memmap(pre,dtype='<i2',mode='r',shape=(saved,512))
    assert not np.any(mm[:c['samples'],481]);del mm
    old=ROOT/'results/extra4_shank0/w7b-exclude248-01';selection=read(ROOT/'configs/extra4_shank0_working_run.json')
    assert sha(old/'output-manifest.json')==selection['run_manifest_sha256']
    verify_manifest(old/'output-manifest.json')
    for name,digest in c['pinned_files'].items():assert sha(ROOT/name)==digest,name
    oldlabels=list(csv.DictReader((old/'kilosort4/cluster_KSLabel.tsv').open(),delimiter='\t'))
    comparison=[dict(run='historical',events=read(old/'status.json')['events'],clusters=len(oldlabels),automated_good=sum(r['KSLabel']=='good' for r in oldlabels),automated_mua=sum(r['KSLabel']=='mua' for r in oldlabels)),dict(run='native_int16',**{k:status[k] for k in ['events','clusters','automated_good','automated_mua']})]
    out.mkdir()
    with (out/'clusters.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['run_id','cluster_id','automated_label','events','curation_state']);w.writeheader()
        for k in sorted(counts):w.writerow(dict(run_id=c['run_id'],cluster_id=k,automated_label=labels[k],events=counts[k],curation_state='not_reviewed'))
    summary=dict(state='cp2_complete_validated_review_pending',run_path=run.relative_to(ROOT).as_posix(),status=status,
        comparison_inventory_only=comparison,active_channels=511,excluded_source=1921,excluded_binary=481,
        source_dtype='int16',effective_input_uv_per_count=-.6103515625,sorter_fs=10000,physical_fs=10080,samples=c['samples'],
        saved_preprocessing_samples=saved,saved_preprocessing_excluded_column_zero=True,
        all_output_hashes_verified=True,historical_output_hashes_verified=True,input_pins_unchanged=True,
        output_manifest_sha256=sha(run/'output-manifest.json'),config_sha256=sha(ROOT/'configs/extra4_shank0_cp2_native.json'),
        validation_script_sha256=sha(Path(__file__)),unit_acceptance=False,cluster_correspondence_not_yet_reviewed=True)
    save(out/'summary.json',summary)
    keys=['run','events','clusters','automated_good','automated_mua']
    table='<table><tr>'+''.join('<th>'+k+'</th>' for k in keys)+'</tr>'+''.join('<tr>'+''.join('<td>'+html.escape(str(r[k]))+'</td>' for k in keys)+'</tr>' for r in comparison)+'</table>'
    body='<!doctype html><meta charset="utf-8"><title>CP2 native int16 sort</title><style>body{font:17px system-ui;max-width:1050px;margin:40px auto;line-height:1.6;padding:20px;color:#193b46}table{border-collapse:collapse}td,th{border:1px solid #ccd;padding:12px}</style><h1>CP2: native int16 shank0 sort</h1><p>Completed and validated; scientific review remains CP3.</p>'+table+'<p>Automated labels are not accepted neurons. Cluster IDs belong to their own runs. These totals do not establish improvement, deterioration, neuron correspondence, or the isolated effect of float16 rounding.</p><p>Native package int16 input, unchanged source ordering and probe. Source1921 excluded as binary481. 511 active channels; all 3,000,000 original samples. Scale 0.6103515625 with one sign inversion; historical sorter clock 10,000 Hz retained, physical time 10,080 Hz.</p><p>Validated output hashes, shapes, event accounting, finite arrays, resolved settings, source mapping, saved preprocessing and unchanged input pins. Historical output manifest and all its payloads also verified. No curation or new analysis mask applied.</p><p><a href="clusters.csv">All new clusters: inventory only</a> · <a href="summary.json">Validation summary</a> · <a href="../cp2-native-int16-01/kilosort4/kilosort4.log">Sorter log</a></p>'
    # Log filename is checked rather than assuming it exists.
    if not (src/'kilosort4.log').exists():body=body.replace(' · <a href="../cp2-native-int16-01/kilosort4/kilosort4.log">Sorter log</a>','')
    (out/'index.html').write_text(body,encoding='utf-8')
    save(out/'manifest.json',{p.name:sha(p) for p in out.iterdir() if p.is_file()})
    summary['review_manifest_sha256']=sha(out/'manifest.json');save(ROOT/'configs/extra4_cp2_native_result.v1.json',summary)
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
