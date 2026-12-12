from pathlib import Path
import subprocess,os,json,hashlib,time,signal,shutil,sys,posixpath,urllib.parse
root=Path(sys.argv[1]);source=Path(sys.argv[2]);binary=Path(sys.argv[3]);tex=sys.argv[4];platform=sys.argv[5]
root.mkdir(parents=True,exist_ok=True)
pin='2e5ec8302601301f284b063b1b8bdd6da52399bb';ref='fc63ef9fc03a65a6cf740666341f5c5db5be926f'
paths=[p for p in sorted(source.rglob('*')) if not p.is_symlink()];assert not (source/'.git').exists() and not(source/'Cargo.toml').exists();assert len([p for p in paths if p.is_file()])==1927
normal={k:v for k,v in os.environ.items() if not k.startswith('PROBLEMARIUM_')};runtime=dict(normal);runtime['PATH']='/nonexistent'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def census():
 return {str(p.relative_to(source)):{'kind':'dir' if p.is_dir() else 'file','mode':p.stat().st_mode,'mtime_ns':p.stat().st_mtime_ns,'sha256':digest(p) if p.is_file() else None} for p in paths}
before=census();(root/'source-before.json').write_text(json.dumps(before,indent=2)+'\n');builds=source/'builds';builds.mkdir();prior=builds/'prior';prior.mkdir();sentinel=prior/'sentinel';sentinel.write_bytes(b'existing product\x00bytes\n');sentinel_before=(sentinel.stat().st_dev,sentinel.stat().st_ino,sentinel.stat().st_mode,sentinel.stat().st_mtime_ns,sentinel.read_bytes())
commands=[]
def call(label,args,expected=0,env=runtime):
 cmd=[str(binary),'--format=json',*args];start=time.monotonic();p=subprocess.run(cmd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE);(root/(label+'-stdout.json')).write_bytes(p.stdout);(root/(label+'-stderr.txt')).write_bytes(p.stderr);j=json.loads(p.stdout);commands.append({'label':label,'command':cmd,'exit':p.returncode,'expected':expected,'seconds':time.monotonic()-start,'PATH':env['PATH']});assert p.returncode==expected,(label,p.returncode,j,p.stderr);return j
check=call('check',['check','--source-root',str(source),'--pdflatex',tex]);assert check['collection']=='main' and check['ready'] and check['output'] is None and not check['artifacts'];assert check['counts']=={'topics':20,'problems':213,'attachments':40}
book=builds/'rendered';j=call('render',['build','--source-root',str(source),'--output',str(book),'--pdflatex',tex]);assert j['rendered'] and j['counts']==check['counts'];print(platform,'real render PASS',flush=True)
gen=builds/'generated-only';j=call('generate-only',['build','--source-root',str(source),'--output',str(gen),'--pdflatex','/definitely/missing/renderer','--generate-only']);assert not j['rendered'] and not(gen/'archive/Archive.pdf').exists();assert all(a['role']!='pdf' for a in j['artifacts'])
j=call('existing-output',['build','--source-root',str(source),'--output',str(prior),'--pdflatex',tex],1);assert j['diagnostic']['code']=='E_OUTPUT_EXISTS'
perl_output=builds/'perl-reference';perl=shutil.which('perl');cmd=[perl,str(source/'Archive.pl'),'--source-root',str(source),'--output',str(perl_output),'--pdflatex',tex];p=subprocess.run(cmd,env=normal,stdout=subprocess.PIPE,stderr=subprocess.PIPE);(root/'perl-stdout.txt').write_bytes(p.stdout);(root/'perl-stderr.txt').write_bytes(p.stderr);assert p.returncode==0,p.stderr;commands.append({'label':'fresh-perl','command':cmd,'exit':p.returncode,'PATH':'normal tool PATH'})
a=json.loads((perl_output/'inventory.json').read_text());b=json.loads((book/'inventory.json').read_text());assert set(a).issubset(b) and set(b)-set(a)=={'schema_version','build'};allowed={'movies','problem_scripts','solution_scripts','stem','topic_title'}
for key,value in a.items():
 if key=='inputs':
  assert len(value)==len(b[key])==213
  for x,y in zip(value,b[key]):
   assert set(x).issubset(y) and set(y)-set(x)<=allowed
   for k,v in x.items():assert y[k]==v,(k,x.get('source'))
 else:assert b[key]==value,key
for attachment in a['attachments']:
 assert (book/attachment['destination']).read_bytes()==(perl_output/attachment['destination']).read_bytes()==(source/attachment['source']).read_bytes();assert digest(book/attachment['destination'])==attachment['sha256']
for name in ['archive/Archive.tex','archive/figure-geometry.tsv']:assert (book/name).read_bytes()==(perl_output/name).read_bytes(),name
texts=[];pages=[]
for label,workspace in [('rust',book),('perl',perl_output)]:
 text=subprocess.check_output([shutil.which('pdftotext'),'-layout',str(workspace/'archive/Archive.pdf'),'-'],env=normal);texts.append(text);(root/(label+'-text.txt')).write_bytes(text)
 info=subprocess.check_output([shutil.which('pdfinfo'),str(workspace/'archive/Archive.pdf')],text=True,env=normal);pages.append(int(next(x.split(':')[1] for x in info.splitlines() if x.startswith('Pages:'))));(root/(label+'-pdfinfo.txt')).write_text(info)
