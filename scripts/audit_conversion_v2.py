"""Windows acceptance of published converter 2.0.0; preserve original recordings."""
from pathlib import Path
import json,csv,hashlib,time,sys,platform,importlib.metadata as md,subprocess,shutil
import h5py,numpy as np
from cnea_v5_data_conversion import convert_adc,export_kilosort,probe_geometry,verify_raw
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/extra4/conversion-v2-audit01'
RAW=Path('C:/DATA/cnea_data/invivo/26-11-06/0192/extra_4.h5')
OLD=RAW.with_name('extra_4_signals.h5')
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dump(p,d):p.write_text(json.dumps(d,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else str(x)),encoding='utf-8')
def writecsv(p,rows):
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def synthetic():
    out=OUT/'synthetic';out.mkdir();checks=[]
    def passed(name,**extra):checks.append(dict(test=name,status='passed',**extra))
    def reject(name,fn,types=(ValueError,FileExistsError)):
        try:fn()
        except types as e:passed(name,exception=type(e).__name__,message=str(e))
        else:raise AssertionError('Unexpected acceptance: '+name)
    raw=out/'codes.h5';x=((np.arange(4096)[:,None]*17+np.arange(4096)[None,:])%4096).astype('u2')
    with h5py.File(raw,'x') as f:f.create_dataset('signals',data=x,chunks=(4096,256))
    rawsha=sha(raw);base=dict(dataset='signals',layout='channels-samples',fs=10080,adc_range_v=1.,gain=-400.,channel_stop=16,block_channels=16,block_samples=256,compression='lzf')
    for dtype in ['float32','float64']:
        for referred,offset in [(False,0.),(True,0.),(True,.5)]:
            dest=out/f'{dtype}-{referred}-{offset}.h5';kw=dict(base,output_dtype=dtype,input_referred=referred,offset=offset)
            convert_adc(raw,dest,**kw)
            expect=((x[:16].astype('f8')/4096-offset)/(-400 if referred else 1)).astype(dtype)
            with h5py.File(dest,'r') as f:
                np.testing.assert_array_equal(f['signals'][:],expect);assert f.attrs['conversion_complete']
                assert len(np.unique(f['signals'][0]))==4096
            convert_adc(raw,dest,resume=True,**kw);passed(f'{dtype} referred={referred} offset={offset} all 4096 codes and completed resume')
    reject('reject float16 output',lambda:convert_adc(raw,out/'bad16.h5',**dict(base,output_dtype='float16')))
    reject('reject source overwrite',lambda:convert_adc(raw,raw,**base))
    reject('reject merged levels from excessive offset',lambda:convert_adc(raw,out/'merged.h5',**dict(base,offset=1e20)))
    reject('reject zero gain',lambda:convert_adc(raw,out/'zero.h5',**dict(base,gain=0)))
    wrong=out/'wrong.h5'
    with h5py.File(wrong,'x') as f:f.create_dataset('signals',shape=(2048,8),dtype='u2')
    reject('reject reduced raw structure',lambda:verify_raw(wrong))
    class Stop(Exception):pass
    def stop(done,total):
        if done>=8192:raise Stop('Cooperative test interruption after verified block')
    interrupted=out/'interrupted.h5'
    reject('cooperative voltage interruption',lambda:convert_adc(raw,interrupted,progress=stop,**dict(base,input_referred=True)),(Stop,))
    with h5py.File(interrupted,'r') as f:assert not f.attrs['conversion_complete']
    reject('reject resume calibration mismatch',lambda:convert_adc(raw,interrupted,resume=True,**dict(base,input_referred=True,adc_range_v=3.3)))
    convert_adc(raw,interrupted,resume=True,**dict(base,input_referred=True))
    with h5py.File(interrupted,'r') as f:np.testing.assert_array_equal(f['signals'][:],(x[:16].astype('f8')/4096/-400).astype('f4'))
    passed('interrupted voltage resumes exactly')
    corrupt=out/'corrupt-voltage.h5';shutil.copyfile(interrupted,corrupt)
    with h5py.File(corrupt,'r+') as f:f['signals'][0,0]=12
    reject('reject corrupted committed voltage',lambda:convert_adc(raw,corrupt,resume=True,**dict(base,input_referred=True)),(OSError,))
    for mode,args in [('vitro',dict(array='in-vitro')),('vivo',dict(array='in-vivo')),('single',dict(array='in-vivo',shank=3)),('split',dict(array='in-vivo',split_shanks=True))]:
        p=out/mode;export_kilosort(raw,p,fs=10080,adc_range_v=1.,gain=-400,block_samples=256,**args)
        m=json.loads((p/'export.json').read_text());assert m['export_complete']
        for b in m['contract']['bundles']:
            arr=np.memmap(p/(b['name']+'.bin'),dtype='<i2',mode='r',shape=(4096,len(b['source_channel_indices'])))
            np.testing.assert_array_equal(arr,x[b['source_channel_indices']].T)
        export_kilosort(raw,p,fs=10080,adc_range_v=1.,gain=-400,block_samples=256,resume=True,**args)
        passed(mode+' counts exact, order and completed resume')
    exp=out/'interrupted-export'
    def estop(done,total):
        if done>=512:raise Stop('Interrupted export')
    ek=dict(array='in-vivo',split_shanks=True,fs=10080,adc_range_v=1.,gain=-400,block_samples=256)
    reject('cooperative export interruption',lambda:export_kilosort(raw,exp,progress=estop,**ek),(Stop,))
    assert not json.loads((exp/'export.json').read_text())['export_complete']
    with (exp/'shank-1.bin').open('ab') as f:f.write(b'uncommitted tail')
    export_kilosort(raw,exp,resume=True,**ek)
    for n in range(1,5):assert sha(exp/f'shank-{n}.bin')==sha(out/'split'/f'shank-{n}.bin')
    passed('export resumes and removes uncommitted tail exactly')
    with (exp/'shank-1.bin').open('r+b') as f:f.write(b'\xff\x7f')
    reject('reject corrupted committed export',lambda:export_kilosort(raw,exp,resume=True,**ek))
    high=out/'high.h5'
    with h5py.File(high,'x') as f:
        ds=f.create_dataset('signals',shape=(4096,3),dtype='u2');ds[0,0]=4096
    verify_raw(high);passed('structural verify intentionally does not scan ADC codes')
    reject('voltage rejects out-of-range code',lambda:convert_adc(high,out/'high-v.h5',**base))
    reject('export rejects out-of-range code',lambda:export_kilosort(high,out/'high-k',**ek))
    cmd=[sys.executable,'-m','cnea_v5_data_conversion',str(raw),'--verify-raw']
    result=subprocess.run(cmd,capture_output=True,text=True);assert result.returncode==0;passed('CLI verify-raw',stdout=result.stdout)
    assert sha(raw)==rawsha;passed('synthetic source hash unchanged')
    dump(OUT/'synthetic-checks.json',checks);print('Synthetic checks passed:',len(checks),flush=True)
