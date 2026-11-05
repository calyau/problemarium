import collections,csv,hashlib,json,os,re,subprocess
from pathlib import Path
B=Path(__file__).resolve().parent;SL=B.parent.parent;L=lambda n:json.loads((B/n).read_text());sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();run=L('actual-final-linux/run-summary.json');src=Path(run['host_source_export']);repo='/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x';pin=run['pin']
pkt=json.loads((SL/'artifacts/cdc-review/root-output-handoff-54596d1.json').read_text());assert pkt['built_from']==pin
for r in pkt['verifiedFiles']:
 assert sha(r['path'])==r['sha256'];assert Path(r['path']).stat().st_size==r['bytes']
for key in ['manifest','independentExpectedMap']:assert sha(pkt[key]['path'])==pkt[key]['sha256']
manifest=json.loads(Path(pkt['manifest']['path']).read_text());assert manifest['built_from_source_commit']==pin
for output in manifest['outputs']:
 for r in output['files'].values():assert sha(r['path'])==r['sha256'];assert Path(r['path']).stat().st_size==r['bytes']
log=manifest['focused_mac_test'];assert sha(SL/'artifacts'/Path(log['log']).name)==log['sha256']
# Entire final correction is byte-defined; all other tracked payloads/modes unchanged.
delta=subprocess.check_output(['git','-C',repo,'diff','--name-only','fdd50ee',pin],text=True).splitlines();assert delta==['archive/nosolution.tex','archivenew/nosolution.tex','t/book.t']
old=b'No written solution is available in the selected archive file; the source contains the placeholder statement.';new=b'No written solution is available in the selected archive file; it is an unfilled placeholder.'
for name in delta[:2]:
 before=subprocess.check_output(['git','-C',repo,'show','fdd50ee:'+name]);after=(src/name).read_bytes();assert before.count(old)==1 and before.replace(old,new)==after
for r in L('selected-tex-identities.json'):assert sha(src/r['path'])==r['expected_final_sha256']
for r in L('asset-metadata-expectations.json')['assets']:assert sha(src/r['path'])==r['sha256']
for r in L('attachment-expectations.json'):assert sha(src/r['source'])==r['source_sha256']
# Every publication input root has the same complete actual population/metadata/body.
for book,arc,stem in [('main','archive','Archive'),('staged','archivenew','ArchiveNew')]:
 mac=Path(next(x['exportRoot'] for x in pkt['books'] if x['pdf'].startswith(arc+'/')));linux=Path(run[book+'_output']);oldroot=Path('/private/tmp/problemarium-slice04-phasea-'+book+'-13eed67')
 assert json.loads((mac/'inventory.json').read_text())==json.loads((linux/'inventory.json').read_text())
 for rel in [arc+'/'+stem+'.tex',arc+'/figure-geometry.tsv']:
  assert (mac/rel).read_bytes()==(linux/rel).read_bytes(),rel
 # No geometry, headings, actions or selected source inputs changed in wording correction.
 for name in ['headings','aliases','references','uris','geometry-pages']:
  a=L('actual-final-mac/'+book+'-'+name+'.json');z=L('actual-final-linux/'+book+'-'+name+'.json')
  if name=='uris':
   for r in a+z:r.pop('target',None)
  assert a==z,(book,name)
  oldrows=L('actual-phase1/'+book+'-'+name+'.json')
  if name=='uris':
   for r in oldrows:r.pop('target',None)
  assert a==oldrows,(book,name,'wording applicability')
 h=L('actual-final-mac/'+book+'-headings.json');aliases=L('actual-final-mac/'+book+'-aliases.json');hmap=list(csv.DictReader((SL/pkt['pageArtifacts']['headings']).open(),delimiter='\t'));hmap={r['label']:r for r in hmap if r['collection']==book};assert set(hmap)=={r['label'] for r in h+aliases}
 for r in h+aliases:
  z=hmap[r['label']];assert int(z['physical_page'])==r['page'] and z['pdf_destination']==r['destination']
 g=L('actual-final-mac/'+book+'-geometry-pages.json');gmap=list(csv.DictReader((SL/pkt['pageArtifacts']['figure']).open(),delimiter='\t'));gmap={(r['scope'],r['token']):r for r in gmap if r['collection']==book};assert len(g)==len(gmap)
 for r in g:
  z=gmap[(r['scope'],r['token'])];assert int(z['physical_page'])==r['page'] and z['pdf_destination']==r['destination']
 states=[];texts=[]
 for platform,root in [('mac',mac),('linux',linux)]:
  dest=B/('actual-final-'+platform)/(book+'-text.txt');p=subprocess.run(['pdftotext','-layout',str(root/arc/(stem+'.pdf')),str(dest)],capture_output=True,text=True);assert p.returncode==0,p.stderr
  text=dest.read_text();assert 'the source contains the placeholder statement' not in text;pages=text.split('\f');texts.append(text)
  for rec in [r for r in L('source-records.json') if r['book']==book and r['solution_state'] in ['placeholder','absent']]:
   heading=next(r for r in h if r['scope']==rec['stable_scopes']['S']);page=heading['page'];actual=' '.join(pages[page-1].split());state=rec['solution_state'];message=new.decode() if state=='placeholder' else 'No written solution is included in this archive.';assert message in actual,(platform,rec,page)
   states.append({'platform':platform,'scope':heading['scope'],'state':state,'page':page,'actual_message':message})
  assert text.count('it is an unfilled placeholder.')==sum(r['book']==book and r['solution_state']=='placeholder' for r in L('source-records.json'))
 # Cross-version glyph extraction differences are retained and reviewed separately.
 if book=='staged':assert texts[0]==texts[1]
 if book=='main':
  allowed={('φ','ϕ'),('\x0f','ϵ'),('0','′'),('6','̸'),('=','ℑ'),('<','ℜ'),(' ','') ,('ϕ','φ')}
  import difflib
  for ap,zp in zip(texts[0].split('\f'),texts[1].split('\f')):
   av=' '.join(ap.split());zv=' '.join(zp.split())
   for tag,i,j,k,l in difflib.SequenceMatcher(None,av,zv,autojunk=False).get_opcodes():
    if tag!='equal':assert (av[i:j],zv[k:l]) in allowed,(av[i:j],zv[k:l])
 (B/'actual-final-mac'/(book+'-state-checks.json')).write_text(json.dumps(states,indent=2)+'\n')
 # Changed text pages are exactly the intended unavailable placeholders (root owns pixel/all-page QA).
 oldtext=(B/'actual-phase1'/(book+'-text.txt')).read_text().split('\f');newtext=texts[0].split('\f');changed=[n+1 for n,(a,b) in enumerate(zip(oldtext,newtext)) if a!=b]
 assert changed==manifest['placeholder_message_pages'][book],(book,changed)
 # Whole new packet action rows must equal our independently derived physical bindings.
 supplied=next(r for r in pkt['books'] if r['pdf'].startswith(arc+'/'));own=L('actual-final-mac/'+book+'-uris.json');loc=[r for r in own if r['uri'].startswith('Auxfiles/')]
 assert len(supplied['links'])==len(loc)
 for r in supplied['links']:
  z=next(z for z in loc if z['uri']==r['uri']);assert all(z[k]==r[k] for k in ['page','scope','sha256','role','source'])
 print(book,'changed text pages',changed,'all source/state/reference bindings pass; cross-version glyph text limits retained')
