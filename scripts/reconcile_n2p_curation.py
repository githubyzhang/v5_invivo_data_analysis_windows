"""Build a proposal-only reconciliation from frozen N2/N2P review evidence."""
from pathlib import Path
from collections import Counter
import csv
import hashlib
import html
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/extra4_shank0/n2p-reconciliation01'
LEDGER = ROOT / 'docs/reviews/2026-12-08-n2p-reconciliation.csv'
SOURCES = [
    'docs/reviews/2026-12-08-n2-shank0-proposals.csv',
    'docs/reviews/2026-12-08-n2-bombcell-comparison.csv',
    'results/extra4_shank0/n2-bombcell02/metrics.json',
    'results/extra4_shank0/n2p-exact-validation01.json',
    'results/extra4_shank0/n2-bombcell02/comparison02/validation.json',
]

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    OUT.mkdir(parents=True, exist_ok=False)
    assert not LEDGER.exists(), 'Do not overwrite a proposal ledger.'
    hashes = {s: digest(ROOT / s) for s in SOURCES}
    manual = list(csv.DictReader((ROOT / SOURCES[0]).open(encoding='utf-8-sig')))
    bc = {int(r['cluster_id']): r for r in csv.DictReader((ROOT / SOURCES[1]).open(encoding='utf-8-sig'))}
    q = json.loads((ROOT / SOURCES[2]).read_text())
    exact = json.loads((ROOT / SOURCES[3]).read_text())
    assert exact['state'] == 'passed'
    assert {'spike_times', 'spike_clusters'} <= set(exact['exact_equal_arrays'])
    assert 'templates' in exact['bombcell_aligned_input_equal_arrays']
    assert list(q['phy_clusterID']) == list(range(56))
    failed = {15, 16, 17, 19, 21, 22, 42, 43, 45, 51}
    assert {i for i, x in enumerate(q['RPV_status']) if x == -1} == failed
    sparse = {8, 9, 24, 25, 26, 27, 31, 54}
    feature = {13, 29, 30, 39, 40, 46, 52}
    close = {1, 18}
    rows = []
    for m in manual:
        k = int(m['cluster_id']); b = bc[k]
        assert int(m['events']) == int(b['events'])
        old = m['proposal']; new = old
        if k in failed:
            assert old == 'hold'
            new = 'withhold'
            queue = 'whole-cluster refractory failure'
            why = 'Manual refractory concerns and Bombcell evidence above its contamination limit agree: withhold this whole cluster from the current single-unit subset. This does not establish artifact identity or exclude recoverable neuronal subgroups.'
            action = 'No whole-cluster acceptance or automatic merge. Reopen only with validated event attribution or a feature-defined split and fresh subgroup quality checks.'
            if k == 45:
                action = 'Priority recovery: assess native feature-defined subgroups; verify raw waveforms, refractory evidence, stability and neighboring isolation. Do not split by historical cluster membership.'
            elif k in {42, 43, 51}:
                action += ' Include in the coupled review of C39/C42, C43/C46 or C51/C52, respectively.'
        elif old == 'withhold':
            queue = 'prior insufficient/artifact evidence'
            why = 'Retain prior withholding on the recorded raw/context evidence. Bombcell low-count NOISE fallback adds no independent artifact proof.'
            action = 'Preserve events; no current single-unit inclusion. Reopen only with new supporting evidence.'
        elif old == 'propose_putative':
            queue = 'candidate pending acceptance'
            why = 'Retain the manual putative recommendation and its limitations; no automatic adoption.'
            action = 'Review candidate and exposure-policy proposal for explicit acceptance.'
            if k in {7, 11, 32, 33}:
                why += ' Bombcell GOOD independently supports aggregate quality, without proving neuron identity.'
            elif k in {6, 38, 48}:
                why += ' Bombcell MUA is refractory uncertainty rather than demonstrated excess contamination; passing manual R/Q and raw evidence remain supportive.'
            elif k == 41:
                why += ' Bombcell duration 1190.48 us exceeds 1150 us by less than one 99.21-us sample; a one-sample sensitivity changes NOISE to MUA, not GOOD. Manual isolation supports retaining the candidate with the width and refractory-confidence flags.'
            elif k == 49:
                why += ' Bombcell NON-SOMA is a morphology warning (peak/trough about 0.868), not proof of noise or a soma. Retain only as a putative neuronal unit candidate with non-somatic morphology and uncertain refractory confidence; do not count it as a confirmed somatic neuron.'
        elif k in feature:
            queue = 'targeted feature/isolation review'
            why = 'Retain hold: aggregate quality does not settle within-cluster structure or competitor overlap.'
            action = 'Assess native feature-defined groups against raw waveforms, spatial footprints, time stability, refractory evidence and competitor isolation before proposing a split or whole-cluster acceptance.'
            if k == 30:
                why += ' Bombcell GOOD supports the dominant population, but the feature minority/outliers still require attribution; no automatic promotion.'
            if k in {39, 52}:
                action = 'Review jointly with C42 or C51, respectively; test event attribution and overlap, not an automatic merge. Recheck quality for any resulting population.'
        elif k in close:
            queue = 'targeted close-event attribution'
            why = 'Retain hold: distinguish overlapping neurons, repeat detection and true within-unit short intervals using the specific raw episodes.'
            action = 'C1: resolve the 18-sample pair and multiphasic morphology. C18: resolve the 8- and 19-sample pairs in the already combined population; no additional merge is proposed.'
        elif k in sparse:
            queue = 'deferred sparse/unstable evidence'
            why = 'Retain unresolved status: low count or temporal instability limits a defensible single-unit conclusion. Missing metrics and sparse NOISE fallbacks are not evidence of artifacts.'
            action = 'Defer from the active split queue; revisit with targeted raw-event/competitor evidence or a longer recording of the same population if available. Do not force acceptance from a zero-violation count.'
        else:
            assert old == 'hold'
            queue = 'refractory disagreement/attribution'
            why = 'Manual purity concerns persist while Bombcell is uncertain, not a confident pass or failure. Keep hold rather than converting uncertainty into rejection.'
            action = 'Assess the documented short intervals and competitor attribution; promote only with new isolation evidence. No automatic merge or threshold relaxation.'
        rows.append(dict(run_id='n2p-signed-scale-01', cluster_id=k, events=int(m['events']),
                         kilosort_label=m['automated_label'], previous_proposal=old,
                         bombcell_label=b['bombcell_polarity_aligned'], bombcell_rpv=b['rpv_interpretation'],
                         bombcell_noise_failures=b['noise_failures'], bombcell_mua_failures=b['mua_failures'],
                         proposed_disposition=new, adoption='pending_user_acceptance', review_queue=queue,
                         manual_reason=m['reason'], reconciliation_reason=why, next_action=action,
                         evidence=m['evidence']))
    assert [r['cluster_id'] for r in rows] == list(range(56))
    assert sum(r['events'] for r in rows) == 39325
    counts = dict(Counter(r['proposed_disposition'] for r in rows))
    assert counts == {'hold': 29, 'propose_putative': 9, 'withhold': 18}
    assert {r['cluster_id'] for r in rows if r['previous_proposal'] != r['proposed_disposition']} == failed
    for r in rows:
        assert (ROOT / r['evidence'].split('#')[0]).is_file()
    with LEDGER.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    esc = lambda s: html.escape(str(s))
    h = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>N2P curation reconciliation</title><style>body{font:16px system-ui;line-height:1.5;color:#193c43;max-width:1500px;margin:30px auto;padding:20px}table{border-collapse:collapse;width:100%}td,th{border:1px solid #ccc;padding:9px;text-align:left;vertical-align:top}img{max-width:100%}.note{background:#eef3df;padding:18px}details{margin:15px 0}a{color:#126b75}</style><h1>N2P: Bombcell and manual-review reconciliation</h1><p>8 December 2026 · shank0 · 10,080 Hz · proposal only</p>',
         '<p class="note">Proposed: <b>9 putative candidates, 29 holds, 18 withheld whole clusters</b>. No acceptance, merge, split, deletion or label overwrite has occurred. Withholding excludes a whole cluster from the proposed single-unit subset; it does not mean its events are non-neuronal.</p>',
         '<p>The corrected run has exactly the same event membership as N2. The polarity-aligned Bombcell input templates and other main inputs equal the corrected exports; this reconciliation reuses that validated trial, not a newly executed Bombcell run. Raw manual waveforms were already calibrated with negative gain. Saved-PC plots below are historical N2 coordinates: global sign reversal preserves their separation.</p>',
         '<h2>Proposed dispositions</h2><table><tr><th>Disposition</th><th>Count</th><th>Cluster IDs</th></tr>']
    for label in ['propose_putative','hold','withhold']:
        ids = [r['cluster_id'] for r in rows if r['proposed_disposition'] == label]
        h.append(f'<tr><td>{esc(label)}</td><td>{len(ids)}</td><td>{esc(ids)}</td></tr>')
    h += ['</table><h2>What to do with the 39 previously held clusters</h2><table><tr><th>Action group</th><th>IDs</th></tr>']
    for queue in dict.fromkeys(r['review_queue'] for r in rows if r['previous_proposal']=='hold'):
        ids=[r['cluster_id'] for r in rows if r['previous_proposal']=='hold' and r['review_queue']==queue]
        h.append(f'<tr><td>{esc(queue)}</td><td>{esc(ids)}</td></tr>')
    h += ['</table><p><b>First recovery pass:</b> C13, C29, C30, C40, C45 and C46 feature-defined populations; include C43 when resolving C46. C45 is withheld as a whole but stays in the recovery queue. Then C1/C18 close-event attribution and coupled C39/C42 and C51/C52 isolation. No merge is currently justified. A visible feature group is a reason to investigate, not proof of a second neuron.</p>',
          '<h2>How to interpret the disagreement</h2><p>Bombcell has 5 GOOD / 32 MUA / 18 NOISE / 1 NON-SOMA. Refractory status is a separate field: pass, uncertain, excess contamination, or not computed. The uncertain branch is not measured 100% contamination. Twelve low-count clusters lack waveform metrics; their NOISE fallback is not independent evidence of artifacts. Spatial decay was disabled by the package at this geometry. Supplementary PC isolation did not change labels, and missing metrics are not passes. Threshold sensitivity is diagnostic, not adopted tuning.</p>',
          '<p>Four manual candidates agree with GOOD (C7, C11, C32, C33). C6/C38/C48 retain refractory-confidence warnings. C41 retains a near-threshold width warning. C49 retains a non-somatic morphology warning; neither somatic origin nor distinct-neuron identity is established. C30 remains held despite GOOD. The nine-candidate recommendation is unchanged, not a claim that all nine pass Bombcell.</p>',
          '<p>The previous boundary-context exclusion and remaining quality-annotation proposal is unchanged and unaccepted. Bombcell did not apply that proposed time policy. This round adds no temporal masking and does not rerun sorting.</p>',
          '<h2>Feature evidence revisited</h2><p>These frozen panels were visually rechecked for the present reconciliation. Each shows internal saved-feature structure and its time distribution; a two-dimensional projection alone cannot establish a split.</p><img src="../n2-curation02/focused/internal_pc_0.png" alt="C13 C29 C30 C39 saved feature structure"><img src="../n2-curation02/focused/internal_pc_1.png" alt="C40 C45 C46 C52 saved feature structure">',
          '<h2>All 56 clusters: reasons and next actions</h2><p>Each row preserves the earlier manual reason and Bombcell criteria. Links open raw-waveform evidence and the prior full review; original results are unchanged.</p>']
    for r in rows:
        k=r['cluster_id']
        h.append(f'<details id="c{k}"><summary><b>C{k}</b> · {r["events"]} events · KS {esc(r["kilosort_label"])} · Bombcell {esc(r["bombcell_label"])} · proposed {esc(r["proposed_disposition"])}</summary>')
        for key in ['previous_proposal','review_queue','bombcell_rpv','bombcell_noise_failures','bombcell_mua_failures','manual_reason','reconciliation_reason','next_action']:
            h.append(f'<p><b>{esc(key.replace("_"," "))}:</b> {esc(r[key] or "None recorded")}</p>')
        h.append(f'<a href="../n2-curation02/index.html#c{k}">Full review and pair evidence</a> · <a href="../n2-curation02/unit_{k}.png">Raw-waveform panel</a></details>')
        assert (OUT.parent / f'n2-curation02/unit_{k}.png').is_file()
    h += ['<h2>Sources and reproducibility</h2><p><a href="../../../docs/reviews/2026-12-08-n2p-reconciliation.csv">56-cluster proposal ledger</a> · <a href="../n2-bombcell02/comparison02/index.html">Bombcell comparison and limitations</a> · <a href="../n2p-exact-validation01.json">Exact N2/N2P equivalence receipt</a> · <a href="validation.json">Reconciliation validation</a></p></html>']
    (OUT/'index.html').write_text('\n'.join(h), encoding='utf-8')
    assert hashes == {s:digest(ROOT/s) for s in SOURCES}
    receipt=dict(state='passed',clusters=56,events=39325,previous_holds=39,counts=counts,
                 changed_proposals=sorted(failed),all_source_files_unchanged=True,
                 source_sha256=hashes,ledger_sha256=digest(LEDGER),scientific_adoption=False,
                 scope='Reconciliation of frozen evidence; not a new sort, Bombcell execution or completed split review.')
    (OUT/'validation.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(receipt,indent=2))

if __name__ == '__main__':
    main()
