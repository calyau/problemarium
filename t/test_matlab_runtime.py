#!/usr/bin/env python3
"""Run the MATLAB/Octave slice checks against private copies of tracked source.

Uses only the Python standard library and the installed Octave runtime. No
tracked .m file is executed or written in place.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest
import zipfile

DURATION_DRIVERS = {
    "blocked": {
        "path": "Problems/04-Mechanical-Systems/005-Blocked-Springs/blockedspringssol.m",
        "callback": "Problems/04-Mechanical-Systems/005-Blocked-Springs/Eqblockedspringssol.m",
        "setup": "k=1e6",
        "inputs": ["1e6"],
        "T": 0.2,
        "bounds": (1e-6, 3e-5),
    },
    "crash": {
        "path": "Problems/04-Mechanical-Systems/011-Crashworthiness/crashworthinesssol.m",
        "callback": "Problems/04-Mechanical-Systems/011-Crashworthiness/Eqcrashworthinesssol.m",
        "setup": "zeta=0.1",
        "inputs": ["0.1"],
        "T": 0.5,
        "bounds": (5e-4, 1e-2),
    },
    "engine": {
        "path": "Problems/16-Case-Studies/011-Engine-Block-Vibration-3/engstartsol.m",
        "callback": "Problems/16-Case-Studies/011-Engine-Block-Vibration-3/EqEngStartsol.m",
        "setup": "Om=30",
        "inputs": ["30"],
        "T": 0.2,
        "bounds": (5e-7, 5e-5),
    },
}

INTERVAL_DRIVERS = {
    "car": {
        "path": "Problems/16-Case-Studies/006-Pinewood-Derby-3/car.m",
        "callback": "Problems/16-Case-Studies/006-Pinewood-Derby-3/carvisc.m",
        "inputs": ["2", "10", "0.4", "0", "[0,0.5,1,1.5,2]"],
        "kind": "car",
    },
    "carsol": {
        "path": "Problems/16-Case-Studies/006-Pinewood-Derby-3/carsol.m",
        "callback": "Problems/16-Case-Studies/006-Pinewood-Derby-3/carviscsol.m",
        "inputs": ["2", "10", "0.4", "0", "[0,0.5,1,1.5,2]"],
        "kind": "car",
        "stale_global": True,
    },
    "velfdbk": {
        "path": "Problems/16-Case-Studies/002-CD-Player-2/velfdbksol.m",
        "callback": "Problems/16-Case-Studies/002-CD-Player-2/EqVelFdbksol.m",
        "inputs": ["2", "0.5", "10", "1.5", "0", "[0,0.5,1,1.5,2]"],
        "kind": "cd",
    },
}


def quote(value: str | Path) -> str:
    return "'" + str(value).replace("'", "''") + "'"


def run(cmd: list[str], *, cwd: Path, stdin: str | None = None,
        timeout: int = 120, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, input=stdin, capture_output=True,
                          text=True, errors="replace", timeout=timeout,
                          env=env or os.environ.copy())


def tracked_paths(source: Path) -> list[str]:
    raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=source)
    return [p.decode("utf-8", "surrogateescape") for p in raw.split(b"\0") if p]


def _stat_or_missing(path: Path, *, label: str):
    try:
        return path.stat()
    except FileNotFoundError:
        return None
    except OSError as exc:
        raise ValueError(f"cannot stat {label} path {path}: {exc}") from exc


def validate_workspace(source_arg: Path, output_arg: Path) -> tuple[Path, Path]:
    """Resolve source/output and reject physical output ancestry inside source."""
    try:
        source = source_arg.expanduser().resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        raise ValueError(f"source must resolve to an existing directory: {exc}") from exc
    try:
        source_stat = source.stat()
    except OSError as exc:
        raise ValueError(f"cannot stat resolved source directory {source}: {exc}") from exc
    if not stat.S_ISDIR(source_stat.st_mode):
        raise ValueError(f"source must resolve to an existing directory: {source}")

    try:
        output = output_arg.expanduser().resolve(strict=False)
    except (OSError, RuntimeError) as exc:
        raise ValueError(f"cannot resolve output path: {exc}") from exc

    # Walk upward from the resolved candidate until the nearest existing
    # directory is found. A missing output may have several missing parents.
    ancestor = output
    while True:
        ancestor_stat = _stat_or_missing(ancestor, label="output ancestor")
        if ancestor_stat is not None and stat.S_ISDIR(ancestor_stat.st_mode):
            break
        parent = ancestor.parent
        if parent == ancestor:
            raise ValueError(f"cannot find an existing directory ancestor for output: {output}")
        ancestor = parent

    source_identity = (source_stat.st_dev, source_stat.st_ino)
    current = ancestor
    while True:
        current_stat = _stat_or_missing(current, label="output ancestry")
        if current_stat is None or not stat.S_ISDIR(current_stat.st_mode):
            raise ValueError(f"cannot verify output ancestry at directory: {current}")
        if (current_stat.st_dev, current_stat.st_ino) == source_identity:
            raise ValueError(f"output must be outside selected source tree: {output}")
        parent = current.parent
        if parent == current:
            break
        current = parent

    output_stat = _stat_or_missing(output, label="output")
    if output_stat is not None and not stat.S_ISDIR(output_stat.st_mode):
        raise ValueError(f"output must be a directory: {output}")
    return source, output


def snapshot_inputs(source: Path, scratch: Path, paths: list[str]) -> list[dict]:
    records = []
    for name in paths:
        src = source / name
        if not src.is_file():
            continue
        dst = scratch / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        data = src.read_bytes()
        records.append({"path": name, "sha256": hashlib.sha256(data).hexdigest(),
                        "size": len(data), "mode": src.stat().st_mode & 0o777,
                        "scratch": str(dst)})
    return records


def octave_parse(octave: str, records: list[dict], out: Path) -> list[dict]:
    manifest = out / "parse-inputs.json"
    manifest.write_text(json.dumps(records, ensure_ascii=True), encoding="utf-8")
    result_path = out / "parse-results.json"
    code = f"""items=jsondecode(fileread({quote(manifest)}));
