#!/usr/bin/env python3
"""Import one surviving archive snapshot using file modification timestamps.

Historical commits introduce each file's surviving version; they do not recover
prior revisions. Refuses to overwrite an existing destination.
"""
import collections
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys

SOURCE = Path('/Users/oubiwann/Dropbox/Friends/David Trumper/MIT/ProblemArchiveWorking2026')
DEST = Path('/Users/oubiwann/lab/calyau/problemarium')
DAVID = 'David Trumper <trumper@mit.edu>'
PENDING = 'Problemarium archive import <archive-import@problemarium.invalid>'

def run(*args, **kwargs):
    return subprocess.run(args, cwd=DEST, check=True, **kwargs)

def tooling(path):
    return path.parts[0] == 'Documentation' or path.suffix.lower() in {'.pl', '.bat', '.txt'} or path.name == 'Icon\r'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

if DEST.exists():
    sys.exit(f'Refusing to overwrite existing destination: {DEST}')
entries = []
directories = []
for path in sorted(SOURCE.rglob('*')):
    rel = path.relative_to(SOURCE)
    if path.is_symlink():
        sys.exit(f'Unexpected symlink: {rel}')
    if path.is_dir():
        directories.append(rel.as_posix())
        continue
    if not path.is_file():
        sys.exit(f'Unexpected special file: {rel}')
    s = path.stat()
    entries.append(dict(path=rel.as_posix(), size=s.st_size, mtime_ns=s.st_mtime_ns,
                        birthtime=getattr(s, 'st_birthtime', None), mode=stat.S_IMODE(s.st_mode),
                        sha256=digest(path), git_author=PENDING if tooling(rel) else DAVID))
DEST.mkdir()
for name in directories:
    (DEST / name).mkdir(parents=True, exist_ok=True)
for entry in entries:
    source, target = SOURCE / entry['path'], DEST / entry['path']
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    if digest(target) != entry['sha256'] or target.stat().st_mtime_ns != entry['mtime_ns']:
        sys.exit(f'Copy verification failed: {entry["path"]}')
run('git', 'init', '-b', 'main', stdout=subprocess.PIPE)
run('git', 'config', 'core.autocrlf', 'false')
name = run('git', 'config', 'user.name', stdout=subprocess.PIPE, text=True).stdout.strip()
email = run('git', 'config', 'user.email', stdout=subprocess.PIPE, text=True).stdout.strip()
if not name or not email or any(x in name + email for x in '\n\r<>'):
    sys.exit('Missing or unsafe Git committer identity')
