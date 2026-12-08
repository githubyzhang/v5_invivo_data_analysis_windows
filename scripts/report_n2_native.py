"""Authored N2 full-cluster recommendations and acceptance-policy proposal."""
import csv,html,re
import numpy as np
from review_n2_native import ROOT,RUN,OUT,read,save,sha,table

PUTATIVE=[6,7,11,32,33,38,41,48,49]
WITHHOLD=[10,34,35,36,37,50,53,55]
NOTES={
0:'Repeatable localized waveform, but R failure and eight short gaps leave within-cluster purity unresolved; do not merge with C2.',
1:'Promising triphasic counterpart of CP2 C3/historical C1; Q=0.252 fails despite R=0. The remaining 18-sample pair has overlapping multiphasic activity on raw and saved preprocessing; event identity remains unresolved.',
2:'Repeatable source8 waveform, but R=0.221 and four short gaps remain; spatial separation from C0/C3 does not establish purity.',
3:'Stable spike-like mean and distinct footprint, but 14 short gaps and R=0.614 prevent single-unit recommendation.',
4:'Repeatable source140 mean with ten short gaps and R=0.637; neighboring C0/C3/C5 activity needs attribution.',
5:'Stable waveform but R=0.233 and four short gaps. Features distinguish C6, without resolving C5 internal purity.',
6:'Stable localized waveform and passing R/Q; common saved features separate it from C5/C7. One short pair and one peak-guard event remain annotated; putative identity does not certify every detection.',
7:'Stable high-count waveform, strong refractory depletion and feature separation from C6. Two short gaps and rare quality exposure remain annotated.',
8:'Consistent low-count waveform, but Q failure and only 86 events leave refractory/isolation evidence insufficient.',
9:'Only 32 events, Q=0.5 and variable quarter means; retain as unresolved sparse neuronal candidate.',
10:'Ten events, one without complete context; refractory test unavailable and sparse variable raw evidence does not support acceptance.',
11:'Stable localized waveform and strong refractory depletion with no <2ms gaps. Different footprint/means from C12; only one common saved-PC channel limits feature evidence. Three peak-guard events include disturbance context and remain explicit annotations.',
12:'Spike-like mean but R/Q failure; limited common-channel comparison with C11 cannot settle internal event attribution.',
13:'Good label and stable mean coexist with a clear minority in native saved-PC/amplitude space across time. Whole-cluster purity unresolved; prioritize a feature-defined subgroup assessment.',
14:'Repeatable mean but substantial refractory failure and 14 short gaps; overlap with C15/C16 requires event-level assessment.',
15:'Central autocorrelation excess and 22 short gaps, including four below1ms; stable mean does not establish single-unit purity.',
16:'Strong central autocorrelation excess and 38 short gaps; neighboring C17/C18 activity and possible mixtures remain unresolved.',
17:'Very large R and 35 short gaps, many below1ms; whole population is not supported as an isolated single unit.',
18:'Production combines CP2 C18/C20: 427 and 510 matches plus nine unmatched. Whole R=0.330 fails; two close episodes include an eight-sample pair. No further merge is needed, but event attribution remains unresolved.',
19:'One part of redistributed CP2 C21, with spike-like mean but R/Q failure and ten short gaps; historical membership does not establish purity.',
20:'Other redistributed CP2 C21 population, with weaker/variable waveform, R/Q failure and six short gaps; do not merge with C19.',
21:'Consistent mean, but R/Q failure and 13 short gaps; nearby C19/C20 unions worsen refractory evidence.',
22:'Sparse waveform evidence and strong refractory failure; 90 events and three short gaps require mixture/duplicate assessment.',
23:'Only 140 events with large R/Q and two short gaps; stable-looking average alone is insufficient.',
24:'Sixty events, variable quarter means and Q failure; one short interval leaves sparse event attribution unresolved.',
25:'Repeatable waveform but only88 events and Q=0.240; low-count refractory/isolation evidence remains limited.',
26:'Thirteen events with incomplete quarter support and unstable means; hold for sparse evidence, not automatic noise classification.',
27:'Automated good but only33 events and poorly consistent quarter means; passing R/Q is insufficient.',
28:'R failure, two short gaps and changing background/quarter means; possible overlap with C31 needs attribution.',
29:'Good label and stable central waveform, but native saved-PC space retains two broad populations across time; no validated whole-unit or split interpretation.',
30:'Strong refractory evidence and separation from C32 coexist with a distinct native feature minority/outliers and slow-background variation; whole-cluster acceptance remains premature.',
31:'Changed CP2 C30 counterpart with late event concentration, variable quarters and Q failure; population stability remains unresolved.',
32:'Stable central waveform, strong refractory evidence and clear saved-feature separation from C30/C33. Slow background, rare short pairs, quality flags and one boundary event remain explicit limitations.',
33:'Strong refractory evidence and feature separation from C32/C29. Central waveform remains consistent despite slower baseline variation; one short pair and eleven peak-guard events require annotation rather than a perfect-purity claim.',
34:'Two events with step-like raw activity and no quarter/refractory support; withhold from putative subset.',
35:'Single boundary event with no complete raw context; no supported unit identity.',
36:'Single event with large step-like raw activity; no supported single-unit population.',
37:'Single boundary event with no complete raw context; no supported unit identity.',
38:'Distinct narrow multiphasic waveform, passing R/Q and no short gaps or guard hits. Moderate quarter/background variation retained; no shared saved-PC channels with C41 limits isolation evidence.',
39:'Passing R/Q but overlap/bridge with C42 in shared features; central autocorrelation structure and internal feature variation leave isolation unresolved.',
40:'Good label, but current saved-PC features show multiple groups across time. Separation from C41 does not resolve internal purity; prioritize subgroup review.',
41:'Consistent localized waveform, passing R/Q, no short gaps and feature/footprint separation from C40 and C39. Temporal amplitude variation remains documented.',
42:'R/Q failure and shared-feature overlap with C39; seven short gaps and nearby C43 coincidences remain unresolved.',
43:'R/Q failure, ten short gaps and 48 near-coincident pairs with C46; raw event attribution is needed, not an automatic merge.',
44:'Part of redistributed CP2 C48. R/Q failure, one short gap and waveform overlap with C47 leave purity unresolved.',
45:'CP2 C47 counterpart retains two amplitude/feature populations. Historical C46-only874/C47-only180/unmatched29; whole R=0.356 and eight short gaps. Recommend feature-defined split investigation, not acceptance or historical-label slicing.',
46:'Automated good despite two short gaps; native saved features have a secondary group and 48 near-coincident pairs with C43. Current purity remains unresolved.',
47:'Other part of redistributed CP2 C48. Sparse variable mean and refractory failure; merging with C44 is unsupported.',
48:'Consistent distinct multiphasic waveform with passing R/Q and no short gaps/guard hits. Low similarity to tested C44/C47 supports keeping separate; limited common PCs remain a caveat.',
49:'Stable multiphasic waveform with passing R/Q, no short gaps and no guard hits. No eligible close competitor in the bounded screen; this does not prove exhaustive isolation.',
50:'Three events with variable slow-background activity; insufficient stable waveform/refractory evidence.',
51:'R/Q failure, 14 short gaps and limited feature separation from C52; no supported merge or acceptance.',
52:'Good label but only181 events, weaker quarter support and overlapping shared features with C51; retain hold for isolation.',
53:'Three events with inconsistent raw waveforms and no meaningful refractory assessment; withhold.',
54:'Good label but only23 events, three informative quarters and variable raw evidence; hold for sparse support.',
55:'Single boundary event with no complete raw context; no supported unit identity.'}

