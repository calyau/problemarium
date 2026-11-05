#!/usr/bin/env python3
"""CDC counted byte/mode proof, not numerical acceptance or release payload."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

REPO = Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
BASE = '80234b7dbfdb6dcdbe3cd7c6253ac44da43090ab'
PIN = sys.argv[1]
OUT = Path(sys.argv[2])


def blob(ref, name):
    return subprocess.check_output(['git', 'show', ref + ':' + name], cwd=REPO)


def replace(data, before, after):
    if data.count(before) != 1:
        raise ValueError(f'expected one exact span: {before!r}, got {data.count(before)}')
    return data.replace(before, after, 1)


expected = {}
car = 'Problems/16-Case-Studies/006-Pinewood-Derby-3/car.m'
carsol = 'Problems/16-Case-Studies/006-Pinewood-Derby-3/carsol.m'
cd = 'Problems/16-Case-Studies/002-CD-Player-2/velfdbksol.m'
raw = blob(BASE, car)
for text in [b"xlabel('Time [seconds]'", b"ylabel('Speed, [meters/second]'", b"title('Speed of car on incline'"]:
    raw = replace(raw, text + b'\n', text + b')\n')
raw = replace(raw, b"ode45('carvisc'", b'ode45(@carvisc')
expected[car] = raw
raw = replace(blob(BASE, carsol), b'global g alpha b\n', b'global g alpha b m\n')
for text in [b"b = input('Enter the value of the friction coefficient \"b\" in SI units: '", b"v0 = input('Enter the initial velocity in SI units: '"]:
    raw = replace(raw, text + b'\n', text + b')\n')
raw = replace(raw, b"ode45('carviscsol'", b'ode45(@carviscsol')
expected[carsol] = raw
raw = replace(blob(BASE, cd), b'grid\\\\\r\n', b'grid\r\n')
expected[cd] = replace(raw, b"ode45('EqVelFdbksol'", b'ode45(@EqVelFdbksol')

validation = (b"if ~(isnumeric(T) && isreal(T) && isscalar(T) && ...\r\n"
              b"        ~isnan(T) && ~isinf(T) && T > 0)\r\n"
              b"    error('Problemarium:InvalidDuration', ...\r\n"
              b"        'T must be a positive finite real numeric scalar.');\r\n"
              b"end\r\n"
              b"tspan = [0 double(T)];\r\n")
line = b"tspan = input('Enter the duration \"T\" of the desired time history, in seconds ');\r\n"
for path, oldcall, newcall in [
    ('Problems/04-Mechanical-Systems/005-Blocked-Springs/blockedspringssol.m', 'Eqblockedspringssol', 'Eqblockedspringssol'),
    ('Problems/04-Mechanical-Systems/011-Crashworthiness/crashworthinesssol.m', 'Eqcrashworthinesssol.m', 'Eqcrashworthinesssol'),
    ('Problems/16-Case-Studies/011-Engine-Block-Vibration-3/engstartsol.m', 'EqEngStartsol', 'EqEngStartsol'),
]:
    raw = replace(blob(BASE, path), line, line.replace(b'tspan =', b'T =', 1) + validation)
    raw = replace(raw, ("ode45('" + oldcall + "'").encode(), ('ode45(@' + newcall).encode())
    if newcall == 'EqEngStartsol':
        raw = replace(raw, b'\\end{verbatim}', b'')
    expected[path] = raw
path = 'Problems/16-Case-Studies/011-Engine-Block-Vibration-3/EqEngStartsol.m'
expected[path] = replace(blob(BASE, path), b'\\end{verbatim}', b'')
for path in ['Problems/12-Signals,-Transforms,-and-Transfer-Functions/010-spring-mass-system/springmasssol.m',
             'Old and Unused Files/Problem-Set-6/xoldprobs/022-spring-mass-system/springmasssol.m']:
    expected[path] = replace(blob(BASE, path), b'end plot(t,X)\r\n', b'end\r\nplot(t,X)\r\n')
for path in ['Problems/12-Signals,-Transforms,-and-Transfer-Functions/011-Transfer-Function/tfsol.m',
             'Old and Unused Files/Problem-Set-6/xoldprobs/033-Transfer-Function/tfsol.m']:
    expected[path] = replace(blob(BASE, path), b'step(num,den)', b'step(tf(num,den))')
path = 'Problems/13-Controls/001-Rooftop-Antenna/xp4.m'
expected[path] = replace(blob(BASE, path), b"plot(real(s),imag(s),'X')", b"plot(real(s),imag(s),'x')")

copy_names = {'car.m', 'carsol.m', 'velfdbksol.m', 'blockedspringssol.m',
              'crashworthinesssol.m', 'EqEngStartsol.m', 'engstartsol.m'}
for path, data in list(expected.items()):
    if path.startswith('Problems/') and Path(path).name in copy_names:
        copy = 'archive/Auxfiles/' + Path(path).name
        if blob(BASE, copy) != blob(BASE, path):
            raise ValueError('baseline canonical/copy mismatch: ' + copy)
        expected[copy] = data

rows = []
for name, wanted in expected.items():
    before, actual = blob(BASE, name), blob(PIN, name)
    before_mode = subprocess.check_output(['git', 'ls-tree', BASE, '--', name], cwd=REPO).split()[0]
    after_mode = subprocess.check_output(['git', 'ls-tree', PIN, '--', name], cwd=REPO).split()[0]
    rows.append({'path': name, 'matches_only_assigned_byte_spans': actual == wanted,
                 'original_git_mode_preserved': before_mode == after_mode,
                 'before_sha256': hashlib.sha256(before).hexdigest(),
                 'actual_sha256': hashlib.sha256(actual).hexdigest(),
                 'expected_sha256': hashlib.sha256(wanted).hexdigest(),
                 'before_crlf': before.count(b'\r\n'), 'after_crlf': actual.count(b'\r\n'),
                 'before_bare_lf': before.count(b'\n') - before.count(b'\r\n'),
                 'after_bare_lf': actual.count(b'\n') - actual.count(b'\r\n')})
report = {'baseline': BASE, 'candidate': PIN, 'teaching_paths': len(rows),
          'all_pass': len(rows) == 19 and all(r['matches_only_assigned_byte_spans'] and r['original_git_mode_preserved'] for r in rows),
          'rows': rows, 'limits': 'Exact permitted byte spans/modes only; numerical output acceptance is separately reviewed by a fresh approved CDC.'}
OUT.write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps({'candidate': PIN, 'paths': len(rows), 'all_pass': report['all_pass'],
                  'mismatches': [r['path'] for r in rows if not r['matches_only_assigned_byte_spans']]}))
raise SystemExit(0 if report['all_pass'] else 1)
