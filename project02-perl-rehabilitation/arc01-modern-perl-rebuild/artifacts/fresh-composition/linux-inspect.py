#!/usr/bin/env python3
from pathlib import Path
import subprocess,json,re,hashlib,collections,os
base=Path('/workspace/fresh-composition-b4cb930-independent'); source=base/'source copy'; evidence=base/'evidence'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def exact(p): return p.exists() and p.name in os.listdir(p.parent)
results=[]
for label,out,book,driver,pages in [('main','main output','archive','Archive',[1,2,3,53,211,342,436,691]),('staged','staged output','archivenew','ArchiveNew',[1,4,6])]:
    workspace=base/out; b=workspace/book; pdf=b/(driver+'.pdf'); inv=json.loads((workspace/'inventory.json').read_text()); tex=(b/(driver+'.tex')).read_text(encoding='cp1252')
    expected_primary=[]; expected_solution=[]; expected_absent=[]; errors=[]; figure_entries=0
    for r in inv['inputs']:
        pp=Path(r['source']); sp=Path(r['solution']) if r['solution'] else None
        if not exact(pp): errors.append(['primary-not-exact',str(pp)])
        if sp and not exact(sp): errors.append(['solution-not-exact',str(sp)])
        expected_primary.append([r['topic'],r['problem'],pp.name])
        (expected_solution if sp else expected_absent).append([r['topic'],r['problem'],sp.name] if sp else [r['topic'],r['problem']])
        for req,name in r['figures'].items():
            figure_entries+=1
            if not exact(pp.parent/name): errors.append(['figure-not-exact',str(pp.parent/name)])
    primary=[]; solution=[]; absent=[]; scripts=[]; movies=[]; chapter=None; topic=None; chapter_counts=collections.Counter()
    for line in tex.splitlines():
        m=re.fullmatch(r'\\chapter\{([^{}]+)\}',line)
        if m: chapter=m[1]; chapter_counts[chapter]+=1
        m=re.fullmatch(r'\\topic\{.*\}\{([^{}]+)\}',line)
        if m: topic=m[1]
        m=re.fullmatch(r'\\input(problem|solution)\{.*\}\{([^{}]+)\}\{([^{}]+)\}',line)
        if m: (primary if m[1]=='problem' else solution).append([topic,m[2],m[3]])
        m=re.fullmatch(r'\\inputnosolution\{.*\}\{([^{}]+)\}',line)
        if m: absent.append([topic,m[1]])
        m=re.fullmatch(r'\\inputscript\{([^{}]+)\}\{([^{}]+)\}\{([^{}]+)\}',line)
        if m: scripts.append({'chapter':chapter,'filename':m[1],'problem':m[2],'relative':m[3]})
        m=re.fullmatch(r'\\inputfile\{([^{}]+)\}',line)
        if m: movies.append({'chapter':chapter,'relative':m[1]})
    assert primary==expected_primary,(label,'primary projection mismatch')
    assert solution==expected_solution,(label,'solution projection mismatch')
    assert absent==expected_absent,(label,'absent projection mismatch')
    assert chapter_counts=={'Problems':1,'Solutions':1},chapter_counts
    att=[]; role_counts=collections.Counter()
    for r in inv['attachments']:
        orig=Path(r['source']); dest=workspace/r['destination']; role_counts[r['role']]+=1
        assert not Path(r['destination']).is_absolute()
        same=exact(orig) and dest.is_file() and sha(orig)==sha(dest)
        if not same: errors.append(['attachment-byte-mismatch',r])
        consumers=[s for s in scripts+movies if s['relative']==str(Path(r['destination']).relative_to('Auxfiles'))]
        assert len(consumers)==1,consumers
        assert consumers[0]['chapter']==('Problems' if r['role']=='problem' else 'Solutions'),consumers
        att.append({'source':str(orig),'destination':r['destination'],'source_sha256':sha(orig),'copy_sha256':sha(dest),'byte_identical':same})
    assert len(scripts)+len(movies)==len(inv['attachments'])
    assert len(set((r['topic'],r['problem']) for r in inv['inputs']))==inv['problems']
    assert len(set(r['topic'] for r in inv['inputs']))==inv['topics']
    assert not errors,errors
    info=subprocess.check_output(['pdfinfo',str(pdf)]).decode(); (evidence/(label+'-pdfinfo.txt')).write_text(info)
    text=subprocess.check_output(['pdftotext','-layout',str(pdf),'-']).decode(); (evidence/(label+'-text.txt')).write_text(text)
    links=subprocess.check_output(['pdfinfo','-url',str(pdf)]).decode(); (evidence/(label+'-urls.txt')).write_text(links)
    log=(b/'pdflatex-pass-3.log').read_text(errors='replace')
    duplicate=re.findall(r"LaTeX Warning: Label `([^']+)'\s+multiply\s+defined\.",log,re.S)
    undefined=[x for x in log.splitlines() if 'undefined' in x.lower()]
    warnings=[x for x in log.splitlines() if 'Warning' in x or 'Overfull' in x or 'Underfull' in x]
    (evidence/(label+'-warnings.txt')).write_text('\n'.join(warnings)+'\n')
    pdf_pages=int(re.search(r'^Pages:\s+(\d+)',info,re.M)[1])
    selected=(213,20,150,40) if label=='main' else (1,1,1,0)
    assert (inv['problems'],inv['topics'],len(expected_solution),len(inv['attachments']))==selected
    assert '\\usepackage[cp1252]{inputenc}' in tex
    assert re.search(r'^Problems\s*$',text,re.M) and re.search(r'^Solutions\s*$',text,re.M)
    sample=evidence/'visual-samples'; sample.mkdir(exist_ok=True)
    for n in pages:
        subprocess.run(['pdftoppm','-f',str(n),'-l',str(n),'-singlefile','-scale-to','1200','-png',str(pdf),str(sample/(label+'-'+str(n)))],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    states=collections.Counter()
    for r in inv['inputs']:
        if not r['solution']: states['absent']+=1; continue
        body=Path(r['solution']).read_text(encoding='cp1252')
        # Bounded literal TeX line-comment classifier, consistent with preservation of placeholder state.
        active=[]
        for line in body.splitlines():
            active.append(re.split(r'(?<!\\)%',line)[0])
        states['nonempty' if ''.join(active).strip() else 'placeholder']+=1
    result={'label':label,'problems':inv['problems'],'topics':inv['topics'],'selected_solutions':len(expected_solution),'absent_solutions':len(expected_absent),'solution_source_states':dict(states),'attachments':len(inv['attachments']),'attachment_roles':dict(role_counts),'figure_map_entries':figure_entries,'complete_primary_projection':len(primary),'complete_solution_projection':len(solution),'exact_path_errors':errors,'chapters':dict(chapter_counts),'pages_observed':pdf_pages,'pdf_sha256':sha(pdf),'driver_sha256':sha(b/(driver+'.tex')),'inventory_sha256':sha(workspace/'inventory.json'),'undefined_diagnostic_lines':undefined,'duplicate_label_count':len(duplicate),'duplicate_labels':duplicate,'sampled_pages':pages,'full_pdf_text_chars':len(text),'uri_action_count':len(links.splitlines())-1}
    (evidence/(label+'-attachment-checks.json')).write_text(json.dumps(att,indent=2)+'\n')
    results.append(result)
(evidence/'composition-checks.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results,indent=2))
