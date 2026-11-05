from pathlib import Path
import subprocess,json,hashlib,os,stat,time,datetime
base=Path(__file__).resolve().parent
source=Path(json.loads((base/'final-candidate-location.json').read_text())['source_copy'])
assert subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD']).decode().strip()=='6ea89292546a5dc8bf4137fcce57c6aba9a8ec47'
def snapshot(label):
    rows=[]
    for current,dirs,files in os.walk(source,followlinks=False):
        if Path(current)==source:dirs[:]=[x for x in dirs if x!='.git']
        for name in dirs+files:
            p=Path(current)/name;s=p.lstat();r={'path':p.relative_to(source).as_posix(),'mode':stat.S_IMODE(s.st_mode)}
            if stat.S_ISLNK(s.st_mode):r.update(type='symlink',target=os.readlink(p))
            elif stat.S_ISDIR(s.st_mode):r.update(type='directory')
            elif stat.S_ISREG(s.st_mode):r.update(type='file',bytes=s.st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
            else:r.update(type='other')
            rows.append(r)
    rows.sort(key=lambda r:r['path']);data=(json.dumps(rows,sort_keys=True,indent=2)+'\n').encode();(base/(label+'.json')).write_bytes(data)
    return {'sha256':hashlib.sha256(data).hexdigest(),'files':sum(r['type']=='file' for r in rows),'directories':sum(r['type']=='directory' for r in rows),'symlinks':sum(r['type']=='symlink' for r in rows)}
checks=[]
def run(argv,label):
    print(label,'START',flush=True);start=time.time()
    p=subprocess.run(argv,cwd=source,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=900)
    (base/(label+'.stdout')).write_bytes(p.stdout);(base/(label+'.stderr')).write_bytes(p.stderr)
    row={'argv':argv,'cwd':str(source),'exit':p.returncode,'seconds':time.time()-start,'stdout':label+'.stdout','stderr':label+'.stderr'};checks.append(row);(base/'executed-commands.json').write_text(json.dumps(checks,indent=2)+'\n')
    print(label,'EXIT',p.returncode,flush=True)
    assert p.returncode==0,row
before=snapshot('source-before-final')
run(['/opt/homebrew/bin/python3','-B','-m','unittest','-v','t.test_matlab_runtime'],'actual-boundary-tests')
after_units=snapshot('source-after-boundary');assert before==after_units
run(['/opt/homebrew/bin/python3','-B',str(source/'t/test_matlab_runtime.py'),'--source',str(source),'--output',str(base/'actual final runtime'),'--octave','/opt/homebrew/bin/octave-cli'],'actual-full-runtime')
after_full=snapshot('source-after-full-runtime');assert before==after_full
assert subprocess.check_output(['git','-C',str(source),'status','--porcelain=v1'])==b''
(base/'actual-run-summary.json').write_text(json.dumps({'source_pin':'6ea89292546a5dc8bf4137fcce57c6aba9a8ec47','started_from_clean_detached_candidate':True,'before':before,'after_units':after_units,'after_full':after_full,'source_unchanged':True,'git_clean_after':True,'commands':checks,'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+'\n')
print('Final candidate actual gates complete and full source snapshot unchanged.',flush=True)
