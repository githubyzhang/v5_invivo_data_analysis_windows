"""Read-only converter and actual Kilosort post-drift reader polarity audit."""
from pathlib import Path
import json,hashlib,importlib,copy
from unittest.mock import patch
import numpy as np,h5py,torch
from kilosort import io
R=Path(__file__).resolve().parents[1];O=R/'results/extra4_shank0/n2-polarity-audit03'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def main():
 assert not O.exists();O.mkdir(parents=True)
 export=R/'data/conversion-v2-extra4-01/kilosort-int16';meta=json.loads((export/'export.json').read_text());checks=[]
 with h5py.File(meta['contract']['source'],'r') as h:
  for b in meta['contract']['bundles']:
   f=export/(b['name']+'.bin');ids=b['source_channel_indices'];rd=io.BinaryRWFile(f,n_chan_bin=len(ids),dtype='int16',fs=10080,device=torch.device('cpu'))
   for start in [0,100000,1500000,2999744]:
    expect=h['signals'][ids,start:start+256].T
    np.testing.assert_array_equal(rd[start:start+256],expect)
   checks.append(dict(bundle=b['name'],channels=len(ids),windows=4,counts_equal_raw=True))
   del rd
 run=R/'results/extra4_shank0/n2-native-10080-01';device=torch.device('cuda');ops=io.load_ops(run/'kilosort4/ops.npy',device=device)
 assert ops['invert_sign'] is True and ops['scale']==.6103515625
 rk=importlib.import_module('kilosort.run_kilosort');seen=[]
 def reuse_drift(o,bfile,**kwargs):seen.append(bool(bfile.invert_sign));return o,None
 # Exercise actual installed constructor path, reusing the frozen drift estimate instead of recomputing it.
 with patch.object(rk.datashift,'run',reuse_drift):_,reader,_=rk.compute_drift_correction(copy.deepcopy(ops),device)
 assert seen==[True] and reader.invert_sign is False
 corrected=io.bfile_from_ops(ops=ops,device=device)
 saved=np.memmap(run/'kilosort4/temp_wh.dat',dtype='<i2',mode='r',shape=(3000000,512));cm=np.asarray(ops['chanMap']);comparisons=[]
 for batch in [0,12,25,49]:
  actual=reader.padded_batch_to_torch(batch,ops).cpu().numpy();intended=corrected.padded_batch_to_torch(batch,ops).cpu().numpy()
  np.testing.assert_allclose(actual,-intended,atol=2e-4,rtol=1e-5)
  start=batch*60000+1000;z=np.asarray(saved[start:start+256,cm],dtype=float);pred=actual[:,ops['nt']+1000:ops['nt']+1256].T*200
  corr=float(np.corrcoef(z.ravel(),pred.ravel())[0,1]);opposite=float(np.corrcoef(z.ravel(),-pred.ravel())[0,1]);assert corr>.999
  comparisons.append(dict(batch=batch,saved_vs_actual_reader_correlation=corr,saved_vs_intended_polarity_correlation=opposite,max_quantized_difference=int(np.max(np.abs(z-pred.astype('int16'))))))
 # Candidate configuration workaround, diagnostic only: signed scale travels through both reader constructions.
 candidate=copy.deepcopy(ops);candidate['invert_sign']=False;candidate['scale']=-.6103515625;candidate['settings']['scale']=-.6103515625
 seen.clear()
 with patch.object(rk.datashift,'run',reuse_drift):_,signedreader,_=rk.compute_drift_correction(candidate,device)
 x=signedreader.padded_batch_to_torch(12,candidate);y=corrected.padded_batch_to_torch(12,ops);np.testing.assert_allclose(x.cpu(),y.cpu(),rtol=1e-5,atol=2e-4)
 # Independent calibrated input check before highpass/whitening.
 r=io.BinaryFiltered(export/'shank-1.bin',n_chan_bin=512,fs=10080,dtype='int16',chan_map=cm,scale=.6103515625,invert_sign=True,do_CAR=False,device=torch.device('cpu'))
 raw=np.memmap(export/'shank-1.bin',dtype='<i2',mode='r',shape=(3000000,512));expected=raw[100000:100256,cm].T.astype('f4')*np.float32(-.6103515625);expected-=expected.mean(1,keepdims=True)
 np.testing.assert_allclose(r[100000:100256].cpu(),expected,atol=1e-3,rtol=1e-5)
 manifest=json.loads((run/'output-manifest.json').read_text())
 for name,digest in manifest.items():assert sha(run/name)==digest
 package=R/'.venv-conversion-v2/Lib/site-packages/cnea_v5_data_conversion';old=json.loads((R/'results/extra4/conversion-v2-audit01/environment.json').read_text())
 for name,digest in old['package_files'].items():assert sha(package/name)==digest
 cfg=json.loads((R/'configs/extra4_shank0_n2_native.json').read_text());assert sha(R/cfg['binary_path'])==cfg['pinned_files'][cfg['binary_path']]
 save(O/'audit.json',dict(state='confirmed_kilosort_invert_sign_propagation_defect',converter_version=old['versions']['cnea-v5-data-conversion'],converter_source_unchanged=True,count_reader_checks=checks,volts_per_count=-1/4096/400,input_uV_per_count=-.6103515625,configured_invert_sign=True,drift_reader_invert_sign=True,returned_detection_reader_invert_sign=False,correctly_configured_reader_matches_calibration=True,saved_preprocessing_replays=comparisons,signed_scale_workaround_reader_equivalence_passed=True,workaround_adopted=False,original_N2_manifest_and_binary_unchanged=True,method='Actual compute_drift_correction constructors exercised; drift computation stubbed to reuse saved drift; no sorting or installed-package edits.',source_hashes={'run_kilosort.py':sha(Path(rk.__file__)),'io.py':sha(Path(io.__file__))},script_sha256=sha(Path(__file__))))
 del reader,corrected,signedreader,r
 print((O/'audit.json').read_text())
if __name__=='__main__':main()
