#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
ART=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice01-editorial-corrections/artifacts')
BASE='b4cb930cf5adc44502db263fc4a874da07f08ec9'
TMP=Path('/private/tmp/problemarium-editorial-octave'); TMP.mkdir(parents=True,exist_ok=True)
SCRIPTS={
'diff2':('Problems/10-Differential-Equations/002-diff-eq-2/diff2sol.m',['k','m','b','wn','zeta','wd','sigma','s1','s2','t1','B','C','x','c1','c2','t','y']),
'diff3':('Problems/10-Differential-Equations/003-diff-eq-3/diff3sol.m',['t','y']),
}
commands=[]; results={}
for key,(rel,_) in SCRIPTS.items():
 for label,content in [('before',subprocess.check_output(['git','-C',str(ROOT),'show',f'{BASE}:{rel}'])),('after',(ROOT/rel).read_bytes())]:
  home=TMP/key/label; home.mkdir(parents=True,exist_ok=True)
  script=home/Path(rel).name; script.write_bytes(content)
  wrapper=home/'run_capture.m'; result=home/'result.json'
  if key=='diff2':
   capture="S.kind='diff2'; S.numeric=struct('k',k,'m',m,'b',b,'wn',wn,'zeta',zeta,'wd',wd,'sigma',sigma,'s1',[real(s1),imag(s1)],'s2',[real(s2),imag(s2)],'t1',t1,'B',B,'C',C,'x',x,'c1',c1,'c2',c2,'t',t,'y',y,'y_at_01',interp1(t,y,0.1),'dy_at_01',-sigma*(c1*exp(-sigma*0.1)*cos(wd*0.1)+c2*exp(-sigma*0.1)*sin(wd*0.1))-c1*wd*exp(-sigma*0.1)*sin(wd*0.1)+c2*wd*exp(-sigma*0.1)*cos(wd*0.1));"
  else:
   capture="S.kind='diff3'; S.numeric=struct('t',t,'y',y,'y0',1,'yp0',1,'tmin',min(t),'tmax',max(t));"
  m=f"set(0,'defaultfigurevisible','off'); graphics_toolkit('gnuplot'); run('{script.as_posix()}');\naxes_handles=findall(0,'type','axes'); titles={{}}; for ii=1:numel(axes_handles), th=get(axes_handles(ii),'title'); val=get(th,'string'); if !isempty(val), titles{{end+1}}=val; end; end; {capture} S.titles=titles; fp=fopen('{result.as_posix()}','w'); fwrite(fp,jsonencode(S),'char'); fclose(fp); close all;\n"
  wrapper.write_text(m)
  cmd=['/opt/homebrew/bin/octave','--no-gui','--quiet',str(wrapper)]
  env=os.environ.copy(); env['GNUTERM']='dumb'
  run=subprocess.run(cmd,cwd=home,env=env,text=True,capture_output=True)
  log=home/'stdout.txt'; err=home/'stderr.txt'; log.write_text(run.stdout); err.write_text(run.stderr)
  commands.append({'command':cmd,'cwd':str(home),'exit':run.returncode,'stdout':str(log),'stderr':str(err),'result':str(result)})
  if run.returncode!=0: raise RuntimeError(f'Octave failed {key}/{label}: {run.stderr[-3000:]}')
  data=json.loads(result.read_text()); results.setdefault(key,{})[label]=data
# Compare actual arrays/parameters before vs after, allowing only title strings to differ.
for key,pair in results.items():
 if pair['before']['numeric'] != pair['after']['numeric']:
  raise AssertionError(f'{key}: numerical workspace output changed')
 if pair['before']['titles']==pair['after']['titles']:
  raise AssertionError(f'{key}: expected corrected title strings')
# Independently assert planned model identities and conditions.
import math
coef=[1,10,35,50,24]
rootpoly=[1]
for r in [1,2,3,4]:
 nxt=[0]*(len(rootpoly)+1)
 for i,x in enumerate(rootpoly): nxt[i]+=x; nxt[i+1]+=r*x
 rootpoly=nxt
if coef!=rootpoly: raise AssertionError(f'characteristic polynomial differs: {rootpoly}')
nums=results['diff2']['after']['numeric']
if nums['k']!=10000 or nums['m']!=1 or nums['b']!=10 or nums['sigma']!=5 or abs(nums['wd']-math.sqrt(9975))>1e-12: raise AssertionError('diff2 parameters differ')
if abs(nums['y_at_01']+3)>1e-9 or abs(nums['dy_at_01'])>1e-8: raise AssertionError(f'diff2 conditions fail: {nums["y_at_01"]}, {nums["dy_at_01"]}')
# Distinct displayed model coefficients and derivative orders.
for rel,expected in [('Problems/03-Higher-Order-Systems/001-structure-higher/structure-higher.tex','a_4 {d^4 x\\over dt^4} + a_3 {d^3 x\\over dt^3} + a_2 {d^2 x\\over dt^2} + a_1 {d x\\over dt} + a_0'),('Problems/03-Higher-Order-Systems/002-structure-higher/structure-higher.tex','a_4 {d^4 x\\over dt^4} + a_3 {d^3 x\\over dt^3} + a_2 {d^2 x\\over dt^2} + a_1 {d x\\over dt} + a_0')]:
 text=(ROOT/rel).read_bytes().decode('cp1252')
 if expected not in text: raise AssertionError(f'corrected derivative identity missing in {rel}')
# Analytic diff3 solution y=(1+101t)e^-100t.
def y3(t): return (1+101*t)*math.exp(-100*t)
def dy3(t): return (101-100*(1+101*t))*math.exp(-100*t)
def d2y3(t): return (-200*101+10000*(1+101*t))*math.exp(-100*t)
if abs(y3(0)-1)>1e-12 or abs(dy3(0)-1)>1e-12 or abs(d2y3(0)+200*dy3(0)+10000*y3(0))>1e-9: raise AssertionError('diff3 analytic conditions/equation fail')
proof={'baseline':BASE,'tool':'/opt/homebrew/bin/octave','version':'11.3.0','interpretation':'Octave evidence only; not native MATLAB certification','commands':commands,'results':results,'checks':{'quartic_coefficients':coef,'quartic_factor_coefficients':rootpoly,'diff2_parameters_and_conditions':{'k':nums['k'],'m':nums['m'],'b':nums['b'],'sigma':nums['sigma'],'wd':nums['wd'],'y_at_0.1':nums['y_at_01'],'dy_at_0.1':nums['dy_at_01']},'diff3_analytic':{'y0':y3(0),'dy0':dy3(0),'residual_at_zero':d2y3(0)+200*dy3(0)+10000*y3(0)},'before_after_numeric_state_equal':True}}
(ART/'octave-model-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps({'model_comparisons':{k:{'before_titles':v['before']['titles'],'after_titles':v['after']['titles'],'numeric_equal':v['before']['numeric']==v['after']['numeric']} for k,v in results.items()},'checks':proof['checks'],'commands':commands},indent=2))
