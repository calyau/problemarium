"""Fresh immutable final-book Linux run; only own private prefix and evidence."""
import datetime,hashlib,json,os,subprocess,tarfile,tempfile,time
from pathlib import Path
B=Path(__file__).resolve().parent;E=B/'actual-final-linux';E.mkdir(exist_ok=False)
pin='54596d103cfd380f2ce935ea4d71162b567d2ef6';repo='/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x';container='problemarium-project02-linux'
private=Path(tempfile.mkdtemp(prefix='problemarium fresh final books 54596d1 ',dir='/private/tmp'));src=private/'source with spaces';src.mkdir();archive=private/'source.tar'
with archive.open('wb') as f:subprocess.run(['git','-C',repo,'archive',pin],stdout=f,check=True)
with tarfile.open(archive) as t:t.extractall(src,filter='data')
tree=subprocess.check_output(['git','-C',repo,'ls-tree','-r','-z',pin]);bound=[]
for row in tree.split(b'\0'):
 if not row:continue
 info,path=row.split(b'\t',1);mode,typ,oid=info.decode().split();p=src/os.fsdecode(path);data=p.read_bytes();assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==oid
 assert ('100755' if p.stat().st_mode&0o111 else '100644')==mode
 bound.append({'path':os.fsdecode(path),'git_mode':mode,'oid':oid,'sha256':hashlib.sha256(data).hexdigest()})
(E/'immutable-source-binding.json').write_text(json.dumps(bound,indent=2)+'\n')
base='/workspace/fresh-book-review-54596d1-'+private.name.rsplit(' ',1)[1];csrc=base+'/source with spaces';scratch=base+'/scratch';logs=[]
subprocess.run(['docker','exec',container,'mkdir','-p',csrc,scratch],check=True)
with archive.open('rb') as f:subprocess.run(['docker','exec','-i',container,'tar','-xf','-','-C',csrc],stdin=f,check=True)
subprocess.run(['docker','exec',container,'chown','-R','65534:65534',base],check=True)
prefix=['docker','exec','--user','65534:65534','--env','texmf_casefold_search=0','--env','TMPDIR='+scratch,'--workdir',csrc,container]
snapshot_code='''import os,sys,json,hashlib,stat
from pathlib import Path
root=Path(sys.argv[1]);rows=[]
for p in sorted(root.rglob('*'),key=lambda p:os.fsencode(str(p.relative_to(root)))):
 s=p.lstat();r={'path':str(p.relative_to(root)),'mode':oct(stat.S_IMODE(s.st_mode)),'type':'symlink' if p.is_symlink() else 'dir' if p.is_dir() else 'file','mtime_ns':s.st_mtime_ns}
 if p.is_symlink():r['target']=os.readlink(p)
 elif p.is_file():r['bytes']=s.st_size;r['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
 rows.append(r)
print(json.dumps(rows,sort_keys=True))
'''
def snap(name):
 x=json.loads(subprocess.check_output(prefix+['python3','-c',snapshot_code,csrc]));(E/(name+'.json')).write_text(json.dumps(x,indent=2)+'\n');return x
def run(name,args):
 start=time.monotonic();r=subprocess.run(prefix+args,capture_output=True);(E/(name+'.stdout')).write_bytes(r.stdout);(E/(name+'.stderr')).write_bytes(r.stderr)
 result={'name':name,'argv':prefix+args,'exit':r.returncode,'seconds':round(time.monotonic()-start,4),'stdout_sha256':hashlib.sha256(r.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(r.stderr).hexdigest()};logs.append(result);print(json.dumps(result),flush=True);assert r.returncode==0,name
before=snap('source-before')
run('versions',['sh','-c','id; /usr/local/bin/perl -V:version; pdflatex --version; pdftotext -v; printf "casefold=%s\\n" "$texmf_casefold_search"; touch "$TMPDIR/CaseProbe" "$TMPDIR/caseprobe"; ls -i "$TMPDIR/CaseProbe" "$TMPDIR/caseprobe"'])
for p in sorted(src.rglob('*.pl'))+sorted((src/'lib').rglob('*.pm')):run('syntax-'+p.name,['/usr/local/bin/perl','-Ilib','-c',str(p.relative_to(src))])
run('final-suites',['/usr/local/bin/prove','-Ilib','-v','t/build.t','t/book.t'])
aftertests=snap('source-after-suites');assert before==aftertests,'source changed during tests'
for book,wrapper in [('main','Archive.pl'),('staged','ArchiveNew.pl')]:run('public-'+book,['/usr/local/bin/perl',wrapper,'--source-root',csrc,'--output',base+'/'+book+' fresh output'])
after=snap('source-after-books');assert before==after,'source changed during real builds'
for book in ['main','staged']:subprocess.run(['docker','cp',container+':'+base+'/'+book+' fresh output',str(private/book)],check=True)
meta={'reviewer':'/root/project02_arc01_review','model':'OpenAI gpt-6.1-sol/high','pin':pin,'source_paths':len(bound),'private':str(private),'host_source_export':str(src),'container':container,'container_prefix':base,'container_source':csrc,'network':'none','mounts':[],'runtime_uid':65534,'texmf_casefold_search':0,'full_source_snapshots_equal':before==aftertests==after,'snapshot_rows':len(before),'main_output':str(private/'main'),'staged_output':str(private/'staged'),'commands':logs,'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(E/'run-summary.json').write_text(json.dumps(meta,indent=2)+'\n');print(json.dumps(meta,indent=2),flush=True)
