import os,json,subprocess
from pathlib import Path
assert os.getuid()==1000
rows=[]
commands=[('fmt',['cargo','fmt','--all','--','--check']),('check',['cargo','check','--locked','--offline','--all-targets']),('clippy',['cargo','clippy','--locked','--offline','--all-targets','--','-D','warnings']),('tests',['cargo','test','--locked','--offline']),('docs',['cargo','doc','--locked','--offline','--no-deps'])]
commands.append(('release',['cargo','build','--locked','--offline','--release']))
for name,command in commands:
 print('Running',name,flush=True)
 env=dict(os.environ)
 if name=='docs':env['RUSTDOCFLAGS']='-D warnings'
 result=subprocess.run(command,env=env)
 rows.append({'gate':name,'command':command,'exit':result.returncode})
for phase in ['version','pass']:
 command=['python3','/control/parent_retarget_probe.py','--binary','/tmp/target/debug/problemarium','--fixture-root','/fixtures','--workdir','/tmp/probes/'+phase,'--phase',phase]
 print('Running independent retarget',phase,flush=True)
 result=subprocess.run(command)
 rows.append({'gate':'retarget-'+phase,'command':command,'exit':result.returncode})
Path('/tmp/gates.json').write_text(json.dumps({'source_pin':'2e5ec8302601301f284b063b1b8bdd6da52399bb','uid':os.getuid(),'gates':rows,'pass':all(r['exit']==0 for r in rows)},indent=2)+'\n')
print('GATE_RESULTS',json.dumps(rows),flush=True)
