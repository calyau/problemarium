from pathlib import Path
import subprocess,json,re,hashlib
src=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x'); planning=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning'); a=planning/'project02-perl-rehabilitation/arc01-modern-perl-rebuild/artifacts/fresh-composition'
def git(*args): return subprocess.check_output(['git','-C',str(src),*args]).decode()
baseline='24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0'; pin='b4cb930cf5adc44502db263fc4a874da07f08ec9'
paths=['Problems','ProblemsNew','archive/Auxfiles','docs/provenance/archive-manifest.json','.mailmap','archive/ArchiveWithSolutions.tex','archive/ArchiveWithSolutions.pdf']
preserved={path:{'baseline':git('rev-parse',baseline+':'+path).strip(),'candidate':git('rev-parse',pin+':'+path).strip()} for path in paths}
assert all(row['baseline']==row['candidate'] for row in preserved.values())
assert not git('diff',baseline,pin,'--',*paths)
assert git('rev-parse','HEAD').strip()==pin and git('status','--porcelain=v1')==''
assert git('rev-parse','main','1.0.0^{}').splitlines()==[baseline,baseline]
findings=json.loads((planning/'project01-legacy-assessment/slice01-full-audit/artifacts/2026.11.02-findings.json').read_text())
ids=[r['id'] for r in findings]
ledger=(planning/'project02-perl-rehabilitation/ledger.md').read_text(); rows=re.findall(r'^\| ([A-Z][A-Z0-9-]+) \|',ledger,re.M)
assert set(ids)<=set(rows) and len(ids)==22 and len(set(rows))==len(rows)
tracked=git('ls-files','-z').split('\0')[:-1]
markers=[p for p in tracked if re.search(r'(^|/)(version|package(?:-lock)?\.json|pyproject\.toml|cargo\.toml|makefile)$',p,re.I)]
lines=[]
for path in tracked:
 if path.lower().endswith(('.pl','.pm')) or Path(path).name.startswith('README') or path=='docs/BUILDING.md':
  for n,line in enumerate((src/path).read_text(errors='replace').splitlines(),1):
   if re.search(r'version|\$VERSION|1\.1\.0|1\.0\.0',line,re.I): lines.append({'path':path,'line':n,'text':line})
# Every exported file must match the exact candidate Git blob; dirs are preserved by full before/after snapshots.
copy=json.loads((a/'linux/source-before.json').read_text()); files={r['path']:r for r in copy if r['type']=='file'}
assert set(files)==set(tracked)
for path in tracked:
 blob=subprocess.check_output(['git','-C',str(src),'show',pin+':'+path])
 assert hashlib.sha256(blob).hexdigest()==files[path]['sha256'],path
result={'source_pin':pin,'source_clean':True,'main':baseline,'tag_1_0_0_peeled':baseline,'preserved_objects':preserved,'all_audit_ids':ids,'audit_count':len(ids),'project_row_count':len(rows),'project_row_ids':rows,'missing_audit_ids':sorted(set(ids)-set(rows)),'exported_source_files_match_candidate':len(files),'version_named_candidates':markers,'version_text_candidates':lines,'version_step':'no-op: no authoritative current Problemarium marker; historical release/third-party utility versions remain'}
(a/'preservation-and-obligations.json').write_text(json.dumps(result,indent=2)+'\n')
retained=[]
for name in ['prove-macos.log','linux/prove-linux.log']:
 f=planning/'project02-perl-rehabilitation/arc01-modern-perl-rebuild/slice01-safe-book-builder/artifacts/cdc-84aec0a'/name
 text=f.read_text(errors='replace')
 retained.append({'path':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'result_lines':[x for x in text.splitlines() if re.search(r'All tests|Files=|Result:|\.\. ok|1\.\.144',x)]})
(a/'retained-test-evidence.json').write_text(json.dumps(retained,indent=2)+'\n')
config=subprocess.check_output(['docker','exec','problemarium-project02-linux','sh','-c','kpsewhich -var-value=texmf_casefold_search; kpsewhich -all texmf.cnf; /usr/local/bin/perl -e \'print "$^V\\n"\'']).decode()
(a/'linux-default-configuration.txt').write_text(config)
print('Preservation matches all',len(preserved),'tracked paths/trees; all',len(ids),'audit IDs accounted; project rows',len(rows)); print('Exact exported candidate file population',len(files));print('Marker filenames',markers);print(config)
