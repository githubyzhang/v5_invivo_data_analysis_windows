"""Explicit manual resolutions over preserved numerical gates; no adoption."""
from pathlib import Path
from collections import Counter
import csv, hashlib, html, json, os
import numpy as np
from run_sorting import verify_manifest

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/extra4_shank0/protocol-v1-reconciliation01'
CAL=ROOT/'results/extra4_shank0/gate-calibration02'
REVIEW=ROOT/'results/extra4_shank0/n2-curation02'
RUN=ROOT/'results/extra4_shank0/n2p-signed-scale-01'
LEDGER=ROOT/'docs/reviews/2026-12-09-protocol-v1-shank0.csv'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def table(p,rr):
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
def save(p,obj):p.write_text(json.dumps(obj,indent=2)+'\n',encoding='utf-8')

ISOLATION={
6:'C4 separation screen supports; C6/C7 silhouette0.154 is uncertain, but prior common-PC/raw review shows distinguishable populations with zero +/-2-sample cross-events. C1/C8/C9 lack sufficient common channels; lower raw-shape agreement and prior footprint review support bounded retention, not proof of independence.',
7:'C4/C6 silhouette0.142/0.154 remain uncertain, with prior distinct raw/common-PC evidence. New C1/C7 warning:23 unique near-coincidences (10.4% of C1; see actual C7 fraction in pair ledger). Eight raw episodes show opposite/differing components at source12/source268 on shared background. One common PC channel cannot establish identity. Keep C1 unresolved: it may contain related/duplicate activity. Retain C7 as the supported population, without asserting C1 is a second neuron, merging, or deleting those23 events. Other sparse neighbors remain a bounded-review limitation.',
11:'Selected C10/C12/C13/C53 have raw correlations0.04-0.18 and <=1 common PC channel. Earlier C11/C12 spatial/raw review supports distinct footprints; absence of sufficient common PC evidence is recorded, not a numerical pass.',
32:'C29/C30/C31/C33 pass silhouette support (0.39-0.42). C28 has only1 common PC channel and raw r0.584; prior footprint/raw review supports retention with this missing-score limitation. C32/C33 have88 near pairs, below the unique-participation trigger; common-PC separation supports retaining both without merge.',
33:'C29/C32 silhouette0.428/0.407 support separation. C28/C31 have insufficient common channels; raw r0.476/0.454 and prior spatial/raw evidence support bounded retention. No automatic independence inference from an absent score.',
38:'Only selected neighbor C41 has raw r0.234, no common PC channels and zero near pairs. Spatial/raw evidence supports bounded isolation; numerical feature separation is unavailable.',
41:'C39/C40 silhouettes0.198/0.245 remain uncertain (not rounded up to0.25). Prior common-PC/footprint review supports distinguishable populations; neither has near coincidences with C41. C38 has no common channels and low raw agreement. Explicit manual exception, not a numerical pass.',
48:'C45/C46/C47 raw correlations0.06-0.15; <=1 common PC channel. Earlier waveform/footprint review supports retention, with unavailable feature scores. No selected coincidence trigger.',
49:'No eligible selected local competitor: this is unavailable isolation evidence, not perfect isolation. Prior spatially localized raw waveform, temporal consistency and passing R/Q support bounded retention with this limitation.'}

