from pathlib import Path
import subprocess,os,json,sys,hashlib,tempfile
expected=sys.argv[1];out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==expected
assert not subprocess.check_output(['git','status','--porcelain'])
env={k:v for k,v in os.environ.items() if not k.startswith('PROBLEMARIUM_')};env['PATH']=env['PATH']+':/Library/TeX/texbin'
rows=[]
for name,command in [('fmt',['cargo','fmt','--all','--','--check']),('check',['cargo','check','--locked','--offline','--all-targets']),('clippy',['cargo','clippy','--locked','--offline','--all-targets','--','-D','warnings']),('tests',['cargo','test','--locked','--offline']),('docs',['cargo','doc','--locked','--offline','--no-deps']),('release',['cargo','build','--locked','--offline','--release'])]:
 print('Running independent',name,flush=True);local=dict(env)
 if name=='docs':local['RUSTDOCFLAGS']='-D warnings'
 with (out/(name+'.log')).open('wb') as log:r=subprocess.run(command,env=local,stdout=log,stderr=subprocess.STDOUT)
 rows.append({'gate':name,'command':command,'exit':r.returncode});print(name,r.returncode,flush=True)
 if r.returncode:print((out/(name+'.log')).read_text()[-5000:],flush=True)
target=Path(env.get('CARGO_TARGET_DIR','target'));binary=target/'release/problemarium'
result={'source_pin':expected,'uid':os.getuid(),'platform':sys.platform,'gates':rows,'pass':all(x['exit']==0 for x in rows),'binary_sha256':hashlib.sha256(binary.read_bytes()).hexdigest() if binary.exists() else None,'source_clean':not subprocess.check_output(['git','status','--porcelain'])}
(out/'gates.json').write_text(json.dumps(result,indent=2)+'\n');assert result['pass'],result
