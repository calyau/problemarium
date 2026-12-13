from pathlib import Path
import subprocess,sys,json,hashlib,os,re,platform
source=Path(sys.argv[1]);evidence=Path(sys.argv[2]);pin=sys.argv[3];evidence.mkdir(parents=True,exist_ok=False)
env=os.environ.copy()
for key in list(env):
 if key.startswith('PROBLEMARIUM_'):env.pop(key)
if Path('/Library/TeX/texbin').is_dir():env['PATH']='/Library/TeX/texbin:'+str(Path('/Users/oubiwann/.cargo/bin'))+':'+env['PATH']
env['RUSTDOCFLAGS']='-D warnings';env['CARGO_NET_OFFLINE']='true'
def git(*args):return subprocess.check_output(['git',*args],cwd=source,env=env,text=True).strip()
assert git('rev-parse','HEAD')==pin
assert git('status','--porcelain')==''
(evidence/'case-a').write_text('lower');(evidence/'case-A').write_text('upper');case_sensitive=(evidence/'case-a').read_text()=='lower' and(evidence/'case-A').read_text()=='upper'
if sys.platform.startswith('linux'):assert case_sensitive and os.getuid()!=0
versions={}
for name,args in [('rustc',['--version']),('cargo',['--version']),('pdflatex',['--version']),('pdfinfo',['-v'])]:
 q=subprocess.run([name,*args],cwd=source,env=env,capture_output=True,text=True);assert q.returncode==0;versions[name]=(q.stdout+q.stderr).splitlines()[0]
report={'source_pin':pin,'platform':platform.platform(),'uid':os.getuid(),'case_sensitive_fs':case_sensitive,'versions':versions,'gates':[],'pass':False}
commands=[('fmt',['cargo','fmt','--all','--','--check']),('check',['cargo','check','--locked','--offline','--all-targets']),('clippy',['cargo','clippy','--locked','--offline','--all-targets','--','-D','warnings']),('tests',['cargo','test','--locked','--offline']),('docs',['cargo','doc','--locked','--offline','--no-deps']),('release',['cargo','build','--locked','--offline','--release'])]
for name,command in commands:
 with(evidence/(name+'.log')).open('wb') as log:q=subprocess.run(command,cwd=source,env=env,stdout=log,stderr=subprocess.STDOUT)
 result={'gate':name,'command':command,'exit':q.returncode};report['gates'].append(result);(evidence/'gates.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(result),flush=True);assert q.returncode==0,(name,'see retained log')
 if name=='tests':
  summaries=[dict(zip(['passed','failed','ignored'],map(int,m))) for m in re.findall(r'test result: ok\. (\d+) passed; (\d+) failed; (\d+) ignored;', (evidence/'tests.log').read_text())];assert summaries and all(x['failed']==0 and x['ignored']==0 for x in summaries);report['test_summaries']=summaries;report['tests_passed']=sum(x['passed'] for x in summaries)
report['source_clean']=git('status','--porcelain')=='';assert report['source_clean'];report['binary_sha256']=hashlib.sha256((source/'target/release/problemarium').read_bytes()).hexdigest();report['pass']=True;(evidence/'gates.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'pass':True,'tests_passed':report['tests_passed'],'binary_sha256':report['binary_sha256']}),flush=True)
