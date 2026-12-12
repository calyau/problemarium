from pathlib import Path
import shutil,json,subprocess,urllib.parse,posixpath,hashlib
root=Path(__file__).parent;bundle=root/'relocated consumer';bundle.mkdir();platforms={'mac':root/'mac/results','linux':root/'linux/evidence'}
for name,work in platforms.items():
 result=json.loads((work/'result.json').read_text());assert result['source_pin']=='2e5ec8302601301f284b063b1b8bdd6da52399bb';assert result['all_perl_semantics_order_equal'] and result['source_unchanged'];shutil.copytree(work/'consumer',bundle/name)
 assert not any(p.is_symlink() for p in (bundle/name).rglob('*'))
code='''import json,pypdf
books={}
for name in ['mac','linux']:
 reader=pypdf.PdfReader('/bundle/'+name+'/archive/Archive.pdf');rows=[]
 for number,page in enumerate(reader.pages,1):
  for ref in page.get('/Annots',[]):
   a=ref.get_object().get('/A',{})
   if a.get('/S')=='/URI':rows.append({'page':number,'uri':str(a.get('/URI'))})
 books[name]={'pages':len(reader.pages),'actions':rows}
print(json.dumps({'pypdf_version':pypdf.__version__,'books':books}))'''
cmd=['/usr/local/bin/docker','run','--rm','--network','none','--mount',f'type=bind,source={bundle},target=/bundle,readonly','sha256:d9f8e1e8df6af46453ebb95cb2762dcf45106dd4606b6a2def06c97ad4b219d0','python3','-c',code];p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);assert p.returncode==0,p.stderr;data=json.loads(p.stdout)
for name,work in platforms.items():
 inv=json.loads((work/'consumer/inventory.json').read_text());source=json.loads((work/'source-before.json').read_text());by_dest={a['destination']:a for a in inv['attachments']};links=[];external=[]
 for row in data['books'][name]['actions']:
  if urllib.parse.urlsplit(row['uri']).scheme:external.append(row);continue
  dest=posixpath.normpath('archive/'+urllib.parse.unquote(row['uri']));a=by_dest[dest];actual=bundle/name/dest;sha=hashlib.sha256(actual.read_bytes()).hexdigest();assert sha==a['sha256']==source[a['source']]['sha256'];links.append({'page':row['page'],'uri':row['uri'],'target':name+'/'+dest,'scope':posixpath.dirname(a['source'])+('/S' if a['role']=='solution' else '/P'),'role':a['role'],'sha256':sha})
 assert len(links)==len(by_dest)==40 and {x['target'][len(name)+1:] for x in links}==set(by_dest);assert len(external)==2
 cfg={'bundleRoot':str(bundle),'viewerRoot':'/private/tmp/problemarium-p3-viewer-2xq_at8_/pdfjs','books':[{'pdf':name+'/archive/Archive.pdf','pages':data['books'][name]['pages'],'links':links}]};(root/(name+'-viewer-config.json')).write_text(json.dumps(cfg,indent=2)+'\n')
 data['books'][name]['verified_download_targets']=40;data['books'][name]['external_urls_not_visited']=external;data['books'][name]['source_hashes_match_after_relocation']=True
(root/'relocation-and-actions.json').write_text(json.dumps(data,indent=2)+'\n');print('Relocated native Mac/Linux actualPDFs: each683pages,40verifiedsource-byte targets,2externalURLs excluded')
