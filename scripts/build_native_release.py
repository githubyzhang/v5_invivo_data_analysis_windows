"""Assemble explicitly accepted unchanged-parent results; never sort or adopt proposals."""
import argparse
from collections import Counter
import html
import os
from pathlib import Path
import numpy as np
from curation_workflow.core import (ROOT, read, save, rows, local, fresh, validate,
                                    manifest, sha, verify_manifest)


def retained_intervals(policy, samples):
    """Validate half-open exclusions and subtract them from the accepted interior."""
    lo, hi = policy['retained_half_open_samples']
    if not (type(lo) is int and type(hi) is int and 0 <= lo < hi <= samples):
        raise ValueError('Invalid retained interior')
    result, cursor = [], lo
    for left, right in policy.get('additional_excluded_intervals', []):
        if not (type(left) is int and type(right) is int and cursor <= left < right <= hi):
            raise ValueError('Exclusions must be sorted, disjoint and within the interior')
        if left > cursor:
            result.append([cursor, left])
        cursor = right
    if cursor < hi:
        result.append([cursor, hi])
    if not result:
        raise ValueError('No retained exposure')
    return result


def membership(times, intervals):
    keep = np.zeros(len(times), dtype=bool)
    for left, right in intervals:
        keep |= (times >= left) & (times < right)
    return keep


def release_identity(acceptance, ledger, run_id):
    ids = acceptance['accepted_cluster_ids']
    candidates = [d['cluster_id'] for d in ledger['decisions'] if d['decision'] == 'propose_putative']
    if (acceptance['state'] != 'user_accepted' or acceptance['run_id'] != run_id
        or ledger['run_id'] != run_id or len(ids) != len(set(ids))
        or set(ids) != set(candidates) or acceptance.get('assignment_edits') is not False):
        raise ValueError('Acceptance, unchanged-parent ledger and run must agree exactly')
    if sha(local(acceptance['proposal'])) != acceptance['proposal_sha256']:
        raise ValueError('Accepted proposal hash changed')
    return set(ids)


def link(target, output):
    return html.escape(os.path.relpath(target, output).replace('\\', '/'), quote=True)


def table(headers, body):
    return '<table><thead><tr>'+''.join('<th>'+html.escape(h)+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in row)+'</tr>' for row in body)+'</tbody></table>'


STYLE = '''<style>body{font:16px system-ui;color:#20313b;margin:32px auto;padding:0 24px;max-width:1500px;line-height:1.5}h1,h2{color:#164c59}table{border-collapse:collapse;width:100%;margin:20px 0}td,th{border:1px solid #ccd7db;padding:10px;text-align:left;vertical-align:top}th{background:#eaf2f4}tr:nth-child(even){background:#f7f9fa}a{color:#075b80}input{padding:10px;width:90%;font:inherit}details{margin:8px 0}img{width:100%;max-width:1250px}.note{background:#edf4f6;padding:16px}nav a{margin-right:20px}</style>'''


