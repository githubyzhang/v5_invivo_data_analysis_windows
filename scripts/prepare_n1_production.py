"""Prepare four 10080-Hz native configs and real-input preflights; never sort."""
from pathlib import Path
import csv,copy,json,shutil,html
import numpy as np,h5py,torch
from kilosort.io import BinaryRWFile,BinaryFiltered
from kilosort.preprocessing import get_highpass_filter
from run_sorting import ROOT,read,save,sha,prepare
from native_production import validate_contract,second_edges,seconds,rate,waveforms,padded_intervals

OUT=ROOT/'results/extra4/n1-production-preflight01'
FOLDER=ROOT/'data/conversion-v2-extra4-01/kilosort-int16'
RUNS=['w7b-exclude248-01','w15a-allchannels01','w15b-exclude54-14801','w15c-exclude25901']
EXCLUSIONS=[[1921],[],[872,353],[2045]]

def table(path,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    paths=[ROOT/f'configs/extra4_shank{s}_n{s+2}_native.proposed.json' for s in range(4)]
    assert not OUT.exists() and all(not p.exists() for p in paths)
    OUT.mkdir(parents=True)
    meta=read(FOLDER/'export.json');expected=read(ROOT/'results/extra4/conversion-v2-audit01/output-hashes.json')
    quality=ROOT/'results/extra4/corrected-quality01'
    qr=list(csv.DictReader((quality/'channels.csv').open()))
    flat=list(csv.DictReader((quality/'flat_intervals.csv').open()))
    concurrent=np.load(quality/'concurrency.npz')
    summary=[];exclusion_rows=[];allmaps=[];checks=[]
    assert torch.cuda.is_available()
    with h5py.File(meta['contract']['source'],'r') as source:
        for s,configpath in enumerate(paths):
            bundle=next(b for b in meta['contract']['bundles'] if b['name']==f'shank-{s+1}')
            ids=np.array(bundle['source_channel_indices']);probe=bundle['probe'];N=meta['contract']['source_shape'][1]
            binary=FOLDER/f'shank-{s+1}.bin';probepath=FOLDER/f'shank-{s+1}.probe.json'
            for p in [binary,probepath,FOLDER/'export.json']:assert sha(p)==expected[p.relative_to(ROOT).as_posix()]
            rows=[dict(binary_channel=b,original_channel_id=int(g),shank_zero_based=s,x_um=probe['xc'][b],y_um=probe['yc'][b]) for b,g in enumerate(ids)]
            mapping=OUT/f'shank{s}_channel_map.csv';table(mapping,rows);allmaps.extend(rows)
            bad=[int(np.flatnonzero(ids==g)[0]) for g in EXCLUSIONS[s]]
            basepath=ROOT/f'results/extra4_shank{s}/{RUNS[s]}/run_contract.json';base=read(basepath)
            cfg=read(ROOT/'configs/extra4_shank0_cp2_native.proposed.json')
            cfg.update(state='preflight_only',authorization='N1 production setup authorized; sorting belongs to the subsequent shank round.',shank_zero_based=s,
                run_id=f'n{s+2}-native-10080-01',output_path=f'results/extra4_shank{s}/n{s+2}-native-10080-01',
                binary_path=binary.relative_to(ROOT).as_posix(),probe_path=probepath.relative_to(ROOT).as_posix(),mapping_path=mapping.relative_to(ROOT).as_posix(),
                nominal_fs_hz=10080,physical_fs_hz=10080,settings_reference=basepath.relative_to(ROOT).as_posix(),
                settings_overrides=dict(fs=10080,scale=.6103515625),excluded_binary_channels=bad,excluded_source_channels=EXCLUSIONS[s],
                scientific_scope='Native production preparation, not scientific subset adoption; full original sample axis; no time masking.',save_preprocessed_copy=True)
            pins=[binary,probepath,FOLDER/'export.json',mapping,basepath,ROOT/'scripts/run_sorting.py',ROOT/'scripts/shank_input.py',ROOT/'scripts/native_production.py',
                  ROOT/'.venv/Lib/site-packages/kilosort/io.py',ROOT/'.venv/Lib/site-packages/kilosort/preprocessing.py']
            cfg['pinned_files']={p.relative_to(ROOT).as_posix():sha(p) for p in pins};save(configpath,cfg)
            c,out,binary,geometry,active,info=prepare(configpath,preflight=True);validate_contract(c,info['settings'])
            assert not out.exists();save(OUT/f'shank{s}_runner_preflight.json',info)
            try:prepare(configpath)
            except ValueError as e:assert 'authorization' in str(e)
            else:raise AssertionError('Preflight-only config could launch')
            reader=BinaryRWFile(binary,512,fs=10080,dtype='int16',scale=.6103515625,device=torch.device('cpu'))
            for a in [0,59980,994380,1500000,N-128]:
                raw=source['signals'][ids,a:a+128].T
                np.testing.assert_array_equal(reader[a:a+128],raw.astype('f8')*.6103515625)
            del reader
            mm=np.memmap(binary,dtype='<i2',mode='r',shape=(N,512));ch=active[:8];tt,w=waveforms(mm,[100,1500000,N-101],ch)
            for j,t in enumerate(tt):
                ref=source['signals'][ids[ch],int(t)-100:int(t)+101].T.astype('f4')*np.float32(-.6103515625);ref-=np.median(ref[:70],axis=0)
                np.testing.assert_array_equal(w[j],ref)
            del mm
            for device in ['cpu','cuda']:
                dev=torch.device(device);hp=get_highpass_filter(fs=10080,cutoff=info['settings']['highpass_cutoff'],device=dev)
                common=dict(fs=10080,NT=60000,nt=61,nt0min=20,dtype='int16',chan_map=active,do_CAR=True,hp_filter=hp,device=dev)
                a=BinaryFiltered(binary,512,scale=.6103515625,invert_sign=True,**common)
                b=BinaryFiltered(binary,512,scale=-.6103515625,invert_sign=False,**common)
                for batch in [0,49]:
                    x=a.padded_batch_to_torch(batch);y=b.padded_batch_to_torch(batch)
                    torch.testing.assert_close(x,y,rtol=0,atol=0);assert x.shape==(len(active),60122) and torch.isfinite(x).all()
                    checks.append(dict(shank=s,device=device,batch=batch,active_channels=len(active),calibration_highpass_equivalence_exact=True))
                del a,b,x,y
            # Source-keyed guards from corrected raw audit; no re-timing old detector warnings.
            guardrows=[]
            for g in ids:
                spans=[(int(r['start']),int(r['stop'])) for r in flat if r['representation']=='raw' and int(r['source_channel'])==g]
                merged=padded_intervals(spans,N)
                expectedrow=next(r for r in qr if int(r['source_channel'])==g)
                assert int(np.diff(merged,axis=1).sum())==int(expectedrow['raw_guard_samples'])
                for a,b in merged:guardrows.append([int(g),int(a),int(b)])
            guard=np.asarray(guardrows,dtype='i8').reshape(-1,3)
            np.savez_compressed(OUT/f'shank{s}_quality.npz',guard_source_start_stop=guard,shared_core=concurrent[f'shank{s}_raw_flat']>=256)
            for g,b in zip(EXCLUSIONS[s],bad):
                r=next(r for r in qr if int(r['source_channel'])==g)
                exclusion_rows.append(dict(shank=s,source_channel=g,old_binary=r['old_binary'],native_binary=b,raw_guard_fraction=int(r['raw_guard_samples'])/N,raw_flat_fraction=int(r['raw_flat_samples'])/N,reason='Retain selected historical source exclusion: corrected raw audit confirms persistent impairment; no universal threshold.'))
            changes={k:[base['settings'].get(k),v] for k,v in info['settings'].items() if base['settings'].get(k)!=v}
            assert set(changes)=={'fs','scale'}
            for p,digest in cfg['pinned_files'].items():assert sha(ROOT/p)==digest
            summary.append(dict(shank=s,config=configpath.relative_to(ROOT).as_posix(),config_sha256=sha(configpath),active_channels=len(active),excluded_source_channels=EXCLUSIONS[s],excluded_binary_channels=bad,settings_changes=changes,samples=N,duration_seconds=float(seconds(N)),production_path=cfg['output_path'],output_not_created=not out.exists(),shared_core_samples=int((concurrent[f'shank{s}_raw_flat']>=256).sum())))
            print('Shank',s,'native production preflight passed',flush=True)
    table(OUT/'exclusions.csv',exclusion_rows);table(OUT/'channel_maps.csv',allmaps)
    edges=second_edges(N);assert edges[-1]==N and np.diff(edges).sum()==N
    result=dict(state='n1_preflight_complete_no_sorting',sorter_fs_hz=10080,physical_fs_hz=10080,shanks=summary,reader_windows=20,raw_waveform_replays=12,cpu_cuda_checks=checks,
        corrected_guard_channel_checks=2048,final_second_bin_samples=int(np.diff(edges)[-1]),final_second_bin_seconds=float(seconds(np.diff(edges)[-1])),
        generic_coincidence='unavailable_for_native_production; historical float16/10000-Hz detector warnings are not silently reused',
        quality_policy='annotation only; raw flat minimum10 samples, guard padding500 samples retained from audited definition (49.603ms); shared core >=256 of512 raw channels; no temporal censoring adopted',
        boundary_policy='201-sample complete waveform windows; [100,N-100), descriptive context filter only, no production event exclusion adopted',
        fixed_sample_settings='batch_size60000, nt61, nt0min20 remain unchanged; physical durations change with fs. highpass300Hz and duplicate_spike_ms0.25 retain physical definitions.',
        disk_free_bytes=shutil.disk_usage(ROOT).free,gpu=torch.cuda.get_device_name(),script_sha256=sha(Path(__file__)),
        limitations='Reader/calibration/filtering and config preflight only; full whitening/drift/clustering not exercised. Historical baseline/curation scripts are not native-compatible; N2 must use production helpers and validate its report adapter. Joint runner remains J1.')
    save(OUT/'summary.json',result)
    text='<html><head><meta charset="utf-8"><title>N1 production preflight</title><style>body{font:16px system-ui;max-width:1100px;margin:40px auto;line-height:1.6}td,th{padding:10px;border:1px solid #ccc}table{border-collapse:collapse}pre{white-space:pre-wrap}</style></head><body><h1>N1: native-int16 production setup</h1><p>10,080 Hz · four independent shanks · no sorting launched</p><table><tr><th>Shank</th><th>Excluded source IDs</th><th>Native columns</th><th>Active channels</th></tr>'
    for r in summary:text+=f'<tr><td>{r["shank"]}</td><td>{r["excluded_source_channels"]}</td><td>{r["excluded_binary_channels"]}</td><td>{r["active_channels"]}</td></tr>'
    text+='</table><p>All 3,000,000 samples retained: 297.619047619 seconds. Preflight-only configs cannot launch sorting. Exclusions retain source identities supported by corrected raw evidence. No new unit acceptance or time-exclusion policy.</p><h2>Validation and limitations</h2><pre>'+html.escape(json.dumps(result,indent=2))+'</pre><p><a href="exclusions.csv">Exclusion evidence</a> · <a href="channel_maps.csv">Source mappings</a> · <a href="summary.json">Summary</a></p></body></html>'
    (OUT/'index.html').write_text(text,encoding='utf-8')
    save(OUT/'manifest.json',{p.name:sha(p) for p in OUT.iterdir() if p.is_file()})
    save(ROOT/'configs/extra4_n1_production_setup.v1.json',dict(state='validated_preflight_not_sorted',report=OUT.relative_to(ROOT).as_posix()+'/index.html',manifest_sha256=sha(OUT/'manifest.json'),summary=result,
        quality_input_hashes={p.relative_to(ROOT).as_posix():sha(p) for p in [quality/'summary.json',quality/'channels.csv',quality/'flat_intervals.csv',quality/'concurrency.npz']}))
    print('N1 complete: four preflight-only configs; no sorts launched',flush=True)

if __name__=='__main__':main()
