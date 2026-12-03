"""Independent readback of HR1 identity, original counts/labels and evidence links."""
from pathlib import Path
import csv,json,hashlib,re
from collections import Counter
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8',newline='')))
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    packet=ROOT/'results/extra4/hr1-held-inventory01'
    output=ROOT/'results/extra4/hr1-validation01'
    assert not output.exists()
    plan=rows(packet/'held_inventory.csv')
    expected=rows(ROOT/'docs/reviews/2026-11-24-w17-four-shank-ledger.csv')
    key=lambda r:(int(r['shank']),r['run_id'],int(r['cluster_id']))
    holds={key(r):r for r in expected if r['disposition']=='hold_deferred'}
    assert len(plan)==len(holds)==89 and {key(r) for r in plan}==set(holds)
    assert rows(ROOT/'docs/reviews/2026-12-02-hr1-held-review-plan.csv')==plan
    selected=load(ROOT/'configs/extra4_working_runs.v1.json')['runs']
    runs={int(r['shank_zero_based']):(r['run_id'],ROOT/r['run_path']/'kilosort4') for r in selected}
    pilot=load(ROOT/'configs/extra4_shank0_working_run.json')
    runs[0]=(pilot['run_id'],ROOT/pilot['results_path'])
    totals={};labelmaps={}
    for s,(run,p) in runs.items():
        totals[s]=Counter(np.load(p/'spike_clusters.npy').ravel().tolist())
        with (p/'cluster_KSLabel.tsv').open() as f:
            labelmaps[s]={int(r['cluster_id']):r['KSLabel'] for r in csv.DictReader(f,delimiter='\t')}
    for r in plan:
        s,run,c=key(r)
        assert run==runs[s][0]
        assert int(r['original_events'])==totals[s][c]
        assert r['original_automated_label']==labelmaps[s][c]
        assert r['original_reason']==holds[key(r)]['reason']
        assert r['current_disposition']=='hold_deferred' and r['adoption_status']=='no_change'
        assert (ROOT/r['waveform_evidence']).exists()
    groups=rows(packet/'review_groups.csv'); assignments=[]
    for g in groups:
        for cid in g['held_clusters'].split(';'):
            assignments.append((int(g['shank']),int(cid)))
    assert len(assignments)==len(set(assignments))==89
    assert set(assignments)=={(int(r['shank']),int(r['cluster_id'])) for r in plan}
    for s in rows(packet/'summary.csv'):
        subset=[r for r in plan if r['shank']==s['shank']]
        assert len(subset)==int(s['held'])
        assert sum(int(r['original_events']) for r in subset)==int(s['original_events'])
        for p in ['P1','P2','P3']:assert sum(r['priority']==p for r in subset)==int(s[p])
    for name,digest in load(packet/'source_pins.json').items():assert sha(ROOT/name)==digest
    for name,digest in load(packet/'manifest.json').items():assert sha(packet/name)==digest
    links=re.findall(r'href="([^"]+)"',(packet/'index.html').read_text(encoding='utf-8'))
    for link in links:assert (packet/link).resolve().exists(),link
    checks=dict(state='passed',clusters=89,groups=len(groups),original_sorter_counts_and_labels_verified=True,original_events=sum(int(r['original_events']) for r in plan),local_links=len(links),source_pins_unchanged=True,manifest_verified=True,scientific_adoption=False)
    output.mkdir();(output/'checks.json').write_text(json.dumps(checks,indent=2));print(json.dumps(checks,indent=2))
if __name__=='__main__':main()