def geometry():
    # Existing independently retained per-electrode release mapping is the oracle.
    rows=list(csv.DictReader((ROOT/'results/extra4/w17-release-v1/channel_map.csv').open()))
    mapped=[]
    for s in range(4):
        channels,p=probe_geometry('in-vivo',shank=s+1);old={int(r['original_channel_id']):r for r in rows if int(r['shank'])==s}
        assert len(channels)==512 and set(channels)==set(old)
        for b,ch in enumerate(channels):
            r=old[ch];assert p['xc'][b]-350*s==float(r['local_x_um']) and p['yc'][b]==float(r['local_y_um'])
            assert p['kcoords'][b]==s
            mapped.append(dict(shank_zero_based=s,package_shank=s+1,source_channel=ch,old_binary_channel=int(r['binary_channel']),new_binary_channel=b,local_x_um=p['xc'][b]-350*s,y_um=p['yc'][b]))
    writecsv(OUT/'channel-order-crosswalk.csv',mapped)
    dump(OUT/'mapping-checks.json',dict(all_2048_coordinates_match=True,old_pad_order_new_source_order=True,package_shanks='1..4',project_shanks='0..3',exclusion_crosswalk=[r for r in mapped if (r['shank_zero_based'],r['old_binary_channel']) in [(0,248),(2,54),(2,148),(3,259)]]))
