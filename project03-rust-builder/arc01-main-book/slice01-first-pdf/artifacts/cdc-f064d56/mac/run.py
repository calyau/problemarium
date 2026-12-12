from pathlib import Path
import subprocess,json,os
root=Path(__file__).parent
pin='f064d5608baa88d46067a04cf62c7623bdd4c98c'
source=root/'source'
env={k:v for k,v in os.environ.items() if not k.startswith('PROBLEMARIUM_')}
env['CARGO_TARGET_DIR']=str(root/'target')
rows=[]
with (root/'gates.log').open('w') as log:
 for command in [['git','clone','--shared','--no-checkout','/Users/oubiwann/lab/calyau/problemarium',str(source)],['git','-C',str(source),'checkout','--detach',pin]]:
  result=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT);assert result.returncode==0
 commands=[('fmt',['cargo','fmt','--all','--','--check']),('check',['cargo','check','--locked','--offline','--all-targets']),('clippy',['cargo','clippy','--locked','--offline','--all-targets','--','-D','warnings']),('tests',['cargo','test','--locked','--offline']),('docs',['cargo','doc','--locked','--offline','--no-deps']),('release',['cargo','build','--locked','--offline','--release'])]
 for name,command in commands:
  gate_env=dict(env)
  if name=='docs':gate_env['RUSTDOCFLAGS']='-D warnings'
  result=subprocess.run(command,cwd=source,env=gate_env,stdout=log,stderr=subprocess.STDOUT)
  rows.append({'gate':name,'command':command,'exit':result.returncode})
  print('Mac',name,'exit',result.returncode,flush=True)
 (root/'probes').mkdir()
 for phase in ['version','pass']:
  command=['python3','/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project03-rust-builder/arc01-main-book/slice01-first-pdf/artifacts/cdc-initial-review/parent_retarget_probe.py','--binary',str(root/'target/debug/problemarium'),'--fixture-root','/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project03-rust-builder/arc01-main-book/slice01-first-pdf/artifacts/cdc-reference/source','--workdir',str(root/'probes'/phase),'--phase',phase]
  result=subprocess.run(command,env=env,stdout=log,stderr=subprocess.STDOUT)
  rows.append({'gate':'retarget-'+phase,'command':command,'exit':result.returncode})
  print('Mac retarget',phase,'exit',result.returncode,flush=True)
(root/'result.json').write_text(json.dumps({'source_pin':pin,'uid':os.getuid(),'gates':rows,'pass':all(row['exit']==0 for row in rows)},indent=2)+'\n')
print((root/'result.json').read_text(),flush=True)
