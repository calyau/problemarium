from pathlib import Path
import json,math,sys
base=Path(__file__).resolve().parent;sys.path.insert(0,str(base))
import reference_models as ref
full=json.loads((base/'actual final runtime/test-results.json').read_text());rows=[]
for case in full['interactive_driver_results']:
    label=case['label']
    if label.startswith('invalid-'):
        assert case['rejected'] and case['identifier']=='Problemarium:InvalidDuration';continue
    times=case['t'];actual=case['state'];expected=[];bounds=None;kind=''
    if label in ['driver-blocked','duration-uint8']:
        expected=[ref.oscillator(t,1134,1e6,19930,4448)[:2] for t in times];kind='constant-force default driver'
        assert times[0]==0 and abs(times[-1]-(1 if label=='duration-uint8' else .2))<1e-12
        if label=='driver-blocked':bounds=[1e-6,3e-5]
    elif label=='driver-crash':
        expected=[ref.oscillator(t,907.2,780500,2*.1*29.33*907.2,0,0,4.470)[:2] for t in times];bounds=[5e-4,1e-2];kind='free impact default driver';assert times[0]==0 and abs(times[-1]-.5)<1e-12
    elif label=='driver-engine':
        expected=[ref.forced_engine(t)[:2] for t in times];bounds=[5e-7,5e-5];kind='forced engine default driver';assert times[0]==0 and abs(times[-1]-.2)<1e-12
    else:
        actual=[[x] for x in actual]
        nonzero=label.startswith('nonzero-');t0=1 if nonzero else 0
        assert times==([1,1.5,2] if nonzero else [0,.5,1,1.5,2])
        if label.endswith('velfdbk'):
            expected=[[ref.cd(t,reference=(2/1.5)*10,initial=.4 if nonzero else 0,t0=t0)[0]] for t in times];bounds=[1e-4];kind='actual CD entered steady speed10'
        else:
            expected=[[ref.car(t,initial=1.2 if nonzero else 0,t0=t0)[0]] for t in times];bounds=[1e-6];kind='actual incline entered mass2'
    errors=[max(abs(x[j]-y[j]) for x,y in zip(actual,expected)) for j in range(len(actual[0]))]
    peaks=[max(abs(x[j]) for x in expected) for j in range(len(expected[0]))]
    relative=[err/peak if peak else None for err,peak in zip(errors,peaks)]
    assert bounds is None or all(e<b for e,b in zip(errors,bounds)),(label,errors,bounds)
    row={'label':label,'model':kind,'actual_times':times,'reference':'independent complex-mode/phasor Python derivation','max_abs_state_error':errors,'reference_abs_peak_at_actual_times':peaks,'peak_scaled_relative_error':relative,'bounds':bounds}
    if label=='driver-carsol':
        stale=[ref.car(t,m=999)[0] for t in times];row['max_difference_from_wrong_stale_mass999']=max(abs(x[0]-y) for x,y in zip(actual,stale));assert row['max_difference_from_wrong_stale_mass999']>.1
    rows.append(row)
result={'source_pin':'6ea89292546a5dc8bf4137fcce57c6aba9a8ec47','analyzed_real_driver_cases':len(rows),'invalid_rejections_analyzed':sum(r['label'].startswith('invalid-') for r in full['interactive_driver_results']),'rows':rows,'typed_duration_limits':'duration-uint8 verifies accepted numeric type and0..1; no new default-error bound imposed outside declared0.2representative'}
(base/'independent-driver-comparison.json').write_text(json.dumps(result,indent=2)+'\n')
for r in rows:print(r['label'],r['max_abs_state_error'],r['peak_scaled_relative_error'])
