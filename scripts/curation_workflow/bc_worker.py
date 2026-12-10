"""Official Bombcell assessment of corrected signed-scale N3; original outputs immutable."""
from pathlib import Path
import json,hashlib,shutil,sys,importlib.metadata,subprocess,argparse
import numpy as np
import matplotlib
matplotlib.use('Agg')
import bombcell as bc
ROOT=Path(__file__).resolve().parents[2]
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def default(x):
 if isinstance(x,np.ndarray):return x.tolist()
 if isinstance(x,np.generic):return x.item()
 return str(x)
def save(p,v):p.write_text(json.dumps(v,indent=2,default=default)+'\n',encoding='utf-8')
def run(config, output):
 RUN=ROOT/config["run"]; OUT=Path(output)
 profile=json.loads((ROOT/config['bombcell_profile']).read_text())
 assert bc.__version__==profile['package_version'], "Revalidate changed Bombcell version"
 assert not OUT.exists(),'Use a fresh destination'
 OUT.mkdir(parents=True);ks=OUT/'input-sort-copy';ks.mkdir()
 pins=json.loads((RUN/'output-manifest.json').read_text())
 for name,digest in pins.items():assert sha(RUN/name)==digest,name
 for p in (RUN/'kilosort4').iterdir():
  if p.is_file() and p.suffix in ['.npy','.tsv','.py'] and p.name!='ops.npy':shutil.copy2(p,ks/p.name)
 # ops includes runtime tensors; explicit validated duplicate setting instead of loading pickle.
 cfg=json.loads((RUN/'config.json').read_text()); assert cfg['polarity_contract']=='signed-scale-v1'
 raw=ROOT/cfg['binary_path'];assert sha(raw)==cfg['pinned_files'][cfg['binary_path']]
 p=bc.get_default_parameters(ks,raw_file=raw,kilosort_version=4,gain_to_uV=-.6103515625)
 save(OUT/'package-defaults.json',p)
 # Complete reviewed parameter snapshot; package defaults cannot silently change behavior.
 p=dict(profile['parameters'])
 for name in profile['nan_parameters']:p[name]=float('nan')
 p.update(ephysKilosortPath=str(ks),raw_data_file=str(raw))
 save(OUT/'parameters-requested.json',p)
 (OUT/'environment-lock.txt').write_text(subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True),encoding='utf-8')
 save(OUT/'provenance.json',dict(package_version=bc.__version__,template_sign=1,python=sys.version,script_sha256=sha(Path(__file__)),native_binary_sha256=sha(raw),sort_manifest_sha256=sha(RUN/'output-manifest.json'),package_source_hashes={f.name:sha(f) for f in Path(bc.__file__).parent.glob('*.py')},notes=['Official direct Kilosort pipeline; SpikeInterface not installed or required.','Raw counts polarity via signed gain; waveform shape uses sorter templates.','No duplicate deletion, time censoring, merging, splitting or original TSV writes.']))
 q,p,u,labels=bc.run_bombcell(str(ks),str(OUT/'official'),p)
 save(OUT/'metrics.json',q);save(OUT/'parameters-resolved.json',p);save(OUT/'labels.json',dict(cluster_ids=p['unique_templates'],labels=labels,codes=u))
 assert len(labels)==len(np.unique(np.load(ks/'spike_clusters.npy')))
 assert np.array_equal(np.load(ks/'spike_clusters.npy'),np.load(RUN/'kilosort4/spike_clusters.npy'))
 for name,digest in pins.items():assert sha(RUN/name)==digest,name
 save(OUT/'execution-validation.json',dict(original_run_unchanged=True,clusters=len(labels),events=len(np.load(ks/'spike_times.npy')),fs=10080,labels={x:int(sum(labels==x)) for x in np.unique(labels)}))
 print('FINAL',np.unique(labels,return_counts=True),flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--config',required=True);ap.add_argument('--output',required=True);args=ap.parse_args()
 run(json.loads(Path(args.config).read_text()),Path(args.output))
