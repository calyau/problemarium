"""Independent actual PDF consumer check against own immutable6ea readiness bindings.
No builder import, private prototype, author expected render arrays, or source mutation.
"""
import argparse,bisect,csv,hashlib,json,re,collections
from pathlib import Path
from urllib.parse import unquote
from pypdf import PdfReader
BASE=Path(__file__).resolve().parent
load=lambda name:json.loads((BASE/name).read_text())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def groups(s):
 out=[];i=0
 while i<len(s):
  while i<len(s) and s[i].isspace():i+=1
  if i==len(s):break
  assert s[i]=='{',repr(s[i:]);i+=1;start=i;depth=1
  while depth:
   assert i<len(s)
   if s[i]=='\\':i+=2;continue
   depth += (s[i]=='{')-(s[i]=='}');i+=1
  out.append(s[start:i-1])
 return out

def labels(path):
 rows={}
 for l in path.read_text(encoding='cp1252').splitlines():
  if not l.startswith('\\newlabel{'):continue
  k,v=groups(l[len('\\newlabel'):]);assert k not in rows,k;rows[k]=groups(v)
 return rows

def figkey(scope,token):
 stem,role=scope.rsplit('/',1)
 return 'pm:'+scope+':fig:'+re.sub(r'\s+',' ',token)+' ../'+stem+'/'+('Prob' if role=='P' else 'Sol')

def counter_rows(c):return [{'scope':k[0],'destination':k[1],'count':v} for k,v in sorted(c.items())]

