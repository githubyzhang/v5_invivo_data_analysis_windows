"""Validate and report threshold sensitivity; all outputs remain proposals."""
import html,json,shutil
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from evaluate_shank0_gates import ROOT,OUT,RUN,REVIEW,SUB,BC,read,rows,save,sha,table
from run_sorting import verify_manifest

def main():
    assert not (OUT/'index.html').exists()
    rr=rows(OUT/'whole-cluster-gates.csv');pairs=rows(OUT/'all-pairs.csv');part=rows(OUT/'partition-gates.csv');sens=rows(OUT/'threshold-sensitivity.csv');summary=read(OUT/'summary.json')
    assert [int(r['cluster']) for r in rr]==list(range(56));assert sum(int(r['events']) for r in rr)==39325
    for name,digest in summary['inputs'].items():assert sha(ROOT/name)==digest,name
    verify_manifest(REVIEW/'manifest.json');verify_manifest(SUB/'report-manifest.json')
    cfg=read(RUN/'config.json');assert cfg['physical_fs_hz']==10080 and cfg['settings_overrides']['scale']==-.6103515625 and cfg['invert_sign'] is False
    ks=RUN/'kilosort4';t=np.load(ks/'spike_times.npy').ravel();cl=np.load(ks/'spike_clusters.npy').ravel();q=read(BC/'metrics.json')
    # Independent direct enumeration on every triggered pair plus evenly spaced controls.
    selected=[p for p in pairs if p['coincidence_trigger']=='True']+[pairs[i] for i in np.linspace(0,len(pairs)-1,12).astype(int)]
    for p in selected:
        a,b=int(p['a']),int(p['b']);aa=t[cl==a];bb=t[cl==b];ia=set();ib=set();count=0
        for i,x in enumerate(aa):
            jj=np.flatnonzero(np.abs(bb-x)<=2);count+=len(jj)
            if len(jj):ia.add(i);ib.update(jj.tolist())
        assert (count,len(ia),len(ib))==(int(p['near2_pairs']),int(p['near2_unique_a']),int(p['near2_unique_b']))
    qchecks=0
    for r in rr:
        k=int(r['cluster']);assert len(t[cl==k])==int(r['events'])
        assert r['G3']=={1:'pass',0:'uncertain',-1:'fail'}.get(q['RPV_status'][k],'unavailable')
        d=np.load(REVIEW/f'unit_{k}.npz');m=d['mean'][80:141];m=(m-m.mean(0)).ravel();cors=[]
        for qm in d['quarter_means']:
            x=qm[80:141];x=(x-x.mean(0)).ravel()
            if np.isfinite(x).all() and np.isfinite(m).all():
                x=x-x.mean();y=m-m.mean();cors.append(float(x@y/np.sqrt((x@x)*(y@y))));qchecks+=1
        if r['min_centered_quarter_r']:np.testing.assert_allclose(min(cors),float(r['min_centered_quarter_r']),atol=1e-6)
    parameter_notes=[
      ('G1','40 uV amplitude; 100–1150 us duration; ≤2 peaks, ≤1 trough; baseline fraction ≤0.3; second-peak/trough ≤0.8','Reuse existing Bombcell morphology conventions as screens, not artifact truth. Within one sample (99.206 us) of a duration boundary is uncertain. Main-peak/trough >0.8 requires non-somatic morphology review.','All 44 measured amplitudes exceed 40 uV: this recording cannot validate the lower limit. C25/C39/C41 are in the upper-width uncertainty band; C40 exceeds it. C1/C43 trigger trough count and C49 morphology review.'),
      ('G4','≥20 events in each quarter; minimum centered waveform r ≥0.90; max/min anchor PTP ≤2; maximum local centroid separation ≤30 um','Candidate routine-support screen. Any insufficient quarter is uncertain; other breaches prompt review, not rejection. Correlation uses 61 samples on fixed eight channels with each channel temporal-mean centered. Centroid uses squared PTP weights on those same eight channels, not a global drift estimate.','32 pass, 19 uncertain, 5 review. C33/C38 trigger r<0.90 despite prior candidacy. No whole cluster exceeds ratio2 or shift30um: these two limits are provisional safeguards, not empirically validated boundaries.'),
      ('G5','Top three neighbors within150um; add any centered raw r≥0.80 pair and any pair with ≥3 unique coincident events on each side and ≥5% participation in either cluster within±2 samples','Search/coincidence triggers only. For ≥3 common PC channels and ≥50 events in each population: balanced silhouette≥0.25 supplies support, <0.10 prompts inspection, intermediate values are uncertain. Otherwise feature evidence is unavailable. No hard isolation/merge/rejection threshold.','94 pairs selected, 8 coincidence warnings. Requiring all selected comparisons to pass would support only one cluster; reject that as an automatic acceptance rule. C1/C7 has 23 near pairs but raw correlation about−0.008. C43/C46 recovers the known concern.'),
      ('G6','Review every quality flag; prioritize peak-guard fraction≥1% OR ≥5 peak-guard events; any incomplete boundary context or shared-core event is priority','No numerical safe/artifact fraction established. Small fractions remain annotations requiring interpretation. Neighborhood flags also remain visible. Counts are event-center overlaps under existing masks.','10 priority, 15 annotation review, 31 unflagged. Peak-only priority identifies C33; other priority cases involve boundary/shared-core events. This does not validate masks or establish source artifact causation.'),
      ('G7','Minimum two-component refit ARI≥0.95 AND assignment posterior<0.90 in ≤1% of events; 100% event accounting','Mechanical stability screen only, using documented dimension/seed/subsample/quarter refits. Passing does not validate two neurons; model order, raw evidence, competitors and post-edit metrics still matter.','Five exploratory partitions pass stability; C45 fails. ARI0.99 also flags C30/C40. C29 passes despite unresolved biology. Full subgroup Bombcell classification remains unavailable for all six partitions.')]
    config=dict(state='proposed_not_adopted',calibration_scope='Retrospective shank0; previous manual proposals are not ground truth; no sensitivity/specificity estimated.',G1=dict(raw_amplitude_min_uv=40,duration_us=[100,1150],duration_uncertain_margin_samples=1,max_peaks=2,max_troughs=1,max_baseline_fraction=.3,max_second_peak_trough_ratio=.8,non_somatic_review_ratio=.8),G4=dict(min_events_each_quarter=20,min_centered_waveform_correlation=.9,max_anchor_amplitude_ratio=2,max_local_centroid_separation_um=30),G5=dict(local_radius_um=150,top_neighbors=3,additional_centered_raw_correlation=.8,coincidence_tolerance_samples=2,min_unique_coincident_events_each=3,min_coincidence_fraction_either=.05,min_common_pc_channels=3,min_events_each_for_silhouette=50,max_balanced_events_each=256,silhouette_support=.25,silhouette_review_below=.1,automatic_isolation_decision=False),G6=dict(any_flag_requires_review=True,priority_peak_guard_fraction=.01,priority_peak_guard_events=5,any_boundary_or_shared_core_is_priority=True,automatic_rejection_fraction=None),G7=dict(min_two_component_refit_ARI=.95,max_fraction_posterior_below_09=.01,complete_event_accounting=True,stability_implies_neuron_identity=False))
    save(OUT/'thresholds.proposed.json',config)
    # Quantitative overview: unavailable evidence is visually distinct from failure.
    mapping={'verified':0,'pass':0,'support':0,'uncertain':1,'unavailable':2,'review':3,'fail':3,'priority_review':3,'annotation_review':1}
    gs=['G0','G1','G2','G3','G4','G5','G6'];mat=np.array([[mapping[r[g]] for g in gs] for r in rr])
    from matplotlib.colors import ListedColormap,BoundaryNorm
    fig,ax=plt.subplots(figsize=(10,15),layout='constrained');colors=['#95c9aa','#f3d986','#d6d9de','#e99a85']
    im=ax.imshow(mat,cmap=ListedColormap(colors),norm=BoundaryNorm([-.5,.5,1.5,2.5,3.5],4),aspect='auto');ax.set_xticks(range(7),gs);ax.set_yticks(range(56),[f'C{r["cluster"]}  {r["prior_proposal"]}' for r in rr],fontsize=7)
    ax.set_title('Numerical dry run — not final manual dispositions\nGreen: support; yellow: uncertainty/annotation; gray: unavailable; red: fail/review')
    fig.savefig(OUT/'gate-overview.png',dpi=130);plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(14,4),layout='constrained')
    for ax,key,line,title in zip(axes,['min_centered_quarter_r','quarter_amplitude_ratio','max_local_centroid_shift_um'],[.9,2,30],['Quarter waveform r','Quarter max/min PTP','Local centroid separation (um)']):
        for r in rr:
            if r[key]:ax.scatter(int(r['cluster']),float(r[key]),c='#147a93' if r['prior_proposal']=='propose_putative' else '#999999',s=18)
        ax.axhline(line,c='#c44',ls='--');ax.set(xlabel='Cluster ID',title=title)
    fig.savefig(OUT/'stability-measurements.png',dpi=130);plt.close(fig)
    esc=lambda x:html.escape(str(x))
    h=['<!doctype html><html lang="en"><meta charset="utf-8"><title>Shank0 gate calibration</title><style>body{font:16px system-ui;line-height:1.5;max-width:1500px;margin:25px auto;padding:20px;color:#183d47}table{border-collapse:collapse;width:100%;font-size:13px}td,th{border:1px solid #ccd;padding:9px;text-align:left;vertical-align:top}img{max-width:100%}.note{background:#f2efda;padding:18px}a{color:#167586}details{margin:18px 0}</style><h1>Shank0 gate evaluation and proposed thresholds</h1><p>9 December 2026 · 56 original clusters / 39,325 events · six previously explored partitions</p><div class="note"><b>Retrospective calibration, not scientific adoption.</b> Numerical screens identify supporting evidence and review workload. No cluster was relabeled, no subgroup adopted and no shank1 sort launched. Previous nine candidates and three subgroup proposals are reference decisions, not ground-truth training labels. No accuracy or optimal threshold is claimed.</div>',
       '<h2>Proposed values and what they mean</h2><table><tr><th>Gate</th><th>Values</th><th>Action and measurement</th><th>Evidence / limit</th></tr>']
    for cells in parameter_notes:h.append('<tr>'+''.join('<td>'+esc(c)+'</td>' for c in cells)+'</tr>')
    h+=['</table><p>G0 integrity, G2 R&lt;0.2 and Q&lt;0.2, and G3 official refractory status remain unchanged. The new thresholds are provisional review rules. Some are borrowed package settings, some geometry-based or procedural choices, and some are calibrated against observed workload; they are not uniformly evidence-established rejection limits.</p><h2>Gate totals</h2><table><tr><th>Gate</th><th>Counts</th></tr>']
    for g,c in summary['gates'].items():h.append(f'<tr><td>{g}</td><td>{esc(c)}</td></tr>')
    h+=['</table><p>G1 pass means the numerical morphology screen passes, not that raw artifact interpretation is complete. G4 uses the frozen review sampling (up to32 events per quarter, 128 overall), not all-event quarter means. G5 includes previously recorded internal-population concerns; its support/uncertain/review codes are diagnostic, not final isolation decisions. G6 unflagged means no relevant recorded flags, not guaranteed artifact freedom.</p>',
        '<img src="gate-overview.png" alt="All 56 numerical gate results"><img src="stability-measurements.png" alt="Stability measurements and proposed thresholds">',
        '<h2>Consequences for previous candidate proposals</h2><p>All nine retain their previous proposal status. C33/C38 need explicit G4 explanations under the 0.90 correlation screen. C41 is within one sample of the width cutoff; its original Bombcell NOISE label is preserved, while the manual numerical check is uncertain. C49 retains non-somatic morphology review. G3 remains uncertain for five of the nine. C7 additionally triggers the C1 coincidence screen despite very different waveforms. None of these flags alone is a rejection or merge instruction.</p>',
        '<h2>All 56 clusters</h2><table><tr><th>ID</th><th>Events</th><th>Prior proposal</th><th>Bombcell</th>'+''.join(f'<th>{g}</th>' for g in gs[1:])+'</tr>']
    for r in rr:
        h.append(f'<tr><td><a href="../n2p-reconciliation01/index.html#c{r["cluster"]}">C{r["cluster"]}</a></td>'+''.join(f'<td>{esc(r[x])}</td>' for x in ['events','prior_proposal','bombcell_label']+gs[1:])+'</tr>')
    h+=['</table><h2>Assignment stability: six exploratory partitions</h2><table><tr><th>Parent</th><th>Minimum ARI</th><th>Ambiguous fraction</th><th>Stability screen</th><th>Adoption readiness</th></tr>']
    for r in part:h.append('<tr>'+''.join(f'<td>{esc(r[x])}</td>' for x in ['parent','min_refit_ARI','ambiguous_fraction','stability_screen','G7'])+'</tr>')
    h+=['</table><p>This assesses the six existing partition proposals, not twelve complete new unit classifications. Earlier subgroup raw/timing evidence remains in the <a href="../n2p-subgroups01/index.html">subgroup report</a>. Passing stability alone would incorrectly resolve C29; do not use it that way.</p>',
        '<h2>One-factor sensitivity</h2><p>Each row varies one threshold. Counts include low-support cases unless otherwise stated; composite G4 marks insufficient quarter support uncertain first. Prior-candidate columns expose consequences, not false-positive/false-negative rates. The supplied CSV lists exact affected IDs.</p><table><tr><th>Gate / parameter</th><th>Value</th><th>Triggered count</th><th>Prior nine affected</th></tr>']
    for r in sens:h.append(f'<tr><td>{esc(r["gate"]+" / "+r["parameter"])}</td><td>{r["value"]}</td><td>{r["triggered_count"]}</td><td>{esc(r["prior_nine_triggered"] or "none")}</td></tr>')
    h+=['</table><h2>What remains manual and what happens next</h2><p>There is no established universal cutoff here for neuron-like morphology, true independence, artifact causation or number of neurons in a mixture. The table makes the procedure concrete while preserving those explicit judgments. Review/approve or amend these proposals, record criterion-specific exceptions during bounded shank0 reconciliation, then freeze the method for prospective shank1. Do not keep tuning until previous recommendations all pass.</p>',
        '<h2>Validation and reproducibility</h2><p>All cluster/event counts agree with the preserved corrected sort. Original review and subgroup manifests verified, source hashes checked, 20 triggered/control pair cases independently brute-forced, quarter correlations independently replayed, and all56 G3 statuses replayed from official output. The first generation stopped on missing guard metrics for boundary-only clusters; it is preserved as incomplete calibration01. Complete calibration02 keeps missing values explicit rather than converting them to zero. No raw data, sorter output or prior decisions were edited.</p><ul>']
    for name in ['thresholds.proposed.json','whole-cluster-gates.csv','quarter-measurements.csv','all-pairs.csv','partition-gates.csv','threshold-sensitivity.csv','validation.json']:
        h.append(f'<li><a href="{name}">{name}</a></li>')
    h.append('</ul></html>');(OUT/'index.html').write_text('\n'.join(h),encoding='utf-8')
    save(OUT/'validation.json',dict(state='passed',clusters=56,events=39325,independent_pair_cases=len(selected),quarter_correlations_replayed=qchecks,official_RPV_status_replays=56,source_manifests_verified=True,original_assignments_unchanged=True,adoption=False))
    dest=ROOT/'docs/reviews/2026-12-09-shank0-gate-evaluation.csv';assert not dest.exists();shutil.copyfile(OUT/'whole-cluster-gates.csv',dest)
    config['result_path']=OUT.relative_to(ROOT).as_posix();config['source_pins']=summary['inputs'];config['ledger_sha256']=sha(dest)
    save(ROOT/'configs/extra4_shank0_gate_thresholds.proposed.json',config)
    print('REPORT COMPLETE',summary['gates'],flush=True)

if __name__=='__main__':main()
