from pathlib import Path
import subprocess,sys,json,hashlib,os,shutil,re,time
source=Path(sys.argv[1]);evidence=Path(sys.argv[2]);pin=sys.argv[3];evidence.mkdir(parents=True,exist_ok=False);work=evidence.parent/(evidence.name+'-work');work.mkdir();archive=work/'fc63';archive.mkdir();env=os.environ.copy()
for key in list(env):
 if key.startswith('PROBLEMARIUM_'):env.pop(key)
if Path('/Library/TeX/texbin').exists():env['PATH']='/Library/TeX/texbin:'+env['PATH']
engine=shutil.which('pdflatex',path=env['PATH']);assert engine;binary=source/'target/release/problemarium';assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip()==pin
packet=subprocess.check_output(['git','archive','--format=tar','fc63ef9fc03a65a6cf740666341f5c5db5be926f'],cwd=source);subprocess.run(['tar','-xf','-','-C',str(archive)],input=packet,check=True)
def census(root):
 d={}
 for p in sorted(root.rglob('*')):
  st=p.lstat();v={'mode':st.st_mode,'mtime_ns':st.st_mtime_ns}
  if p.is_file():v['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
  elif p.is_symlink():v['symlink']=os.readlink(p)
  d[str(p.relative_to(root))]=v
 return d
def run(label,command,cwd,structured=False):
 q=subprocess.run(command,cwd=cwd,env=env,capture_output=True);(evidence/(label+'.stdout')).write_bytes(q.stdout);(evidence/(label+'.stderr')).write_bytes(q.stderr);assert q.returncode==0,(label,q.stderr.decode(errors='replace')[-3000:]);return json.loads(q.stdout) if structured else q.stdout
def urls(pdf):
 data=subprocess.check_output(['pdfinfo','-url',str(pdf)],env=env,text=True);return [line.split(maxsplit=2) for line in data.splitlines() if line.split() and line.split()[0].isdigit()]
def pages(pdf):
 t=subprocess.check_output(['pdfinfo',str(pdf)],env=env,text=True);return int(next(x.split(':',1)[1].strip() for x in t.splitlines() if x.startswith('Pages:')))
before=census(archive);(work/'source-before.json').write_text(json.dumps(before,indent=2)+'\n');result={'source_pin':pin,'reference_pin':'fc63ef9fc03a65a6cf740666341f5c5db5be926f','binary_sha256':hashlib.sha256(binary.read_bytes()).hexdigest(),'pdflatex':engine,'source_has_git':(archive/'.git').exists(),'collections':[],'pass':False};assert not result['source_has_git']
for key,entry,folder,stem,expected in [('staged','ArchiveNew.pl','archivenew','ArchiveNew',(1,1,0,6)),('main','Archive.pl','archive','Archive',(20,213,40,683))]:
 ready=run(key+'-check',[str(binary),'--format=json','check','--collection',key,'--source-root',str(archive),'--pdflatex',engine],archive,True);assert ready['ready'] is True and ready['artifacts']==[] and ready['output'] is None
 ref=work/('reference-'+key);out=work/('rust-'+key);run(key+'-reference',['perl',entry,'--source-root',str(archive),'--output',str(ref),'--pdflatex',engine],archive);actual=run(key+'-rust',[str(binary),'--format=json','build','--collection',key,'--source-root',str(archive),'--output',str(out),'--pdflatex',engine],archive,True);assert actual['rendered'] is True and actual['collection']==key
 ri=json.loads((ref/'inventory.json').read_text());ci=json.loads((out/'inventory.json').read_text());assert ri['topics']==ci['topics'] and ri['problems']==ci['problems'];assert len(ri['inputs'])==len(ci['inputs'])
 for left,right in zip(ri['inputs'],ci['inputs']):
  for field in ['topic','problem','title','primary_filename','solution_filename','solution_state','source','solution','figures','references']:assert left[field]==right[field],(key,field)
 assert ri['attachments']==ci['attachments']
 for attachment in ci['attachments']:
  original=(archive/attachment['source']).read_bytes();assert (out/attachment['destination']).read_bytes()==(ref/attachment['destination']).read_bytes()==original;assert hashlib.sha256(original).hexdigest()==attachment['sha256']
 for filename in [stem+'.tex','figure-geometry.tsv']:assert(out/folder/filename).read_bytes()==(ref/folder/filename).read_bytes(),(key,filename)
 rp=ref/folder/(stem+'.pdf');cp=out/folder/(stem+'.pdf');assert pages(rp)==pages(cp);assert subprocess.check_output(['pdftotext','-layout',str(rp),'-'],env=env)==subprocess.check_output(['pdftotext','-layout',str(cp),'-'],env=env);assert urls(rp)==urls(cp)
 observed=(ci['topics'],ci['problems'],len(ci['attachments']),pages(cp));assert observed==expected,(key,observed)
 local=[x[2] for x in urls(cp) if not re.match(r'^[A-Za-z][A-Za-z0-9+.-]*:',x[2])];assert len(local)==len(ci['attachments'])
 from urllib.parse import unquote
 for uri in local:assert(cp.parent/unquote(uri)).is_file(),(key,uri)
 gen=work/('generated-'+key);g=run(key+'-generate-only',[str(binary),'--format=json','build','--collection',key,'--source-root',str(archive),'--output',str(gen),'--generate-only','--pdflatex','/nonexistent/intentional-pdflatex'],archive,True);assert g['rendered'] is False and not(gen/folder/(stem+'.pdf')).exists() and all(x['role']!='pdf' for x in g['artifacts'])
 record=json.loads((out/'build-record.json').read_text());assert record['effective_config']['collection_settings']['validate_order_identifiers']==(key=='main')
 result['collections'].append({'key':key,'topics':observed[0],'problems':observed[1],'attachments':observed[2],'pages':observed[3],'driver_text_geometry_inventory_exports_and_uri_equal':True,'local_actions':len(local),'all_uri_actions':len(urls(cp)),'check_no_output':True,'missing_tex_generate_only_no_pdf':True,'pdf_sha256':hashlib.sha256(cp.read_bytes()).hexdigest(),'pdf':str(cp)})
 if key=='staged':shutil.copy2(cp,evidence/'ArchiveNew.pdf')
 assert census(archive)==before;print(json.dumps(result['collections'][-1]),flush=True)
# Execute the literal new user-facing candidate shell block from this exact checkout.
blocks=re.findall(r'```sh\n(.*?)```',(source/'docs/CLI.md').read_text(),re.S);candidate=[x for x in blocks if '--collection staged' in x and 'PROB_OUTPUT=' in x and 'build' in x];assert len(candidate)==1
run('documented-staged-command',['/bin/sh','-c',candidate[0]],source);result['documented_staged_block_pass']=True;result['source_census_entries']=len(before);result['source_census_preserved']=census(archive)==before;assert result['source_census_preserved'];result['pass']=True;(evidence/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'workflow_pass':True,'source_census_entries':len(before)}),flush=True)
