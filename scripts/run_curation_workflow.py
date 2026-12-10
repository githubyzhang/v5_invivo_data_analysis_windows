"""Reusable entrypoint: existing sort replay, fresh evidence/BC, or explicit guarded sort."""
import argparse, subprocess
from pathlib import Path
from threadpoolctl import threadpool_limits
from curation_workflow.core import ROOT,read,save,local,fresh,validate,manifest,compare_tables,sha,sort_destination

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config',required=True);p.add_argument('--output',required=True)
    p.add_argument('--mode',choices=['replay','build'],default='replay')
    p.add_argument('--sort',action='store_true',help='Explicitly execute authorized fresh guarded sort before build')
    a=p.parse_args();config=read(local(a.config));reference=dict(config);out=fresh(a.output)
    if not __debug__: raise ValueError('Run without -O; scientific validation requires assertions')
    save(out/'requested-config.json',config)
    if a.sort:
        if a.mode!='build': raise ValueError('--sort requires build')
        if local(config['run']).exists(): raise ValueError('Sort already exists; never overwrite')
        sort_config=sort_destination(config)
        subprocess.run([str(ROOT/'.venv/Scripts/python.exe'),str(ROOT/'scripts/run_native_signed.py'),'--config',str(sort_config)],check=True,cwd=ROOT)
    cfg,ledger=validate(config,products=False)
    save(out/'manual-ledger.snapshot.json',ledger)
    # All stages consume the same captured decisions even if the source ledger is edited mid-run.
    config=dict(config,manual_ledger=(out/'manual-ledger.snapshot.json').relative_to(ROOT).as_posix())
    if a.mode=='build':
        # Fresh destinations only. Existing reference products are never rewritten.
        config=dict(config,evidence=(out/'evidence').relative_to(ROOT).as_posix(),bombcell=(out/'bombcell').relative_to(ROOT).as_posix())
        save(out/'effective-config.json',config)
        subprocess.run([str(ROOT/'.venv-bombcell/Scripts/python.exe'),'-X','utf8',str(ROOT/'scripts/curation_workflow/bc_worker.py'),'--config',str(out/'effective-config.json'),'--output',str(out/'bombcell')],check=True,cwd=ROOT)
        from curation_workflow import evidence,focused,visual
        evidence.run(config,out/'evidence');focused.run(config,out/'evidence');visual.run(config,out/'evidence')
        manifest(out/'evidence');manifest(out/'bombcell')
    cfg,ledger=validate(config)
    save(out/'effective-config.json',config);save(out/'manual-ledger.snapshot.json',ledger)
    from curation_workflow import gates
    with threadpool_limits(limits=2): gates.run(config,out/'gates')
    subprocess.run([str(ROOT/'.venv-bombcell/Scripts/python.exe'),'-X','utf8',str(ROOT/'scripts/curation_workflow/bombcell_replay.py'),'--config',str(out/'effective-config.json'),'--output',str(out/'bombcell-replay.json')],check=True,cwd=ROOT)
    checks={}
    if config.get('baseline_gates'):
        for name,ignored in [('whole-cluster-gates.csv',('prior_proposal','disposition')),('all-pairs.csv',()),('quarter-measurements.csv',())]:
            checks[name]=compare_tables(out/'gates'/name,local(config['baseline_gates'])/name,ignored)
    if a.mode=='build' and config.get('baseline_gates'):
        from validate_curation_workflow import check
        save(out/'regression.json',check(reference,out))
    from curation_workflow.report import render
    render(config,out,ledger)
    validate(config)
    save(out/'validation.json',dict(state='passed',mode=a.mode,regression_cells=checks,sorting_rerun=a.sort,bombcell_metrics_recomputed=a.mode=='build',bombcell_classifications_replayed=True,frozen_protocol_verified=True,original_runs_unchanged=True,manual_review_complete=all(d['decision']!='unreviewed' for d in ledger['decisions'])))
    sources=list((ROOT/'scripts/curation_workflow').glob('*.py'))+[Path(__file__),local(config['quality']),local(config['manual_ledger']),local(config['run'])/'output-manifest.json']
    sources.extend(ROOT/p for p in ['configs/manual_curation_protocol.v1.json','configs/manual_curation_thresholds.v1.json','scripts/validate_curation_workflow.py'])
    if config.get('bombcell_profile'):sources.append(local(config['bombcell_profile']))
    if ledger.get('acceptance_registry'):sources.append(local(ledger['acceptance_registry']))
    if ledger.get('followup_path'):
        from run_sorting import verify_manifest
        followup_manifest=local(ledger['followup_path'])/'manifest.json'
        verify_manifest(followup_manifest)
        sources.append(followup_manifest)
    for item in ledger.get('supporting_reports',[]):
        from run_sorting import verify_manifest
        supporting_manifest=local(item['path'])/'manifest.json'
        verify_manifest(supporting_manifest)
        sources.append(supporting_manifest)
    save(out/'provenance.json',{p.relative_to(ROOT).as_posix():sha(p) for p in sources})
    manifest(out)
    print('COMPLETE',out)

if __name__=='__main__': main()