def check(book,root,out,expected_pin):
 root=Path(root); arc='archive' if book=='main' else 'archivenew';stem='Archive' if book=='main' else 'ArchiveNew'
 pdf=root/arc/(stem+'.pdf');reader=PdfReader(pdf);lab=labels(root/arc/(stem+'.aux'));dest=reader.named_destinations
 destpages={k:reader.get_destination_page_number(v)+1 for k,v in dest.items()}
 records=[r for r in load('source-records.json') if r['book']==book]
 aliases=collections.defaultdict(list)
 for r in records:
  for role in 'PS':aliases[r['title']+(' Solution' if role=='S' else '')].append(r['stable_scopes'][role])
 headings=[];allaliases=[]
 for r in records:
  for role,scope in r['stable_scopes'].items():
   k='prob:id:'+scope;assert k in lab,k;value=lab[k];assert value[3] in destpages
   page=destpages[value[3]];assert str(page)==value[1],(k,value,page)
   headings.append({'scope':scope,'label':k,'number':value[0],'page':page,'destination':value[3]})
 for alias,scopes in aliases.items():
  k='prob:'+alias
  if len(scopes)>1:assert k not in lab,('ambiguous emitted',k);continue
  assert k in lab,k;assert lab[k]==lab['prob:id:'+scopes[0]],k
  allaliases.append({'label':k,'scope':scopes[0],'page':destpages[lab[k][3]],'destination':lab[k][3]})
 assert {k for k in lab if k.startswith('prob:')}=={h['label'] for h in headings}|{h['label'] for h in allaliases}
 headings.sort(key=lambda r:r['page']);pages=[h['page'] for h in headings];assert len(set(pages))==len(pages)
 def owner(page):
  n=bisect.bisect_right(pages,page)-1
  return headings[n]['scope'] if n>=0 else None
 expectations=collections.Counter();references=[]
 for typ,name in [('problem','problem-reference-resolution.json'),('ordinary','ordinary-reference-resolution.json'),('figure','figure-reference-resolution.json')]:
  for r in load(name):
   if not r['scope'].startswith('Problems/' if book=='main' else 'ProblemsNew/'):continue
   if typ=='problem':key='prob:id:'+r['resolved_scopes'][0]
   elif typ=='ordinary':key='pm:'+r['scope']+':'+r['mouth_key']
   else:key=figkey(r['scope'],r['raw_key'])
   assert key in lab,(typ,key)
   anchor=lab[key][3];assert anchor in destpages,(key,anchor)
   assert owner(destpages[anchor])==(r['resolved_scopes'][0] if typ=='problem' else r['scope']),(typ,key,destpages[anchor])
   expectations[(r['scope'],anchor)]+=1
   references.append({'type':typ,'scope':r['scope'],'raw':r.get('raw_key'),'key':key,'number':lab[key][0],'destination':anchor,'destination_page':destpages[anchor]})
 actual=collections.Counter();uri=[];other=[]
 for page,pg in enumerate(reader.pages,1):
  for a in pg.get('/Annots',[]):
   a=a.get_object();action=a.get('/A');action=action.get_object() if action else None
   if action and action.get('/S')=='/GoTo':
    target=str(action['/D']);assert target in destpages,(page,target)
    if owner(page):actual[(owner(page),target)]+=1
   elif action and action.get('/S')=='/URI':uri.append({'page':page,'scope':owner(page),'uri':str(action['/URI']),'rect':[float(v) for v in a['/Rect']]})
   elif a.get('/Subtype')=='/Link':other.append({'page':page,'action':str(action),'dest':str(a.get('/Dest'))})
 missing=expectations-actual;extra=actual-expectations
 # A wrapped hyperlink can create multiple physical annotation rectangles.
 # Retain every extra rectangle explicitly; inspect duplicates against text/layout.
 assert not missing,('missing internal actions',counter_rows(missing))
 attachments=[r for r in load('attachment-expectations.json') if r['book']==book]
 local=[r for r in uri if not re.match(r'^https?://',r['uri'])];external=[r for r in uri if r not in local]
 assert len(local)==len(attachments)
 for a in attachments:
  matches=[u for u in local if unquote(u['uri'])==a['expected_pdf_relative_uri_decoded']]
  assert len(matches)==1,(a,matches);u=matches[0];assert u['scope']==a['reference_scope'],(a,u)
  target=root/a['expected_bundle_destination'];assert sha(target)==a['source_sha256'];assert target.name==a['leaf']
  u.update(source=a['source'],sha256=sha(target),role=a['role'],target=str(target))
 if book=='main':
  assert [(u['scope'],u['uri']) for u in external]==[
   ('Problems/10-Differential-Equations/001-diff-eq-1/S','http://web.mit.edu/2.003/www/activlab/activlab.html'),
   ('Problems/10-Differential-Equations/002-diff-eq-2/S','http://web.mit.edu/2.003/www/ActivLab/activlab.html')]
 else:assert not external
 geom=list(csv.DictReader((root/arc/'figure-geometry.tsv').open(),delimiter='\t'))
 figs=[r for r in load('figure-call-expectations.json') if r['book']==book]
 assert collections.Counter((r['scope'],r['token'],r['actual_filename']) for r in geom)==collections.Counter((r['scope'],r['token'],Path(r['actual_asset']).name) for r in figs)
 dimension=lambda s:float(s.removesuffix('pt'))
 max_aspect=0;gpages=[]
 for g in geom:
  d={k:dimension(v) for k,v in g.items() if v.endswith('pt')}
  assert d['render_width']<=d['linewidth']+.0001,g
  assert d['render_totalheight']<=d['heightlimit']+.0001,g
  assert d['render_width']<=d['original_width']+.0001,g
  assert d['render_image_totalheight']<=d['original_image_totalheight']+.0001,g
  err=abs(d['original_width']/d['original_image_totalheight']-d['render_width']/d['render_image_totalheight']);max_aspect=max(err,max_aspect);assert err<.002,g
  assert abs(d['render_totalheight']-d['render_image_totalheight']-d['caption_totalheight'])<.0001,g
  k=figkey(g['scope'],g['token']);assert k in lab,k;anchor=lab[k][3];page=destpages[anchor];assert owner(page)==g['scope'],(k,page)
  gpages.append(dict(g,page=page,destination=anchor))
 for log in (root/arc).glob('pdflatex-pass-3.log'):
  text=log.read_text(errors='replace');assert not re.search(r'LaTeX Warning: Reference|multiply defined|destination with the same identifier',text)
 inv=json.loads((root/'inventory.json').read_text());assert inv['problems']==len(records)
 for r,a in zip(records,inv['inputs']):
  for k in ['topic','problem','source','solution','solution_state']:
   assert a.get(k)==r.get('primary' if k=='source' else k),(k,a,r)
 result={'status':'PASS bounded actual source/reference/action/geometry checks; whole-slice/Arc2 gates pending','built_from':expected_pin,'pdf':str(pdf),'sha256':sha(pdf),'pages':len(reader.pages),'stable':len(headings),'unique_aliases':len(allaliases),'ambiguous_strings':[k for k,v in aliases.items() if len(v)>1],'expected_reference_calls':len(references),'expected_reference_classes':dict(collections.Counter(r['type'] for r in references)),'actual_body_goto_rectangles':sum(actual.values()),'missing':counter_rows(missing),'extra_rectangles':counter_rows(extra),'local_uri_actions':len(local),'external_uri_actions':len(external),'other_link_actions':other,'figures':len(geom),'scaled':sum(g['scaled']=='yes' for g in geom),'maximum_aspect_ratio_delta':max_aspect,'solution_states':dict(collections.Counter(r['solution_state'] for r in records))}
 out.mkdir(parents=True,exist_ok=True)
 for name,obj in [('summary',result),('headings',headings),('aliases',allaliases),('references',references),('uris',uri),('geometry-pages',gpages),('body-goto-rectangles',counter_rows(actual))]:
  (out/(book+'-'+name+'.json')).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--main',required=True);p.add_argument('--staged',required=True);p.add_argument('--output',required=True);p.add_argument('--pin',required=True);a=p.parse_args()
 for b in ['main','staged']:print(json.dumps(check(b,getattr(a,b),Path(a.output),a.pin),indent=2))
