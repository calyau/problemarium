#!/usr/bin/env python3
"""Read-only semantic source, inventory, TeX, link and geometry checks for Arc3 Mac outputs."""
import collections
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess

SOURCE = Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
OUT = Path('/private/tmp/problemarium-arc3-mac-4b51208-run01')
FRESH = Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice04-corrected-books/artifacts/fresh-review')

def load(p):
    return json.loads(Path(p).read_text())

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()

def points(s):
    if not s.endswith('pt'):
        raise ValueError(f'expected TeX point dimension, got {s!r}')
    return float(s[:-2])

def aux_keys(path):
    result=set()
    for line in Path(path).read_text(encoding='cp1252').splitlines():
        if line.startswith(r'\newlabel{'):
            m=re.match(r'\\newlabel\{(.*?)\}',line)
            if m:
                result.add(m.group(1))
    return result

def pdfinfo(pdf, urls=False):
    argv=['pdfinfo']+(['-url'] if urls else [])+[str(pdf)]
    p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
    return p.stdout.decode('utf-8','replace'),p.stderr.decode('utf-8','replace')

def references_for(book):
    result=[]
    for typ,name in [('problem','problem-reference-resolution.json'),('ordinary','ordinary-reference-resolution.json'),('figure','figure-reference-resolution.json')]:
        for r in load(FRESH/name):
            if not r['scope'].startswith('Problems/' if book=='main' else 'ProblemsNew/'):
                continue
            if typ=='problem':
                key='prob:id:'+r['resolved_scopes'][0]
            elif typ=='ordinary':
                key='pm:'+r['scope']+':'+r['mouth_key']
            else:
                scope=r['scope']; stem,role=scope.rsplit('/',1)
                token=re.sub(r'\s+',' ',r['raw_key'])
                key='pm:'+scope+':fig:'+token+' ../'+stem+'/'+('Prob' if role=='P' else 'Sol')
            result.append({'type':typ,'scope':r['scope'],'key':key})
    return result

