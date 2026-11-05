#!/usr/bin/env python3
"""Run actual Arc3 public Mac builds and bind full source snapshots."""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import platform
import stat
import subprocess
import sys
import time

SOURCE = Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
OUTPUT_ROOT = Path('/private/tmp/problemarium-arc3-mac-4b51208-run01')
PERL = Path('/opt/homebrew/bin/perl')
PDFLATEX = Path('/Library/TeX/texbin/pdflatex')
EXCLUDED_ROOTS = {'.git'}

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def snapshot(root: Path) -> list[dict[str, object]]:
    result: list[dict[str, object]] = []
    for base, dirs, files in os.walk(root, topdown=True, followlinks=False):
        basep = Path(base)
        if basep == root:
            dirs[:] = sorted(d for d in dirs if d not in EXCLUDED_ROOTS)
        else:
            dirs.sort()
        files.sort()
        for name in list(dirs):
            p = basep / name
            st = p.lstat()
            rel = p.relative_to(root).as_posix()
            row: dict[str, object] = {'path': rel, 'type': 'dir' if stat.S_ISDIR(st.st_mode) else 'symlink', 'mode': format(stat.S_IMODE(st.st_mode), '04o'), 'mtime_ns': st.st_mtime_ns}
            if stat.S_ISLNK(st.st_mode):
                row['target'] = os.readlink(p)
                dirs.remove(name)
            result.append(row)
        for name in files:
            p = basep / name
            st = p.lstat()
            rel = p.relative_to(root).as_posix()
            row = {'path': rel, 'type': 'file' if stat.S_ISREG(st.st_mode) else 'symlink', 'mode': format(stat.S_IMODE(st.st_mode), '04o'), 'mtime_ns': st.st_mtime_ns}
            if stat.S_ISREG(st.st_mode):
                row['bytes'] = st.st_size
                row['sha256'] = sha256_file(p)
            else:
                row['target'] = os.readlink(p)
            result.append(row)
    return sorted(result, key=lambda r: str(r['path']))

def run(label: str, script: str, output: Path, evidence: Path, env: dict[str, str]) -> dict[str, object]:
    argv = [str(PERL), script, '--output', str(output), '--pdflatex', str(PDFLATEX)]
    if output.exists():
        raise RuntimeError(f'refusing non-fresh build output: {output}')
    start = time.monotonic()
    proc = subprocess.run(argv, cwd=SOURCE, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    elapsed = time.monotonic() - start
    (evidence / f'{label}.stdout.bin').write_bytes(proc.stdout)
    (evidence / f'{label}.stderr.bin').write_bytes(proc.stderr)
    return {
        'label': label,
        'argv': argv,
        'cwd': str(SOURCE),
        'environment': {'texmf_casefold_search': env.get('texmf_casefold_search')},
        'exit_code': proc.returncode,
        'seconds': round(elapsed, 3),
        'stdout_bytes': len(proc.stdout),
        'stdout_sha256': hashlib.sha256(proc.stdout).hexdigest(),
        'stderr_bytes': len(proc.stderr),
        'stderr_sha256': hashlib.sha256(proc.stderr).hexdigest(),
        'output': str(output),
        'output_exists': output.exists(),
    }

def version(argv: list[str], evidence: Path, name: str) -> dict[str, object]:
    proc = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    data = proc.stdout
    (evidence / name).write_bytes(data)
    return {'argv': argv, 'exit_code': proc.returncode, 'sha256': hashlib.sha256(data).hexdigest(), 'first_lines': data.decode('utf-8', 'replace').splitlines()[:6]}

def main() -> int:
    if not SOURCE.is_dir() or not PERL.is_file() or not PDFLATEX.is_file():
        raise RuntimeError('source or pinned runtime executable is unavailable')
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=False)
    evidence = OUTPUT_ROOT / 'evidence'
    evidence.mkdir()
    env = os.environ.copy()
    env['texmf_casefold_search'] = '0'
    before = snapshot(SOURCE)
    before_path = evidence / 'source-before.json'
    before_path.write_text(json.dumps(before, indent=2, sort_keys=True) + '\n')
    versions = {
        'python': {'executable': sys.executable, 'version': sys.version.splitlines()[0]},
        'host': {'platform': platform.platform(), 'machine': platform.machine()},
        'perl': version([str(PERL), '-v'], evidence, 'perl-version.txt'),
        'pdflatex': version([str(PDFLATEX), '--version'], evidence, 'pdflatex-version.txt'),
    }
    runs = [
        run('main', 'Archive.pl', OUTPUT_ROOT / 'main-output', evidence, env),
        run('staged', 'ArchiveNew.pl', OUTPUT_ROOT / 'staged-output', evidence, env),
    ]
    after = snapshot(SOURCE)
    after_path = evidence / 'source-after.json'
    after_path.write_text(json.dumps(after, indent=2, sort_keys=True) + '\n')
    source_unchanged = before == after
    summary = {
        'source': str(SOURCE),
        'source_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=SOURCE, text=True).strip(),
        'git_metadata_scope': 'The .git worktree pointer file is included as a source file; the Git object database is stored outside the checkout and is not traversed.',
        'source_entry_types_before': dict(__import__('collections').Counter(r['type'] for r in before)),
        'source_entry_types_after': dict(__import__('collections').Counter(r['type'] for r in after)),
        'source_entries_before': len(before),
        'source_entries_after': len(after),
        'source_snapshots_equal': source_unchanged,
        'source_before_sha256': hashlib.sha256(before_path.read_bytes()).hexdigest(),
        'source_after_sha256': hashlib.sha256(after_path.read_bytes()).hexdigest(),
        'versions': versions,
        'runs': runs,
        'casefold_setting': env['texmf_casefold_search'],
        'evidence_directory': str(evidence),
    }
    (evidence / 'run-summary.json').write_text(json.dumps(summary, indent=2, sort_keys=True) + '\n')
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if source_unchanged and all(r['exit_code'] == 0 and r['output_exists'] for r in runs) else 1

if __name__ == '__main__':
    raise SystemExit(main())
