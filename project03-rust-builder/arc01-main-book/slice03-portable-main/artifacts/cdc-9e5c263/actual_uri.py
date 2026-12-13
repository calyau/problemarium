from pathlib import Path
import json,hashlib,posixpath,urllib.parse,tempfile,pypdf
p=Path('/proof');run=json.loads((p/'mac/workflow/result.json').read_text());pdf=p/Path(run['pdf']).relative_to(Path('/private/var/folders/_j/0spgkqmj781_drg31_1tzgtr0000gn/T/problemarium-p3-cdc-docs-vhs5l4fr'))
reader=pypdf.PdfReader(pdf);local=[];external=[]
for n,page in enumerate(reader.pages,1):
 for ref in page.get('/Annots',[]):
  a=ref.get_object().get('/A')
  if a and '/URI' in a:
   uri=str(a['/URI']);(external if urllib.parse.urlsplit(uri).scheme else local).append({'page':n,'uri':uri})
old=json.loads(Path('/old.json').read_text())['books']['mac']
key=lambda x:(x['page'],x['uri'])
assert sorted(local+external,key=key)==sorted(old['actions'],key=key)
assert external==old['external_urls_not_visited']
inv=json.loads((pdf.parents[1]/'inventory.json').read_text());targets={a['destination']:a for a in inv['attachments']}
for row in local:
 dest=posixpath.normpath('archive/'+urllib.parse.unquote(row['uri']));target=pdf.parents[1]/dest;assert target.is_file() and hashlib.sha256(target.read_bytes()).hexdigest()==targets[dest]['sha256']
with tempfile.TemporaryDirectory(dir='/tmp') as d:
 d=Path(d);(d/'a').write_text('lower');(d/'A').write_text('upper');case=(d/'a').read_text()=='lower' and (d/'A').read_text()=='upper';assert case
print(json.dumps({'runtime_source_pin':run['runtime_source_pin'],'pypdf':pypdf.__version__,'pages':len(reader.pages),'local_actions':len(local),'external_actions_not_visited':len(external),'all42_actual_page_URI_maps_equal_to_frozen_2e_Mac':True,'all40_actual_targets_exist_with_inventory_hash':True,'parser_container_native_tmp_case_sensitive':case,'actions':local+external},indent=2))
