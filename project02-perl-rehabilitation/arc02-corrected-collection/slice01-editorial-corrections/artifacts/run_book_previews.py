#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,subprocess
from pathlib import Path
SOURCE=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
ART=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice01-editorial-corrections/artifacts')
OUT=ART/'previews'; OUT.mkdir(parents=True,exist_ok=True)
PERL='/opt/homebrew/bin/perl5.44.0'; TEX='/Library/TeX/texbin/pdflatex'
def snapshot(path):
 rows=[]
 for cur,dirs,files in os.walk(path,followlinks=False):
  dirs[:]=sorted(d for d in dirs if d!='.git')
  relbase=Path(cur).relative_to(path)
  for d in dirs:
   p=Path(cur)/d; rel=str((relbase/d).as_posix())
   if p.is_symlink(): rows.append({'path':rel,'type':'symlink-dir','target':os.readlink(p)})
   else: rows.append({'path':rel,'type':'dir'})
  for f in sorted(files):
   p=Path(cur)/f; rel=str((relbase/f).as_posix())
   if p.is_symlink(): rows.append({'path':rel,'type':'symlink','target':os.readlink(p)})
   elif p.is_file(): rows.append({'path':rel,'type':'file','size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
   else: rows.append({'path':rel,'type':'other'})
 rows.sort(key=lambda x:x['path'])
 return {'path':str(path),'count':len(rows),'files':sum(r['type']=='file' for r in rows),'directories':sum(r['type']=='dir' for r in rows),'symlinks':sum(r['type'].startswith('symlink') for r in rows),'entries':rows,'canonical_sha256':hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
initial=snapshot(SOURCE); (ART/'source-snapshot-before-previews.json').write_text(json.dumps(initial,indent=2)+'\n')
commands=[]
for label,entry,dest in [('main','Archive.pl',OUT/'main output'),('staged','ArchiveNew.pl',OUT/'staged output')]:
 if dest.exists(): raise FileExistsError(f'output must be new: {dest}')
 cmd=[PERL,str(SOURCE/entry),'--output',str(dest),'--pdflatex',TEX]
 env=os.environ.copy()
 run=subprocess.run(cmd,cwd=SOURCE,env=env,text=True,capture_output=True)
 stdout=ART/f'{label}-build.stdout.txt'; stderr=ART/f'{label}-build.stderr.txt'
 stdout.write_text(run.stdout); stderr.write_text(run.stderr)
 row={'label':label,'command':cmd,'cwd':str(SOURCE),'exit':run.returncode,'stdout':str(stdout),'stderr':str(stderr),'output':str(dest)}
 commands.append(row)
 print(json.dumps(row))
 if run.returncode!=0: raise RuntimeError(f'{label} build failed; see {stderr}')
 mid=snapshot(SOURCE)
 if mid['canonical_sha256']!=initial['canonical_sha256']:
  (ART/f'source-snapshot-after-{label}-failure.json').write_text(json.dumps(mid,indent=2)+'\n')
  raise AssertionError(f'source tree changed after {label} build')

results=[]
for label,dest in [('main',OUT/'main output'),('staged',OUT/'staged output')]:
 inv=dest/'inventory.json'
 data=json.loads(inv.read_text())
 pdf=dest/('archive/Archive.pdf' if label=='main' else 'archivenew/ArchiveNew.pdf')
 info=subprocess.run(['/opt/homebrew/bin/pdfinfo',str(pdf)],text=True,capture_output=True,check=True).stdout
 (ART/f'{label}-pdfinfo.txt').write_text(info)
 results.append({'label':label,'output':str(dest),'inventory':str(inv),'inventory_top_keys':sorted(data.keys()),'pdf':str(pdf),'pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'pdfinfo':str(ART/f'{label}-pdfinfo.txt'),'drivers':str(dest/('archive/Archive.tex' if label=='main' else 'archivenew/ArchiveNew.tex')),'build_log':str(dest/('archive/Archive.log' if label=='main' else 'archivenew/ArchiveNew.log'))})
final=snapshot(SOURCE); (ART/'source-snapshot-after-previews.json').write_text(json.dumps(final,indent=2)+'\n')
if final['canonical_sha256']!=initial['canonical_sha256']: raise AssertionError('source tree changed across previews')
proof={'source_pin_before':'b4cb930cf5adc44502db263fc4a874da07f08ec9','perl':subprocess.run([PERL,'-e','print $^V'],text=True,capture_output=True,check=True).stdout,'pdflatex':subprocess.run([TEX,'--version'],text=True,capture_output=True,check=True).stdout.splitlines()[0],'commands':commands,'results':results,'source_snapshots_equal':initial['canonical_sha256']==final['canonical_sha256'],'snapshot_counts':{'files':initial['files'],'directories':initial['directories'],'symlinks':initial['symlinks']},'snapshot_sha256':initial['canonical_sha256']}
(ART/'build-preview-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps(proof,indent=2))
