"""Authored N3 manual proposals; numerical gates and automated labels stay separate."""
from pathlib import Path
from collections import Counter
import csv,json,html,hashlib,os
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'results/extra4_shank1/n3-curation01';G=ROOT/'results/extra4_shank1/n3-gates02';B=ROOT/'results/extra4_shank1/n3-bombcell01';O=ROOT/'results/extra4_shank1/n3-report01'
LEDGER=ROOT/'docs/reviews/2026-12-09-n3-shank1-proposals.csv'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def save(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def table(p,rr):
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)

CANDIDATES=[1,4,7,10,11,24,25]
HOLD=[3,5,6,9,15,16,17,23,26,27,29]
REASONS={
0:'Four heterogeneous raw events, with no reproducible central waveform or assessable refractory/stability evidence. Withhold as an unsupported unit; this is not proof that every event is noise.',
1:'Localized negative-positive raw spike repeats across quarters and sampled events; R/Q pass, no short intervals, stable features. Bombcell second-trough noise flag is not reproduced as a substantial second spike in calibrated raw means. Propose with morphology, refractory-confidence and isolation limitations.',
2:'Only one event at sample1; no complete pre-event waveform context and no repeated population. Withhold boundary-only detection.',
3:'Consistent neuronal-like negative raw waveform, but47 events give Q0.389 and sparse quarter support. Bombcell low-count NOISE adds no artifact proof. Hold for insufficient purity/stability evidence.',
4:'Localized repeatable negative waveform, passing refractory and temporal screens. The visible feature branch was checked once: diagnostic regions1874/213 share source600 and near-overlapping raw shape/footprint, PTP104.8/98.7uV. This supports retaining the whole cluster without claiming the branch is a second neuron or adopting a split.',
5:'Stable positive-dominant localized waveform and NON-SOMA morphology may be neuronal. Q0.277 fails despite no short intervals; Bombcell refractory confidence remains uncertain. Hold; positive polarity alone is not rejection.',
6:'26 events with plausible negative waveform; Q0.421 and sparse quarters leave purity/stability unsupported. Hold rather than call the low-count Bombcell fallback an artifact.',
7:'Strong localized stable waveform; both refractory screens support the population. One14-sample interval contains differently sized raw components; attribution of the weak first event is not established. Two neighborhood-guard examples retain localized spikes on changing background. Propose whole cluster with event-level caveat, not certification of every detection.',
8:'Two differing isolated raw events do not establish a reproducible single-unit population. Withhold from the subset without asserting non-neuronal origin.',
9:'Raw neuronal-like mean but irregular template, Q0.295 and uncertain refractory confidence. Same peak as C10; common-PC separation supports different feature groups, but a5-sample shift makes central shapes more alike. Identity versus alignment-state split remains unresolved; hold and do not merge or count as a second unit.',
10:'Stable localized negative-positive waveform, R/Q pass and zero short intervals. Raw morphology supports a second-trough exception. Retain as the better-supported population in the C9/C10 comparison; C9 remains held and no second-neuron or merge claim is made.',
11:'Localized repeatable negative spike, passing waveform/refractory/temporal screens, no short intervals or quality exposure, and no material internal-structure concern in the sampled feature view. Propose with bounded isolation limitations.',
12:'One raw spike-like event on the C7 peak electrode cannot establish an independent repeatable unit or its refractory properties. Withhold as unsupported identity, not proven noise.',
13:'Three raw events vary in central morphology, including a positive transient; insufficient repeated spatial/temporal identity. Withhold unsupported population.',
14:'One negative raw event on the C7 peak electrode cannot establish a separate unit. Withhold; no merge or event reassignment.',
15:'44 events with coherent negative waveform and passing R/Q, but insufficient events per quarter and unavailable Bombcell shape/refractory metrics. Hold; Kilosort good alone does not settle sparse evidence.',
16:'44 plausible negative events; Q0.364 fails and quarter evidence is sparse. Shares a peak with C17; no validated identity/merge conclusion. Hold.',
17:'43 plausible negative events; Q0.344 fails and quarter evidence is sparse. Shares a peak with C16; no validated identity/merge conclusion. Hold.',
18:'Only one sample1 event; complete raw context unavailable. Withhold boundary-only detection.',
19:'One broad shared-background transition dominates the raw trace, with no repeated spike population. Withhold artifact-like/unsupported unit; no biological identity claim.',
20:'Single positive transient; repetition, purity and stability cannot be established. Withhold unsupported unit without treating positive polarity itself as noise.',
21:'Only one sample1 event; complete raw context unavailable. Withhold boundary-only detection.',
22:'Four sparse heterogeneous events do not give a reproducible central spike waveform. Withhold unsupported population.',
23:'Eleven low-count, variable but potentially neuronal negative events; Q0.5 and missing confidence/stability evidence. Hold; no defensible promotion or artifact conclusion.',
24:'Stable localized central spike, no short intervals, both refractory screens pass. Quarter3 background and later components lower centered correlation to0.888; eight-electrode follow-up preserves central morphology and footprint. Retain with explicit temporal and isolation exceptions; no threshold adjustment.',
25:'Repeatable localized negative waveform, passing R/Q and quarter checks, distinguishable from C24 in common-PC/footprint review. Bombcell refractory confidence uncertain. One3-sample interval lies on a single broad/double-component raw episode; potential repeat detection remains annotated, with no automatic deletion. Propose population with these limitations.',
26:'Seven complete raw events plus one boundary event; negative waveforms coexist with broad background changes. Too sparse to establish purity/stability. Hold; boundary removal alone would not validate the population.',
27:'34 events including one sample1 detection; remaining negative waveform is plausible, but quarter support and Bombcell metrics are insufficient. Hold despite Kilosort good; no promotion from zero short intervals.',
28:'Two short intervals (17 and10 samples) remain unresolved in raw attribution; Q0.229 fails and official Bombcell refractory confidence fails. Multicomponent template adds concern. Withhold whole cluster from single-unit subset; potentially neuronal events are preserved.',
29:'Fifteen low-count negative events with variable background; Q0.5 and inadequate quarter/refractory confidence support hold, not an artifact assertion.',
30:'One boundary detection and one complete isolated raw event do not establish a repeated unit. Withhold unsupported identity.',
31:'Single spike-like raw event cannot establish repeated identity, purity or stability. Withhold unsupported unit; not proof of noise.',
32:'Single variable raw event without a reproducible population or assessable refractory evidence. Withhold unsupported unit.'}

