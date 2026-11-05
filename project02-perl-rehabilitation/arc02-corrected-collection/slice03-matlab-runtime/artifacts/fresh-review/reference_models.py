"""Independent references derived from pinned physical statements and callbacks.
Readiness preparation only: this module does not execute any candidate or solver.
Uses distinct complex modal coefficients/phasors rather than the author's sin/cos recipe.
"""
from __future__ import annotations
import cmath,math,json,hashlib
from pathlib import Path

def oscillator(t,m,k,b,force=0.0,y0=0.0,v0=0.0,t0=0.0):
    tau=t-t0
    r1=(-b+cmath.sqrt(b*b-4*m*k))/(2*m)
    r2=(-b-cmath.sqrt(b*b-4*m*k))/(2*m)
    if abs(r1-r2)<1e-14:raise ValueError('Reference is scoped to the distinct-root selected fixtures')
    equilibrium=force/k
    z0=y0-equilibrium
    c1=(v0-r2*z0)/(r1-r2);c2=z0-c1
    mode1=c1*cmath.exp(r1*tau);mode2=c2*cmath.exp(r2*tau)
    return [(equilibrium+mode1+mode2).real,(r1*mode1+r2*mode2).real,(r1*r1*mode1+r2*r2*mode2).real]

def forced_engine(t,m=90.7,k=3.152e6,b=350.0,force=8.90,omega=30.0):
    # f(t)=Im(force exp(i omega t)); particular displacement is Im(P exp(i omega t)).
    P=force/complex(k-m*omega*omega,b*omega)
    r1=(-b+cmath.sqrt(b*b-4*m*k))/(2*m);r2=(-b-cmath.sqrt(b*b-4*m*k))/(2*m)
    z0=-P.imag;w0=-(1j*omega*P).imag
    c1=(w0-r2*z0)/(r1-r2);c2=z0-c1
    particular=P*cmath.exp(1j*omega*t);h1=c1*cmath.exp(r1*t);h2=c2*cmath.exp(r2*t)
    return [particular.imag+(h1+h2).real,(1j*omega*particular).imag+(r1*h1+r2*h2).real,(-omega*omega*particular).imag+(r1*r1*h1+r2*r2*h2).real]

def first_order(t,rate,target,initial=0.0,t0=0.0):
    transient=(initial-target)*math.exp(-rate*(t-t0))
    return target+transient,-rate*transient

def car(t,m=2.0,alpha=10.0,b=0.4,initial=0.0,t0=0.0):
    acceleration=9.81*math.sin(math.radians(alpha));rate=b/m
    return first_order(t,rate,acceleration/rate,initial,t0)

def cd(t,reference=10.0,initial=0.0,t0=0.0):
    # Callback r=10 differs from the driver's entered steady speed ss=10.
    return first_order(t,(0.5+1.5)/2.0,1.5*reference/(0.5+1.5),initial,t0)

def quadratic_drag(t):
    acceleration=9.81*math.sin(math.radians(10.0));drag=0.3/2.0
    q=math.tanh(math.sqrt(acceleration*drag)*t)
    return math.sqrt(acceleration/drag)*q,acceleration*(1-q*q)

def polyval(coefficients,s):
    value=0j
    for c in coefficients:value=value*s+c
    return value

def transfer_step(t):
    poles=[complex(-.5,sign*math.sqrt(discriminant)/2) for discriminant in (3,199) for sign in (-1,1)]
    residues=[polyval([1,110,1100,1000],p)/(p*polyval([4,6,104,51],p)) for p in poles]
    return (20+sum(r*cmath.exp(p*t) for p,r in zip(poles,residues))).real

def spring_pulse(t):
    def step(tau):return oscillator(tau,1,1,1,1)[0] if tau>=0 else 0.0
    return step(t-2)-step(t-10)

