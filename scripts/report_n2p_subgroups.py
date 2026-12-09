"""Publish proposal-only subgroup findings with evidence and explicit limitations."""
import csv,json,html,hashlib
import numpy as np
from sklearn.mixture import GaussianMixture
from threadpoolctl import threadpool_limits
from investigate_n2p_subgroups import ROOT,RUN,OUT,TARGETS,save,table

FINDINGS={
13: ('Propose A as a putative candidate; retain B unresolved',
     'A (402 events) is compact, stable across all quarters and distinct from tested competitors. B (69) has a different peak source, 30 um away, and weaker isolation from C14. The two-group assignment is reproducible, but the sparse B population cannot yet be counted as a second neuron.'),
29: ('Keep the parent unresolved; do not count A/B as two neurons',
     'The 131/107 partition is reproducible, but both groups have the same dominant source1601 and very similar central negative spikes. Adjacent-electrode morphology differs and cannot be explained away by a global +/-3-sample shift. Waveform states, overlapping activity and two units remain alternatives. Both groups have insufficient Bombcell refractory confidence; separation in feature space alone does not settle identity.'),
30: ('Propose A as a putative candidate; withhold B from an independent-unit count',
     'A (1784) has stable raw morphology, no within-group intervals below 2 ms, passing Bombcell refractory confidence and separation from C32/C31/C28. B (110) has variable broad/background activity, shares the anchor source and accounts for the other member of both original short pairs. The 4- and 10-sample raw episodes do not justify treating B as a second neuron. Three-component model sensitivity preserves A exactly and subdivides the heterogeneous remainder.'),
40: ('Propose A as a lower-count putative candidate; retain B unresolved',
     'A (185) has a stable localized waveform, no intervals below 2 ms and separation from tested C39/C41 competitors. A/B peak sources are 67.1 um apart and the partition is mostly reproducible. B (110) remains lower-count with broader feature structure and nearby-cluster questions. Bombcell refractory confidence is uncertain for both; A is a manual-evidence candidate, not Bombcell GOOD.'),
45: ('Retain whole-cluster withholding; do not adopt this split',
     'The 879/204 partition is less stable (minimum refit ARI 0.835; 39 low-confidence assignments), shares one peak electrode and retains short intervals in both groups. A still fails the manual R threshold, while both subgroups are Bombcell-uncertain. Raw episodes and overlap with C43/C46 do not support an isolated recovered unit. Changing model order also repartitions A. Historical lineage was not used to define groups.'),
46: ('Retain A unresolved; withhold B as an independent unit pending C43 attribution',
     'The 386/100 partition is reproducible and the peaks differ by 30 um. However, 47 of B\'s 100 events coincide within two samples with 47 distinct C43 events. Representative raw episodes show shared event structure. A retains two short pairs and unresolved neighbor isolation. Neither an independent B unit nor a whole-C43 merge is justified. Review C43/C46 jointly if this population is reopened.'),
}
DISPOSITIONS={13:['propose_putative','hold'],29:['hold','hold'],30:['propose_putative','withhold_independent_unit'],40:['propose_putative','hold'],45:['withhold_current_subset','hold'],46:['hold','withhold_independent_unit']}

