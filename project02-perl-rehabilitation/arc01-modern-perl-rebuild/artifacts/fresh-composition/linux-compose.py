#!/usr/bin/env python3
import os,sys,json,hashlib,subprocess,time
from pathlib import Path
base=Path('/workspace/fresh-composition-b4cb930-independent')
source=base/'source copy'
evidence=base/'evidence'
evidence.mkdir(exist_ok=False)
env=dict(os.environ,texmf_casefold_search='0')
commands=[]
def run(argv,name,cwd=base):
    start=time.time()
    p=subprocess.run(argv,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    (evidence/(name+'.stdout')).write_bytes(p.stdout)
    (evidence/(name+'.stderr')).write_bytes(p.stderr)
    commands.append({'argv':argv,'cwd':str(cwd),'env_overrides':{'texmf_casefold_search':'0'},'exit':p.returncode,'seconds':time.time()-start,'stdout':name+'.stdout','stderr':name+'.stderr'})
    (evidence/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
    print(name, 'exit',p.returncode,flush=True)
    if p.returncode: raise SystemExit(p.returncode)
    return p.stdout.decode('utf-8',errors='replace')
def snapshot(label):
    rows=[]
    for p in sorted(source.rglob('*')):
        rel=p.relative_to(source).as_posix()
        if p.is_symlink(): row={'path':rel,'type':'symlink','target':os.readlink(p)}
        elif p.is_dir(): row={'path':rel,'type':'directory'}
        elif p.is_file(): row={'path':rel,'type':'file','bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
        else: row={'path':rel,'type':'other'}
        rows.append(row)
    data=(json.dumps(rows,sort_keys=True,indent=2)+'\n').encode()
    (evidence/(label+'.json')).write_bytes(data)
    return {'sha256':hashlib.sha256(data).hexdigest(),'paths':len(rows),'files':sum(r['type']=='file' for r in rows),'directories':sum(r['type']=='directory' for r in rows),'symlinks':sum(r['type']=='symlink' for r in rows)}
versions={}
for name,argv in [('identity',['id']),('perl',['/usr/local/bin/perl','-V']),('pdflatex',['/usr/bin/pdflatex','--version']),('casefold',['kpsewhich','-var-value=texmf_casefold_search']),('os',['cat','/etc/os-release'])]: versions[name]=run(argv,'version-'+name)
assert os.getuid()==65534
assert versions['casefold'].strip()=='0'
probe=base/'case proof'; probe.mkdir(); (probe/'Case.txt').write_text('upper'); (probe/'case.txt').write_text('lower')
assert len(list(probe.iterdir()))==2
before=snapshot('source-before')
for name,wrapper,output in [('main','Archive.pl','main output'),('staged','ArchiveNew.pl','staged output')]:
    run(['/usr/local/bin/perl',str(source/wrapper),'--output',str(base/output),'--pdflatex','/usr/bin/pdflatex'],'compose-'+name)
    current=snapshot('source-after-'+name)
    assert current==before,(name,before,current)
    (evidence/('snapshot-'+name+'-verdict.json')).write_text(json.dumps({'unchanged':True,'before':before,'after':current},indent=2)+'\n')
    print(name,'source unchanged',flush=True)
(evidence/'run-summary.json').write_text(json.dumps({'uid':os.getuid(),'source':str(source),'snapshot':before,'case_sensitive_proof':True,'texmf_casefold_search':versions['casefold'].strip(),'actual_main_and_staged':True},indent=2)+'\n')
