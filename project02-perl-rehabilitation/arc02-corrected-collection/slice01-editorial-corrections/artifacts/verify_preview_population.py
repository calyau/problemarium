#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,re
from pathlib import Path
from pypdf import PdfReader
SOURCE=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
ART=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice01-editorial-corrections/artifacts')
PRE=ART/'previews'

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
res={}
for label,expected in [('main',{'topics':20,'problems':213,'solutions':150,'absent':63,'attachments':40,'problem_roles':7,'solution_roles':33}),('staged',{'topics':1,'problems':1,'solutions':1,'absent':0,'attachments':0,'problem_roles':0,'solution_roles':0})]:
 home=PRE/(label+' output'); inv=json.loads((home/'inventory.json').read_text())
 solutions=sum(bool(x.get('solution')) for x in inv['inputs']); absent=sum(not bool(x.get('solution')) for x in inv['inputs'])
 role_counts={r:sum(a['role']==r for a in inv['attachments']) for r in ('problem','solution')}
 actual={'topics':inv['topics'],'problems':inv['problems'],'solutions':solutions,'absent':absent,'attachments':len(inv['attachments']),'problem_roles':role_counts['problem'],'solution_roles':role_counts['solution']}
 if actual!=expected: raise AssertionError(f'{label} population {actual} != {expected}')
 input_checks=[]
 for row in inv['inputs']:
  for k in ('source','solution'):
   value=row.get(k)
   if value:
    p=Path(value)
    if not p.is_file(): raise AssertionError(f'{label} missing input {value}')
    input_checks.append({'field':k,'path':value,'sha256':sha(p)})
 attachment_checks=[]; driver=home/('archive/Archive.tex' if label=='main' else 'archivenew/ArchiveNew.tex')
 driver_text=driver.read_text(errors='replace')
 if label=='main':
  calls=re.findall(r'\\inputscript\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}',driver_text)
  if len(calls)!=40: raise AssertionError(f'main driver script-call count {len(calls)} != 40')
 for a in inv['attachments']:
  src=Path(a['source']); dest=home/a['destination']
  if not src.is_file() or not dest.is_file(): raise AssertionError(f'missing attachment {src} => {dest}')
  shas=sha(src),sha(dest)
  if shas[0]!=shas[1]: raise AssertionError(f'attachment byte mismatch {src} => {dest}')
  attachment_checks.append({'source':str(src),'destination':a['destination'],'role':a['role'],'sha256':shas[0],'byte_equal':True})
  if label=='main':
   rel=src.relative_to(SOURCE/'Problems').as_posix(); parts=Path(rel).parts
   call=(Path(rel).name,parts[1],rel)
   if calls.count(call)!=1: raise AssertionError(f'attachment consumer not unique: {call} count={calls.count(call)}')
   if src.name in ('diff2sol.m','diff3sol.m') and dest.read_bytes()!=src.read_bytes(): raise AssertionError('corrected script attachment differs')
 pdf=home/('archive/Archive.pdf' if label=='main' else 'archivenew/ArchiveNew.pdf')
 reader=PdfReader(pdf)
 expected_pages=691 if label=='main' else 6
 if len(reader.pages)!=expected_pages: raise AssertionError(f'{label} page count {len(reader.pages)} != {expected_pages}')
 text_pages=[page.extract_text() or '' for page in reader.pages]
 text='\n'.join(text_pages)
 if label=='main':
  required={
   'higher_order_primary':'As we will see later in the term',
   'diff2_statement':'Differential Equations 2',
   'part_d':'No solution to this part is preserved in the source archive.',
   'corrected_diff2_title':'+10dy/dt+10000y=0',
   'corrected_diff3_title':'+200dy/dt+10000y=0',
   'diff2_listing':'title(’d^2y/dt^2+10dy/dt+10000y=0',
   'diff3_listing':'title(’d^2y/dt^2+200dy/dt+10000y=0',
  }
  missing=[k for k,v in required.items() if v not in text]
  if missing: raise AssertionError(f'main missing rendered text {missing}')
  exact_lettering=next(p for p in text_pages if 'At what time is the value of the response guaranteed' in p)
  for marker in ['(a)','(b)','(c)','(d)','(e)']:
   if marker not in exact_lettering: raise AssertionError(f'DiffEq2 statement missing {marker}')
  solpage=next(p for p in text_pages if 'No solution to this part is preserved' in p)
  if not solpage.index('(d) No solution') < solpage.index('(e) One physical system'): raise AssertionError('solution parts d/e order incorrect')
  for stale in ['+10dy/dt+1000y=0','+200dy/dt+1000y=0']:
   if stale in text: raise AssertionError(f'stale title in main PDF text: {stale}')
 res[label]={'population':actual,'inputs_exist_count':len(input_checks),'input_checks':input_checks,'attachment_checks':attachment_checks,'attachment_bytes_equal_count':sum(x['byte_equal'] for x in attachment_checks),'driver':str(driver),'script_calls':len(calls) if label=='main' else 0,'pdf':str(pdf),'pdf_sha256':sha(pdf),'pdf_pages':len(reader.pages),'required_rendered_text':required if label=='main' else None,'status':'PASS'}
proof={'source_pin':'b4cb930cf5adc44502db263fc4a874da07f08ec9','results':res,'interpretation':'Intermediate editorial previews only; remaining Arc 2 defects and final corrected book are still open.'}
(ART/'preview-population-proof.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({k:{'population':v['population'],'attachment_bytes_equal_count':v['attachment_bytes_equal_count'],'driver_script_calls':v['script_calls'],'pdf_pages':v['pdf_pages'],'pdf_sha256':v['pdf_sha256'],'status':v['status']} for k,v in res.items()},indent=2))