ISOLATION={1:'Selected C3/C32 have low centered raw similarity (0.046/0.068) and sparse/unavailable PC evidence. Localized footprint and no coincidence trigger support bounded retention; unavailable isolation is not a pass.',4:'C3/C22 have low shape agreement and insufficient common-PC evidence. Diagnostic C4 branch retains the same central waveform/peak/footprint; no split is justified. Numerical isolation remains unavailable.',7:'Sparse C0/C6/C12/C14 neighbors have low raw similarity; only one C6 coincidence, below v1 trigger. C12/C14 could contain isolated related events, not established independent neurons. Dominant C7 identity remains supported; unavailable feature scores stay explicit.',10:'C9/C10 silhouette0.323 supports feature separation, but shift sensitivity prevents a confident two-neuron claim. C10 retained while C9 is held. C8/C11 comparisons have low raw agreement or unavailable common-PC scores; no coincidence trigger.',11:'C9/C10 are150um away with low raw agreement (-0.003/0.141); only two C10 near-coincidences. Bounded spatial/raw evidence supports retention despite unavailable numerical isolation.',24:'C24/C25 silhouette0.212 is uncertain, not rounded to a pass. Four common PC channels show distinguishable populations, peak locations60um apart and different waveform footprints; combined R0.504 fails. These jointly support retaining separately. Sparse C19/C23 have low agreement; no triggered duplicate pair.',25:'Same C24/C25 evidence supports a manual isolation exception (silhouette0.212). Sparse C19/C23 have low or negative raw agreement; two C23 near pairs do not meet v1 trigger. No automatic merge or event deletion.'}