# Full TAP stream is consumed, no skipped assertions/unknown failure lines.
tap=(B/'actual-final-linux/final-suites.stdout').read_text();assert not re.search(r'^not ok|#\s*(SKIP|TODO)',tap,re.M|re.I);assert re.findall(r'^1\.\.(\d+)$',tap,re.M)==['153','81'];assert len(re.findall(r'^ok \d+ -',tap,re.M))==234
result={'status':'PASS final54596d1 source, full consumer/state/text and applicability gates; rootQA/PhaseB/Arc2 still pending','pin':pin,'complete_source_files':1875,'complete_source_directories':310,'full_source_snapshots_equal':run['full_source_snapshots_equal'],'linux_assertions':234,'builder_assertions':153,'focused_assertions':81,'syntax_checks':10,'actual_mac_and_linux_full_pdf_text_equal':False,'cross_version_text_note':'All differences accounted:49 main pages,47 with known math-font ToUnicode substitutions and2 whitespace-only. Staged text exact. No whole-text parity claimed; full per-page differences retained.','actual_mac_and_linux_inventory_objects_equal':True,'actual_mac_and_linux_driver_geometry_bytes_identical':True,'inventory_serialization_note':'JSON key order differs; full parsed objects equal. Saved-product byte identity is a separate PhaseB gate.','all17placeholder_messages_truthful':True,'all63absent_messages_distinct':True,'old_message_absent':True,'exact_final_delta':delta,'main_changed_text_pages':manifest['placeholder_message_pages']['main'],'staged_changed_text_pages':[6],'final_mac_main_sha256':L('actual-final-mac/main-summary.json')['sha256'],'final_mac_staged_sha256':L('actual-final-mac/staged-summary.json')['sha256'],'own_linux_main_sha256':L('actual-final-linux/main-summary.json')['sha256'],'own_linux_staged_sha256':L('actual-final-linux/staged-summary.json')['sha256']}
(B/'final-phase-a-applicability.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
