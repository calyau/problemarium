import collections,csv,hashlib,json,re,stat,subprocess
from pathlib import Path
B=Path(__file__).resolve().parent;SL=B.parent.parent;src=Path('/private/tmp/problemarium fresh books 13eed67 aqeb9wgm/source');repo=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
L=lambda name:json.loads((B/name).read_text());sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def git(pin,path):return subprocess.check_output(['git','-C',str(repo),'show',pin+':'+path])
def modes(pin):
 x=subprocess.check_output(['git','-C',str(repo),'ls-tree','-r','-z',pin]);return {p.decode():h.decode().split()[0] for row in x.split(b'\0') if row for h,p in [row.split(b'\t',1)]}
m6=modes('6ea89292546a5dc8bf4137fcce57c6aba9a8ec47');m13=modes('13eed67df07f2705e997ea601ea6a7a7201c3319')
tex=L('selected-tex-identities.json');assets=L('asset-metadata-expectations.json')['assets'];att=L('attachment-expectations.json')
for r in tex:
 assert sha(src/r['path'])==r['expected_final_sha256'],r['path'];assert m6[r['path']]==m13[r['path']]==r['git_mode']
for r in assets:
 assert sha(src/r['path'])==r['sha256'],r['path'];assert m6[r['path']]==m13[r['path']]
for r in att:
 assert sha(src/r['source'])==r['source_sha256'];assert m6[r['source']]==m13[r['source']]
identity=json.loads((SL/'artifacts/phase-a-input-identities.json').read_text())
for r in identity:
 assert sha(src/r['path'])==r['sha256'],r;assert oct((src/r['path']).stat().st_mode & 0o777)[2:]==r['mode'],r
app=json.loads((SL/'artifacts/phase-a-test-doc-applicability-b08601c.json').read_text())
for group in ['retainedLogs','frozenRootQAArtifacts']:
 for r in app[group].values():assert sha(r['path'])==r['sha256'];assert Path(r['path']).stat().st_size==r['bytes']
for r in app['runtimeListingInputs']['sources']:
 assert sha(src/r['source'])==r['sha256'];a=[a for a in att if a['source']==r['source']];assert len(a)==1 and a[0]['source_sha256']==r['sha256']
for r in app['runtimeListingInputs']['wrappers']:
 path=r.get('path',r.get('source'));assert sha(src/path)==r['sha256']
delta=subprocess.check_output(['git','-C',str(repo),'diff','--name-only','13eed67','fdd50ee'],text=True).splitlines();assert delta==['README.md','docs/BUILDING.md','t/book.t'],delta
for book in ['main','staged']:
 headings=L('actual-phase1/'+book+'-headings.json');aliases=L('actual-phase1/'+book+'-aliases.json');figs=L('actual-phase1/'+book+'-geometry-pages.json')
 hmap=list(csv.DictReader((SL/'artifacts/phase-a-heading-pages.tsv').open(),delimiter='\t'))
 hmap={r['label']:r for r in hmap if r['collection']==book};assert set(hmap)=={r['label'] for r in headings+aliases}
 for r in headings+aliases:
  a=hmap[r['label']];assert int(a['physical_page'])==r['page'] and a['pdf_destination']==r['destination']
 fmap=list(csv.DictReader((SL/'artifacts/phase-a-figure-pages.tsv').open(),delimiter='\t'))
 fmap={(r['scope'],r['token']):r for r in fmap if r['collection']==book};assert set(fmap)=={(r['scope'],r['token']) for r in figs}
 for r in figs:
  a=fmap[(r['scope'],r['token'])];assert int(a['physical_page'])==r['page'] and a['pdf_destination']==r['destination']
  for k in ['actual_filename','scaled','original_width','original_totalheight','render_width','render_totalheight','linewidth','heightlimit','original_depth','render_depth']:assert a[k]==r[k]
# Preserve complete unchanged source-state representations, rather than inventing prose.
records=L('source-records.json');placeholders=[]
for r in records:
 if r['solution_state']!='placeholder':continue
 data=(src/r['solution']).read_bytes();placeholders.append({'path':r['solution'],'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'empty':not data,'decoded':data.decode('cp1252')})
assert len(placeholders)==17 and sum(r['empty'] for r in placeholders)==3
(B/'actual-phase1/placeholder-source-representations.json').write_text(json.dumps(placeholders,indent=2)+'\n')
# Keep the full applicability input/object available by source hash, but no copied doer acceptance.
result={'status':'PASS for bound identities/maps; old rendered placeholder wording remains superseded/pending correction','source_pin':'13eed67df07f2705e997ea601ea6a7a7201c3319','selected_tex':len(tex),'unchanged_tex':sum(r['allowed_change'] is None for r in tex),'exact_url_only_tex':sum(r['allowed_change'] is not None for r in tex),'assets':len(assets),'canonical_scripts':len(att),'selected_identity_rows':len(identity),'heading_map_rows':848,'figure_map_rows':446,'final_test_doc_delta':delta,'applicability_sha256':sha(SL/'artifacts/phase-a-test-doc-applicability-b08601c.json'),'placeholder_source_count':len(placeholders),'empty_placeholder_sources':3,'comment_only_placeholder_sources':14,'independent_extra_internal_action':'Sunday-Bike-Ride/P source footnote[1], actual Hfootnote.92; sole extra internal body annotation beyond 371 authored references'}
(B/'actual-phase1/bindings-summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