def full():
    times={};before={str(p):dict(size=p.stat().st_size,mtime_ns=p.stat().st_mtime_ns,sha256=sha(p)) for p in [RAW,OLD]};dump(OUT/'sources-before.json',before)
    print('Source hashes recorded',flush=True)
    dest=ROOT/'data/conversion-v2-extra4-01';assert not dest.exists();dest.mkdir()
    stage=time.perf_counter();last=[-1]
    def progress(done,total):
        pc=int(done*100/total)
        if pc//10!=last[0]:last[0]=pc//10;print(f'progress {pc}%',flush=True)
    kw=dict(dataset='signals',layout='channels-samples',fs=10080,adc_bits=12,adc_range_v=1.,gain=-400.,input_referred=True,offset=0.,channel_start=0,channel_stop=2048,output_dtype='float32',compression='lzf',block_channels=2048,block_samples=1000)
    dump(OUT/'settings.json',dict(voltage=kw,kilosort=dict(array='in-vivo',split_shanks=True,fs=10080,adc_range_v=1.,gain=-400.,offset=0.,block_samples=1000),offset_basis='Explicit zero-offset comparison; bounded source sample exactly matched historical float16 formula; no baseline subtraction',sample_rate_basis='Project physical sampling rate 10080 Hz; no resampling'))
    convert_adc(RAW,dest/'extra_4_input_volts_float32.h5',progress=progress,**kw)
    times['voltage_seconds']=time.perf_counter()-stage;stage=time.perf_counter();last[0]=-1
    export_kilosort(RAW,dest/'kilosort-int16',array='in-vivo',split_shanks=True,fs=10080,adc_range_v=1.,gain=-400.,offset=0.,block_samples=1000,progress=progress)
    times['int16_export_seconds']=time.perf_counter()-stage;dump(OUT/'conversion-timing.json',times)
    print('Full conversions complete; independent comparison next',flush=True)
    compare(dest,before)
