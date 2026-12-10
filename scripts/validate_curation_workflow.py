"""Read-only two-generation regression, including rebuilt evidence and decision lineage."""
import argparse,json
from pathlib import Path
import numpy as np
from curation_workflow.core import ROOT,local,read,save,rows,validate,compare_tables,manifest

def check(reference,result):
    config=read(result/'effective-config.json');cfg,ledger=validate(config)
    checks={}
    for name,ignore in [('whole-cluster-gates.csv',('prior_proposal','disposition')),('all-pairs.csv',()),('quarter-measurements.csv',())]:
        checks[name]=compare_tables(result/'gates'/name,local(reference['baseline_gates'])/name,ignore)
    legacy=reference.get('baseline_evidence_correlation')=='uncentered'
    for name in ['clusters.csv','quarters.csv','waveform_samples.csv']:
        ignored=('min_quarter_r',) if legacy and name=='clusters.csv' else ('correlation',) if legacy and name=='quarters.csv' else ()
        checks['evidence/'+name]=compare_tables(local(config['evidence'])/name,local(reference['evidence'])/name,ignored)
    old=np.load(local(reference['evidence'])/'means.npz');new=np.load(local(config['evidence'])/'means.npz')
    np.testing.assert_array_equal(new['ids'],old['ids'])
    np.testing.assert_allclose(new['means'],old['means'],rtol=1e-7,atol=1e-8,equal_nan=True)
    for k in new['ids']:
        a=np.load(local(config['evidence'])/f'unit_{k}.npz');b=np.load(local(reference['evidence'])/f'unit_{k}.npz')
        for key in b.files:np.testing.assert_allclose(a[key],b[key],rtol=1e-7,atol=1e-8,equal_nan=True)
    if legacy:
        # Explicitly verify both formulas; this is not a blanket numeric tolerance/ignore.
        for folder,centered in [(local(reference['evidence']),False),(local(config['evidence']),True)]:
            quarters=rows(folder/'quarters.csv');clusters=rows(folder/'clusters.csv')
            for k in new['ids']:
                unit=np.load(folder/f'unit_{k}.npz');values=[]
                for q in [r for r in quarters if int(r['cluster'])==k]:
                    a=unit['quarter_means'][int(q['quarter'])-1,80:141];b=unit['mean'][80:141]
                    if centered:a=a-a.mean(0);b=b-b.mean(0)
                    value=float(np.corrcoef(a.ravel(),b.ravel())[0,1]) if int(q['selected'])>1 and np.isfinite(a).all() and np.isfinite(b).all() else None
                    if value is None:
                        if q['correlation']!='':raise ValueError('Unexpected quarter correlation')
                    else:
                        np.testing.assert_allclose(float(q['correlation']),value,rtol=1e-7,atol=1e-8);values.append(value)
                row=next(r for r in clusters if int(r['cluster'])==k)
                if values:np.testing.assert_allclose(float(row['min_quarter_r']),min(values),rtol=1e-7,atol=1e-8)
                elif row['min_quarter_r']!='':raise ValueError('Unexpected minimum quarter correlation')
        checks['legacy_uncentered_and_current_centered_formulas_verified']=True
    checks['raw_unit_arrays']=len(new['ids'])
    # Compare every official numeric metric, not just classification counts.
    aa=read(local(config['bombcell'])/'metrics.json');bb=read(local(reference['bombcell'])/'metrics.json')
    if set(aa)!=set(bb):raise ValueError('Bombcell metric schema changed')
    for key in bb:np.testing.assert_allclose(aa[key],bb[key],rtol=1e-7,atol=1e-8,equal_nan=True,err_msg=key)
    if read(local(config['bombcell'])/'labels.json')!=read(local(reference['bombcell'])/'labels.json'):raise ValueError('Bombcell classifications changed')
    checks['bombcell_metric_fields']=len(bb)
    oldledger=read(local(reference['manual_ledger']))
    if ledger!=oldledger:raise ValueError('Manual judgments changed')
    source=rows(local(ledger['source_ledger']))
    if len(source)!=len(ledger['decisions']):raise ValueError('Historical ledger row count differs')
    for d,r in zip(ledger['decisions'],source):
        if d['cluster_id']!=int(r['cluster_id']) or d['decision']!=r['proposal'] or d['reason']!=r['reason'] or d['exceptions']!=r.get('manual_resolution',r.get('exceptions','')):
            raise ValueError('Migrated manual judgment differs from historical ledger')
    return dict(state='passed',run_id=cfg['run_id'],checks=checks,all_manual_judgments_preserved=True,original_inputs_and_outputs_verified=True,sorting_rerun=False)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--config',required=True);p.add_argument('--result',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    out=local(a.output)
    if out.exists():raise ValueError('Fresh validation output required')
    result=check(read(local(a.config)),local(a.result));save(out,result);print(json.dumps(result,indent=2))
