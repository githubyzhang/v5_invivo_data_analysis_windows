"""Build an offline collaborator package from the validated pair survey."""
from pathlib import Path
import json,shutil,hashlib,zipfile,html,re,csv
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'results/extra4/pair-decisions01'
OUT=ROOT/'outputs/extra4-pair-survey-v1'
PACKAGE='extra4-pair-survey-v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    assert not (OUT/'index.html').exists();archive=OUT.with_suffix('.zip');assert not archive.exists()
    if OUT.exists():assert {p.name for p in OUT.iterdir()} <= {'assets'},'Only an incomplete asset-copy attempt may be resumed'
    for name,digest in json.loads((SOURCE/'manifest.json').read_text()).items():assert sha(SOURCE/name)==digest
    OUT.mkdir(parents=True,exist_ok=True);(OUT/'assets').mkdir(exist_ok=True)
    data=json.loads((SOURCE/'evidence.json').read_text());assets={}
    def copy(relative):
        src=(SOURCE/relative).resolve();assert src.is_relative_to(ROOT) and src.is_file()
        key=src.relative_to(ROOT).as_posix()
        if key not in assets:
            name='assets/'+hashlib.sha256(key.encode()).hexdigest()[:12]+'-'+src.name
            shutil.copyfile(src,OUT/name);assets[key]=dict(path=name,sha256=sha(src));assert sha(OUT/name)==sha(src)
        return assets[key]['path']
    for p in data['pairs']:
        p['spatial']=copy(p['spatial']);p['prior']=[copy(x) for x in p['prior']]
    for u in data['units']:
        # The original fallback links to a project-wide HTML report. Include the
        # exact accepted unit's image instead of a report with external links.
        u['evidence']=[copy(str(Path(x).parent/f"unit_{u['cluster_id']}.png") if x.endswith('.html') else x) for x in u['evidence']]
    data['package_id']=PACKAGE
    template=(ROOT/'scripts/pair_decision_survey.html').read_text(encoding='utf-8')
    def replace(old,new):
        nonlocal template
        assert old in template,old[:80]
        template=template.replace(old,new)
    replace('<body>','<body class="independent">')
    replace('</style>','.independent .judgment{display:none!important} .review-mode{background:#fff4dc;padding:14px;border:1px solid #c7ad6d;border-radius:6px} </style>')
    replace('Pair identity, evidence & your decisions','Independent pair assessment')
    replace('<h2>Pair recommendations</h2><div id="counts"></div>','<h2>Pair assessment</h2><div id="counts" class="judgment"></div>')
    replace('<label>Recommendation <select','<label class="judgment">Recommendation <select')
    replace('<div id="kpis" class="kpis"></div>','<div id="kpis" class="kpis"></div><div class="review-mode"><strong>Independent review mode is on.</strong> Finn’s judgments and current dispositions are hidden. This is not a blinded study: historical plots and source tables can contain prior context. Record your initial assessment before revealing judgments. <button id="reveal">Reveal prior judgments</button><button id="newReviewer">Start a new reviewer</button><p id="exposure" class="small">Prior judgments not revealed in this session.</p></div>')
    replace('Reviewer name <input id="reviewer" placeholder="Optional for a draft">','Reviewer name / unique initials <input id="reviewer" placeholder="Required when downloading responses">')
    replace('Review each pair’s recommendation, evidence and limitations.','Review each pair’s evidence and limitations independently. Prior judgments are hidden until you reveal them.')
    replace('give its saved path to Finn for reconciliation.','send the downloaded file to Yuchang for collection. There is no automatic submission.')
    replace('provide its location when you are ready.','send the downloaded file to Yuchang when you are ready.')
    replace('No pair currently has sufficient reviewed evidence for an immediate adopted merge.','<span class="judgment">No pair currently has sufficient reviewed evidence for an immediate adopted merge.</span>')
    replace('These 133 clusters participate in the pair comparisons. The recommendation in this round is to retain each current individual disposition; pair separation alone does not resolve the recorded hold concerns.','These 133 clusters participate in the pair comparisons. Assess each independently; pair separation alone does not establish purity. <span class="judgment">Finn recommends retaining current individual dispositions pending resolution of the recorded concerns.</span>')
    replace('href="../pair-spatial-review03/index.html"','href="METHODS.html"')
    replace('href="recommendations.csv"','class="judgment" href="recommendations.csv"')
    replace('href="evidence.json"','class="judgment" href="evidence.json"')
    replace('<div><strong>0</strong>immediate merges recommended</div>','<div class="judgment"><strong>0</strong>immediate merges recommended</div>')
    replace('pair recommendations</div>','pair assessments</div>')
    replace('<span class="tag">A: ${a.current}</span>','<div class="judgment"><span class="tag">A: ${a.current}</span>')
    replace('${esc(p.next_action)}</p><div class="scroll">','${esc(p.next_action)}</p></div><div class="scroll">')
    replace('<details><summary>Individual quality and existing decisions</summary>','<details class="judgment"><summary>Individual quality and existing decisions</summary>')
    replace('<button data-agree=','<button class="judgment" data-agree=')
    replace(' · ${u.current} · ${u.events} events',' <span class="judgment">· ${u.current}</span> · ${u.events} events')
    replace('<p><strong>Recommendation: retain current disposition.</strong>','<div class="judgment"><p><strong>Recommendation: retain current disposition.</strong>')
    replace('${esc(u.remaining)}</p><p>R ','${esc(u.remaining)}</p></div><p>R ')
    replace('<div id="otherList" class="scroll">','<div id="otherList" class="scroll judgment">')
    replace("const KEY='finn-pair-survey:'+DATA.report_id;","const KEY='finn-collaborator-survey:'+DATA.package_id+':'+DATA.report_id;\nconst sessionId=()=>Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,12);")
    replace("schema:'extra4-pair-decisions-v1',report_id:DATA.report_id,reviewer:","schema:'extra4-pair-decisions-v1',report_id:DATA.report_id,package_id:DATA.package_id,review_session_id:sessionId(),recommendations_revealed_at:null,reviewer:")
    replace('const clean=blank();for(const field',"if(input.package_id!==DATA.package_id||typeof input.review_session_id!=='string'||!input.review_session_id||!(input.recommendations_revealed_at===null||typeof input.recommendations_revealed_at==='string'))throw Error('Invalid package/session metadata');\n const clean=blank();clean.review_session_id=input.review_session_id;clean.recommendations_revealed_at=input.recommendations_revealed_at;for(const field")
    replace('function update(){const n=',"function update(){document.body.classList.toggle('independent',!state.recommendations_revealed_at);$('exposure').textContent=state.recommendations_revealed_at?'Prior judgments revealed: '+state.recommendations_revealed_at:'Prior judgments not revealed in this session.';const n=")
    replace("const w=conflicts(state);$('warnings')","const w=conflicts(state).filter(x=>state.recommendations_revealed_at||!x.startsWith('New acceptance'));$('warnings')")
    replace('(`${p.key} ${p.reason} ${p.recommendation}`.toLowerCase()',"(`${p.key} ${state.recommendations_revealed_at?p.reason+' '+p.recommendation:''}`.toLowerCase()")
    replace("$('export').onclick=()=>{const blob=","$('export').onclick=()=>{if(!state.reviewer.trim()){alert('Please enter your name or unique initials before downloading.');return;}const blob=")
    replace("a.download='extra4-pair-decisions-'+new Date()","a.download='extra4-'+state.reviewer.replace(/[^a-zA-Z0-9_-]/g,'_').slice(0,50)+'-'+state.review_session_id+'-'+new Date()")
    replace("render();window.SurveyTest=", "$('reveal').onclick=()=>{if(!state.recommendations_revealed_at){state.recommendations_revealed_at=new Date().toISOString();save();}};\n$('newReviewer').onclick=()=>{if(!confirm('Start a blank review for a different reviewer? Download the current responses first.'))return;state=blank();$('shank').value='';$('category').value='';$('heldOnly').checked=false;$('unanswered').checked=false;$('search').value='';render();save();};\nrender();window.SurveyTest=")
    template=template.replace('/*REPORT_DATA*/',json.dumps(data).replace('<','\\u003c'))
    (OUT/'index.html').write_text(template,encoding='utf-8')
    (OUT/'evidence.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    # Only explanatory prose and relative assets belong in the package.
    (OUT/'METHODS.html').write_text('''<!doctype html><meta charset="utf-8"><title>Survey methods</title><style>body{font:17px system-ui;max-width:850px;margin:40px auto;padding:20px;line-height:1.6}</style><h1>extra_4 pair-review methods</h1><p><a href="index.html">Return to survey</a></p><p>113 selected-run within-shank comparisons, 133 participating clusters. This is not every possible pair and not cross-shank identity matching. All source sorting outputs remain unchanged.</p><p>Spatial maps use up to 128 complete chronological-rank-spaced events and up to 32 per original quarter. Raw context is -100 through +100 samples, per-event/channel baseline subtraction uses the first 70 samples, and amplitude is peak-to-peak of the mean at -20 through +40. Source values multiplied by 1e6 are not calibrated microvolts. Top maps share an amplitude scale; bottom maps normalize each cluster to its own peak. Equal x/y geometry uses local probe coordinates. Raw maps need not equal Phy template displays.</p><p>New correlograms use B minus A and all cross-event pairs within +/-500 samples, with ten-sample bins. Exact close-pair and unmodified-union short-interval counts are separate metrics. Nominal rate is 10,000 Hz; physical rate is 10,080 Hz. Histograms have no chance correction and do not prove synchrony, causality or shared neuron identity. Original panels may use reversed cluster ordering; follow their labels.</p><p>Shared-channel feature projections are descriptive and derived from sorter features. Sparse events, quality warnings, incomplete context and shank3 shared signal loss limit interpretation. Keep pair separation distinct from individual purity. A merge preference requires diagnostic union/event-policy validation before adoption.</p><p>Independent mode hides prior judgments by default, but this is not a formally blinded study. Historical figures can contain previous context, and evidence.json/recommendations.csv contain the prior assessments. Avoid opening those tables or revealing judgments until your initial review is complete if independence is important. A reveal timestamp is included in exported responses; it cannot track viewing files outside this page.</p>''',encoding='utf-8')
    with (SOURCE/'recommendations.csv').open(encoding='utf-8',newline='') as f: table=list(csv.DictReader(f))
    mapped={p['id']:p for p in data['pairs']}
    for row in table:row['spatial']=mapped[row['id']]['spatial']
    with (OUT/'recommendations.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(table[0]));writer.writeheader();writer.writerows(table)
    (OUT/'START_HERE.txt').write_text('''EXTRA_4 — INDEPENDENT PAIR REVIEW

1. Extract the entire ZIP into a folder. Do not open index.html from inside the ZIP.
2. Open index.html in a current desktop browser on Windows, macOS or Linux.
   No Python, Phy, Kilosort, installation, internet connection or web server is needed.
   Keep index.html and the assets folder together. Mobile/mail previewers may not run the survey.
3. Enter your name or unique initials. Review evidence and select your decisions.
   All decisions begin unanswered. You may review only a subset; leave others unanswered.
   Prior judgments are hidden initially. Reveal them only after your independent assessment.
4. Click Download decisions JSON. Verify the file was saved by your browser.
5. Send that JSON file to Yuchang using your usual agreed communication channel.
   Nothing is sent automatically. You do not need to return the large evidence package.
6. To resume, open the survey and choose Load saved JSON. Browser caching is only a convenience;
   always download your work. Another browser/computer needs the exported JSON.

Multiple reviewers on the same computer: first download the current review, then use
Start a new reviewer. Each review has a distinct session identifier. Do not share response
files with other reviewers before their independent assessment is complete.

Pair decisions and individual-unit acceptance are separate. No sorting labels, events,
merges or accepted release are changed by this page. Merge/acceptance choices record intent
pending scientific reconciliation and event/exposure-policy validation.

Independent mode is NOT a formally blinded study. Prior context can appear in historical
figures; evidence.json and recommendations.csv contain prior judgments. Revealing judgments
in the page is recorded in the export, but opening external files is not tracked.

Contents: index.html (survey), assets/ (all linked evidence images), METHODS.html,
evidence.json, recommendations.csv, asset-provenance.json and manifest.json.
No raw recording binaries, executables or existing reviewer responses are included.
''',encoding='utf-8')
    (OUT/'asset-provenance.json').write_text(json.dumps(dict(package_id=PACKAGE,source_report_id=data['report_id'],source_manifest_sha256=sha(SOURCE/'manifest.json'),assets=assets),indent=2))
    manifest={p.relative_to(OUT).as_posix():sha(p) for p in OUT.rglob('*') if p.is_file()}
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2))
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(OUT.rglob('*')):
            if p.is_file():z.write(p,PACKAGE+'/'+p.relative_to(OUT).as_posix())
    print(json.dumps(dict(package=str(archive),images=len(assets),files=len(manifest)+1,size_mb=round(archive.stat().st_size/1e6,2),sha256=sha(archive)),indent=2))
if __name__=='__main__':main()
