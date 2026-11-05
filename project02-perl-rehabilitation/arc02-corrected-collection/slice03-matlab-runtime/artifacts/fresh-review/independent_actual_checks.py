from pathlib import Path
import json,subprocess,shutil,hashlib,sys,math
base=Path(__file__).resolve().parent;sys.path.insert(0,str(base))
import reference_models as ref
source=Path(json.loads((base/'final-candidate-location.json').read_text())['source_copy'])
out=base/'independent actual checks';out.mkdir(exist_ok=False)
def q(s):return "'"+str(s).replace("'","''")+"'"
def run(code,folder):
    script=folder/'runner.m';script.write_text(code+'\n');cmd=['/opt/homebrew/bin/octave-cli','--no-init-file','--no-site-file','--no-history','--quiet',str(script)]
    p=subprocess.run(cmd,cwd=folder,capture_output=True,timeout=120);(folder/'stdout.log').write_bytes(p.stdout);(folder/'stderr.log').write_bytes(p.stderr)
    assert p.returncode==0,(cmd,p.returncode,p.stderr[-1500:]);return {'command':cmd,'exit':p.returncode}
rows=[]
for name,path,kind in ref.CALLBACKS:
    folder=out/name;folder.mkdir();shutil.copy2(source/path,folder/Path(path).name)
    if kind=='constant-force':setup='global m k b fa; m=1;k=4;b=.4;fa=3;';x0='[0;0]';T=2
    elif kind=='free-impact':setup='global m k b; m=1;k=4;b=.4;';x0='[0;1]';T=2
    elif kind=='feedback':setup='global Itot Bm r G; Itot=2;Bm=.5;r=10;G=1.5;';x0='0';T=2
    elif kind=='viscous-incline':setup='global g alpha b m; g=9.81;alpha=10;b=.4;m=2;';x0='0';T=2
    elif kind=='quadratic-incline':setup='global g alpha ACd m; g=9.81;alpha=10;ACd=.3;m=2;';x0='0';T=2
    else:setup='global m k b fa Om; m=90.7;k=3.152e6;b=350;fa=8.90;Om=30;';x0='[0;0]';T=.2
    code=f"addpath({q(folder)}); {setup} opts=odeset('RelTol',1e-10,'AbsTol',1e-12); tt=linspace(0,{T},201)'; [t,state]=ode45(@{name},tt,{x0},opts); rhs0={name}(0,{x0}); fid=fopen({q(folder/'actual.json')},'w'); fputs(fid,jsonencode(struct('time',t,'state',state,'initial_rhs',rhs0,'version',version))); fclose(fid);"
    execution=run(code,folder);data=json.loads((folder/'actual.json').read_text());actual=data['state'];actual=[[x] for x in actual] if isinstance(actual[0],(int,float)) else actual
    assert len(data['time'])==201 and max(abs(t-T*i/200) for i,t in enumerate(data['time']))<1e-14
    expected=[]
    for t in data['time']:
        if kind=='constant-force':row=ref.oscillator(t,1,4,.4,3)[:2]
        elif kind=='free-impact':row=ref.oscillator(t,1,4,.4,0,0,1)[:2]
        elif kind=='feedback':row=[ref.cd(t)[0]]
        elif kind=='viscous-incline':row=[ref.car(t)[0]]
        elif kind=='quadratic-incline':row=[ref.quadratic_drag(t)[0]]
        else:row=ref.forced_engine(t)[:2]
        expected.append(row)
    errors=[max(abs(a[j]-e[j]) for a,e in zip(actual,expected)) for j in range(len(actual[0]))];assert max(errors)<1e-7,(name,errors)
    rows.append({'name':name,'source_path':path,'source_sha256':hashlib.sha256((source/path).read_bytes()).hexdigest(),'copied_byte_identity':(source/path).read_bytes()==(folder/Path(path).name).read_bytes(),'time_points':201,'endpoint':T,'relative_tolerance':1e-10,'absolute_tolerance':1e-12,'reference':'independent complex-modal/phasor implementation in reference_models.py','max_abs_error_per_state':errors,'initial_rhs':data['initial_rhs'],**execution})
    print(name,errors,flush=True)
# Actual unchanged script computations and plot data, compared with independently derived model roots/response.
plots=[]
paths={'tf':'Problems/12-Signals,-Transforms,-and-Transfer-Functions/011-Transfer-Function/tfsol.m','xp':'Problems/13-Controls/001-Rooftop-Antenna/xp4.m','spring':'Problems/12-Signals,-Transforms,-and-Transfer-Functions/010-spring-mass-system/springmasssol.m'}
for name,path in paths.items():
    folder=out/('plot-data-'+name);folder.mkdir();script=folder/Path(path).name;shutil.copy2(source/path,script)
    prefix=f"pkg load control; graphics_toolkit('gnuplot');set(0,'defaultfigurevisible','off');pause('off');run({q(script)}); "
    if name=='tf':suffix="figure(2); h=findobj(gca,'type','line'); tt=get(h(1),'xdata'); yy=get(h(1),'ydata'); payload=struct('time',tt,'value',yy,'num',num,'den',den);"
    elif name=='xp':suffix="figure(1);subplot(211);h=findobj(gca,'type','line');payload=struct('real',get(h(1),'xdata'),'imag',get(h(1),'ydata'),'marker',get(h(1),'marker'));"
    else:suffix="h=findobj(gca,'type','line');payload=struct('time',get(h(1),'xdata'),'value',get(h(1),'ydata'));"
    execution=run(prefix+suffix+f"fid=fopen({q(folder/'actual.json')},'w');fputs(fid,jsonencode(payload));fclose(fid);",folder)
    data=json.loads((folder/'actual.json').read_text())
    if name=='tf':
        assert data['num']==[1,110,1100,1000] and data['den']==[1,2,52,51,50]
        err=max(abs(y-ref.transfer_step(t)) for t,y in zip(data['time'],data['value']));assert err<1e-3
        row={'case':name,'points':len(data['time']),'max_abs_reference_error':err,'last_step_value':data['value'][-1],'analytical_steady_limit':20}
    elif name=='xp':
        exact=[-5-math.sqrt(15),-5+math.sqrt(15)];err=max(abs(a-b) for a,b in zip(sorted(data['real']),exact));assert err<1e-10 and max(abs(x) for x in data['imag'])<1e-10 and data['marker']=='x'
        row={'case':name,'actual_poles':data['real'],'independently_derived_poles':exact,'max_abs_reference_error':err,'marker':data['marker'],'approximate_xt_not_certified':True}
    else:
        err=max(abs(y-ref.spring_pulse(t)) for t,y in zip(data['time'],data['value']));assert err<1e-12
        row={'case':name,'points':len(data['time']),'max_abs_reference_error':err,'pulse_on':2,'pulse_off':10}
    row.update(execution);plots.append(row);print('plot-data',row,flush=True)
(out/'independent-results.json').write_text(json.dumps({'source_pin':'6ea89292546a5dc8bf4137fcce57c6aba9a8ec47','actual_fresh_callback_processes':len(rows),'callbacks':rows,'actual_plot_data_checks':plots},indent=2)+'\n')