def main():
    O.mkdir(exist_ok=False);assert not LEDGER.exists()
    gates=rows(G/'whole-cluster-gates.csv');metrics=rows(E/'clusters.csv');q=read(B/'metrics.json');pp=rows(G/'all-pairs.csv');result=[]
    for g,m in zip(gates,metrics):
        k=int(g['cluster']);assert k==int(m['cluster']);decision='propose_putative' if k in CANDIDATES else 'hold' if k in HOLD else 'withhold'
        exceptions={}
        if k in CANDIDATES:
            if g['G1']!='pass':exceptions['G1']='Bombcell counts2 template troughs. Raw mean and20-event packet show one dominant localized negative spike with recovery; no substantial second spike/artifact explanation established. Explicit morphology exception; original NOISE label preserved.'
            if g['G3']!='pass':exceptions['G3']='Official refractory status is uncertain, not failed. Passing R/Q, temporal consistency, raw waveform and bounded identity evidence support a manual exception; contamination below10% is not established.'
            if g['G4']!='pass':exceptions['G4']='Minimum r0.887662 remains below0.90. Central spike is consistent across all eight electrodes despite Q3 background/later-component variation; amplitude ratio1.183 and centroid shift2.07um support manual temporal exception. Approved window/threshold unchanged.'
            exceptions['G5']=ISOLATION[k]
            if g['G6']!='pass':exceptions['G6']='Two near-eight guard events show localized spikes on background changes; zero peak-guard/shared-core/boundary events. Retain annotations; population is not established artifact-dominated. No censoring or claim that all events are neuronal.'
        r=dict(run_id='n3-signed-scale-01',shank_zero_based=1,cluster_id=k,events=int(m['events']),kilosort_label=g['kilosort_label'],bombcell_label=g['bombcell_label'],proposal=decision,adoption='pending_user_acceptance',protocol='v1',reason=REASONS[k],exceptions=' | '.join(f'{a}: {b}' for a,b in exceptions.items()),reviewer='Finn (AI-assisted manual review)',date='2026-12-09',stop='Bounded review complete; reopen only for new evidence, method defect or agreed question.',evidence=f'results/extra4_shank1/n3-report01/index.html#c{k}')
        r.update({name:g[name] for name in ['G0','G1','G2','G3','G4','G5','G6','G7','R','Q','min_quarter_count','min_centered_quarter_r','quarter_amplitude_ratio','max_local_centroid_shift_um','G1_triggers']})
        if k in CANDIDATES:
            assert g['G2']=='pass'
            for gate in ['G1','G3','G4','G5','G6']:
                if g[gate] not in ['pass','support']:assert gate in exceptions
        result.append(r)
    assert len(result)==33 and sum(r['events'] for r in result)==11365
    counts=dict(Counter(r['proposal'] for r in result));assert counts=={'withhold':15,'propose_putative':7,'hold':11}
    assert sum(r['events'] for r in result if r['proposal']=='propose_putative')==10583
    table(LEDGER,result);table(O/'cluster-ledger.csv',result)
    esc=lambda x:html.escape(str(x))
    def link(path,label):return f'<a href="{Path(os.path.relpath(path,O)).as_posix()}">{esc(label)}</a>'
    h=['<!doctype html><html lang="en"><meta charset="utf-8"><title>N3 shank1: three-stage curation</title><style>body{font:16px system-ui;line-height:1.5;max-width:1450px;margin:30px auto;padding:20px;color:#173a44}table{border-collapse:collapse;width:100%}th,td{border:1px solid #bac8cd;padding:9px;text-align:left;vertical-align:top}img{max-width:100%}.note{background:#edf3df;padding:20px}details{margin:14px 0}a{color:#116d8c}</style><h1>N3 — shank1 under frozen protocol v1</h1><p>9 December2026 · native int16 · 10,080Hz · all512 electrodes · guarded negative signed scale</p>',
       '<p class="note"><b>Propose7 putative units: C1,C4,C7,C10,C11,C24,C25.</b> Together10,583 events. Other dispositions:11 holds /15 withheld. All33 clusters and11,365 events have a decision and reason. These proposals and the shank1 exposure policy await user acceptance. No original labels, events or memberships were changed.</p>',
       '<p>'+link(ROOT/'docs/CURATION_PROTOCOL_V1.md','Frozen method')+' · '+link(LEDGER,'Tracked full ledger')+' · '+link(G/'whole-cluster-gates.csv','All numerical gates')+' · <a href="validation.json">Validation</a></p>',
       '<h2>Three distinct stages</h2><table><tr><th>Stage</th><th>Result</th><th>Interpretation</th></tr><tr><td>S1 Kilosort</td><td>9 good /24 mua</td><td>Original automatic labels, not neuron identity.</td></tr><tr><td>S2 Bombcell</td><td>4 GOOD /1 MUA /27 NOISE /1 NON-SOMA</td><td>23 NOISE are low-count metric skips, not confirmed artifacts. Parameters and labels preserved.</td></tr><tr><td>S3 manual v1</td><td>7 putative /11 hold /15 withhold</td><td>Rule-guided proposals with explicit exceptions; not an automatic intersection of labels.</td></tr></table><h2>Disposition summary</h2><table><tr><th>Decision</th><th>Clusters</th><th>IDs</th></tr>']
    for label in ['propose_putative','hold','withhold']:h.append(f'<tr><td>{label}</td><td>{counts[label]}</td><td>'+', '.join(str(r['cluster_id']) for r in result if r['proposal']==label)+'</td></tr>')
    h+=['</table><h2>What the bounded follow-up resolved</h2><ul><li>C4 feature branch retains essentially the same raw shape and source600 footprint. Retain whole cluster; no split adopted.</li><li>C9/C10 differ in feature space, but timing-shift sensitivity leaves neuron identity unresolved. Retain better-supported C10; hold C9. Do not count them as two confirmed neurons or merge automatically.</li><li>C24 retains its central spike despite quarter-background variation; record r0.888 as a failed numerical screen with a manual exception.</li><li>C24/C25 are retained separately with spatial, waveform, common-PC and combined refractory evidence; silhouette0.212 remains numerically uncertain.</li><li>C1/C10 require morphology and refractory-confidence exceptions; C25 requires refractory-confidence exception and retains a possible repeat-detection caveat.</li></ul>',
        '<h2>Exposure-policy proposal</h2><p>For shank1, propose the half-open domain [100,2999900) at10,080Hz, excluding incomplete waveform context from both events and duration. Keep other quality warnings as annotations. There are no shared-core samples in this shank sidecar and no peak-guard events on any reviewable cluster; three neighborhood-guard events occur in C5/C7. The seven candidates have no boundary events:10,583 events would remain over297.599206349 seconds. This policy is proposed separately from shank0 acceptance.</p>',
        '<h2>Evidence and limitations</h2><p>All33 inventory/feature panels and exact time-spaced raw samples were reviewed;13 flagged-category examples were inspected. Up to20 eligible events per cluster (373 total) and up to8 per flag category follow v1. Mean estimates use up to128 events, quarters up to32, separately from the visual sample. The pair screen evaluates all528 possible pairs and selects39. Two eligible pairs have numerical silhouettes;37 lack adequate counts/common channels. Unavailable scores remain limitations. Pair plots support targeted decisions; they are not proof of independent neurons. Holds are a completed endpoint, not an obligation to tune thresholds or seek zero holds.</p><p>Official Bombcell0.94 receives unchanged corrected-run templates with signed raw gain. No extra template flip, duplicate deletion, time censoring, drift/distance classification or original TSV write. Spatial decay is disabled by the installed package for this30um geometry.30 raw means and10 metric-eligible clusters were independently replayed; all33 labels replayed.23 low-count clusters have unavailable shape/refractory metrics. SNR uses the averaged baseline, not continuous noise.</p>',
        '<details><summary>Bombcell calibrated raw/template agreement</summary>'+link(B/'validation/polarity-shape.png','Open full figure')+'<img src="../n3-bombcell01/validation/polarity-shape.png" alt="Raw versus template polarity"></details>']
    for name,label in [('c4-branch.png','C4 branch follow-up'),('c9-c10-shift.png','C9/C10 timing-shift diagnostic'),('c24-quarters.png','C24 quarter stability')]:h.append(f'<details><summary>{label}</summary><img src="../n3-curation01/questions02/{name}" alt="{label}"></details>')
    h+=['<h2>All-cluster table</h2><table><tr><th>Cluster</th><th>Events</th><th>Kilosort</th><th>Bombcell</th><th>Proposal</th><th>Reason</th></tr>']
    for r in result:h.append(f'<tr><td><a href="#c{r["cluster_id"]}">C{r["cluster_id"]}</a></td><td>{r["events"]}</td><td>{r["kilosort_label"]}</td><td>{r["bombcell_label"]}</td><td>{r["proposal"]}</td><td>{esc(r["reason"])}</td></tr>')
    h.append('</table><h2>Per-cluster evidence and gate resolutions</h2>')
    for r in result:
        k=r['cluster_id'];h.append(f'<section id="c{k}"><h3>C{k}: {r["proposal"]}</h3><p>{esc(r["reason"])}</p><p>'+esc(' / '.join(g+': '+r[g] for g in ['G0','G1','G2','G3','G4','G5','G6','G7']))+'</p><p><b>Exceptions:</b> '+esc(r['exceptions'] or 'None toward acceptance; disposition remains unresolved/withheld.')+'</p>')
        h.append(f'<details><summary>Waveform, spatial map, timing and quarters</summary><img loading="lazy" src="../n3-curation01/unit_{k}.png" alt="C{k} evidence"></details>')
        h.append('<p>'+link(E/f'visual20/page_{k//6}.png','Exact raw-event sample page')+' · '+link(E/f'focused/structure_{k//6}.png','Internal feature structure')+'</p>')
        flags=sorted((E/'focused').glob(f'c{k}_flags_*.png'))
        for p in flags:h.append('<p>'+link(p,'Flagged raw-event evidence')+'</p>')
        selected=[p for p in pp if p['selected']=='True' and k in [int(p['a']),int(p['b'])]]
        if selected:h.append('<p>Selected competitors: '+' · '.join(link(E/f'pair_{p["a"]}_{p["b"]}.png',f'C{p["a"]}/C{p["b"]}') for p in selected)+'</p>')
        h.append('</section>')
    h.append('<h2>Reproducibility and status</h2><p>Original sorter output manifest and binary pins remain unchanged. Frozen protocol thresholds are unchanged; shank1 is the first prospective application. An initial gate-summary metadata count and an initial diagnostic plot viewport were corrected in fresh destinations (n3-gates02 and questions02); original attempts remain non-authoritative. No sort or metric threshold was changed.</p></html>')
    (O/'index.html').write_text('\n'.join(h),encoding='utf-8')
    summary=dict(state='curation_complete_proposals_pending',run='n3-signed-scale-01',protocol='v1',clusters=33,events=11365,counts=counts,candidates=CANDIDATES,candidate_events=10583,holds=HOLD,withholds=[r['cluster_id'] for r in result if r['proposal']=='withhold'],exposure_policy_proposed=dict(half_open_samples=[100,2999900],seconds=2999800/10080,other_quality_flags='annotations',candidate_boundary_exclusions=0),assignment_changes=False,adopted=False)
    save(O/'summary.json',summary);print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