def next_step(k,decision):
    if decision=='propose_putative':return 'User subset/policy acceptance; retain stated caveats and inspect any analysis-sensitive flagged events.'
    if decision=='withhold':return 'Reconsider only with materially stronger event/population evidence; preserve original events.'
    if k in [13,29,30,40,45,46]:return 'Test native feature-defined subgroups with all-event accounting, raw support, temporal stability and neighboring competitors; propose any split separately.'
    if k in [1,18]:return 'Resolve the documented short-event episodes against multichannel raw/preprocessed waveforms and neighboring detections before acceptance.'
    if k in [8,9,24,25,26,27,54]:return 'Additional independent waveform/refractory evidence or longer valid recording; do not force a sparse cluster decision.'
    return 'Event-level mixture/duplicate and competitor assessment; require new isolation evidence before promotion.'

def main():
    rows=list(csv.DictReader((OUT/'clusters.csv').open()));pairs=list(csv.DictReader((OUT/'pair_metrics.csv').open()));cor=list(csv.DictReader((OUT/'correspondence.csv').open()));ledger=[]
    exceptions=list(csv.DictReader((OUT/'focused/events.csv').open()));rawmeans=np.load(OUT/'means.npz');sources=rawmeans['source_channels']
    for r in rows:
        k=int(r['cluster']);decision='propose_putative' if k in PUTATIVE else 'withhold' if k in WITHHOLD else 'hold'
        ledger.append(dict(run_id=RUN.name,cluster_id=k,automated_label=r['auto_label'],events=int(r['events']),proposal=decision,adoption='pending_user_acceptance',reason=NOTES[k],next_step=next_step(k,decision),evidence=f'results/extra4_shank0/n2-curation02/index.html#c{k}'))
    assert set(NOTES)==set(int(r['cluster']) for r in rows)
    table(ROOT/'docs/reviews/2026-12-08-n2-shank0-proposals.csv',ledger);table(OUT/'proposals.csv',ledger)
    t=np.load(RUN/'kilosort4/spike_times.npy').ravel();cl=np.load(RUN/'kilosort4/spike_clusters.npy').ravel();chosen=np.isin(cl,PUTATIVE);interior=(t>=100)&(t<2999900)
    policy=dict(state='proposed_not_adopted',run_id=RUN.name,putative_cluster_ids=PUTATIVE,analysis_interval_samples_half_open=[100,2999900],exposure_samples=2999800,fs_hz=10080,exposure_seconds=2999800/10080,
        original_subset_events=int(chosen.sum()),proposed_retained_events=int((chosen&interior).sum()),boundary_events_omitted=int((chosen&~interior).sum()),
        other_quality_handling='Retain corrected raw guard/shared-core/short-ISI annotations; no additional event or time censoring. Generic detector coincidence unavailable. Flagged events are not guaranteed neuronal.',
        no_merges_or_splits_applied=True,original_sort_labels_unchanged=True)
    save(ROOT/'configs/extra4_shank0_n2_curation.proposed.json',policy);save(OUT/'policy.proposed.json',policy)
    h='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>N2 shank0 production curation</title><style>body{font:16px system-ui;line-height:1.6;max-width:1450px;margin:24px auto;padding:20px;color:#163944}table{border-collapse:collapse;width:100%;font-size:14px}td,th{border:1px solid #ccd;padding:8px;text-align:left;vertical-align:top}img{max-width:100%;height:auto}.scroll{overflow:auto}.note{background:#e5f1ed;padding:20px;border-left:5px solid #258579}a{color:#126575}section{margin-top:35px}input,select{padding:9px;margin:5px}</style></head><body><h1>N2: native-int16 shank0 production curation</h1><p>8 December 2026 · n2-native-10080-01 · 10,080 Hz · 297.619 seconds · source1921 excluded</p><div class="note"><strong>Full-cluster review completed; decisions are proposals.</strong> 39,325 events in 56 clusters: 18 automated good / 38 mua. Recommend 9 putative units, retain 39 holds and withhold 8 clusters from the subset. No accepted subset, merge, split or event deletion has been applied.</div><h2>Proposed disposition summary</h2><table><tr><th>Proposal</th><th>Count</th><th>Cluster IDs</th></tr>'''
    for name in ['propose_putative','hold','withhold']:
        kk=[r['cluster_id'] for r in ledger if r['proposal']==name];h+=f'<tr><td>{name}</td><td>{len(kk)}</td><td>{", ".join(map(str,kk))}</td></tr>'
    h+='</table><h2>Key findings</h2><ul><li>C1 (former CP2 C3) remains promising but Q=0.252 and one 18-sample event pair remain unresolved.</li><li>C18 already combines former CP2 C18/C20. The 946-event result fails R=0.330; there is no remaining two-cluster merge to apply. Two close episodes need attribution.</li><li>C45 (former CP2 C47) retains two feature/amplitude populations and now fails R=0.356. A native feature-defined split needs validation; matching old labels is not a production split rule.</li><li>Native feature structure also supports retaining holds on automated-good C13, C29, C30, C40 and C46. Good labels do not establish one neuron per cluster.</li></ul>'
    h+=f'<h2>Subset and exposure policy for acceptance</h2><p>Propose clusters <strong>{PUTATIVE}</strong> as putative single units, with original events preserved. For derived analysis only, propose complete-context interval [100,2999900): {policy["exposure_seconds"]:.9f} seconds. This retains {policy["proposed_retained_events"]:,} of {policy["original_subset_events"]:,} subset events, omitting {policy["boundary_events_omitted"]} boundary event. Retain other quality warnings as annotations; this is not a claim that every event is clean. No global detector coincidence result is available for this production input.</p><p><a href="policy.proposed.json">Exact proposed subset/policy</a> · Explicit user acceptance is required before derived adoption.</p>'
    h+='<h2>All 56 clusters</h2><p>Filter the table; click evidence for waveforms, quarters, spatial footprint, timing and nearby pairs. All cluster numbers below refer to this production run.</p><input id="search" placeholder="Search cluster, reason or evidence"><select id="decision"><option value="">All proposals</option><option>propose_putative</option><option>hold</option><option>withhold</option></select><div class="scroll"><table id="ledger"><thead><tr><th>Cluster</th><th>Auto</th><th>Events</th><th>Proposal</th><th>Reason</th><th>Evidence</th></tr></thead><tbody>'
    for r in ledger:h+=f'<tr data-decision="{r["proposal"]}"><td>C{r["cluster_id"]}</td><td>{r["automated_label"]}</td><td>{r["events"]}</td><td>{r["proposal"]}</td><td>{html.escape(r["reason"])}</td><td><a href="#c{r["cluster_id"]}">Review evidence</a></td></tr>'
    h+='</tbody></table></div><h2>Methods and limits</h2><p>All 56 clusters have mean/quarter, rate/amplitude, R/Q and quality review. Ten inventory sheets were visually inspected, along with selected competitor, internal-feature and raw/preprocessed exception panels. Fifty-nine within-run pair panels support a bounded competitor screen; generation is not exhaustive manual identification of every event or every possible competitor.</p><p>Raw means: up to128 rank-selected complete events; quarter means up to32 per equal sample-axis quarter. Input calibration -0.6103515625 microvolts/count; 201-sample windows, median baseline first70 samples; no raw filtering/CAR. R/Q are replayed at10080Hz; good requires R&lt;0.2 and Q&lt;0.2. R is not a probability and can exceed one. Short gaps use the physical &lt;2ms criterion, including20 samples. The exported contamination percentage is rounded to one decimal; calculations retain full precision.</p><p>Pair panels show four common source-electrode traces with150uV offsets, source-space amplitude footprints, common saved-PC projections, uncorrected all-cross-event lag counts and sorter amplitudes. Unions passing R/Q do not justify merging. Saved preprocessing is a quantized diagnostic copy divided by200, not calibrated voltage. Source1921 is excluded throughout. New sample-clock settings can alter clustering; one run cannot attribute every difference solely to sampling rate.</p><p>Corrected source-keyed flat guards and shared cores are annotation only. Source-level guard overlap does not prove artifact or lost neuronal exposure. Original time and event indices are authoritative. Potential unit identity and perfect event purity are different claims.</p><p><a href="focused/internal_pc_0.png">Internal features: C13/29/30/39</a> · <a href="focused/internal_pc_1.png">Internal features: C40/45/46/52</a> · <a href="focused/c18_lineage.png">C18 lineage</a> · <a href="focused/c45_lineage.png">C45 lineage</a></p>'
    for r,m in zip(ledger,rows):
        k=r['cluster_id'];h+=f'<section id="c{k}"><h2>C{k}: {r["proposal"]}</h2><p>{html.escape(r["reason"])}</p><p><strong>Next:</strong> {html.escape(r["next_step"])}</p><p>R={m["R"] or "untested"}; Q={m["Q"] or "untested"}; short gaps={m["short_isi_2ms"]}; near-eight guard events={m["near8_guard_events"] or "unavailable"}; boundary events={m["boundary_events"]}.</p><a href="unit_{k}.png"><img loading="lazy" src="unit_{k}.png" alt="C{k} waveform, spatial and timing evidence"></a>'
        best=[]
        for ref in ['cp2','historical']:
            rr=max((v for v in cor if v['reference']==ref and int(v['new'])==k),key=lambda v:float(v['dice']))
            best.append(f'{ref} C{rr["old"]}: {rr["matched"]} matches; {float(rr["old_fraction"]):.1%} reference / {float(rr["new_fraction"]):.1%} production')
        h+='<p>Best timing correspondence within two samples (not identity proof): '+html.escape(' · '.join(best))+'</p><ul>'
        for p in pairs:
            a,b=int(p['a']),int(p['b'])
            if k not in [a,b]:continue
            ca=np.load(OUT/f'unit_{a}.npz')['binary_channels'];cb=np.load(OUT/f'unit_{b}.npz')['binary_channels'];shown=sources[np.unique(np.r_[ca[:4],cb[:4]])[:4]].tolist()
            h+=f'<li><a href="pair_{a}_{b}.png">Within-run C{a}/C{b}</a> — trace sources bottom-to-top {shown}; raw r={float(p["raw_correlation"]):.3f}; common-PC channels={p["common_pc_channels"]}.</li>'
        h+='</ul><p>'+ ' · '.join(f'<a href="{name}">{name}</a>' for name in sorted({e['evidence'] for e in exceptions if int(e['cluster'])==k}))+'</p></section>'
    h+='<h2>Tables and reproducibility</h2><p>'+' · '.join(f'<a href="{name}">{name}</a>' for name in ['proposals.csv','clusters.csv','quarters.csv','pair_metrics.csv','all_pairs.csv','correspondence.csv','short_intervals.csv','focused/subgroups.csv','focused/events.csv','summary.json','validation.json','manifest.json'])+'</p><script>function filter(){let q=document.getElementById("search").value.toLowerCase(),d=document.getElementById("decision").value;document.querySelectorAll("#ledger tbody tr").forEach(r=>r.hidden=!!((d&&r.dataset.decision!==d)||(q&&!r.textContent.toLowerCase().includes(q))))}document.getElementById("search").oninput=filter;document.getElementById("decision").onchange=filter;</script></body></html>'
    (OUT/'index.html').write_text(h,encoding='utf-8')
    save(OUT/'review-summary.json',dict(state='full_cluster_proposals_not_adopted',clusters=56,events=39325,putative=PUTATIVE,hold=[r['cluster_id'] for r in ledger if r['proposal']=='hold'],withhold=WITHHOLD,policy=policy,script_sha256=sha(__file__)))
    print(read(OUT/'review-summary.json'))

if __name__=='__main__':main()