def main():
    assert not LEDGER.exists() and not (OUT/'index.html').exists()
    freeze=read(ROOT/'configs/manual_curation_protocol.v1.json')
    for name,digest in freeze['files'].items():
        assert hashlib.sha256((ROOT/name).read_text(encoding='utf-8').replace('\r\n','\n').encode()).hexdigest()==digest
    approved=read(ROOT/'configs/manual_curation_thresholds.v1.json');prior=read(ROOT/'configs/extra4_shank0_gate_thresholds.proposed.json')
    for g in ['G1','G4','G5','G6','G7']:assert approved[g]==prior[g]
    for manifest in [RUN/'output-manifest.json',REVIEW/'manifest.json',CAL/'manifest.json',ROOT/'results/extra4_shank0/n2p-subgroups01/report-manifest.json']:verify_manifest(manifest)
    old=rows(ROOT/'docs/reviews/2026-12-08-n2p-reconciliation.csv');gates=rows(CAL/'whole-cluster-gates.csv')
    ks=RUN/'kilosort4';cl=np.load(ks/'spike_clusters.npy').ravel();times=np.load(ks/'spike_times.npy').ravel()
    results=[]; exceptions=[]
    for m,g in zip(old,gates):
        k=int(m['cluster_id']);assert k==int(g['cluster']) and int(m['events'])==int(sum(cl==k))
        r=dict(run_id=m['run_id'],cluster_id=k,events=int(m['events']),protocol='v1',reviewer='Finn (AI-assisted review)',review_date='2026-12-09',kilosort_label=m['kilosort_label'],bombcell_label=m['bombcell_label'])
        r.update({key:g[key] for key in g if key.startswith('G')})
        r.update(previous_proposal=m['proposed_disposition'],proposal=m['proposed_disposition'],adoption='pending_user_acceptance',reason=m['manual_reason']+' '+m['reconciliation_reason'])
        resolution={}
        if r['proposal']=='propose_putative':
            assert g['G0']=='verified' and g['G2']=='pass'
            if g['G1']!='pass':
                resolution['G1']='C41 width1190.48us is40.48us beyond1150, less than one99.21us sample. Raw neuronal-like morphology supports manual retention; width remains uncertain.' if k==41 else 'C49 main peak/trough0.868 triggers non-somatic morphology review. Localized, repeatable multiphasic raw waveform supports putative neuronal activity, not a confirmed somatic neuron. NON-SOMA label retained.'
            if g['G3']!='pass':resolution['G3']='Official Bombcell refractory status is uncertain, not failed. Passing R/Q, raw morphology, temporal and bounded isolation evidence support a manual exception; no claim that contamination is proven below10%.'
            if g['G4']!='pass':resolution['G4']=f'Minimum centered r={float(g["min_centered_quarter_r"]):.3f} remains below0.90. Eight-electrode quarter follow-up shows preserved central timing/morphology with background and later-component variation. Anchor PTP ratio={float(g["quarter_amplitude_ratio"]):.3f}; local centroid shift={float(g["max_local_centroid_shift_um"]):.2f}um. Accept temporal support by manual exception; do not narrow the approved window or relabel the numerical screen pass.'
            if g['G5']!='support':resolution['G5']=ISOLATION[k]
            if g['G6']!='pass':resolution['G6']='Existing peak/short-event panels plus new shared-core/neighborhood panels show a mixture of localized spikes, common background excursions and ambiguous flagged detections. These do not establish that the population is artifact-dominated, but not every retained event is verified as neuronal. Retain the population proposal and quality annotations; no silent quality censoring. Boundary exclusion remains a separate policy proposal.'
            r['reason']='Retain whole-cluster putative candidate on prior raw/timing/footprint evidence with the explicit v1 exceptions below. '+m['manual_reason']
            r['stop_rule']='Bounded follow-up complete. Candidate ready for user review; no further search required to force all numerical screens to pass.'
        else:
            resolution['overall']='No gate override toward acceptance. Preserve prior '+r['proposal']+' with the specific raw/refractory/isolation reason above. Numerical flags remain visible; missing metrics and Bombcell uncertainty are not proof of noise.'
            r['stop_rule']='Completed review endpoint: unresolved or withheld. Reopen only for new evidence, a method defect or an agreed question.'
            if k in [13,29,30,40,45,46]:
                resolution['G7']='Focused subgroup investigation reused. Parent assignment unchanged; exploratory subgroup ledger is separate. No split adoption or inherited subgroup Bombcell label. C45 partition fails v1 stability; other stable partitions still require complete resulting-population assessment.'
            if k==1:resolution['G5']='C1/C7 near-coincidence follow-up does not establish independent identity or authorize a merge. C1 remains held; possible related/duplicate activity must not be counted as a second accepted neuron.'
        r['manual_resolution']=' | '.join(f'{key}: {value}' for key,value in resolution.items())
        r['evidence']=f'results/extra4_shank0/n2-curation02/index.html#c{k}'
        r['assignment_change']='none';r['exposure_policy']='not_adopted'
        results.append(r)
        for gate,why in resolution.items():exceptions.append(dict(cluster=k,gate=gate,numerical_status=g.get(gate,''),manual_resolution=why,proposal=r['proposal']))
    assert [r['cluster_id'] for r in results]==list(range(56))
    assert sum(r['events'] for r in results)==39325
    counts=dict(Counter(r['proposal'] for r in results));assert counts=={'hold':29,'propose_putative':9,'withhold':18}
    for r in results:
        if r['proposal']=='propose_putative':
            for gate in ['G1','G3','G4','G5','G6']:
                if r[gate] not in ['pass','support']:assert any(e['cluster']==r['cluster_id'] and e['gate']==gate for e in exceptions)
    table(LEDGER,results);table(OUT/'cluster-ledger.csv',results);table(OUT/'manual-resolutions.csv',exceptions)
    # Verify saved selections against original assignments, including exact coincidence set.
    for r in rows(OUT/'visual-sample-indices.csv'):assert np.any((cl==int(r['cluster']))&(times==int(r['sample'])))
    f=read(OUT/'followup.json');aa=times[cl==1];bb=times[cl==7]
    brute=[(int(a),int(b)) for a in aa for b in bb if abs(int(a)-int(b))<=2]
    assert brute==[tuple(p) for p in f['all_c1_c7_pairs']] and len(brute)==23
    e=html.escape
    def link(p,label):return '<a href="'+Path(os.path.relpath(p,OUT)).as_posix()+'">'+e(label)+'</a>'
    h=['<!doctype html><html lang="en"><meta charset="utf-8"><title>Shank0 protocol v1 reconciliation</title><style>body{font:16px system-ui;line-height:1.5;max-width:1450px;margin:35px auto;padding:20px;color:#183d44}table{border-collapse:collapse;width:100%}td,th{padding:10px;border:1px solid #bbc;vertical-align:top}img{max-width:100%}.note{background:#eef3dd;padding:20px}details{margin:20px 0}a{color:#176d86}</style><h1>Shank0 under frozen manual protocol v1</h1><p>9 December 2026 · N2P signed-scale run · 10,080 Hz · retrospective application</p>',
       '<p class="note"><b>Proposed:9 putative candidates /29 unresolved holds /18 withheld whole clusters.</b> All56 clusters and39,325 events accounted for. Protocol approved; scientific subset and exposure policy pending. Original labels, memberships and data unchanged. This is a completed bounded reconciliation, not a ground-truth neuron count.</p>',
       '<p>'+link(ROOT/'docs/CURATION_PROTOCOL_V1.md','Frozen protocol')+' · '+link(LEDGER,'Complete tracked ledger')+' · <a href="manual-resolutions.csv">Gate resolutions</a> · <a href="validation.json">Validation</a></p>',
       '<h2>Three separate results</h2><table><tr><th>Stage</th><th>Result</th></tr><tr><td>S1 Kilosort</td><td>18 good /38 mua; unchanged automated labels</td></tr><tr><td>S2 Bombcell</td><td>5 GOOD /32 MUA /18 NOISE /1 NON-SOMA; configured polarity-aligned assessment, unchanged</td></tr><tr><td>S3 manual v1</td><td>9 proposed putative /29 hold /18 withhold. Proposal only; no automatic intersection of labels.</td></tr></table>',
       '<h2>Disposition summary</h2><table><tr><th>Proposal</th><th>Count</th><th>Cluster IDs</th></tr>']
    for label in ['propose_putative','hold','withhold']:h.append(f'<tr><td>{label}</td><td>{counts[label]}</td><td>'+', '.join(str(r['cluster_id']) for r in results if r['proposal']==label)+'</td></tr>')
    h+=['</table><h2>Focused follow-up findings</h2><p>C33/C38 retain central spike morphology despite varying background/later components. Their numerical r failures remain recorded; manual temporal exceptions do not change the threshold. C1/C7 coincidence does not establish separate identity: retain C7 as the supported population and leave C1 held. No merge or event removal is proposed.</p>',
        '<details open><summary>Eight-electrode quarter follow-up</summary><img src="quarter-followup.png" alt="Quarter means on eight electrodes"></details>',
        '<details><summary>C1/C7: eight of23 near-coincident episodes</summary><p>Blue/source12 is C1 anchor; orange/source268 is C7 anchor. Vertical lines mark sorter event times. These examples contain differing or opposite components on shared background. One common PC channel is insufficient for an independence conclusion.</p><img src="c1-c7-coincidences.png" alt="Raw coincident episodes"></details>',
        '<p>Quality examples include genuine-looking spikes on disturbed background and ambiguous detections. Retaining a cluster is not certifying every event. Proposed analysis policy remains incomplete-boundary exclusion with quality annotations retained elsewhere; no policy or censoring adopted here. Nine candidates contain18,122 original events; the boundary-only proposal would retain18,121, subject to separate acceptance.</p>']
    for j in range(f['quality_pages']):h.append(f'<details><summary>Additional core/neighborhood quality examples {j+1}</summary><img src="quality-followup-{j}.png" alt="Quality context"></details>')
    h+=['<h2>Exploratory subgroups remain separate</h2><p>C13-A(402), C30-A(1,784), C40-A(185) remain conditional recovery candidates, not three additional adopted units. Their parent rows remain held. Stable two-component assignments are necessary evidence, not proof of neurons. C45 fails the v1 split-stability screen. Full subgroup Bombcell classifications and a complete resulting-population v1 ledger are unavailable; refractory-only checks are preserved as such. No assignment edit or full assessment exception is adopted.</p><p>'+link(ROOT/'results/extra4_shank0/n2p-subgroups01/index.html','Prior subgroup evidence')+' · '+link(CAL/'partition-gates.csv','Partition gate evaluation')+'</p>',
        '<h2>All56 clusters: numerical findings and manual resolutions</h2><p>Prior full-cluster packets are reused after exact event identity and manifest validation. New sampling indices are recorded for reproducibility; this round visually rechecked the six new follow-up panels and relevant existing candidate evidence, not every raw event. Numeric neighbor selection covered94 pairs; numerical coverage is not equivalent to exhaustive manual inspection of all94. Unavailable common-PC scores remain explicit limitations.</p>']
    for r in results:
        k=r['cluster_id'];h.append(f'<section id="c{k}"><h3>C{k}: {e(r["proposal"])}</h3><p>{r["events"]} events · Kilosort {e(r["kilosort_label"])} · Bombcell {e(r["bombcell_label"])}</p><p>'+e(' / '.join(g+': '+r[g] for g in ['G0','G1','G2','G3','G4','G5','G6','G7']))+'</p><p>'+e(r['reason'])+'</p><p><b>Manual resolution:</b> '+e(r['manual_resolution'])+'</p><p>'+e(r['stop_rule'])+'</p><details><summary>Preserved waveform, spatial and timing evidence</summary>'+link(REVIEW/'index.html',f'Original report C{k}')+f'<img loading="lazy" src="../n2-curation02/unit_{k}.png" alt="C{k} evidence"></details></section>')
    h.append('</html>');(OUT/'index.html').write_text('\n'.join(h),encoding='utf-8')
    inputs=[ROOT/'configs/manual_curation_protocol.v1.json',ROOT/'configs/manual_curation_thresholds.v1.json',ROOT/'docs/CURATION_PROTOCOL_V1.md',ROOT/'docs/reviews/2026-12-08-n2p-reconciliation.csv',CAL/'manifest.json',REVIEW/'manifest.json',RUN/'output-manifest.json',ROOT/'results/extra4_shank0/n2p-subgroups01/report-manifest.json',Path(__file__),ROOT/'scripts/reconcile_protocol_v1_evidence.py']
    verify_manifest(RUN/'output-manifest.json')
    save(OUT/'validation.json',dict(state='passed',clusters=56,events=39325,unique_parent_accounting=True,candidate_nonpass_gate_resolution_coverage=True,unchanged_approved_numeric_thresholds=True,frozen_canonical_hashes_verified=True,original_run_and_evidence_manifests_verified=True,saved_sample_membership_verified=True,c1_c7_pairs_independent_bruteforce=23,source_hashes={p.relative_to(ROOT).as_posix():sha(p) for p in inputs},scientific_adoption=False,assignment_changes=False,counts=counts))
    save(OUT/'manifest.json',{p.relative_to(OUT).as_posix():sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='manifest.json'})
    print(json.dumps(counts))

if __name__=='__main__':main()