def main():
    assert not (OUT/'index.html').exists()
    metrics=list(csv.DictReader((OUT/'subgroup-metrics.csv').open()))
    bc={(int(r['parent']),r['group']):r for r in csv.DictReader((OUT/'bombcell-refractory.csv').open())}
    pair={int(r['parent']):r for r in csv.DictReader((OUT/'pair-metrics.csv').open())}
    # Reproduce the exploratory component-count sensitivity recorded during review.
    order=[]
    with threadpool_limits(limits=2):
        for k in TARGETS:
            d=np.load(OUT/f'c{k}-evidence.npz');x=d['projection'][:,:6];x=x/np.sqrt(np.mean(np.var(x,axis=0)));base=d['group']==0
            for num in [3,4]:
                m=GaussianMixture(num,covariance_type='full',reg_covar=1e-5,n_init=5,random_state=0,max_iter=400).fit(x);ll=m.predict(x)
                g=max(range(num),key=lambda j:sum(base&(ll==j)));sel=ll==g
                order.append(dict(parent=k,components=num,largest_A_overlap=int(sum(sel&base)),A_count=int(sum(base)),component_count=int(sum(sel)),A_recall=float(sum(sel&base)/sum(base)),A_precision=float(sum(sel&base)/sum(sel))))
    op=OUT/'model-order-sensitivity.json'
    if op.exists():assert json.loads(op.read_text())==order
    else:save(op,order)
    ledger=[]
    for r in metrics:
        k=int(r['parent']);g=r['group'];b=bc[k,g]
        ledger.append(dict(run='n2p-signed-scale-01',parent_cluster=k,provisional_group=g,events=r['events'],proposal=DISPOSITIONS[k]['AB'.index(g)],adoption='pending_user_acceptance',parent_recommendation=FINDINGS[k][0],reason=FINDINGS[k][1],manual_R=r['R'],manual_Q=r['Q'],bombcell_refractory=b['interpretation'],full_bombcell_subgroup_classification='not_run',minimum_quarter_correlation=r['min_quarter_corr'],peak_source=r['peak_source'],peak_guard_events=r['peak_guard_events'],evidence=f'results/extra4_shank0/n2p-subgroups01/index.html#c{k}'))
    lp=ROOT/'docs/reviews/2026-12-08-n2p-subgroup-proposals.csv';assert not lp.exists();table(lp,ledger)
    assert sum(int(r['events']) for r in ledger)==4467
    assert sum(int(r['events']) for r in ledger if r['proposal']=='propose_putative')==2371
    esc=lambda x:html.escape(str(x))
    h=['<!doctype html><html lang="en"><meta charset="utf-8"><title>N2P focused subgroup investigation</title><style>body{font:16px system-ui;line-height:1.55;max-width:1500px;margin:24px auto;padding:24px;color:#183e47}h1,h2{color:#15566a}table{border-collapse:collapse;width:100%;font-size:14px}td,th{border:1px solid #ccd6d9;padding:10px;text-align:left;vertical-align:top}img{max-width:100%}.note{padding:20px;background:#eaf3e6}a{color:#126b84}details{margin:20px 0}</style><h1>N2P: focused subgroup investigation</h1><p>8 December 2026 · Native-int16 shank0 · 10,080 Hz · 6 parents / 4,467 events</p>',
       '<div class="note"><b>Three recoverable subgroup candidates are proposed: C13-A, C30-A and C40-A (2,371 events).</b> These are provisional groups within existing clusters, not new Kilosort cluster IDs or accepted units. No sorting assignment, original label, event or accepted count has changed. The other groups remain accounted for, including withheld activity that may still contain neuronal events.</div>',
       '<h2>Decisions at a glance</h2><table><tr><th>Parent</th><th>A / B events</th><th>Recommendation</th><th>Reason</th></tr>']
    for k in TARGETS:
        rr=[r for r in ledger if r['parent_cluster']==k]
        h.append(f'<tr><td><a href="#c{k}">C{k}</a></td><td>{rr[0]["events"]} / {rr[1]["events"]}</td><td>{esc(FINDINGS[k][0])}</td><td>{esc(FINDINGS[k][1])}</td></tr>')
    h+=['</table><h2>What was tested</h2><p>Each parent was provisionally divided with a two-component Gaussian mixture fitted to six PCA dimensions from its actual corrected Kilosort features. No timing, historical membership, refractory metric or desired label entered the partition. A denotes the larger group; B the smaller. This model is an exploratory hypothesis, not an automatic neuron detector.</p>',
        '<p>We varied PCA dimension (2/4/6/8), random initialization, 80% event subsamples and leave-one-quarter-out fits. ARI measures assignment agreement: 1 means identical partitions; it is not a probability of neuronal identity. Refit checks reuse the fixed PCA transform and are sensitivity tests, not an independent validation dataset. We also tested 1–4 mixture components: more components can subdivide a single population. BIC favored two components for C13/C40/C46, three for C30/C45 and narrowly four for C29; that does not estimate neuron count.</p>',
        '<p>All 4,467 events have complete 201-sample raw windows. Raw means and quarter means use every event, signed gain -0.6103515625 uV/count and a prespike median baseline. Spatial maps retain physical source IDs. We checked nearby competitors within 150 um, including C43/C42 for C46, using all-event means, common-channel features and event coincidences. Supplementary baseline-centered correlations replace misleadingly high broad-background correlations in the initial whole-shank screen. Silhouette values are descriptive, not acceptance thresholds; missing common features are not passes.</p>',
        '<p>C30/C45 short-event episodes and representative C46 episodes were inspected, along with the two candidate peak-guard events. Raw plots show actual observations; diagnostic two-dimensional feature separation alone cannot justify a neuron count. Tested competitors are a bounded screen, not proof of exhaustive isolation.</p>',
        '<h2>What Bombcell says about the provisional groups</h2><p>We reran the installed official Bombcell refractory functions with the same parameters and original trial exposure, first exactly replaying all six parent results. This is <b>refractory-only remeasurement</b>, not full subgroup Bombcell classification. C30-A passes; all eleven other subgroups are uncertain. None is a refractory fail under this test. Several have fewer than the default 300 events. A reported bound of 1 in an uncertain branch must not be read as measured 100% contamination.</p>',
        '<p>C13-A and C40-A are proposed from their combined manual evidence despite that uncertainty. C40-A is explicitly lower-count. If the proposed splits are adopted, final derived labels and full quality metrics must be rebuilt for the new populations; parent GOOD/MUA/NOISE labels cannot simply be inherited. No confidence interval from this exploratory, data-dependent selection should be treated as an unbiased purity guarantee.</p>',
        '<h2>Subgroup ledger</h2><table><tr><th>Group</th><th>Events</th><th>Proposed disposition</th><th>R / Q</th><th>Bombcell refractory</th><th>Minimum quarter r</th><th>Peak source</th></tr>']
    for r in ledger:
        h.append(f'<tr><td>C{r["parent_cluster"]}-{r["provisional_group"]}</td><td>{r["events"]}</td><td>{esc(r["proposal"])}</td><td>{float(r["manual_R"]):.3g} / {float(r["manual_Q"]):.3g}</td><td>{esc(r["bombcell_refractory"])}</td><td>{float(r["minimum_quarter_correlation"]):.3f}</td><td>{r["peak_source"]}</td></tr>')
    h+=['</table><p>Proposals for A/B are conditional review outcomes. In particular, C29 and C45 are not recommended for an adopted two-unit split; their A/B membership is retained only to make the investigation reproducible.</p>']
    for k in TARGETS:
        h.append(f'<section id="c{k}"><h2>C{k}: {esc(FINDINGS[k][0])}</h2><p>{esc(FINDINGS[k][1])}</p><p>Minimum two-component refit ARI: {float(pair[k]["min_refit_ARI"]):.3f}; assignment posterior below 0.9: {pair[k]["uncertain_assignment_count"]}. A model posterior is not a neuron probability.</p><img loading="lazy" src="c{k}.png" alt="C{k} subgroup waveforms, features, timing and quarter stability"><img loading="lazy" src="details/c{k}-details.png" alt="C{k} spatial maps, individual raw events and competitor features">')
        if (OUT/f'details/c{k}-episodes.png').exists():h.append(f'<details><summary>Raw short-event / coincidence episodes</summary><img loading="lazy" src="details/c{k}-episodes.png" alt="C{k} raw exception episodes"></details>')
        h.append('</section>')
    h+=['<h2>Quality annotations and exposure</h2><p>C13-A and C30-A each retain one peak-channel guard annotation, shown below; C40-A has none. These are not perfect-purity claims. Complete-boundary and other quality-annotation policies remain proposed and unchanged. All subgroup events have complete boundary context; no time masking was introduced. Excluding a heterogeneous residual group is event selection, not lost recording duration.</p><img loading="lazy" src="details/candidate-guards.png" alt="Two proposed-candidate guard episodes">',
        '<h2>What happens next</h2><p>Review the three candidate-group and residual-disposition proposals. If adopted, create a new derived assignment ledger and rerun the full applicable quality assessment before publishing revised counts; keep original outputs frozen. Do not adopt a two-neuron interpretation for C29 or the unstable C45 split. Defer the unresolved groups with the named reasons. This bounded pass is complete; no obligation to force all remaining holds into acceptance before N3. N3 must use the validated signed-scale runner.</p>',
        '<h2>Validation and files</h2><p>All 4,467 events occur exactly once in the provisional partitions. All twelve subgroup short-interval counts were independently replayed. Forty-eight windows on three physical source channels were read directly from original uint16 HDF5 and exactly matched the exported binary and calibrated review snippets. The original corrected-sort manifest passed before/after checks. C46B/C43 has 47 pairs involving 47 unique events on each side. No original labels or arrays changed.</p><ul>']
    for path,label in [('provisional-membership.csv','Complete event-index/sample membership'),('subgroup-metrics.csv','All subgroup metrics'),('bombcell-refractory.csv','Official refractory-only results'),('partition-stability.csv','Partition sensitivity'),('model-order-sensitivity.json','Component-count sensitivity'),('details/local-competitors.csv','Local competitor measurements'),('details/episodes.csv','All short/coincident episodes'),('independent-validation.json','Independent validation'),('../../../docs/reviews/2026-12-08-n2p-subgroup-proposals.csv','Tracked proposal ledger')]:h.append(f'<li><a href="{path}">{label}</a></li>')
    h.append('</ul><p>Generated report/evidence are local and ignored by Git. The tracked scripts, proposal ledger and configuration preserve provenance; they are not a backup of the generated arrays.</p></html>')
    (OUT/'index.html').write_text('\n'.join(h),encoding='utf-8')
    pinpaths=[OUT/'provisional-membership.csv',OUT/'subgroup-metrics.csv',OUT/'bombcell-refractory.csv',OUT/'independent-validation.json',lp,RUN/'output-manifest.json']
    save(ROOT/'configs/extra4_shank0_n2p_subgroups.proposed.json',dict(state='proposal_not_adopted',run='results/extra4_shank0/n2p-signed-scale-01',report='results/extra4_shank0/n2p-subgroups01/index.html',parents=TARGETS,proposed_candidate_groups=['13-A','30-A','40-A'],candidate_events=2371,existing_nine_candidates_unchanged=True,full_subgroup_bombcell_labels_computed=False,source_sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in pinpaths}))
    print('REPORT COMPLETE: 3 conditional candidates / 2371 events; no adoption')

if __name__=='__main__':main()
