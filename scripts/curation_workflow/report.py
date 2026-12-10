"""Render judgments from a separate ledger. Never infer scientific acceptance."""
import html, os
from collections import Counter
from .core import read,rows,save,local

def render(config, output, ledger):
    gates={int(r['cluster']):r for r in rows(output/'gates/whole-cluster-gates.csv')}
    accepted=set()
    if ledger.get('acceptance_registry'):
        acceptance=read(local(ledger['acceptance_registry']))
        if acceptance['state']!='user_accepted' or acceptance['run_id']!=ledger['run_id']: raise ValueError('Acceptance identity mismatch')
        accepted=set(acceptance['accepted_cluster_ids'])
        if not accepted.issubset({d['cluster_id'] for d in ledger['decisions'] if d['decision']=='propose_putative'}): raise ValueError('Accepted IDs conflict with ledger')
    esc=lambda v:html.escape(str(v));body=[]
    evidence_index(config, output, ledger)
    for d in ledger['decisions']:
        k=d['cluster_id'];g=gates[k]
        if d['decision']=='propose_putative':
            if g['G0']!='verified': raise ValueError('G0 cannot be waived')
            for gate in ['G1','G2','G3','G4','G5','G6']:
                if g[gate] not in ('pass','support') and gate+':' not in d['exceptions']:
                    raise ValueError(f'C{k} needs explicit {gate} resolution')
        target=local(config['evidence'])/f'unit_{k}.png'
        if not target.is_file():raise ValueError('Missing waveform evidence: '+str(target))
        href=os.path.relpath(target,output).replace('\\','/')
        detail=d['evidence'] or config['evidence']+f'/unit_{k}.png';file,_,anchor=detail.partition('#');source=local(file)
        if not source.exists(): raise ValueError('Missing manual evidence: '+detail)
        sourcehref=os.path.relpath(source,output).replace('\\','/')+('#'+anchor if anchor else '')
        status='accepted' if k in accepted else 'proposed' if d['decision']=='propose_putative' else d['decision']
        body.append(f'<tr id="c{k}"><td>C{k}</td><td>{esc(g["kilosort_label"])}</td><td>{esc(g["bombcell_label"])}</td><td>{d["events"]}</td><td>{status}</td><td>{esc(d["reason"])}<p>{esc(d["exceptions"])}</p></td><td>'+ '<br>'.join(esc(z+': '+g[z]) for z in ['G0','G1','G2','G3','G4','G5','G6','G7'])+f'</td><td><a href="{esc(href)}">Waveform</a><br><a href="evidence.html#c{k}">Full evidence packet</a><br><a href="{esc(sourcehref)}">Manual reference</a></td></tr>')
    summary=dict(run_id=ledger['run_id'],clusters=len(gates),events=sum(int(g['events']) for g in gates.values()),manual_decisions=dict(Counter(d['decision'] for d in ledger['decisions'])),accepted_ids=sorted(accepted),assignment_changes=False)
    save(output/'summary.json',summary)
    intro='<h2>Decision summary</h2><table><tr><th>Disposition</th><th>Clusters</th><th>IDs</th></tr>'
    for state,n in summary['manual_decisions'].items():
        members=[str(d['cluster_id']) for d in ledger['decisions'] if d['decision']==state]
        intro+=f'<tr><td>{esc(state)}</td><td>{n}</td><td>{", ".join(members)}</td></tr>'
    intro+='</table>'
    for section in ledger.get('review_sections',[]):
        intro+='<h2>'+esc(section['title'])+'</h2><p>'+esc(section['text'])+'</p>'
    for item in ledger.get('supporting_reports',[]):
        target=local(item['path'])/'index.html'
        if not target.is_file(): raise ValueError('Missing supporting report: '+str(target))
        href=os.path.relpath(target,output).replace(chr(92),'/')
        intro+='<p><a href="'+esc(href)+'">'+esc(item['title'])+'</a></p>'
    intro+='<p><a href="gates/whole-cluster-gates.csv">Numerical gates CSV</a> Â· <a href="gates/all-pairs.csv">All-pair screen CSV</a> Â· <a href="manual-ledger.snapshot.json">Manual ledger</a></p>'
    (output/'index.html').write_text('<!doctype html><meta charset="utf-8"><title>Curation workflow review</title><style>body{font:16px system-ui;margin:32px}table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:10px;vertical-align:top}td:nth-child(6){min-width:420px}</style><h1>'+esc(ledger['run_id'])+'</h1><p>Original Kilosort labels, configured Bombcell assessment and manual decisions remain separate. Holds are valid review endpoints; proposals are not acceptance.</p><p>'+esc(summary)+'</p>'+intro+'<h2>All-cluster decisions</h2><table><tr><th>Cluster</th><th>Kilosort</th><th>Bombcell</th><th>Events</th><th>Manual state</th><th>Reason and exceptions</th><th>Numeric gates</th><th>Evidence</th></tr>'+''.join(body)+'</table>',encoding='utf-8')

def evidence_index(config, output, ledger):
    esc=lambda v:html.escape(str(v))
    evidence=local(config['evidence']); sections=[]
    def link(path,label):
        href=os.path.relpath(path,output).replace(chr(92),'/')
        return f'<a href="{esc(href)}">{esc(label)}</a>'
    for d in ledger['decisions']:
        k=d['cluster_id']
        files=[(evidence/f'visual20/page_{k//6}.png','20-event raw sample'),(evidence/f'focused/structure_{k//6}.png','Internal features')]
        files += [(p,p.stem) for p in sorted((evidence/'focused').glob(f'c{k}_flags_*.png'))]
        files += [(p,p.stem) for p in sorted(evidence.glob('pair_*.png')) if str(k) in p.stem.split('_')[1:]]
        if ledger.get('followup_path'):
            follow=local(ledger['followup_path'])
            contrast=follow/f'c{k}_contrast.png'
            if contrast.exists():files.append((contrast,'Declared PC/raw contrast'))
        wave=os.path.relpath(evidence/f'unit_{k}.png',output).replace(chr(92),'/')
        sections.append(f'<section id="c{k}"><h2>C{k}: {esc(d["decision"])}</h2><p>{esc(d["reason"])}</p><p>'+ ' Â· '.join(link(p,label) for p,label in files if p.exists())+f'</p><img loading="lazy" style="width:100%;max-width:1300px" src="{esc(wave)}"></section>')
    (output/'evidence.html').write_text('<!doctype html><meta charset="utf-8"><title>Cluster evidence</title><style>body{font:16px system-ui;margin:32px}section{margin-bottom:40px}</style><h1>All-cluster evidence</h1><p><a href="index.html">Back to decisions</a>. Original assignments retained. Links provide raw samples, internal features, quality flags and selected pair comparisons.</p>'+''.join(sections),encoding='utf-8')
