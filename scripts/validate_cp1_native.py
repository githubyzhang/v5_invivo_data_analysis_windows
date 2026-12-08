"""Prepare native int16 preflight and exercise actual Kilosort readers; never sort."""
from pathlib import Path
import csv,json,copy,importlib.metadata as md
import numpy as np,h5py,torch
from kilosort.io import BinaryRWFile,BinaryFiltered,load_probe
from kilosort.preprocessing import get_highpass_filter
from run_sorting import ROOT,read,save,sha,run
OUT=ROOT/'results/extra4_shank0/cp1-native-preflight01'
CONFIG=ROOT/'configs/extra4_shank0_cp2_native.proposed.json'
def main():
    assert not OUT.exists() and not CONFIG.exists();OUT.mkdir(parents=True)
    folder=ROOT/'data/conversion-v2-extra4-01/kilosort-int16';meta=read(folder/'export.json');bundle=meta['contract']['bundles'][0]
    assert bundle['name']=='shank-1';ids=np.array(bundle['source_channel_indices'])
    binary=folder/'shank-1.bin';probe=folder/'shank-1.probe.json'
    expected=read(ROOT/'results/extra4/conversion-v2-audit01/output-hashes.json')
    for p in [binary,probe,folder/'export.json']:assert sha(p)==expected[p.relative_to(ROOT).as_posix()]
    cross=list(csv.DictReader((ROOT/'results/extra4/conversion-v2-audit01/channel-order-crosswalk.csv').open()))
    rr=sorted([r for r in cross if int(r['shank_zero_based'])==0],key=lambda r:int(r['new_binary_channel']))
    mapping=OUT/'channel_map.csv'
    with mapping.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['binary_channel','original_channel_id','shank_zero_based','x_um','y_um']);w.writeheader()
        for r in rr:w.writerow(dict(binary_channel=int(r['new_binary_channel']),original_channel_id=int(r['source_channel']),shank_zero_based=0,x_um=int(float(r['local_x_um'])),y_um=int(float(r['y_um']))))
    basepath=ROOT/'results/extra4_shank0/w7b-exclude248-01/run_contract.json';base=read(basepath)
    cfg=read(ROOT/'configs/extra4_shank1_w15a.json')
    cfg.update(state='preflight_only',authorization='User authorized CP1 validation only; CP2 sorting requires subsequent instruction.',
        shank_zero_based=0,run_id='cp2-native-int16-01',output_path='results/extra4_shank0/cp2-native-int16-01',
        binary_path=binary.relative_to(ROOT).as_posix(),probe_path=probe.relative_to(ROOT).as_posix(),mapping_path=mapping.relative_to(ROOT).as_posix(),
        data_dtype='int16',channel_order='package_source_ascending',excluded_binary_channels=[481],excluded_source_channels=[1921],
        export_metadata_path=(folder/'export.json').relative_to(ROOT).as_posix(),settings_overrides={'scale':0.6103515625},invert_sign=True,
        save_preprocessed_copy=True,scientific_scope='Proposed historical-versus-native workflow comparison; CP1 preflight only, no sorting or adoption.')
    assert ids[481]==1921
    pins=[binary,probe,folder/'export.json',mapping,basepath,ROOT/'scripts/run_sorting.py',ROOT/'scripts/shank_input.py',ROOT/'.venv/Lib/site-packages/kilosort/io.py',ROOT/'.venv/Lib/site-packages/kilosort/preprocessing.py']
    cfg['pinned_files']={p.relative_to(ROOT).as_posix():sha(p) for p in pins};save(CONFIG,cfg)
    run(CONFIG,preflight_output=OUT/'runner-preflight.json')
    # Preflight-only configuration must not reach launch code.
    try:run(CONFIG)
    except ValueError as e:assert 'authorization' in str(e)
    else:raise AssertionError('Preflight-only config allowed sorting')
    active=np.delete(np.arange(512),481);scale=.6103515625;checks=[]
    assert torch.cuda.is_available();assert torch.cuda.get_device_name()==base['gpu']
    devices=['cpu','cuda']
    with h5py.File(meta['contract']['source'],'r') as source,h5py.File(ROOT/'data/conversion-v2-extra4-01/extra_4_input_volts_float32.h5','r') as volts:
        reader=BinaryRWFile(binary,512,fs=10000,dtype='int16',scale=scale,device=torch.device('cpu'))
        for a in [0,59980,994380,1500000,2999872]:
            b=min(a+128,3000000);raw=source['signals'][ids,a:b].T
            np.testing.assert_array_equal(reader[a:b],raw.astype('f8')*scale)
            np.testing.assert_allclose(-reader[a:b],volts['signals'][ids,a:b].T.astype('f8')*1e6,rtol=0,atol=.0002)
        for device in devices:
            dev=torch.device(device);hp=get_highpass_filter(fs=10000,cutoff=300,device=dev)
            filtered=BinaryFiltered(binary,512,fs=10000,NT=60000,nt=61,nt0min=20,dtype='int16',scale=scale,invert_sign=True,chan_map=active,do_CAR=True,hp_filter=hp,device=dev)
            plain=BinaryRWFile(binary,512,fs=10000,NT=60000,nt=61,nt0min=20,dtype='int16',scale=scale,device=dev)
            # Alternate calibration route uses a signed scale and no inversion.
            alternate=BinaryFiltered(binary,512,fs=10000,NT=60000,nt=61,nt0min=20,dtype='int16',scale=-scale,invert_sign=False,chan_map=active,do_CAR=True,hp_filter=hp,device=dev)
            for batch in [0,16,49]:
                x=plain.padded_batch_to_torch(batch)[active];expected_x=-x;expected_x-=expected_x.mean(1,keepdim=True);expected_x-=torch.median(expected_x,0)[0]
                actual=filtered.padded_batch_to_torch(batch,skip_preproc=True)
                torch.testing.assert_close(actual,expected_x,rtol=0,atol=0)
                hpactual=filtered.padded_batch_to_torch(batch);hpexpected=alternate.padded_batch_to_torch(batch)
                torch.testing.assert_close(hpactual,hpexpected,rtol=0,atol=0)
                assert hpactual.shape==(511,60122) and torch.isfinite(hpactual).all()
                checks.append(dict(device=device,batch=batch,shape=list(hpactual.shape),sign_center_car_exact=True,highpass_signed_scale_equivalence_exact=True))
            a=100000;b=a+256;direct=filtered[a:b];alternative=alternate[a:b]
            torch.testing.assert_close(direct,alternative,rtol=0,atol=0)
    for name,digest in cfg['pinned_files'].items():assert sha(ROOT/name)==digest,name
    summary=dict(state='cp1_passed_no_sorting',config=CONFIG.relative_to(ROOT).as_posix(),config_sha256=sha(CONFIG),reader_windows=5,
        checks=checks,gpu=torch.cuda.get_device_name(),preflight_only_launch_rejected=True,binary_and_probe_unchanged=True,
        dtype='int16',scale=scale,invert_sign=True,effective_input_uv_per_count=-scale,excluded_source=1921,excluded_binary=481,
        sorter_fs=10000,physical_fs=10080,clock_override_explicit=True,full_recording_counts_verified_in_prior_conversion_audit=True,
        historical_settings_changes={'scale':[1000000,scale]},historical_invocation_changes={'data_dtype':['float32','int16'],'invert_sign':[False,True]},
        limitation='Reader/CAR/highpass CPU and GPU validation; no full whitening, drift, clustering or sorting run.',script_sha256=sha(Path(__file__)))
    save(OUT/'summary.json',summary);save(OUT/'manifest.json',{p.name:sha(p) for p in OUT.iterdir() if p.is_file()})
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
