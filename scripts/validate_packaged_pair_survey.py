"""Extract into a new location and validate all offline evidence dependencies."""
from pathlib import Path
import json,hashlib,zipfile,re,csv
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    archive=ROOT/'outputs/extra4-pair-survey-v1.zip'
    dest=ROOT/'results/extra4/pair-package-validation02';assert not dest.exists();dest.mkdir(parents=True)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for member in z.namelist():
            target=(dest/member).resolve();assert target.is_relative_to(dest.resolve())
        z.extractall(dest)
    base=dest/'extra4-pair-survey-v1'
    manifest=json.loads((base/'manifest.json').read_text())
    assert {p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file()}==set(manifest)|{'manifest.json'}
    for p,digest in manifest.items():assert sha(base/p)==digest,p
    d=json.loads((base/'evidence.json').read_text());assert len(d['pairs'])==113 and len(d['units'])==133
    refs=[p['spatial'] for p in d['pairs']]+[x for p in d['pairs'] for x in p['prior']]+[x for u in d['units'] for x in u['evidence']]
    def check(v):
        assert not re.match(r'(?i)^(?:[a-z]+:|/|\\)',v),v
        p=(base/v).resolve();assert p.is_relative_to(base.resolve()) and p.is_file(),v
    for v in refs:check(v)
    for row in csv.DictReader((base/'recommendations.csv').open(encoding='utf-8')):check(row['spatial'])
    class Links(HTMLParser):
        def handle_starttag(self,tag,attrs):
            for k,v in attrs:
                if k in ('src','href') and v and not v.startswith('#'):check(v)
    for page in ['index.html','METHODS.html']:Links().feed((base/page).read_text(encoding='utf-8'))
    h=(base/'index.html').read_text(encoding='utf-8')
    assert '<body class="independent">' in h
    assert 'fetch(' not in h and 'XMLHttpRequest' not in h and 'https://' not in h and 'http://' not in h
    assert "reviewer:''" in h and "decision:'pending'" in h
    assets=json.loads((base/'asset-provenance.json').read_text())['assets']
    for original,a in assets.items():assert sha(ROOT/original)==sha(base/a['path'])==a['sha256']
    result=dict(status='passed',archive_sha256=sha(archive),files=len(manifest)+1,unique_images=len(assets),dynamic_evidence_references=len(refs),pairs=113,units=133,relocation='validated after extraction to a new folder',external_dependencies=0,source_images='byte-identical',browser_rendering='not tested; local-file browser preview previously blocked')
    (dest/'checks.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
