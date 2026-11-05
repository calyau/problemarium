"""Actual post-removal public composition; no unrelated suite/model reruns."""
import datetime,hashlib,json,subprocess,time
from pathlib import Path
B=Path(__file__).resolve().parent;meta=json.loads((B/'private-export.json').read_text());private=Path(meta['private']);container='problemarium-project02-linux';base='/workspace/fresh-arc3-4b51208-'+private.name.rsplit(' ',1)[1];csrc=base+'/source with spaces';scratch=base+'/scratch';E=B/'linux';E.mkdir(exist_ok=False)
subprocess.run(['docker','exec',container,'mkdir','-p',csrc,scratch],check=True)
with Path(meta['tar']).open('rb') as f:subprocess.run(['docker','exec','-i',container,'tar','-xf','-','-C',csrc],stdin=f,check=True)
subprocess.run(['docker','exec',container,'chown','-R','65534:65534',base],check=True)
prefix=['docker','exec','--user','65534:65534','--env','texmf_casefold_search=0','--env','TMPDIR='+scratch,'--workdir',csrc,container];code=json.loads((B/'snapshot-helper.json').read_text())['code'];commands=[]
def snapshot(name):
 rows=json.loads(subprocess.check_output(prefix+['python3','-c',code,csrc]));(E/(name+'.json')).write_text(json.dumps(rows,indent=2)+'\n');return rows
def run(name,args):
 start=time.monotonic();r=subprocess.run(prefix+args,capture_output=True);(E/(name+'.stdout')).write_bytes(r.stdout);(E/(name+'.stderr')).write_bytes(r.stderr);commands.append({'name':name,'argv':prefix+args,'exit':r.returncode,'seconds':round(time.monotonic()-start,4),'stdout_sha256':hashlib.sha256(r.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(r.stderr).hexdigest()});print(name,r.returncode,flush=True);assert r.returncode==0,name
before=snapshot('source-before');run('versions',['sh','-c','id; /usr/local/bin/perl -V:version; pdflatex --version; printf "casefold=%s\\n" "$texmf_casefold_search"; touch "$TMPDIR/CaseProbe" "$TMPDIR/caseprobe"; ls -i "$TMPDIR/CaseProbe" "$TMPDIR/caseprobe"'])
for book,wrapper in [('main','Archive.pl'),('staged','ArchiveNew.pl')]:run('public-'+book,['/usr/local/bin/perl',wrapper,'--source-root',csrc,'--output',base+'/'+book+' verification output'])
after=snapshot('source-after');assert before==after
for book in ['main','staged']:subprocess.run(['docker','cp',container+':'+base+'/'+book+' verification output',str(private/book)],check=True)
report={'reviewer':'/root/project02_arc01_review','approved_model':'OpenAI gpt-6.1-sol/high','pin':meta['pin'],'baseline':'692659383ed977a87129d379873342c839b4c1fe','container':container,'container_prefix':base,'container_source':csrc,'network':'none','mounts':[],'uid':65534,'casefold':0,'private':str(private),'source_export':meta['source'],'main_output':str(private/'main'),'staged_output':str(private/'staged'),'source_entries':len(before),'source_files':sum(r['type']=='file' for r in before),'source_directories':sum(r['type']=='dir' for r in before),'all_source_snapshots_equal':True,'commands':commands,'unrelated_tests_parser_numerical_reruns':0,'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()};(E/'run-summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='commands'},indent=2),flush=True)