results=struct('path',cell(1,numel(items)),'ok',cell(1,numel(items)), ...
 'identifier',cell(1,numel(items)),'message',cell(1,numel(items)));
for i=1:numel(items)
 try
  __parse_file__(items(i).scratch,false);
  results(i)=struct('path',items(i).path,'ok',true,'identifier','','message','');
 catch err
  results(i)=struct('path',items(i).path,'ok',false,'identifier',err.identifier,'message',err.message);
 end
end
fid=fopen({quote(result_path)},'w');fputs(fid,jsonencode(results));fclose(fid);
fprintf('OCTAVE_VERSION=%s\\n',version);"""
    script = out / "parse_all.m"
    script.write_text(code, encoding="utf-8")
    result = run([octave, "--no-init-file", "--no-site-file", "--no-history",
                  "--quiet", str(script)], cwd=out, timeout=180)
    (out / "parse-console.txt").write_text(result.stdout + result.stderr, encoding="utf-8")
    if result.returncode:
        raise RuntimeError(f"Octave parser process failed ({result.returncode}):\n{result.stdout}\n{result.stderr}")
    decoded = json.loads(result_path.read_text(encoding="utf-8"))
    return decoded if isinstance(decoded, list) else [decoded]


def execute_noninteractive(octave: str, record: dict, out: Path) -> dict:
    index = record["index"]
    case = out / "eligible-runs" / f"{index:03d}"
    case.mkdir(parents=True)
    source_file = Path(record["scratch"])
    (case / "figure_setup.m").write_text(
        "function figure_setup(h,evt)\n  graphics_toolkit(h,'gnuplot');\nend\n",
        encoding="utf-8")
    code = (f"addpath({quote(case)}); pkg load control; graphics_toolkit('gnuplot'); "
            "set(0,'defaultfigurevisible','off'); pause('off'); "
            "set(0,'defaultfigurecreatefcn',@figure_setup); "
            f"cd({quote(source_file.parent)}); "
            f"try; run({quote(source_file)}); drawnow; "
            "fprintf('PROBLEMARIUM_RUN_OK\\n'); "
            "catch err; fprintf(2,'PROBLEMARIUM_RUN_FAIL: %s\\n',err.message); exit(1); end;")
    proc = run([octave, "--no-init-file", "--no-site-file", "--no-history",
                "--quiet", "--eval", code], cwd=case, timeout=45,
               env={**os.environ, "GNUTERM": "pngcairo"})
    log = proc.stdout + proc.stderr
    (case / "console.txt").write_text(log, encoding="utf-8")
    return {"path": record["path"], "returncode": proc.returncode,
            "completed": proc.returncode == 0 and "PROBLEMARIUM_RUN_OK" in proc.stdout,
            "log": str(case / "console.txt")}


def octave_driver(octave: str, scratch: Path, output: Path, driver: dict,
                  inputs: list[str], label: str, *, invalid: bool = False,
                  duration_value: str | None = None, nonzero_interval: bool = False) -> dict:
    case = output / "drivers" / label
    case.mkdir(parents=True, exist_ok=False)
    driver_src = scratch / driver["path"]
    callback_src = scratch / driver["callback"]
    shutil.copy2(driver_src, case / driver_src.name)
    shutil.copy2(callback_src, case / callback_src.name)
    spy_dir = case / "spy"
    if invalid:
        spy_dir.mkdir()
        (spy_dir / "ode45.m").write_text(
            "function varargout=ode45(varargin)\n"
            "fid=fopen('ode45-called','w');fputs(fid,'called');fclose(fid);\n"
            "error('Problemarium:UnexpectedOde45','ode45 spy was reached');\nend\n", encoding="utf-8")
    script = case / "runner.m"
    result_file = case / "result.json"
    code = [f"cd({quote(case)});",
            "graphics_toolkit('gnuplot'); set(0,'defaultfigurevisible','off'); pause('off');"]
    if invalid:
        code.insert(0, f"addpath({quote(spy_dir)},'-begin');")
    if driver.get("stale_global"):
        code += ["global g alpha b m; g=9.81; m=999;"]
    if invalid:
        code += ["try;", f"run({quote(case / driver_src.name)});",
                 "catch err; caught=err.identifier; msg=err.message; end;",
                 "if ~exist('caught','var') || ~strcmp(caught,'Problemarium:InvalidDuration'); error('Harness:WrongRejection','wrong error id/message'); end;",
                 "if exist('ode45-called','file'); error('Harness:IntegratedBeforeReject','ode45 called before reject'); end;",
                 f"fid=fopen({quote(result_file)},'w');fputs(fid,jsonencode(struct('rejected',true,'identifier',caught,'message',msg)));fclose(fid);"]
    else:
        code += [f"run({quote(case / driver_src.name)});"]
        if driver.get("stale_global"):
            code += ["global g alpha b m; assert(m==2);"]
        if nonzero_interval:
            if driver.get("kind") == "cd":
                code += ["expected=10+(0.4-10).*exp(-((0.5+1.5)/2).*(t-1)); assert(numel(t)==3 && max(abs(t-[1;1.5;2]))<1e-12); assert(max(abs(v-expected))<1e-4);"]
            else:
                code += ["vss=9.81*sin(10*pi/180)/(0.4/2); expected=vss+(1.2-vss).*exp(-(0.4/2).*(t-1)); assert(numel(t)==3 && max(abs(t-[1;1.5;2]))<1e-12); assert(max(abs(v-expected))<1e-6);"]
        elif driver.get("kind") == "car":
            code += ["expected=(9.81*sin(10*pi/180)/(0.4/2))*(1-exp(-(0.4/2).*t)); assert(numel(t)==5 && max(abs(t-[0;.5;1;1.5;2]))<1e-12); assert(max(abs(v-expected))<1e-6);"]
        elif driver.get("kind") == "cd":
            code += ["expected=10*(1-exp(-((0.5+1.5)/2).*t)); assert(numel(t)==5 && max(abs(t-[0;.5;1;1.5;2]))<1e-12); assert(max(abs(v-expected))<1e-4);"]
        else:
            code += ["assert(abs(t(1))<1e-14 && abs(t(end)-T)<1e-12 && rows(X)==numel(t) && columns(X)==2); assert(all(isfinite(X(:))) && norm(X(end,:)-X(1,:))>0);"]
            if label.startswith("driver-blocked"):
                code += ["global m k b fa; sigma=b/(2*m); wd=sqrt(k/m-sigma^2); xe=fa/k*(1-exp(-sigma*t).*(cos(wd*t)+sigma/wd*sin(wd*t))); ve=fa/(m*wd)*exp(-sigma*t).*sin(wd*t); err=max(abs(X-[xe,ve]),[],1); assert(err(1)<1e-6 && err(2)<3e-5);"]
            elif label.startswith("driver-crash"):
                code += ["global m k b; sigma=b/(2*m); wd=sqrt(k/m-sigma^2); xe=exp(-sigma*t).*(0*cos(wd*t)+(4.470/wd)*sin(wd*t)); ve=exp(-sigma*t).*(4.470*cos(wd*t)-(sigma*4.470/wd)*sin(wd*t)); err=max(abs(X-[xe,ve]),[],1); assert(err(1)<5e-4 && err(2)<1e-2);"]
            elif label.startswith("driver-engine"):
                code += ["global m k b fa Om; sigma=b/(2*m); wd=sqrt(k/m-sigma^2); D=k-m*Om^2; E=b*Om; A=fa*D/(D^2+E^2); B=-fa*E/(D^2+E^2); C=-B; S=(sigma*C-A*Om)/wd; xe=A*sin(Om*t)+B*cos(Om*t)+exp(-sigma*t).*(C*cos(wd*t)+S*sin(wd*t)); ve=A*Om*cos(Om*t)-B*Om*sin(Om*t)+exp(-sigma*t).*((-sigma*C+wd*S).*cos(wd*t)+(-sigma*S-wd*C).*sin(wd*t)); err=max(abs(X-[xe,ve]),[],1); assert(err(1)<5e-7 && err(2)<5e-5);"]
        code += ["figs=findall(0,'type','figure'); for j=1:numel(figs); graphics_toolkit(figs(j),'gnuplot'); print(figs(j),sprintf('plot-%02d.png',j),'-dpng'); end;",
                 f"if exist('X','var'); state=X; else; state=v; end; if exist('err','var'); max_error=err; elseif exist('expected','var'); max_error=max(abs(state-expected)); else; max_error=[]; end; fid=fopen({quote(result_file)},'w'); fputs(fid,jsonencode(struct('t',t,'state',state,'max_error',max_error,'figure_count',numel(figs)))); fclose(fid);"]
    script.write_text("\n".join(code) + "\n", encoding="utf-8")
    stdin_lines = inputs[:]
    if duration_value is not None:
        stdin_lines.append(duration_value)
    if nonzero_interval:
        if driver.get("kind") == "car":
            stdin_lines = ["2", "10", "0.4", "1.2", "[1,1.5,2]"]
        else:
            stdin_lines = ["2", "0.5", "10", "1.5", "0.4", "[1,1.5,2]"]
    proc = run([octave, "--no-init-file", "--no-site-file", "--no-history", "--quiet", str(script)],
               cwd=case, stdin="\n".join(stdin_lines) + "\n", timeout=45,
               env={**os.environ, "GNUTERM": "pngcairo"})
    log = proc.stdout + proc.stderr
    (case / "console.txt").write_text(log, encoding="utf-8")
    if proc.returncode or not result_file.exists():
        return {"label": label, "returncode": proc.returncode, "passed": False,
                "log": str(case / "console.txt"), "tail": log[-2000:]}
    result = json.loads(result_file.read_text(encoding="utf-8"))
    result.update({"label": label, "returncode": proc.returncode, "passed": True,
                   "log": str(case / "console.txt"),
                   "plots": [str(p) for p in sorted(case.glob("plot-*.png"))]})
    return result


def run_callback_checks(octave: str, scratch: Path, out: Path) -> dict:
    script = out / "callback-checks.m"
    result_file = out / "callback-results.json"
    folders = [
        "Problems/04-Mechanical-Systems/005-Blocked-Springs",
        "Problems/04-Mechanical-Systems/005-Blocked-Springs",
        "Problems/04-Mechanical-Systems/011-Crashworthiness",
        "Problems/16-Case-Studies/027-Plate-On-Springs-Damped-6",
        "Problems/04-Mechanical-Systems/011-Crashworthiness",
        "Problems/16-Case-Studies/002-CD-Player-2",
        "Problems/16-Case-Studies/006-Pinewood-Derby-3",
        "Problems/16-Case-Studies/006-Pinewood-Derby-3",
        "Problems/16-Case-Studies/008-Pinewood-Derby-5",
        "Problems/16-Case-Studies/011-Engine-Block-Vibration-3",
    ]
    code = ["opts=odeset('RelTol',1e-10,'AbsTol',1e-12); t=linspace(0,2,201)'; errs=zeros(1,10);"]
    for folder in dict.fromkeys(folders): code.append(f"addpath({quote(scratch / folder)});")
    names = ["Eqblockedspringssol", "eqpos", "eqpos2", "eqpossol", "Eqcrashworthinesssol", "EqVelFdbksol", "carvisc", "carviscsol", "cardragsol", "EqEngStartsol"]
    for i, name in enumerate(names[:4]):
        code += ["clear global; global m k b fa; m=1;k=4;b=.4;fa=3;",
                 f"[tt,x]=ode45(@{name},t,[0;0],opts); sigma=b/(2*m); wd=sqrt(k/m-sigma^2); xe=fa/k*(1-exp(-sigma*tt).*(cos(wd*tt)+sigma/wd*sin(wd*tt))); ve=fa/(m*wd)*exp(-sigma*tt).*sin(wd*tt); errs({i+1})=max(max(abs(x-[xe,ve])));"]
    code += ["clear global; global m k b; m=1;k=4;b=.4; [tt,x]=ode45(@Eqcrashworthinesssol,t,[0;1],opts); sigma=b/(2*m); wd=sqrt(k/m-sigma^2); xe=exp(-sigma*tt).*sin(wd*tt)/wd; ve=exp(-sigma*tt).*(cos(wd*tt)-sigma/wd*sin(wd*tt)); errs(5)=max(max(abs(x-[xe,ve])));"]
    code += ["clear global; global Itot Bm r G; Itot=2;Bm=.5;G=1.5;r=10; [tt,x]=ode45(@EqVelFdbksol,t,0,opts); xe=G*r/(Bm+G)*(1-exp(-(Bm+G)/Itot*tt)); errs(6)=max(abs(x-xe));"]
    for idx,name in [(7,'carvisc'),(8,'carviscsol')]:
        code += [f"clear global; global g alpha b m; g=9.81;alpha=10;b=.4;m=2; [tt,x]=ode45(@{name},t,0,opts); xe=g*sin(alpha*pi/180)/(b/m)*(1-exp(-b/m*tt)); errs({idx})=max(abs(x-xe));"]
    code += ["clear global; global g alpha ACd m; g=9.81;alpha=10;ACd=.3;m=2; [tt,x]=ode45(@cardragsol,t,0,opts); acc=g*sin(alpha*pi/180); drag=ACd/m; xe=sqrt(acc/drag)*tanh(sqrt(acc*drag)*tt); errs(9)=max(abs(x-xe));"]
    code += ["clear global; global m k b fa Om; m=90.7;k=3.152e6;b=350;fa=8.90;Om=30; t10=linspace(0,.2,201)'; [tt,x]=ode45(@EqEngStartsol,t10,[0;0],opts); sigma=b/(2*m);wd=sqrt(k/m-sigma^2);D=k-m*Om^2;E=b*Om;A=fa*D/(D^2+E^2);B=-fa*E/(D^2+E^2);C=-B;S=(sigma*C-A*Om)/wd; xe=A*sin(Om*tt)+B*cos(Om*tt)+exp(-sigma*tt).*(C*cos(wd*tt)+S*sin(wd*tt)); ve=A*Om*cos(Om*tt)-B*Om*sin(Om*tt)+exp(-sigma*tt).*((-sigma*C+wd*S).*cos(wd*tt)+(-sigma*S-wd*C).*sin(wd*tt)); errs(10)=max(max(abs(x-[xe,ve])));"]
    code += ["assert(all(errs<1e-7));",
             "clear global; clear m; global g alpha b; g=9.81;alpha=10;b=.4;m=2; missing=false; try; carviscsol(0,1); catch; missing=true; end; assert(missing);",
             "scalar=false; try; ode45(@(tt,xx)-xx,2,1,opts); catch; scalar=true; end; assert(scalar);",
             f"fid=fopen({quote(result_file)},'w'); fputs(fid,jsonencode(struct('errors',errs,'missing_global_control',missing,'scalar_tspan_control',scalar))); fclose(fid);"]
    script.write_text("\n".join(code) + "\n", encoding="utf-8")
    proc = run([octave, "--no-init-file", "--no-site-file", "--no-history", "--quiet", str(script)], cwd=out, timeout=60)
    log = proc.stdout + proc.stderr
    (out / "callback-console.txt").write_text(log, encoding="utf-8")
    if proc.returncode or not result_file.exists():
        raise RuntimeError(f"callback analytical checks failed: {log[-2500:]}")
    return json.loads(result_file.read_text(encoding="utf-8"))


def run_octave_script(octave: str, code: str, case: Path, inputs: str = "", timeout: int = 60) -> tuple[subprocess.CompletedProcess[str], str]:
    script = case / "runner.m"
    script.write_text(code + "\n", encoding="utf-8")
    proc = run([octave, "--no-init-file", "--no-site-file", "--no-history", "--quiet", str(script)],
               cwd=case, stdin=inputs, timeout=timeout,
               env={**os.environ, "GNUTERM": "pngcairo"})
    log = proc.stdout + proc.stderr
    (case / "console.txt").write_text(log, encoding="utf-8")
    return proc, log


def run_plot_checks(octave: str, scratch: Path, out: Path) -> dict:
    result = {}
    # Execute the actual transfer-function script, then compare its plotted
    # step curve with the independent partial-fraction reference at plot points.
    case = out / "plots" / "tfsol"
    case.mkdir(parents=True)
    script_path = scratch / "Problems/12-Signals,-Transforms,-and-Transfer-Functions/011-Transfer-Function/tfsol.m"
    code = f"""pkg load control; graphics_toolkit('gnuplot'); set(0,'defaultfigurevisible','off'); pause('off');