assert texts[0]==texts[1] and pages[0]==pages[1]
def children(pid):
 if sys.platform.startswith('linux'):
  try:return [int(x) for x in Path(f'/proc/{pid}/task/{pid}/children').read_text().split()]
  except FileNotFoundError:return []
 text=subprocess.check_output(['/bin/ps','-axo','pid=,ppid='],text=True)
 return [int(row.split()[0]) for row in text.splitlines() if len(row.split())==2 and int(row.split()[1])==pid]
def active(pid):
 if sys.platform.startswith('linux'):
  try:return Path(f'/proc/{pid}/stat').read_text().split(') ',1)[1].split()[0] not in ['Z','X']
  except FileNotFoundError:return False
 p=subprocess.run(['/bin/ps','-o','stat=','-p',str(pid)],stdout=subprocess.PIPE,text=True);return bool(p.stdout.strip()) and not p.stdout.strip().startswith('Z')
cancels=[]
for sig in [signal.SIGINT,signal.SIGTERM]:
 label='interrupt-'+str(int(sig));out=builds/label;old=set(builds.glob('.problemarium-build-*'));cmd=[str(binary),'--format=json','build','--source-root',str(source),'--output',str(out),'--pdflatex',tex];p=subprocess.Popen(cmd,env=runtime,stdout=subprocess.PIPE,stderr=subprocess.PIPE);deadline=time.monotonic()+30;stage=None;observed=[];logpath=None
 while p.poll() is None and time.monotonic()<deadline:
  candidates=set(builds.glob('.problemarium-build-*'))-old
  for candidate in candidates:
   logs=[f for f in (candidate/'archive').glob('pdflatex-pass-*.log') if f.stat().st_size>0]
   owned=children(p.pid)
   if logs and owned:stage=candidate;observed=owned;logpath=logs[-1];break
  if stage:break
  time.sleep(.01)
 if stage is None:
  p.kill();stdout,stderr=p.communicate();raise AssertionError((label,'no live actual renderer/pass log',stdout,stderr))
 groups=[os.getpgid(pid) for pid in observed];p.send_signal(sig);stdout,stderr=p.communicate(timeout=30);doc=json.loads(stdout);(root/(label+'-stdout.json')).write_bytes(stdout);(root/(label+'-stderr.txt')).write_bytes(stderr);assert p.returncode==128+int(sig),(label,p.returncode,doc);assert doc['diagnostic']['code']=='E_CANCELLED' and not doc['artifacts'] and doc['output'] is None;assert not out.exists() and not out.is_symlink();retained=Path(doc['retained_stage']);assert retained.is_dir() and retained.samefile(stage) and logpath.is_file()
 deadline=time.monotonic()+5
 while any(active(pid) for pid in observed) and time.monotonic()<deadline:time.sleep(.02)
 assert not any(active(pid) for pid in observed),observed
 group_stopped=True
 for group in groups:
  try:os.killpg(group,0);group_stopped=False
  except ProcessLookupError:pass
 assert group_stopped,groups
 export=root/('retained-'+str(int(sig)));export.mkdir();
 for f in (retained/'archive').glob('pdflatex-pass-*.log'):shutil.copy2(f,export/f.name)
 shutil.copy2(retained/'archive/Archive.tex',export/'Archive.tex')
 st=retained.stat();cancels.append({'signal':int(sig),'command':cmd,'exit':p.returncode,'renderer_pids':observed,'process_groups':groups,'nonempty_actual_log':str(logpath),'retained_stage':str(retained),'retained_dev':st.st_dev,'retained_ino':st.st_ino,'owned_processes_stopped':True,'group_absent':True,'no_publication':True,'no_artifact_claims':True});print(platform,label,'real TeX cleanup PASS',flush=True)
assert sentinel_before==(sentinel.stat().st_dev,sentinel.stat().st_ino,sentinel.stat().st_mode,sentinel.stat().st_mtime_ns,sentinel.read_bytes());after=census();assert before==after;(root/'source-after.json').write_text(json.dumps(after,indent=2)+'\n')
consumer=root/'consumer';(consumer/'archive').mkdir(parents=True);shutil.copy2(book/'archive/Archive.pdf',consumer/'archive/Archive.pdf');shutil.copytree(book/'archive/Auxfiles',consumer/'archive/Auxfiles')
for name in ['inventory.json','build-record.json']:shutil.copy2(book/name,consumer/name)
shutil.copy2(perl_output/'archive/Archive.pdf',root/'Perl-Reference.pdf');shutil.copy2(book/'archive/figure-geometry.tsv',root/'figure-geometry.tsv')
(root/'result.json').write_text(json.dumps({'source_pin':pin,'reference_pin':ref,'platform':platform,'uid':os.getuid(),'binary_sha256':digest(binary),'commands':commands,'check':check,'topics':a['topics'],'problems':a['problems'],'attachments':len(a['attachments']),'pages':pages[0],'all_perl_semantics_order_equal':True,'driver_geometry_text_bytes_equal':True,'all_exports_match_source':True,'source_original_entries':len(before),'source_original_files':1927,'source_unchanged':True,'permitted_derived_subtree':str(builds),'source_root_directory_mtime_excluded':True,'prior_sentinel_identity_bytes_unchanged':True,'data_source_has_no_git_or_Cargo':True,'runtime_PATH':'/nonexistent','interruptions':cancels,'consumer_pdf_sha256':digest(consumer/'archive/Archive.pdf'),'perl_pdf_sha256':digest(root/'Perl-Reference.pdf')},indent=2)+'\n');print(platform,'NATIVE CONSUMER PASS',pages[0],len(a['attachments']),flush=True)