def render(output, summary, clusters, units):
    esc = html.escape
    top = '<!doctype html><meta charset="utf-8"><title>extra_4 native independent-shank release</title>'+STYLE
    body = '<h1>extra_4 · Native-int16 independent-shank release</h1><p>N6 · 2026-12-09 · Protocol v1 · 10,080 Hz · User-accepted subsets and exposure policies</p>'
    body += '<p class="note"><strong>'+str(summary['accepted_units'])+' accepted putative units; '+format(summary['retained_events'], ',')+' retained events.</strong> All '+str(summary['clusters'])+' original clusters have documented dispositions. These are putative single-unit populations, not independently proven neurons. Holds are completed review outcomes, not additional accepted units.</p>'
    body += '<nav><a href="#stages">Three-stage comparison</a><a href="#decisions">Decision IDs</a><a href="#units">Accepted units</a><a href="#all">All clusters</a><a href="evidence.html">Waveforms</a></nav>'
    body += '<h2 id="stages">Three separate stages</h2><p>S1 retains original Kilosort labels. S2 retains configured Bombcell labels, including NON-SOMA where present. S3 records accepted manual decisions with explicit exceptions. No assignments were merged, split or deduplicated.</p>'
    body += table(['Shank','S1: clusters / events','Kilosort labels','Bombcell labels','S3: accepted / hold / withhold','Retained accepted events','Exposure (s)'], [
        [s['shank'],f"{s['clusters']} / {s['events']:,}",esc(str(s['kilosort'])),esc(str(s['bombcell'])),f"{s['manual']['accepted']} / {s['manual']['hold']} / {s['manual']['withhold']}",f"{s['retained_events']:,}",f"{s['exposure_seconds']:.9f}"] for s in summary['shanks']])
    body += '<h2 id="decisions">Per-shank decisions</h2>'+table(['Shank','Decision','Count','Run-local cluster IDs'],[[s['shank'],state,len(ids),', '.join('C'+str(k) for k in ids)] for s in summary['shanks'] for state,ids in s['decision_ids'].items()])
    body += '<h2>Methods and exposure</h2><p>Four independent sorts use package-exported native int16 ADC counts, signed scale −0.6103515625 µV/count and invert_sign=False, with actual-reader polarity receipts. Source-electrode IDs preserve mapping identity. Manual v1 review combines calibrated raw waveforms, refractory metrics, temporal stability, spatial/feature evidence and quality annotations; automated labels are evidence rather than acceptance gates by themselves.</p><p>All shanks retain event centers in [100, 2999900). Shanks 0 and 1 add no time censoring. Shank2 excludes its exact shared-loss core. Shank3 excludes its shared-loss core plus 500-sample (49.603 ms) shoulders. Events and exposure are removed together. Other warnings remain annotations. These policies affect derived analysis, not sorter inputs.</p><p>There is no single pooled exposure denominator: unit rates use their own shank duration. Cross-shank synchrony analyses require a separately specified common time domain. Unit identities are recording + run + shank + original cluster; matching cluster numbers across runs do not identify the same neuron.</p>'
    body += table(['Shank','Excluded source electrodes','Accepted interior minus intervals','Accepted events before / after policy','Boundary / core / shoulder removed'],[[s['shank'],str(s['excluded_source_ids']),esc(str(s['policy'])),f"{s['candidate_original_events']} / {s['retained_events']}",f"{s['candidate_boundary_excluded']} / {s['candidate_core_excluded']} / {s['candidate_shoulder_excluded']}"] for s in summary['shanks']])
    body += '<h2>Stage cross-tabulations</h2><p>Counts are original clusters, before exposure filtering. Agreement is not measured accuracy.</p>'
    for fields in [('kilosort_label','bombcell_label'),('bombcell_label','decision'),('kilosort_label','decision')]:
        tally=Counter(tuple(c[k] for k in fields) for c in clusters)
        body += table([*fields,'Clusters'], [[*key,n] for key,n in sorted(tally.items())])
    body += '<p>Accepted clusters with at least one documented gate exception: '+str(summary['accepted_with_exceptions'])+'. Accepted clusters not labeled Bombcell GOOD: '+str(summary['accepted_not_bombcell_good'])+'. Reasons and exceptions below remain part of the accepted interpretation.</p>'
    body += '<h2 id="units">Accepted unit summary</h2>'+table(['Unit','Kilosort','Bombcell','Peak source','Original / retained events','Exposure (s)','Observed rate (Hz)'],[[f"<a href='#s{u['shank']}c{u['cluster_id']}'>{esc(u['unit_id'])}</a>",esc(u['kilosort_label']),esc(u['bombcell_label']),u['peak_source_id'],f"{u['original_events']} / {u['retained_events']}",f"{u['exposure_seconds']:.9f}",f"{u['observed_rate_hz']:.5f}"] for u in units])
    body += '<h2 id="all">All-cluster ledger</h2><p>Search by shank, cluster, label, decision or reason. Full parent-level numerical gates are preserved in clusters.json; they are not recomputed on time-filtered events.</p><input id="search" aria-label="Filter clusters" placeholder="Filter all-cluster rows">'
    records=[]; evidence=[]
    for c in clusters:
        sid=f"s{c['shank']}c{c['cluster_id']}"; waveform=link(local(c['waveform']),output)
        review_path=local(c['review'])/'evidence.html'
        if not review_path.exists():review_path=local(c['review'])/'index.html'
        review=link(review_path,output)+f"#c{c['cluster_id']}"
        evidence_dir=local(c['waveform']).parent;k=c['cluster_id']
        extra=[(evidence_dir/f'visual20/page_{k//6}.png','Time-spaced raw examples'),(evidence_dir/f'focused/structure_{k//6}.png','Internal features')]
        extra += [(p,p.stem) for p in sorted(evidence_dir.glob('pair_*.png')) if str(k) in p.stem.split('_')[1:]]
        extras=' · '.join(f'<a href="{link(p,output)}">{esc(label)}</a>' for p,label in extra if p.exists())
        reason=esc(c['reason'])+'<details><summary>Exceptions and reviewer</summary>'+esc(c['exceptions'])+'<p>'+esc(c['reviewer'])+'</p></details>'
        records.append([f"<span id='{sid}'>{esc(c['unit_id'])}</span>",esc(c['kilosort_label']),esc(c['bombcell_label']),c['original_events'],c['decision'],reason,f"<a href='evidence.html#{sid}'>Waveform</a><br><a href='{review}'>Full review evidence</a>"])
        evidence.append(f"<section id='{sid}'><h2>{esc(c['unit_id'])} · {c['decision']}</h2><p>{esc(c['reason'])}</p><p><a href='{review}'>Source review</a> · <a href='index.html#{sid}'>Decision and exceptions</a></p><p>{extras}</p><img loading='lazy' src='{waveform}' alt='{esc(c['unit_id'])} waveform evidence'></section>")
    body += '<div id="ledger">'+table(['Unit identity','Kilosort','Bombcell','Original events','Manual decision','Reason','Evidence'],records)+'</div>'
    body += '<h2>Files, reproducibility and limitations</h2><p><a href="summary.json">Summary</a> · <a href="units.json">Uniform accepted-unit table</a> · <a href="clusters.json">Complete cluster/gate table</a> · <a href="provenance.json">Source hashes</a> · <a href="manifest.json">Release manifest</a>. Per-shank event exports and policy intervals are listed in summary.json. Original event indices and samples preserve exact lineage; samples / 10080 gives seconds from the recording origin. Retained rates are observed-event rates, not corrected biological firing rates.</p><p>Evidence links require this project tree; this is not a portable sharing package. Historical float16-derived results are preserved separately and are not pooled here. Bounded manual review and exposure masking do not prove purity or absence of residual artifacts. No cross-shank duplicate or joint-sort adjudication is claimed. Joint comparison is the next roadmap stage.</p>'
    body += '<script>document.getElementById("search").addEventListener("input",e=>{let q=e.target.value.toLowerCase();document.querySelectorAll("#ledger tbody tr").forEach(r=>r.hidden=!r.textContent.toLowerCase().includes(q))})</script>'
    (output/'index.html').write_text(top+body,encoding='utf-8')
    (output/'evidence.html').write_text(top+'<h1>All-shank waveform evidence</h1><p><a href="index.html">Back to combined release</a>. Original frozen figures; full review links provide event examples and pair evidence.</p>'+''.join(evidence),encoding='utf-8')