cd({quote(case)}); run({quote(script_path)}); drawnow;
figure(2); graphics_toolkit(gcf(),'gnuplot'); lines=findobj(gca,'type','line'); assert(~isempty(lines));
h=lines(1); tt=get(h,'xdata')(:); yy=get(h,'ydata')(:);
num=[1 110 1100 1000]; den=[1 2 52 51 50]; pp=roots(den); rr=polyval(num,pp)./(pp.*polyval(polyder(den),pp)); ref=20+real(sum(exp(tt*pp.').*rr.',2)); err=max(abs(yy-ref)); assert(err<1e-3);
print(figure(2),{quote(case / 'step.png')},'-dpng');
fid=fopen({quote(case / 'result.json')},'w');fputs(fid,jsonencode(struct('time_points',numel(tt),'max_abs_error',err,'steady_state',yy(end))));fclose(fid);"""
    proc, log = run_octave_script(octave, code, case, timeout=90)
    if proc.returncode or not (case / "result.json").exists():
        raise RuntimeError(f"actual tfsol check failed: {log[-2000:]}")
    result["tfsol"] = json.loads((case / "result.json").read_text(encoding="utf-8"))
    result["tfsol"].update({"log": str(case / "console.txt"), "plot": str(case / "step.png")})

    # Execute the actual xp4 script; verify unchanged-model poles and the
    # lowercase pole marker in the resulting plot object.
    case = out / "plots" / "xp4"
    case.mkdir(parents=True)
    script_path = scratch / "Problems/13-Controls/001-Rooftop-Antenna/xp4.m"
    code = f"""pkg load control; graphics_toolkit('gnuplot'); set(0,'defaultfigurevisible','off'); pause('off');
cd({quote(case)}); run({quote(script_path)}); drawnow;
expected=pole(sys); figure(1); graphics_toolkit(gcf(),'gnuplot'); subplot(211); lines=findobj(gca,'type','line');
assert(~isempty(lines)); found=[]; marker='';
for j=1:numel(lines); x=get(lines(j),'xdata'); y=get(lines(j),'ydata'); if numel(x)==numel(expected); found=x(:)+1i*y(:); marker=get(lines(j),'marker'); break; end; end
assert(numel(found)==numel(expected)); assert(max(abs(sort(real(found))-sort(real(expected))))<1e-10); assert(max(abs(imag(found)))<1e-10); assert(strcmp(marker,'x'));
print(figure(1),{quote(case / 'xp4.png')},'-dpng');
fid=fopen({quote(case / 'result.json')},'w');fputs(fid,jsonencode(struct('poles_real',real(expected),'poles_imag',imag(expected),'marker',marker)));fclose(fid);"""
    proc, log = run_octave_script(octave, code, case, timeout=120)
    if proc.returncode or not (case / "result.json").exists():
        raise RuntimeError(f"actual xp4 check failed: {log[-2500:]}")
    result["xp4"] = json.loads((case / "result.json").read_text(encoding="utf-8"))
    result["xp4"].update({"log": str(case / "console.txt"), "plot": str(case / "xp4.png")})

    # The repaired spring-mass script must run in a real process and create a
    # figure; it is also included in the complete eligible-script population.
    case = out / "plots" / "springmasssol"
    case.mkdir(parents=True)
    script_path = scratch / "Problems/12-Signals,-Transforms,-and-Transfer-Functions/010-spring-mass-system/springmasssol.m"
    code = f"""graphics_toolkit('gnuplot'); set(0,'defaultfigurevisible','off'); pause('off'); cd({quote(case)}); run({quote(script_path)}); drawnow;
figs=findall(0,'type','figure'); assert(~isempty(figs)); graphics_toolkit(figs(1),'gnuplot'); print(figs(1),{quote(case / 'springmass.png')},'-dpng');
fid=fopen({quote(case / 'result.json')},'w'); fputs(fid,jsonencode(struct('figures',numel(figs)))); fclose(fid);"""
    proc, log = run_octave_script(octave, code, case, timeout=60)
    if proc.returncode or not (case / "result.json").exists():
        raise RuntimeError(f"actual springmasssol check failed: {log[-2000:]}")
    result["springmasssol"] = json.loads((case / "result.json").read_text(encoding="utf-8"))
    result["springmasssol"].update({"log": str(case / "console.txt"), "plot": str(case / "springmass.png")})
    return result


def inventory(source: Path, paths: list[str]) -> dict:
    ordinary = [p for p in paths if Path(p).suffix.lower() == ".m"]
    digests = {hashlib.sha256((source / p).read_bytes()).hexdigest() for p in ordinary}
    alternates = [p for p in paths if Path(p).suffix.lower() in {".mnot", ".mfile", ".asv"}]
    zip_members = []
    for name in paths:
        p = source / name
        if p.suffix.lower() == ".zip":
            try:
                with zipfile.ZipFile(p) as zf:
                    zip_members += [f"{name}::{entry}" for entry in zf.namelist() if Path(entry).suffix.lower() == ".m"]
            except zipfile.BadZipFile:
                pass
    return {"ordinary_m_paths": len(ordinary), "unique_m_contents": len(digests),
            "alternate_paths": alternates, "zip_m_members": zip_members,
            "asv_paths": [p for p in alternates if Path(p).suffix.lower() == ".asv"]}


def zip_member_records(source: Path, scratch: Path, paths: list[str]) -> list[dict]:
    records = []
    for name in paths:
        archive = source / name
        if archive.suffix.lower() != ".zip":
            continue
        with zipfile.ZipFile(archive) as zf:
            for member in zf.namelist():
                if Path(member).suffix.lower() != ".m":
                    continue
                payload = zf.read(member)
                target = scratch / "zip-members" / Path(member).name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(payload)
                records.append({"path": f"{name}::{member}",
                                "sha256": hashlib.sha256(payload).hexdigest(),
                                "size": len(payload), "mode": None,
                                "scratch": str(target)})
    return records


def _fixture_tree_snapshot(root: Path) -> dict[str, tuple]:
    """Capture names, types, modes, bytes/targets, and directory mtimes."""
    result = {}
    for current, dirnames, filenames in os.walk(root, followlinks=False):
        base = Path(current)
        relbase = base.relative_to(root)
        for name in [*dirnames, *filenames]:
            path = base / name
            rel = (relbase / name).as_posix()
            info = path.lstat()
            mode = stat.S_IMODE(info.st_mode)
            if stat.S_ISLNK(info.st_mode):
                detail = ("symlink", os.readlink(path))
            elif stat.S_ISDIR(info.st_mode):
                detail = ("directory",)
            elif stat.S_ISREG(info.st_mode):
                detail = ("file", hashlib.sha256(path.read_bytes()).hexdigest())
            else:
                detail = ("other",)
            result[rel] = (*detail, mode, info.st_mtime_ns)
    root_info = root.stat()
    result["."] = ("directory", stat.S_IMODE(root_info.st_mode), root_info.st_mtime_ns)
    return result


class OutputBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="problemarium-boundary-test-")
        self.base = Path(self.temp.name)
        self.source = self.base / "selected-source"
        self.source.mkdir()
        (self.source / "nested").mkdir()
        (self.source / "temp-parent").mkdir()
        (self.source / "Example.m").write_text("disp('fixture');\n", encoding="utf-8")
        subprocess.run(["git", "init", "-q"], cwd=self.source, check=True)
        subprocess.run(["git", "add", "Example.m"], cwd=self.source, check=True)
        self.script = Path(__file__).resolve()

    def tearDown(self):
        self.temp.cleanup()

    def run_harness(self, output: Path, *, octave="/missing/octave", env=None):
        process_env = os.environ.copy()
        if env:
            process_env.update(env)
        return subprocess.run(
            [sys.executable, "-B", str(self.script), "--source", str(self.source),
             "--output", str(output), "--octave", octave],
            cwd=self.base, capture_output=True, text=True, errors="replace",
            env=process_env, timeout=30)

    def assert_rejected_without_source_change(self, output: Path):
        before = _fixture_tree_snapshot(self.source)
        result = self.run_harness(output)
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("outside selected source tree", result.stderr)
        self.assertEqual(_fixture_tree_snapshot(self.source), before)

    def test_source_self_child_symlink_and_lexical_alias_reject_before_write(self):
        self.assert_rejected_without_source_change(self.source)
        self.assert_rejected_without_source_change(self.source / "new-output")
        self.assert_rejected_without_source_change(self.source / "nested" / ".." / "new-output")
        link = self.base / "source-alias"
        link.symlink_to(self.source / "nested", target_is_directory=True)
        self.assert_rejected_without_source_change(link / "new-output")

    def test_case_alias_rejects_when_host_filesystem_supports_it(self):
        alias = self.source.with_name(self.source.name.swapcase())
        if not alias.exists() or not os.path.samefile(alias, self.source):
            self.skipTest("host filesystem does not resolve case aliases")
        self.assert_rejected_without_source_change(alias / "new-output")

    def test_external_sibling_and_posix_literal_backslash_are_valid(self):
        octave = "/opt/homebrew/bin/octave-cli"
        if not Path(octave).exists():
            self.skipTest("installed Octave executable is unavailable")
        sibling = self.base / "selected-source-neighbor"
        source_mtime = self.source.stat().st_mtime_ns
        result = self.run_harness(sibling, octave=octave)
        self.assertIn("alternate/zip source population was not discovered", result.stderr)
        self.assertNotIn("outside selected source tree", result.stderr)
        self.assertTrue(sibling.is_dir())
        self.assertEqual(self.source.stat().st_mtime_ns, source_mtime)
        if os.name == "posix":
            backslash = self.base / "outside\\literal"
            result = self.run_harness(backslash, octave=octave)
            self.assertIn("alternate/zip source population was not discovered", result.stderr)
            self.assertNotIn("outside selected source tree", result.stderr)
            self.assertTrue(backslash.is_dir())

    def test_hostile_source_tmpdir_does_not_receive_private_copies(self):
        octave = "/opt/homebrew/bin/octave-cli"
        if not Path(octave).exists():
            self.skipTest("installed Octave executable is unavailable")
        temp_parent = self.source / "temp-parent"
        parent_mtime = temp_parent.stat().st_mtime_ns
        source_before = _fixture_tree_snapshot(self.source)
        output = self.base / "external output"
        result = self.run_harness(output, octave=octave, env={"TMPDIR": str(temp_parent)})
        # The deliberately minimal Git fixture reaches the later population
        # contract after copies are complete; it is not a numerical test pass.
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("alternate/zip source population was not discovered", result.stderr)
        root = Path((output / "scratch-root.txt").read_text(encoding="utf-8"))
        self.assertTrue(root.is_relative_to(output.resolve()))
        inputs = json.loads((output / "scratch-inputs.json").read_text(encoding="utf-8"))
        self.assertTrue(inputs)
        self.assertTrue(all(Path(item["scratch"]).is_relative_to(root) for item in inputs))
        self.assertFalse(root.exists(), "TemporaryDirectory should remove external scratch")
        self.assertEqual(list(temp_parent.iterdir()), [])
        self.assertEqual(temp_parent.stat().st_mtime_ns, parent_mtime)
        self.assertEqual(_fixture_tree_snapshot(self.source), source_before)


class OutputBoundaryPrecedenceTests(unittest.TestCase):
    def test_source_boundary_precedes_missing_octave_diagnostic(self):
        with tempfile.TemporaryDirectory(prefix="problemarium-boundary-order-") as tmp:
            source = Path(tmp) / "source"
            source.mkdir()
            output = source / "child"
            result = subprocess.run(
                [sys.executable, "-B", str(Path(__file__).resolve()), "--source", str(source),
                 "--output", str(output), "--octave", "/missing/octave"],
                cwd=tmp, capture_output=True, text=True, errors="replace", timeout=30)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("outside selected source tree", result.stderr)
            self.assertNotIn("Octave executable not found", result.stderr)
            self.assertFalse(output.exists())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, required=True,
                        help="fresh external directory for copied inputs, logs and plots")
    parser.add_argument("--octave", default="/opt/homebrew/bin/octave-cli")
    parser.add_argument("--skip-population-runs", action="store_true",
                        help="debugging only; does not satisfy the full slice gate")
    args = parser.parse_args()
    try:
        source, out = validate_workspace(args.source, args.output)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    out_stat = _stat_or_missing(out, label="output")
    if out_stat is not None:
        try:
            if any(out.iterdir()):
                raise SystemExit(f"output must be fresh and empty: {out}")
        except OSError as exc:
            raise SystemExit(f"cannot inspect output directory {out}: {exc}") from exc
    if not Path(args.octave).exists():
        raise SystemExit(f"Octave executable not found: {args.octave}")
    out.mkdir(parents=True, exist_ok=True)

    paths = tracked_paths(source)
    identity_paths = sorted(set(paths) | {"t/test_matlab_runtime.py", "docs/MATLAB.md"})
    source_state = {}
    for name in identity_paths:
        p = source / name
        if p.is_file():
            raw = p.read_bytes()
            source_state[name] = (hashlib.sha256(raw).hexdigest(), p.stat().st_mode & 0o777)
    with tempfile.TemporaryDirectory(prefix="problemarium-matlab-", dir=out) as tmp:
        scratch = Path(tmp) / "snapshot"
        (out / "scratch-root.txt").write_text(str(Path(tmp).resolve()), encoding="utf-8")
        scratch.mkdir()
        records = snapshot_inputs(source, scratch, paths)
        ordinary_records = [r for r in records if Path(r["path"]).suffix.lower() == ".m"]
        alternate_records = [r for r in records if Path(r["path"]).suffix.lower() in {".mnot", ".mfile", ".asv"}]
        zip_records = zip_member_records(source, scratch, paths)
        scratch_inputs = records + zip_records
        (out / "scratch-inputs.json").write_text(
            json.dumps([{"path": item["path"], "scratch": item["scratch"]}
                        for item in scratch_inputs], indent=2) + "\n",
            encoding="utf-8")
        inv = inventory(source, paths)
        if not ordinary_records:
            raise AssertionError("no tracked ordinary .m inputs were selected")
        if not inv["alternate_paths"] or not inv["zip_m_members"]:
            raise AssertionError(f"alternate/zip source population was not discovered: {inv}")
        damaged_candidates = [
            path for path in inv["asv_paths"]
            if path in {
                "Old and Unused Files/Working Files/hw2_prob1.asv",
                "old/Old and Unused Files/Working Files/hw2_prob1.asv",
            }
        ]
        if len(damaged_candidates) != 1:
            raise AssertionError("expected one damaged historical hw2_prob1.asv path")
        damaged_asv = damaged_candidates[0]
        parser_inputs = ordinary_records + alternate_records + zip_records
        parsed = octave_parse(args.octave, parser_inputs, out)
        failures = [item for item in parsed if not item["ok"]]
        ordinary_failures = [item for item in failures if Path(item["path"].split("::", 1)[0]).suffix.lower() == ".m"]
        unexpected_alternate_failures = [item for item in failures if item not in ordinary_failures and item["path"] != damaged_asv]
        if ordinary_failures or unexpected_alternate_failures:
            raise AssertionError(f"Unexpected Octave parse failures: {json.dumps(ordinary_failures + unexpected_alternate_failures, indent=2)}")
        if len(failures) != 1:
            raise AssertionError(f"expected only the declared damaged autosave parse failure; got {len(failures)} failures")
        parse_by_path = {item["path"]: item["ok"] for item in parsed}

        # Derive fresh eligible scripts from complete tracked-path and content
        # sets; do not hard-code a permanent count into the product selector.
        eligible = []
        seen: set[str] = set()
        excluded = []
        for record in ordinary_records:
            digest = record["sha256"]
            if digest in seen:
                continue
            seen.add(digest)
            text = Path(record["scratch"]).read_text(encoding="utf-8", errors="replace")
            if not parse_by_path[record["path"]]:
                reason = "Octave parser failure"
            elif re.search(r"(?m)^\s*function\b", text):
                reason = "function requiring explicit fixture"
            elif re.search(r"\binput\s*\(", text):
                reason = "interactive input"
            else:
                reason = None
            if reason:
                excluded.append({"path": record["path"], "reason": reason})
            else:
                eligible.append({**record, "index": len(eligible)})
        population_runs = []
        if not args.skip_population_runs:
            for record in eligible:
                population_runs.append(execute_noninteractive(args.octave, record, out))
            failed = [item for item in population_runs if not item["completed"]]
            if failed:
                raise AssertionError(f"eligible fresh-script failures: {json.dumps(failed, indent=2)}")

        callbacks = run_callback_checks(args.octave, scratch, out)
        driver_runs = []
        for name, driver in DURATION_DRIVERS.items():
            driver_runs.append(octave_driver(args.octave, scratch, out, driver,
                                             driver["inputs"], f"driver-{name}",
                                             duration_value=str(driver["T"])))
        for name, driver in INTERVAL_DRIVERS.items():
            driver_runs.append(octave_driver(args.octave, scratch, out, driver,
                                             driver["inputs"], f"driver-{name}"))
        for name, driver in INTERVAL_DRIVERS.items():
            driver_runs.append(octave_driver(args.octave, scratch, out, driver,
                                             driver["inputs"], f"nonzero-{name}",
                                             nonzero_interval=True))
        for name, driver in DURATION_DRIVERS.items():
            for invalid_value in ["0", "-1", "NaN", "Inf", "1+1i", "[0 1]", "[]", "'quotedtext'"]:
                label = f"invalid-{name}-{len(driver_runs):02d}"
                driver_runs.append(octave_driver(args.octave, scratch, out, driver,
                                                 driver["inputs"], label, invalid=True,
                                                 duration_value=invalid_value))
        duration_type = octave_driver(args.octave, scratch, out, DURATION_DRIVERS["blocked"],
                                      DURATION_DRIVERS["blocked"]["inputs"], "duration-uint8",
                                      duration_value="uint8(1)")
        driver_runs.append(duration_type)
        failed_drivers = [item for item in driver_runs if not item.get("passed")]
        if failed_drivers:
            raise AssertionError(f"driver checks failed: {json.dumps(failed_drivers, indent=2)}")

        plots = run_plot_checks(args.octave, scratch, out)

        # Tests must leave the caller's source worktree unchanged from the
        # state they started with. The caller separately verifies the approved diff.
        after_state = {}
        for name in identity_paths:
            p = source / name
            if p.is_file():
                raw = p.read_bytes()
                after_state[name] = (hashlib.sha256(raw).hexdigest(), p.stat().st_mode & 0o777)
        if after_state != source_state:
            raise AssertionError("test run mutated source paths or modes")

        report = {
            "runtime": args.octave,
            "version": (out / "parse-console.txt").read_text(encoding="utf-8").strip(),
            "source_population": inv,
            "ordinary_parser_paths": len(ordinary_records),
            "all_parser_inputs": len(parser_inputs),
            "parser_failures": failures,
            "expected_damaged_autosave_exclusion": damaged_asv,
            "distinct_contents": len(seen),
            "eligible_scripts": len(eligible),
            "eligible_exclusions": excluded,
            "population_runs_requested": not args.skip_population_runs,
            "population_runs_completed": sum(item["completed"] for item in population_runs),
            "population_runs": population_runs,
            "tight_callback_results": callbacks,
            "interactive_driver_results": driver_runs,
            "plot_compatibility_results": plots,
            "source_unchanged_during_tests": True,
            "evidence_directory": str(out),
            "scratch_root": str(scratch.parent.resolve()),
            "scratch_root_within_output": scratch.parent.resolve().is_relative_to(out),
        }
        source_identity = [{"path": name, "sha256": digest, "mode": mode}
                           for name, (digest, mode) in sorted(source_state.items())]
        (out / "source-identity.json").write_text(json.dumps(source_identity, indent=2) + "\n", encoding="utf-8")
        (out / "test-results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"ordinary_m_paths": inv["ordinary_m_paths"],
                          "unique_m_contents": inv["unique_m_contents"],
                          "parsed": len(parsed), "eligible": len(eligible),
                          "population_run": len(population_runs),
                          "callbacks_max_error": max(callbacks["errors"]),
                          "drivers": len(driver_runs), "plots": sorted(plots),
                          "evidence": str(out)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