groups = collections.defaultdict(list)
for entry in entries:
    groups[(entry['mtime_ns'] // 1_000_000_000, entry['git_author'])].append(entry)
with (DEST / '.git' / 'archive-import.fi').open('wb') as stream:
    def put(s): stream.write(s.encode('utf-8'))
    mark = 0
    for (seconds, author), group in sorted(groups.items()):
        message = f'Import surviving archive files at {datetime.datetime.fromtimestamp(seconds, datetime.timezone.utc).isoformat()}\n\nReconstructed from file modification timestamps; not a recovered original commit.\n'
        put(f'commit refs/heads/main\nmark :{mark + 1}\nauthor {author} {seconds} +0000\ncommitter {name} <{email}> {seconds} +0000\n')
        mark += 1
        data = message.encode()
        put(f'data {len(data)}\n'); stream.write(data); put('\n')
        for entry in group:
            data = (DEST / entry['path']).read_bytes()
            mode = '100755' if entry['mode'] & 0o111 else '100644'
            # JSON escaping is compatible with Git's quoted-path syntax for these archive paths.
            quoted = json.dumps(entry['path'], ensure_ascii=True)
            put(f'M {mode} inline {quoted}\ndata {len(data)}\n')
            stream.write(data); put('\n')
        put('\n')
with (DEST / '.git' / 'archive-import.fi').open('rb') as stream:
    run('git', 'fast-import', '--quiet', stdin=stream)
(DEST / '.git' / 'archive-import.fi').unlink()
run('git', 'reset', '--mixed', 'HEAD', stdout=subprocess.PIPE)
provenance = DEST / 'docs' / 'provenance'
provenance.mkdir(parents=True)
manifest = dict(source=str(SOURCE), captured_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                file_count=len(entries), total_bytes=sum(e['size'] for e in entries),
                directories=directories, historical_commit_count=len(groups), files=entries)
(provenance / 'archive-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
shutil.copyfile(__file__, provenance / 'import_archive.py')
(DEST / '.gitattributes').write_text('# Preserve imported bytes, including original line endings.\n* -text\n')
(DEST / 'README.md').write_text('''# Problemarium

A curated collection of engineering mathematics problems, with tools to
preserve, organise, and share them.

This repository starts with David Trumper's surviving MIT problem archive.
The original directory structure and file contents have been retained.
The mathematics, problems, solutions, figures, MATLAB models and other teaching
material are credited to **David Trumper <trumper@mit.edu>**, as directed by Duncan.

The downloadable CLI is a future goal; no new CLI has been implemented yet.
The legacy Perl tools have been preserved and have not been executed during import.

See [import provenance](docs/provenance/IMPORT.md) for the timestamp reconstruction,
file manifest, contributor leads, and verification boundaries.
''')
(provenance / 'IMPORT.md').write_text('''# Archive import provenance

Imported on 2026-11-02 from:

`/Users/oubiwann/Dropbox/Friends/David Trumper/MIT/ProblemArchiveWorking2026`

## Preservation and reconstructed history

All 1,854 regular files were copied without content edits, including generated
outputs, backups, temporary files and the Finder icon file. File modification
timestamps were preserved in the working copy. The manifest records each file's
relative path, size, SHA-256, nanosecond modification timestamp, available birth
time and permission bits, plus all 305 source directories. Git does not track
empty directories, macOS resource forks, extended attributes or filesystem times;
the untouched Dropbox source remains the original filesystem record.

Surviving file versions were introduced in modification-time order. Files sharing
a timestamp at whole-second resolution and an attribution are grouped in a commit.
Both Git author and committer dates use that timestamp with UTC offset +0000.
The original instant and nanosecond precision remain in the manifest. Modification
times are import ordering evidence, not proof of original creation, authorship,
or any unavailable intermediate revision. This is one surviving snapshot arranged
chronologically, not a recovered development history. Import documentation is
committed separately at the current time.

## Attribution

Duncan explicitly directed that all mathematics, professorial and teaching material
be credited to `David Trumper <trumper@mit.edu>`. This includes problems, solutions,
figures, models, and generated teaching documents.

The four files under `Documentation/`, eight Perl scripts, two Windows batch files,
`pattern.txt` and the Finder icon use a clearly labelled archive-import placeholder
identity pending contributor confirmation. Duncan is the committer for the import;
that does not claim he wrote the historical material. Placeholder identities can
be replaced after David confirms the contributors and their applicable scope.

Primary local attribution evidence (line numbers count CR, LF and CRLF as lines):

- `Archive.pl:3-4`: created by Ross Hatten; modified by Larry Hawe.
- `ArchiveNew.pl:3-4`: created by Ross Hatten; modified by Larry Hawe.
- `Documentation/ArchiveDocumentation.tex:5`: created by Ross Hatton, modified by Larry Hawe.
- `Documentation/OldVaultDocumentation.tex:5`: Ross Hatton.
- `replace.pl:5-13` and `larryreplace.pl:5-13`: Rainer Hillebrand and original usage terms.

The Hatton/Hatten spelling discrepancy is retained, not silently corrected.
A plausible identity is Ross L. Hatton at Oregon State University. His official
profile lists an MIT SB in Mechanical Engineering (2005), followed by a Carnegie
Mellon MS (2007) and PhD (2011). That fits the period, but does not establish the
identity of the archive author. If it is him, he was likely an MIT undergraduate
at the time rather than a graduate student. Ask David to confirm.

Official profile, consulted 2026-11-02:
https://engineering.oregonstate.edu/about/directory/ross-hatton

No licence was added and existing notices remain intact. No material has been
published to GitHub. The broader code/content audit and planning setup are pending.

## Verification

The import procedure verifies copied bytes and modification timestamps against
the captured manifest, checks every imported Git blob against its SHA-256,
rechecks the source for content or modification-time changes, runs `git fsck --full`,
and checks repository status. This validates preservation, not mathematical
correctness or executable behavior. See `import_archive.py` for the procedure.
''')
run('git', 'add', '--', '.gitattributes', 'README.md', 'docs/provenance/archive-manifest.json',
    'docs/provenance/import_archive.py', 'docs/provenance/IMPORT.md')
run('git', '-c', 'commit.gpgsign=false', 'commit', '-m', 'Document Problemarium archive import and attribution', stdout=subprocess.PIPE)
# Verify committed bytes via one persistent cat-file process.
tree_data = run('git', 'ls-tree', '-r', '-z', 'HEAD', stdout=subprocess.PIPE).stdout
blob_ids = {item.split(b'\t', 1)[1].decode(): item.split(b'\t', 1)[0].split()[2].decode()
            for item in tree_data.split(b'\0') if item}
process = subprocess.Popen(['git', 'cat-file', '--batch'], cwd=DEST, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
for entry in entries:
    process.stdin.write((blob_ids[entry['path']] + '\n').encode()); process.stdin.flush()
    header = process.stdout.readline().decode().strip().split()
    if len(header) != 3 or header[1] != 'blob': raise RuntimeError(header)
    data = process.stdout.read(int(header[2])); assert process.stdout.read(1) == b'\n'
    assert hashlib.sha256(data).hexdigest() == entry['sha256'], entry['path']
    assert digest(SOURCE / entry['path']) == entry['sha256'], entry['path']
    assert (SOURCE / entry['path']).stat().st_mtime_ns == entry['mtime_ns'], entry['path']
    assert digest(DEST / entry['path']) == entry['sha256'], entry['path']
    assert (DEST / entry['path']).stat().st_mtime_ns == entry['mtime_ns'], entry['path']
process.stdin.close(); assert process.wait() == 0
assert sorted(p.relative_to(SOURCE).as_posix() for p in SOURCE.rglob('*') if p.is_file()) == sorted(e['path'] for e in entries)
run('git', 'fsck', '--full', stdout=subprocess.PIPE)
status = run('git', 'status', '--porcelain', '--untracked-files=all', stdout=subprocess.PIPE, text=True).stdout
assert status == '', status
print(json.dumps(dict(destination=str(DEST), files=len(entries), historical_commits=len(groups),
                      teaching_files=sum(e['git_author']==DAVID for e in entries),
                      placeholder_files=sum(e['git_author']==PENDING for e in entries),
                      head=run('git','rev-parse','HEAD',stdout=subprocess.PIPE,text=True).stdout.strip(),
                      verified='all source, copied and committed bytes; mtimes; git fsck; clean status'), indent=2))
