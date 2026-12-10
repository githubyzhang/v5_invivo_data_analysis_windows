"""Contracts shared by execution, replay and manual reporting; no scientific adoption."""
from pathlib import Path
import csv, json, hashlib, math
import numpy as np
from run_sorting import ROOT, verify_manifest, sha

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def save(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')

def rows(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def local(name):
    path=(ROOT/name).resolve()
    if not path.is_relative_to(ROOT.resolve()):
        raise ValueError('Path outside project root')
    return path

def fresh(name):
    path=local(name)
    if not path.is_relative_to((ROOT/'results').resolve()) or path.exists():
        raise ValueError('Use a fresh results destination')
    path.mkdir(parents=True)
    return path

def freeze_check():
    freeze=read(ROOT/'configs/manual_curation_protocol.v1.json')
    for name,digest in freeze['files'].items():
        actual=hashlib.sha256(local(name).read_text(encoding='utf-8').encode()).hexdigest()
        if actual!=digest: raise ValueError('Frozen protocol changed: '+name)

def sort_destination(config):
    """Fail before launching a GPU job if the two configurations select different runs."""
    sort=read(local(config['sort_config']))
    if local(sort['output_path'])!=local(config['run']):
        raise ValueError('Sort destination differs from workflow run')
    return local(config['sort_config'])

def validate_evidence_identity(metrics, ids, counts, means_ids):
    actual=[int(r['cluster']) for r in metrics]
    if actual!=list(ids) or list(means_ids)!=list(ids):
        raise ValueError('Evidence cluster identity mismatch')
    if any(int(r['events'])!=int(n) for r,n in zip(metrics,counts)):
        raise ValueError('Evidence event count mismatch')

def signed_contract(cfg, contract, receipt):
    if (cfg.get('polarity_contract')!='signed-scale-v1' or cfg.get('invert_sign') is not False
        or contract['settings'].get('scale')!=-.6103515625 or contract['settings'].get('fs')!=10080
        or cfg.get('physical_fs_hz')!=10080 or cfg.get('binary_channels')!=512):
        raise ValueError('Unsupported calibration, geometry or sample rate')
    readers=receipt['readers']
    if len(readers)<3 or not any(r['has_drift'] for r in readers) or any(
        r['scale']!=-.6103515625 or r['invert_sign'] is not False or r['shift'] is not None for r in readers):
        raise ValueError('Invalid actual-reader polarity receipt')

def validate_ledger(ledger, run_id, counts):
    if ledger['schema']!='manual-decision-ledger-v1' or ledger['run_id']!=run_id or ledger['protocol']!='v1':
        raise ValueError('Ledger identity mismatch')
    decisions=ledger['decisions']; ids=[d['cluster_id'] for d in decisions]
    if len(ids)!=len(set(ids)) or set(ids)!=set(counts): raise ValueError('Ledger cluster coverage mismatch')
    for d in decisions:
        if d['events']!=counts[d['cluster_id']]: raise ValueError('Ledger event count mismatch')
        if d['decision'] not in ('propose_putative','hold','withhold','unreviewed'): raise ValueError('Invalid decision')
        if d['decision']!='unreviewed' and (not d['reason'].strip() or not d['reviewer'].strip()):
            raise ValueError('A reviewed decision needs its reason and reviewer')
        if type(d.get('internal_structure_review',False)) is not bool: raise ValueError('Invalid observation')

def validate(config, products=True):
    freeze_check()
    if config['schema']!='curation-workflow-v1': raise ValueError('Unsupported workflow schema')
    for key in ('run','sort_config','evidence','bombcell','quality','manual_ledger'):
        local(config[key])
    run=local(config['run']); cfg=read(run/'config.json')
    signed_contract(cfg,read(run/'run_contract.json'),read(run/'actual-reader-contract.json'))
    verify_manifest(run/'output-manifest.json')
    for name,digest in cfg['pinned_files'].items():
        if sha(local(name))!=digest: raise ValueError('Input pin changed: '+name)
    cl=np.load(run/'kilosort4/spike_clusters.npy').ravel();ids,nn=np.unique(cl,return_counts=True)
    # Current Kilosort template/metric indexing contract. Refuse rather than misindex a future edited run.
    if not np.array_equal(ids,np.arange(len(ids))): raise ValueError('Non-contiguous IDs require explicit template mapping')
    ledger_path=local(config['manual_ledger'])
    if ledger_path.exists():
        ledger=read(ledger_path)
    else:
        ledger=dict(schema='manual-decision-ledger-v1',run_id=cfg['run_id'],protocol='v1',acceptance_registry=None,
                    decisions=[dict(cluster_id=int(k),events=int(n),decision='unreviewed',reason='',exceptions='',reviewer='',date=None,evidence='',internal_structure_review=False) for k,n in zip(ids,nn)])
    validate_ledger(ledger,cfg['run_id'],dict(zip(ids,nn)))
    if not products: return cfg,ledger
    for key in ('evidence','bombcell'):
        p=local(config[key]); manifest=p/'manifest.json'
        if manifest.exists(): verify_manifest(manifest)
    evidence=local(config['evidence'])
    with np.load(evidence/'means.npz') as means:
        validate_evidence_identity(rows(evidence/'clusters.csv'),ids,nn,means['ids'])
        mapping=np.genfromtxt(local(cfg['mapping_path']),delimiter=',',names=True,dtype=int)
        np.testing.assert_array_equal(means['source_channels'],mapping['original_channel_id'])
        probe=read(local(cfg['probe_path']))
        np.testing.assert_array_equal(means['positions_um'],np.c_[probe['xc'],probe['yc']])
    params=read(local(config['bombcell'])/'parameters-resolved.json')
    thresholds=read(ROOT/'configs/manual_curation_thresholds.v1.json')
    for key,value in {'gain_to_uV':-.6103515625,'ephys_sample_rate':10080,
                      'maxRPVviolations':thresholds['G3']['max_contamination'],
                      'confidence_threshold':thresholds['G3']['confidence'],
                      'tauC':thresholds['G3']['tauC_seconds']}.items():
        if params.get(key)!=value: raise ValueError('Bombcell parameter mismatch: '+key)
    np.testing.assert_allclose([min(params['tauR_values']),max(params['tauR_values'])],thresholds['G3']['tauR_range_seconds'],rtol=0,atol=1e-12)
    if config.get('bombcell_profile'):
        profile=read(local(config['bombcell_profile']))
        requested=read(local(config['bombcell'])/'parameters-requested.json')
        for key,value in profile['parameters'].items():
            if key in profile['nan_parameters']:
                if not math.isnan(requested[key]):raise ValueError('Bombcell profile mismatch: '+key)
            elif requested[key]!=value:raise ValueError('Bombcell profile mismatch: '+key)
    labels=read(local(config['bombcell'])/'labels.json')
    if labels['cluster_ids']!=ids.tolist(): raise ValueError('Bombcell ID mismatch')
    return cfg,ledger

def compare_tables(actual, expected, ignored=()):
    aa,bb=rows(actual),rows(expected)
    if len(aa)!=len(bb): raise ValueError('Regression row count mismatch: '+str(actual))
    checked=0
    for i,(a,b) in enumerate(zip(aa,bb)):
        for key in b:
            if key in ignored: continue
            av,bv=a[key],b[key]
            if av!=bv:
                try:
                    af,bf=float(av),float(bv)
                    equal=(math.isnan(af) and math.isnan(bf)) or math.isclose(af,bf,rel_tol=1e-7,abs_tol=1e-8)
                except ValueError: equal=False
                if not equal: raise ValueError(f'Regression mismatch {actual.name} row {i} {key}: {av} != {bv}')
            checked+=1
    return checked

def manifest(directory):
    save(directory/'manifest.json',{p.relative_to(directory).as_posix():sha(p) for p in sorted(directory.rglob('*')) if p.is_file() and p.name!='manifest.json'})
