from pathlib import Path
import json,hashlib,subprocess,stat
base=Path(__file__).resolve().parent;sl=base.parent.parent;source=Path(json.loads((base/'final-candidate-location.json').read_text())['source_copy'])
before='80234b7dbfdb6dcdbe3cd7c6253ac44da43090ab';pin='6ea89292546a5dc8bf4137fcce57c6aba9a8ec47'
def git(*args):return subprocess.check_output(['git','-C',str(source),*args])
def replacement(data,a,b,count=1):
 assert data.count(a)==count,(a,data.count(a),count)
 return data.replace(a,b)
def expected(raw,name):
 if name in ['car.m','carsol.m','velfdbksol.m']:
  cb={'car.m':'carvisc','carsol.m':'carviscsol','velfdbksol.m':'EqVelFdbksol'}[name]
  raw=replacement(raw,("ode45('"+cb+"',").encode(),('ode45(@'+cb+',').encode())
 if name=='car.m':
  for s in ["xlabel('Time [seconds]'","ylabel('Speed, [meters/second]'","title('Speed of car on incline'"]:
   raw=replacement(raw,s.encode()+b'\n',s.encode()+b')\n')
 elif name=='carsol.m':
  raw=replacement(raw,b'global g alpha b\n',b'global g alpha b m\n')
  for s in ["b = input('Enter the value of the friction coefficient \"b\" in SI units: '","v0 = input('Enter the initial velocity in SI units: '"]:
   raw=replacement(raw,s.encode()+b'\n',s.encode()+b')\n')
 elif name=='velfdbksol.m':raw=replacement(raw,b'grid\\\\\r\n',b'grid\r\n')
 elif name=='springmasssol.m':raw=replacement(raw,b'end plot(t,X)',b'end\r\nplot(t,X)')
 elif name=='tfsol.m':raw=replacement(raw,b'step(num,den)',b'step(tf(num,den))')
 elif name=='xp4.m':raw=replacement(raw,b"plot(real(s),imag(s),'X')",b"plot(real(s),imag(s),'x')")
 if name in ['EqEngStartsol.m','engstartsol.m']:raw=replacement(raw,b'\\end{verbatim}',b'')
 if name in ['blockedspringssol.m','crashworthinesssol.m','engstartsol.m']:
  old=b'tspan = input(\'Enter the duration "T" of the desired time history, in seconds \');\r\n'
  new=b'T = input(\'Enter the duration "T" of the desired time history, in seconds \');\r\n'+b"if ~(isnumeric(T) && isreal(T) && isscalar(T) && ...\r\n        ~isnan(T) && ~isinf(T) && T > 0)\r\n    error('Problemarium:InvalidDuration', ...\r\n        'T must be a positive finite real numeric scalar.');\r\nend\r\ntspan = [0 double(T)];\r\n"
  raw=replacement(raw,old,new)
  cb={'blockedspringssol.m':('Eqblockedspringssol','Eqblockedspringssol'),'crashworthinesssol.m':('Eqcrashworthinesssol.m','Eqcrashworthinesssol'),'engstartsol.m':('EqEngStartsol','EqEngStartsol')}[name]
  raw=replacement(raw,("ode45('"+cb[0]+"',").encode(),('ode45(@'+cb[1]+',').encode())
 return raw
mapping=json.loads((sl/'artifacts/source-copy-map.json').read_text());rows=[]
for row in mapping['rows']:
 path=row['path'];raw=git('show',before+':'+path);actual=git('show',pin+':'+path);want=expected(raw,Path(path).name);assert actual==want,path
 oldmode=git('ls-tree',before,'--',path).split()[0].decode();mode=git('ls-tree',pin,'--',path).split()[0].decode();assert mode==oldmode
 rows.append({'path':path,'exact_authorized_bytes':True,'git_mode':mode,'old_sha256':hashlib.sha256(raw).hexdigest(),'new_sha256':hashlib.sha256(actual).hexdigest()})
entries={}
for row in git('ls-tree','-r','-z',pin).split(b'\0'):
 if not row:continue
 head,path=row.split(b'\t',1);mode,kind,oid=head.split();assert kind==b'blob';entries[path.decode('utf-8','surrogateescape')]=(mode.decode(),oid.decode())
assert len(entries)==1874
for path,(mode,oid) in entries.items():
 data=(source/path).read_bytes();actualoid=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest();assert actualoid==oid,path
 assert stat.S_IMODE((source/path).stat().st_mode)==int(mode,8)&0o777,path
# Reconcile actual doer precommit-run witness with exact committed Git payloads.
identity=json.loads((sl/'artifacts/iteration01-final-sealed-run/source-identity.json').read_text());assert len(identity)==len(entries) and {r['path'] for r in identity}==set(entries)
for r in identity:
 data=(source/r['path']).read_bytes();assert r['sha256']==hashlib.sha256(data).hexdigest() and r['mode']==stat.S_IMODE((source/r['path']).stat().st_mode),r['path']
protected=['docs/provenance/archive-manifest.json','.mailmap','LICENSE','docs/changes/2026-11-04-editorial-corrections.md','Problems/10-Differential-Equations/001-diff-eq-1/diff-eq-1-solution.tex']
for path in protected:assert git('show',before+':'+path)==git('show',pin+':'+path)
assert git('diff','--name-only',before,pin,'--','*.tex','*.pdf')==b''
assert git('rev-parse','1.0.0^{}').decode().strip()=='24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0'
assert git('status','--porcelain=v1')==b''
result={'source_pin':pin,'predecessor':before,'exact_authorized_teaching_paths':rows,'exported_working_bytes_and_modes_match_git':len(entries),'doer_precommit_manifest_matches_final_git_rows':len(identity),'doer_chronology':'actual full run preceded commit6ea; manifest equivalence checked, not relabeled as postcommit','protected_paths_unchanged':protected,'all_tex_pdf_bytes_unchanged':True,'tag_peeled_unchanged':True,'isolated_source_git_clean':True}
(base/'independent-source-preservation.json').write_text(json.dumps(result,indent=2)+'\n')
(base/'actual-maintenance-commits.txt').write_bytes(git('show','-s','--format=fuller','63230ff7facf42b03d7043b3fcbf0a674f67740c','d8c633c404e0c8afeeea88787246f6d29c8d36ac',pin))
print('All19exact teaching transforms/modes and1874actual candidate Git blobs verified; doer1874precommit manifest matches final pin; protected source/report bytes unchanged.')
