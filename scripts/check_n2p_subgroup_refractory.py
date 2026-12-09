"""Official Bombcell refractory-only remeasurement, not full subgroup labels."""
from pathlib import Path
import json,csv
import numpy as np
from bombcell import quality_metrics as qm

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/extra4_shank0/n2p-subgroups01'
BC=ROOT/'results/extra4_shank0/n2-bombcell02'

def main():
    dest=OUT/'bombcell-refractory.csv';assert not dest.exists()
    p=json.loads((BC/'parameters-resolved.json').read_text());q=json.loads((BC/'metrics.json').read_text());rows=[]
    for k in [13,29,30,40,45,46]:
        d=np.load(OUT/f'c{k}-evidence.npz');times=d['times']/10080;labels=d['group']
        chunks=np.array([q['useTheseTimesStart'][k],q['useTheseTimesStop'][k]])
        for label,tt in [('parent',times),('A',times[labels==0]),('B',times[labels==1])]:
            status=qm.sliding_rp_status(tt,chunks,p)
            contam,tau,viol=qm.sliding_rp_violations(tt,chunks,p,return_per_bin=False)
            if label=='parent':
                np.testing.assert_allclose(status,q['RPV_status'][k]);np.testing.assert_allclose(contam,q['fractionRPVs_estimatedTauR'][k])
            rows.append(dict(parent=k,group=label,events=len(tt),RPV_status=status,interpretation={1:'pass',0:'uncertain',-1:'fail'}[status],contamination_bound=contam,estimated_tauR=tau,violations=viol,exposure_start=chunks[0],exposure_stop=chunks[1],below_default_300_events=len(tt)<p['minNumSpikes']))
    with dest.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(json.dumps(rows,indent=2,default=lambda x:x.item()))

if __name__=='__main__':main()
