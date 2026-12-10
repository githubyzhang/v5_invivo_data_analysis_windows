"""Read-only authored-project inventory, archive preservation and Markdown-link audit."""
from pathlib import Path
import argparse, ast, collections, hashlib, json, re, subprocess
from urllib.parse import unquote

ROOT=Path(__file__).resolve().parents[1]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def anchors(path):
    text=path.read_text(encoding='utf-8-sig')
    result=set(re.findall(r'<a\s+id="([^"]+)"',text));counts={}
    for heading in re.findall(r'^#{1,6} (.+)',text,re.M):
        slug=re.sub(r'[^\w\- ]','',heading.lower()).replace(' ','-')
        n=counts.get(slug,0);counts[slug]=n+1
        result.add(slug if n==0 else slug+'-'+str(n))
    return result

def audit(output):
    output=(ROOT/output).resolve()
    if not output.is_relative_to(ROOT/'results') or output.exists():
        raise ValueError('Use a fresh output under results/')
    output.mkdir(parents=True)
    catalog=read(ROOT/'archive/catalog.json');classified={v['path']:v for v in catalog['files']}
    errors=[];preserved=0
    for row in catalog['files']:
        path=ROOT/row['path']
        if not path.is_file():errors.append('Missing catalog file: '+row['path'])
        elif row.get('sha256'):
            if digest(path)!=row['sha256']:errors.append('Archived bytes changed: '+row['path'])
            else:preserved+=1
    for row in read(ROOT/'archive/relocations.json'):
        if digest(ROOT/row['archive_path'])!=row['archive_sha256']:errors.append('Relocated archive changed: '+row['archive_path'])
    freeze=read(ROOT/'configs/manual_curation_protocol.v1.json')
    for name,expected in freeze['files'].items():
        actual=hashlib.sha256((ROOT/name).read_text(encoding='utf-8').encode()).hexdigest()
        if actual!=expected:errors.append('Frozen protocol changed: '+name)
    files=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard'],cwd=ROOT,text=True,encoding='utf-8').splitlines()
    inventory=[];links=[];duplicates=collections.defaultdict(list)
    for name in sorted(set(files)):
        path=ROOT/name
        if not path.is_file():continue
        if path.suffix.lower() not in {'.md','.py','.mjs','.cjs','.html','.cmd','.json','.txt'}:continue
        text=path.read_text(encoding='utf-8-sig');sha=digest(path);duplicates[sha].append(name)
        item=dict(path=name,bytes=path.stat().st_size,sha256=sha,status=classified.get(name,{}).get('status','cleanup_infrastructure'))
        if path.suffix=='.py':
            tree=ast.parse(text,filename=name)
            item['imports']=sorted({n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom) and n.module}|{a.name for n in ast.walk(tree) if isinstance(n,ast.Import) for a in n.names})
        if path.suffix=='.md':
            item['headings']=re.findall(r'^#{1,6} (.+)',text,re.M)
            for target in re.findall(r'\[[^\]]*\]\(([^\n)]+)\)',text):
                file,sep,fragment=unquote(target.strip('<>')).partition('#')
                if re.match(r'^[A-Za-z]+:',file):continue
                destination=(path.parent/file).resolve() if file else path
                # This invocation writes its own validation receipt after scanning.
                if destination==output/'validation.json':continue
                if not destination.exists():
                    historical=name.startswith(('archive/','custom_pipeline/mac_2026_11_23/','handoffs/','docs/development/rounds/','docs/reviews/'))
                    links.append(dict(source=name,target=target,scope='historical_unavailable' if historical else 'active_broken'))
                    if not historical:errors.append('Broken active link: '+name+' -> '+target)
                elif sep and destination.suffix=='.md' and fragment not in anchors(destination):
                    errors.append('Missing Markdown anchor: '+name+' -> '+target)
        inventory.append(item)
    # Authored transfer documents only: never traverse environment docs or execute archived code.
    local=[]
    paths=subprocess.check_output(['rg','--files','get_started','worker_returns','-g','*.md','-g','!**/.venv*/**','-g','!**/.python/**','-g','!**/.git/**','-g','!**/site-packages/**','-g','!**/results/**','-g','!**/reference_outputs/**','-g','!**/Lib/**','-g','!**/include/**'],cwd=ROOT,text=True,encoding='utf-8').splitlines()
    for name in paths:
        path=ROOT/name
        if path.name.startswith('._'):continue
        text=path.read_text(encoding='utf-8-sig')
        local.append(dict(path=path.relative_to(ROOT).as_posix(),sha256=digest(path),headings=re.findall(r'^#{1,6} (.+)',text,re.M),status='existing_immutable_transfer_archive'))
    summary=dict(state='failed' if errors else 'passed',catalog_files=len(classified),preserved_archive_files=preserved,authored_files_read=len(inventory),markdown_files=sum(v['path'].endswith('.md') for v in inventory),python_files=sum(v['path'].endswith('.py') for v in inventory),local_transfer_markdown=len(local),missing_links=links,errors=errors,exact_duplicate_groups=[v for v in duplicates.values() if len(v)>1])
    for name,value in [('inventory.json',inventory),('local-transfer-documents.json',local),('validation.json',summary)]:
        (output/name).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in summary.items() if k not in ['missing_links','exact_duplicate_groups']},indent=2))
    if errors:raise ValueError('Layout audit failed; see validation.json')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True)
    audit(parser.parse_args().output)