def build(config_path, output_name):
    release=read(local(config_path))
    if release['schema']!='independent-shank-release-v1' or release['fs_hz']!=10080 or [s['shank'] for s in release['shanks']]!=list(range(4)):
        raise ValueError('Expected four ordered independent shanks at 10080 Hz')
    output=fresh(output_name); clusters=[]; units=[]; summaries=[]; pins={}
    def pin(path):
        path=Path(path);pins[path.relative_to(ROOT).as_posix()]=sha(path)
    pin(local(config_path));pin(Path(__file__).resolve())
    pin(ROOT/'configs/manual_curation_protocol.v1.json');pin(ROOT/'configs/manual_curation_thresholds.v1.json')
    for entry in release['shanks']:
        s=entry['shank']; w=read(local(entry['workflow']));a=read(local(entry['acceptance']))
        cfg,ledger=validate(w);accepted=release_identity(a,ledger,cfg['run_id'])
        if cfg['shank_zero_based']!=s or a['exposure_policy']['fs_hz']!=release['fs_hz']:
            raise ValueError('Shank or sample-rate mismatch')
        review=local(entry['review']);verify_manifest(review/'manifest.json')
        if read(review/'manual-ledger.snapshot.json')!=ledger:
            raise ValueError('Reviewed ledger differs from selected ledger')
        if read(review/'validation.json')['state']!='passed':raise ValueError('Review not validated')
        gates={int(g['cluster']):g for g in rows(review/'gates/whole-cluster-gates.csv')}
        run=local(w['run']);ks=run/'kilosort4';times=np.load(ks/'spike_times.npy').ravel();labels=np.load(ks/'spike_clusters.npy').ravel()
        samples=cfg['samples']
        if local(cfg['binary_path']).stat().st_size != samples * cfg['binary_channels'] * np.dtype(cfg['data_dtype']).itemsize:
            raise ValueError('Binary length differs from declared recording length')
        if np.any((times<0)|(times>=samples)):raise ValueError('Unexpected recording duration')
        intervals=retained_intervals(a['exposure_policy'],samples);keep=membership(times,intervals)
        duration=sum(h-l for l,h in intervals)/release['fs_hz']
        if abs(duration-a['retained_duration_seconds'])>1e-10:raise ValueError('Accepted exposure mismatch')
        bc=read(local(w['bombcell'])/'labels.json');bcmap=dict(zip(bc['cluster_ids'],bc['labels']))
        # Read the sorter TSV explicitly; CSV helper is deliberately comma-only.
        import csv
        with (ks/'cluster_KSLabel.tsv').open(newline='',encoding='utf-8') as f:
            kmap={int(r['cluster_id']):r['KSLabel'] for r in csv.DictReader(f,delimiter='\t')}
        metrics={int(r['cluster']):r for r in rows(local(w['evidence'])/'clusters.csv')}
        directory=output/f'shank{s}';directory.mkdir()
        save(directory/'acceptance.snapshot.json',a);save(directory/'manual-ledger.snapshot.json',ledger)
        save(directory/'workflow.snapshot.json',w);save(directory/'retained-intervals.json',intervals)
        selected=np.isin(labels,sorted(accepted));retained=selected&keep
        index=np.arange(len(times),dtype=np.int64)
        np.savez_compressed(directory/'accepted-events.npz',original_event_index=index[retained],original_sample=times[retained],original_cluster=labels[retained],time_seconds=times[retained]/release['fs_hz'])
        manual=np.full(len(times),-1,dtype=np.int8)
        for d in ledger['decisions']:
            k=d['cluster_id'];state='accepted' if k in accepted else d['decision'];n=int(np.sum(labels==k));nk=int(np.sum((labels==k)&keep))
            manual[labels==k]={'accepted':0,'hold':1,'withhold':2}[state]
            if gates[k]['kilosort_label']!=kmap[k] or gates[k]['bombcell_label']!=bcmap[k]:raise ValueError('Stage label mismatch')
            if k in accepted:
                if gates[k]['G0']!='verified':raise ValueError('Unverified accepted cluster')
                for gate in ['G1','G2','G3','G4','G5','G6']:
                    if gates[k][gate] not in ('pass','support') and gate+':' not in d['exceptions']:raise ValueError('Missing gate exception')
            row=dict(recording=release['recording'],run_id=cfg['run_id'],shank=s,cluster_id=k,unit_id=f"extra_4/{cfg['run_id']}/s{s}/C{k}",kilosort_label=kmap[k],bombcell_label=bcmap[k],decision=state,original_events=n,policy_eligible_events=nk,retained_events=nk if k in accepted else None,exposure_seconds=duration if k in accepted else None,observed_rate_hz=nk/duration if k in accepted else None,peak_source_id=int(metrics[k]['raw_peak_source']) if metrics[k]['raw_peak_source'] else None,reason=d['reason'],exceptions=d['exceptions'],reviewer=d['reviewer'],gates=gates[k],waveform=w['evidence']+f'/unit_{k}.png',review=entry['review'])
            clusters.append(row)
            if k in accepted:units.append(row.copy())
        if np.any(manual<0) or int(retained.sum())!=a['retained_events']:raise ValueError('Event accounting mismatch')
        np.savez_compressed(directory/'all-event-lineage.npz',original_event_index=index,original_sample=times,original_cluster=labels,manual_decision_code=manual,policy_eligible=keep,accepted_retained=retained)
        lo,hi=a['exposure_policy']['retained_half_open_samples'];boundary=(times<lo)|(times>=hi)
        with np.load(local(w['quality'])) as quality:core=quality['shared_core'][times.astype(np.int64)]
        excluded=selected&~keep&~boundary
        ids={state:[d['cluster_id'] for d in ledger['decisions'] if ('accepted' if d['cluster_id'] in accepted else d['decision'])==state] for state in ['accepted','hold','withhold']}
        mapping=np.genfromtxt(local(cfg['mapping_path']),delimiter=',',names=True,dtype=int)
        summaries.append(dict(shank=s,run_id=cfg['run_id'],clusters=len(ledger['decisions']),events=len(times),kilosort=dict(Counter(kmap.values())),bombcell=dict(Counter(bcmap.values())),manual={k:len(v) for k,v in ids.items()},decision_ids=ids,policy=a['exposure_policy'],retained_intervals=intervals,exposure_seconds=duration,candidate_original_events=int(selected.sum()),retained_events=int(retained.sum()),candidate_boundary_excluded=int(np.sum(selected&boundary)),candidate_core_excluded=int(np.sum(excluded&core)),candidate_shoulder_excluded=int(np.sum(excluded&~core)),excluded_source_ids=[int(mapping['original_channel_id'][b]) for b in cfg['excluded_binary_channels']],event_export=f'shank{s}/accepted-events.npz',lineage_export=f'shank{s}/all-event-lineage.npz'))
        for p in [local(entry['workflow']),local(entry['acceptance']),local(a['proposal']),local(w['manual_ledger']),run/'output-manifest.json',review/'manifest.json',local(w['evidence'])/'manifest.json',local(w['bombcell'])/'manifest.json',local(w['quality'])]:pin(p)
    summary=dict(schema='native-independent-release-summary-v1',release_id=release['release_id'],state='accepted_subsets_derived',fs_hz=release['fs_hz'],shanks=summaries,clusters=len(clusters),original_events=sum(s['events'] for s in summaries),accepted_units=len(units),holds=sum(s['manual']['hold'] for s in summaries),withholds=sum(s['manual']['withhold'] for s in summaries),retained_events=sum(u['retained_events'] for u in units),accepted_with_exceptions=sum(bool(u['exceptions']) for u in units),accepted_not_bombcell_good=sum(u['bombcell_label']!='GOOD' for u in units),assignment_changes=False,manual_decision_codes={'0':'accepted','1':'hold','2':'withhold'})
    save(output/'summary.json',summary);save(output/'units.json',units);save(output/'clusters.json',clusters)
    save(output/'release-config.snapshot.json',release)
    render(output,summary,clusters,units)
    save(output/'provenance.json',dict(source_sha256=pins,originals_preserved=True))
    manifest(output)
    print({k:v for k,v in summary.items() if k!='shanks'})


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--config',required=True);parser.add_argument('--output',required=True)
    args=parser.parse_args();build(args.config,args.output)