def check_book(book, workspace):
    workspace=Path(workspace)
    arc='archive' if book=='main' else 'archivenew'
    stem='Archive' if book=='main' else 'ArchiveNew'
    pdf=workspace/arc/(stem+'.pdf')
    aux=workspace/arc/(stem+'.aux')
    log=workspace/arc/'pdflatex-pass-3.log'
    inv=load(workspace/'inventory.json')
    saved=load(SOURCE/arc/'inventory.json')
    inventory_equal=(inv==saved) # object-key ordering is irrelevant to parsed JSON.
    keys=aux_keys(aux)
    stable=sum(k.startswith('prob:id:') for k in keys)
    unique_alias=sum(len(r['references']['problem_aliases'])+len(r['references']['solution_aliases']) for r in inv['inputs'])
    state_counts=dict(collections.Counter(r['solution_state'] for r in inv['inputs']))
    refs=references_for(book)
    missing=[r for r in refs if r['key'] not in keys]
    geometry=list(csv.DictReader((workspace/arc/'figure-geometry.tsv').open(),delimiter='\t'))
    expected_figures=[r for r in load(FRESH/'figure-call-expectations.json') if r['book']==book]
    actual_figkeys=collections.Counter((r['scope'],r['token'],Path(r['actual_asset']).name) for r in expected_figures)
    geomkeys=collections.Counter((r['scope'],r['token'],r['actual_filename']) for r in geometry)
    geom_match=(actual_figkeys==geomkeys)
    geom_failures=[]; max_aspect=0.0
    for g in geometry:
        d={k:points(v) for k,v in g.items() if v.endswith('pt')}
        if d['render_width']>d['linewidth']+0.0001: geom_failures.append((g['scope'],g['token'],'width'))
        if d['render_totalheight']>d['heightlimit']+0.0001: geom_failures.append((g['scope'],g['token'],'height'))
        if d['render_width']>d['original_width']+0.0001: geom_failures.append((g['scope'],g['token'],'upscale-width'))
        if d['render_image_totalheight']>d['original_image_totalheight']+0.0001: geom_failures.append((g['scope'],g['token'],'upscale-height'))
        err=abs(d['original_width']/d['original_image_totalheight']-d['render_width']/d['render_image_totalheight'])
        max_aspect=max(max_aspect,err)
        if err>=0.002: geom_failures.append((g['scope'],g['token'],'aspect'))
        if abs(d['render_totalheight']-d['render_image_totalheight']-d['caption_totalheight'])>=0.0001: geom_failures.append((g['scope'],g['token'],'totalheight'))
    actions,_=pdfinfo(pdf,urls=True)
    local=sorted(set(re.findall(r'\bAuxfiles/[^\s]+',actions)))
    external=sorted(set(re.findall(r'https?://[^\s]+',actions)))
    attachments=inv['attachments']
    attachment_errors=[]
    expected_attachments=[r for r in load(FRESH/'attachment-expectations.json') if r['book']==book]
    expected_by_dest={r['expected_bundle_destination']:r for r in expected_attachments}
    for a in attachments:
        src=SOURCE/a['source']; dest=workspace/a['destination']
        exp=expected_by_dest.get(a['destination'])
        actual_hash=sha(dest) if dest.is_file() else None
        if (not src.is_file() or not dest.is_file() or a['filename']!=dest.name or
            actual_hash!=a['sha256'] or (src.is_file() and sha(src)!=a['sha256']) or
            exp is None or (exp and (exp['leaf']!=a['filename'] or exp['source_sha256']!=a['sha256'] or exp['role']!=a['role']))):
            attachment_errors.append(a['destination'])
    expected_uris=sorted('Auxfiles/'+d.split('/Auxfiles/',1)[1] for d in expected_by_dest)
    logs=log.read_text(errors='replace')
    bad_diag=bool(re.search(r'LaTeX Warning: Reference|multiply defined|destination with the same identifier',logs))
    info,_=pdfinfo(pdf)
    m=re.search(r'^Pages:\s+(\d+)',info,re.M)
    pages=int(m.group(1)) if m else None
    text_file=OUT/f'{book}-text.txt'
    subprocess.run(['pdftotext','-layout',str(pdf),str(text_file)],check=True)
    text=text_file.read_text(errors='replace')
    placeholder_text_ok=(
        'No written solution is available in the selected archive file; it is an unfilled placeholder.' in text and
        'the source contains the placeholder statement' not in text
    )
    state_text_ok=placeholder_text_ok and (book!='main' or 'No written solution is included in this archive.' in text)
    return {
        'book':book,'workspace':str(workspace),'pdf':str(pdf),'pdf_sha256':sha(pdf),'pages':pages,
        'inventory_equal_to_saved_semantically':inventory_equal,'problems':inv['problems'],'topics':inv['topics'],'inputs':len(inv['inputs']),'solution_states':state_counts,
        'stable_heading_labels_in_aux':stable,'unique_legacy_aliases_in_inventory':unique_alias,
        'source_reference_count':len(refs),'source_reference_classes':dict(collections.Counter(r['type'] for r in refs)),'missing_expected_aux_keys':missing,
        'figure_geometry_rows':len(geometry),'expected_figure_rows':len(expected_figures),'figure_scope_token_leaf_match':geom_match,'figure_fit_failures':geom_failures,'maximum_aspect_ratio_delta':max_aspect,
        'local_pdf_action_count':len(local),'local_pdf_actions':local,'historical_external_action_count':len(external),'historical_external_actions':external,
        'attachments':len(attachments),'canonical_attachment_errors':attachment_errors,'expected_local_uris_match':(local==expected_uris),
        'final_pass_bad_reference_duplicate_diagnostics':bad_diag,'rendered_solution_state_text_ok':state_text_ok,
    }

results=[check_book('main',OUT/'main-output'),check_book('staged',OUT/'staged-output')]
errors=[]
for r in results:
    if not r['inventory_equal_to_saved_semantically']: errors.append((r['book'],'inventory'))
    if r['missing_expected_aux_keys']: errors.append((r['book'],'reference-keys'))
    if not r['figure_scope_token_leaf_match'] or r['figure_fit_failures']: errors.append((r['book'],'geometry'))
    if r['canonical_attachment_errors'] or not r['expected_local_uris_match']: errors.append((r['book'],'attachments/actions'))
    if r['final_pass_bad_reference_duplicate_diagnostics']: errors.append((r['book'],'TeX diagnostics'))
    if not r['rendered_solution_state_text_ok']: errors.append((r['book'],'solution-state text'))
summary={'source_pin':'4b51208eea7a47f1772775b5aab9b857270cac08','results':results,'errors':errors,'status':'PASS' if not errors else 'FAIL'}
out=OUT/'consumer-check'/'mac-consumer-summary.json'
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(summary,indent=2,ensure_ascii=False))
raise SystemExit(bool(errors))