def compare(dest,before):
    stage=time.perf_counter();n=3000000;channels=2048
    errsum=np.zeros(channels);errsumsq=np.zeros(channels);errmax=np.zeros(channels);mismatch=np.zeros(channels,dtype='i8');changed=np.zeros(channels,dtype='i8');lost=np.zeros(channels,dtype='i8');oldflat=np.zeros(channels,dtype='i8');rawflat=np.zeros(channels,dtype='i8');codehist=np.zeros(4096,dtype='i8');newmax=0.;residues=np.zeros(4,dtype='i8')
    mapping=json.loads((dest/'kilosort-int16/export.json').read_text());bins=[]
    for bundle in mapping['contract']['bundles']:bins.append((bundle,np.memmap(dest/'kilosort-int16'/(bundle['name']+'.bin'),dtype='<i2',mode='r',shape=(n,512))))
    with h5py.File(RAW,'r') as raw,h5py.File(OLD,'r') as old,h5py.File(dest/'extra_4_input_volts_float32.h5','r') as new:
        assert new.attrs['conversion_complete'];np.testing.assert_array_equal(new['source_channel_indices'][:],np.arange(2048))
        prevraw=prevold=None
        for start in range(0,n,10000):
            stop=min(start+10000,n);x=raw['signals'][:2048,start:stop];y=old['signals'][:,start:stop].astype('f8');z=new['signals'][:,start:stop]
            expected=(x.astype('f8')/4096)/-400
            np.testing.assert_array_equal(z,expected.astype('f4'))
            for bundle,b in bins:np.testing.assert_array_equal(b[start:stop],x[bundle['source_channel_indices']].T)
            e=(y-expected)*1e6;errsum+=e.sum(1);errsumsq+=(e*e).sum(1);errmax=np.maximum(errmax,np.max(np.abs(e),axis=1));newmax=max(newmax,float(np.max(np.abs(z.astype('f8')-expected))*1e6))
            mismatch+=np.count_nonzero(y!=expected.astype('f2').astype('f8'),axis=1)
            codehist+=np.bincount(x.ravel(),minlength=4096);residues+=np.bincount((x%4).ravel(),minlength=4)
            xx=x if prevraw is None else np.concatenate([prevraw[:,None],x],axis=1);yy=y if prevold is None else np.concatenate([prevold[:,None],y],axis=1)
            dx=np.diff(xx.astype('i4'),axis=1)!=0;dy=np.diff(yy,axis=1)!=0
            changed+=dx.sum(1);lost+=(dx&~dy).sum(1);oldflat+=(~dy).sum(1);rawflat+=(~dx).sum(1);prevraw=x[:,-1];prevold=y[:,-1]
            if start%300000==0:print('independent comparison',start,'/',n,flush=True)
    codes=np.arange(4096);exact=codes/4096/-400;f16=exact.astype('f2').astype('f8');f32=exact.astype('f4').astype('f8')
    summary=dict(samples_per_channel=n,channels=channels,values_compared=channels*n,raw_code_min=int(np.flatnonzero(codehist)[0]),raw_code_max=int(np.flatnonzero(codehist)[-1]),raw_unique_codes_observed=int(np.count_nonzero(codehist)),raw_code_mod4_hist=residues.tolist(),old_exact_float16_formula_mismatches=int(mismatch.sum()),old_rms_error_uv=float(np.sqrt(errsumsq.sum()/(channels*n))),old_max_abs_error_uv=float(errmax.max()),float32_max_abs_error_uv=newmax,input_adc_lsb_uv=1/4096/400*1e6,all_4096_codes_float16_unique_levels=int(len(np.unique(f16))),all_4096_codes_float32_unique_levels=int(len(np.unique(f32))),raw_changing_adjacent_pairs=int(changed.sum()),raw_changes_hidden_by_float16=int(lost.sum()),fraction_raw_changes_hidden=float(lost.sum()/changed.sum()),old_equal_adjacent_pairs=int(oldflat.sum()),raw_equal_adjacent_pairs=int(rawflat.sum()),all_float32_values_exact_expected_cast=True,all_four_int16_binaries_equal_raw_counts=True,comparison_seconds=time.perf_counter()-stage)
    rows=[dict(source_channel=c,old_rms_error_uv=float(np.sqrt(errsumsq[c]/n)),old_max_abs_error_uv=float(errmax[c]),old_mean_error_uv=float(errsum[c]/n),formula_mismatches=int(mismatch[c]),raw_changes=int(changed[c]),hidden_changes=int(lost[c]),old_equal_adjacent=int(oldflat[c]),raw_equal_adjacent=int(rawflat[c])) for c in range(channels)]
    writecsv(OUT/'per-channel-comparison.csv',rows);dump(OUT/'comparison-summary.json',summary);np.savez_compressed(OUT/'adc-levels.npz',codes=codes,exact=exact,float16=f16,float32=f32,observed_histogram=codehist)
    after={str(p):dict(size=p.stat().st_size,mtime_ns=p.stat().st_mtime_ns,sha256=sha(p)) for p in [RAW,OLD]};assert before==after;dump(OUT/'sources-after.json',after)
    dump(OUT/'output-hashes.json',{p.relative_to(ROOT).as_posix():sha(p) for p in dest.rglob('*') if p.is_file()})
    print(json.dumps(summary,indent=2),flush=True)
def main():
    assert not OUT.exists();OUT.mkdir(parents=True)
    import cnea_v5_data_conversion
    dump(OUT/'environment.json',dict(platform=platform.platform(),python=sys.version,versions={p:md.version(p) for p in ['cnea-v5-data-conversion','numpy','h5py']},package_files={p.name:sha(p) for p in Path(cnea_v5_data_conversion.__file__).parent.iterdir() if p.is_file()}))
    shutil.copyfile(Path(cnea_v5_data_conversion.__file__).parent/'README.md',OUT/'installed-package-guide.md')
    synthetic();geometry();full();dump(OUT/'complete.json',dict(status='passed',new_sorting_performed=False,source_files_unchanged=True))
if __name__=='__main__':main()