CALLBACKS=[
 ('Eqblockedspringssol','Problems/04-Mechanical-Systems/005-Blocked-Springs/Eqblockedspringssol.m','constant-force'),
 ('eqpos','Problems/04-Mechanical-Systems/005-Blocked-Springs/eqpos.m','constant-force'),
 ('eqpos2','Problems/04-Mechanical-Systems/011-Crashworthiness/eqpos2.m','constant-force'),
 ('eqpossol','Problems/16-Case-Studies/027-Plate-On-Springs-Damped-6/eqpossol.m','constant-force'),
 ('Eqcrashworthinesssol','Problems/04-Mechanical-Systems/011-Crashworthiness/Eqcrashworthinesssol.m','free-impact'),
 ('EqVelFdbksol','Problems/16-Case-Studies/002-CD-Player-2/EqVelFdbksol.m','feedback'),
 ('carvisc','Problems/16-Case-Studies/006-Pinewood-Derby-3/carvisc.m','viscous-incline'),
 ('carviscsol','Problems/16-Case-Studies/006-Pinewood-Derby-3/carviscsol.m','viscous-incline'),
 ('cardragsol','Problems/16-Case-Studies/008-Pinewood-Derby-5/cardragsol.m','quadratic-incline'),
 ('EqEngStartsol','Problems/16-Case-Studies/011-Engine-Block-Vibration-3/EqEngStartsol.m','sinusoidal-engine'),
]

def prepare():
    base=Path(__file__).resolve().parent
    inputs=json.loads((base/'readiness-inputs.json').read_text());source=Path(inputs['private_exports'])/'predecessor'
    rows=[]
    for name,path,kind in CALLBACKS:
        endpoint=.2 if kind=='sinusoidal-engine' else 2.0
        times=[endpoint*i/200 for i in range(201)];states=[];residuals=[]
        for t in times:
            if kind=='constant-force':
                x,v,a=oscillator(t,1,4,.4,3);states.append([x,v]);residuals.append(a+.4*v+4*x-3)
            elif kind=='free-impact':
                x,v,a=oscillator(t,1,4,.4,0,0,1);states.append([x,v]);residuals.append(a+.4*v+4*x)
            elif kind=='feedback':
                v,a=cd(t);states.append([v]);residuals.append(a+v-7.5)
            elif kind=='viscous-incline':
                v,a=car(t);states.append([v]);residuals.append(a+.2*v-9.81*math.sin(math.radians(10)))
            elif kind=='quadratic-incline':
                v,a=quadratic_drag(t);states.append([v]);residuals.append(a+.15*v*v-9.81*math.sin(math.radians(10)))
            else:
                x,v,a=forced_engine(t);states.append([x,v]);residuals.append(90.7*a+350*v+3.152e6*x-8.9*math.sin(30*t))
        rows.append({'name':name,'path':path,'predecessor_sha256':hashlib.sha256((source/path).read_bytes()).hexdigest(),'model_family':kind,'time':times,'reference_state':states,'reference_formula_max_abs_equation_residual':max(abs(x) for x in residuals)})
    assert max(r['reference_formula_max_abs_equation_residual'] for r in rows)<1e-10
    assert max(abs(x) for x in forced_engine(0)[:2])<1e-15
    assert abs(transfer_step(0))<1e-12 and abs(transfer_step(100)-20)<1e-12
    result={'phase':'readiness derivation only; no actual candidate execution or acceptance','derivation':'complex modal coefficients from state equations, complex sinusoidal forcing phasor, exact transfer residues','predecessor':inputs['predecessor'],'callback_count':len(rows),'callbacks':rows,'xp4_exact_poles':[-5-math.sqrt(15),-5+math.sqrt(15)],'tf_step_at_zero':transfer_step(0),'tf_steady_limit':20,'shared_mass_discriminator':{'entered_m':2,'stale_m':999,'elapsed_2s_entered_velocity':car(2,m=2)[0],'elapsed_2s_stale_velocity':car(2,m=999)[0]},'interval_reference_cases':{'times':[1,1.5,2],'car_initial':1.2,'car_velocity':[car(t,initial=1.2,t0=1)[0] for t in [1,1.5,2]],'cd_initial':.4,'cd_driver_r':(2/1.5)*10,'cd_velocity':[cd(t,reference=(2/1.5)*10,initial=.4,t0=1)[0] for t in [1,1.5,2]]},'runtime_solver_not_executed':True}
    (base/'prepared-analytical-references.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Prepared independent references for',len(rows),'callbacks; largest formula residual',max(r['reference_formula_max_abs_equation_residual'] for r in rows));print('No candidate/runtime/harness executed.')
if __name__=='__main__':prepare()
