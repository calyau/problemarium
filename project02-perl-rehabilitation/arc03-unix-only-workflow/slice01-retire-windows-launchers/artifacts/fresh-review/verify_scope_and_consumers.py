"""Independent final Arc3 scope/preservation and reused own actual-PDF consumer checks."""
import hashlib,importlib.util,json,os,re,shutil,subprocess,sys
from pathlib import Path
sys.dont_write_bytecode=True
B=Path(__file__).resolve().parent;SL=B.parent.parent;ARC2=SL.parent.parent/'arc02-corrected-collection';P=ARC2/'slice04-corrected-books/artifacts/fresh-review';meta=json.loads((B/'private-export.json').read_text());src=Path(meta['source']);pin=meta['pin'];base='692659383ed977a87129d379873342c839b4c1fe';repo='/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x';sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();git=lambda *a:subprocess.check_output(['git','-C',repo,*a])
def tree(p):
 out={}
 for r in git('ls-tree','-r','-z',p).split(b'\0'):
  if not r:continue
  h,n=r.split(b'\t',1);mode,typ,oid=h.decode().split();out[os.fsdecode(n)]=(mode,oid)
 return out
before=tree(base);final=tree(pin);tag=tree('1.0.0^{}');changed=[os.fsdecode(p) for p in git('diff','--name-only','-z',base,pin).split(b'\0') if p];expected={'Archive.bat','Autorunperl.bat','README.md','docs/BUILDING.md','docs/provenance/CONTRIBUTORS.md'};assert set(changed)==expected;deleted=set(before)-set(final);assert deleted=={'Archive.bat','Autorunperl.bat'};assert not(set(final)-set(before));assert len(final)==1915
for path in final:
 if path not in expected:assert final[path]==before[path]
 else:assert final[path][0]==before[path][0]
recover=[]
for p in sorted(deleted):
 old=git('show',base+':'+p);released=git('show','1.0.0:'+p);assert old==released and before[p]==tag[p];assert not(src/p).exists();recover.append({'path':p,'git_blob':tag[p][1],'mode':tag[p][0],'bytes':len(old),'sha256':hashlib.sha256(old).hexdigest()})
assert not any(Path(p).suffix.lower()=='.bat' for p in final)
products=json.loads((P/'phase-b/exact46copy-proof.json').read_text());assert len(products)==46
for r in products:assert final[r['path']]==before[r['path']] and sha(src/r['path'])==r['sha256'] and final[r['path']][0]==r['git_mode']
# Existing original contributor record is byte-retained; only the dated note is appended.
contrib='docs/provenance/CONTRIBUTORS.md';old=git('show',base+':'+contrib);assert (src/contrib).read_bytes().startswith(old);assert '## Windows launcher retirement (2026-11-05)' in (src/contrib).read_text()
readme=(src/'README.md').read_text();assert 'David Cuff' in readme and 'published **1.0.0** snapshot preserves' in readme and 'supported build targets are macOS' in readme
oldread=git('show',base+':README.md').decode();assert oldread.split('## License\n',1)[1].split('## Archive provenance',1)[0]==readme.split('## License\n',1)[1].split('## Archive provenance',1)[0]
build=(src/'docs/BUILDING.md').read_text();oldbuild=git('show',base+':docs/BUILDING.md').decode();assert build[build.index('## Prerequisites'):]==oldbuild[oldbuild.index('## Prerequisites'):];assert 'Windows-1252' in build and 'macOS and Linux' in build
# Reuse exact prior tests/parser/numerical proof, not a new execution claim.
for n in ['t/build.t','t/book.t','t/test_matlab_runtime.py','t/test_import_archive.py','t/replace.t','t/test_matlab_runtime.py','Archive.pl','ArchiveNew.pl','lib/Problemarium/Builder.pm','lib/Problemarium/Replace.pm','archive/ArchiveHeader.tex','archivenew/ArchiveNewHeader.tex','archive/nosolution.tex','archivenew/nosolution.tex']:assert final[n]==before[n]
refs={n:git('rev-parse',n).decode().strip() for n in ['main','origin/main','1.0.0^{}','1.0.0']};assert {refs[n] for n in ['main','origin/main','1.0.0^{}']}=={'24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0'}
for n in ['.mailmap','LICENSE','docs/provenance/archive-manifest.json','docs/changes/2026-11-04-editorial-corrections.md']:
 if n in final:assert final[n]==before[n]
metadata=git('show','-s','--format=%an <%ae>%n%cn <%ce>%n%B',pin).decode();assert metadata.startswith('Duncan McGreggor <oubiwann@gmail.com>\nDuncan McGreggor <oubiwann@gmail.com>\n')
# No current supported Windows execution dependency: inherited active code exact, historical classifications retained.
active=['Archive.pl','ArchiveNew.pl','lib/Problemarium/Builder.pm','lib/Problemarium/Replace.pm','replace.pl','larryreplace.pl','docs/provenance/import_archive.py'];scan=[]
for n in active:
 text=(src/n).read_text(errors='replace');hits=[{'line':i,'text':l} for i,l in enumerate(text.splitlines(),1) if re.search(r'Windows|Win32|MSWin|COMSPEC|cmd\.exe|\.bat|dos2unix|(?<![A-Za-z])[A-Z]:\\',l,re.I)];scan.append({'path':n,'matches':hits})
# Actual final outputs against own original source-derived expectations; no author prototype use.
helper=P/'check_actual_books.py';spec=importlib.util.spec_from_file_location('own_prior_consumer',helper);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);run=json.loads((B/'linux/run-summary.json').read_text())
for book in ['main','staged']:
 mod.check(book,run[book+'_output'],B/'linux',pin)
 arc='archive' if book=='main' else 'archivenew';stem='Archive' if book=='main' else 'ArchiveNew';out=Path(run[book+'_output']);dest=B/'linux'/(book+'-text.txt');r=subprocess.run(['pdftotext','-layout',str(out/arc/(stem+'.pdf')),str(dest)],capture_output=True,text=True);assert r.returncode==0;assert dest.read_bytes()==(P/'actual-final-linux'/(book+'-text.txt')).read_bytes()
 for rel in ['inventory.json',arc+'/'+stem+'.tex',arc+'/figure-geometry.tsv']:
  if rel.endswith('.json'):assert json.loads((out/rel).read_text())==json.loads((Path('/private/tmp/problemarium-slice04-phasea-'+book+'-54596d1')/rel).read_text())
  else:assert (out/rel).read_bytes()==(Path('/private/tmp/problemarium-slice04-phasea-'+book+'-54596d1')/rel).read_bytes()
 # Retain actual matching output files/downloads without duplicating large verification PDFs.
 saved=B/'linux'/(book+'-products')
 for rel in ['inventory.json',arc+'/'+stem+'.tex',arc+'/'+stem+'.aux',arc+'/figure-geometry.tsv']+[arc+'/pdflatex-pass-'+str(n)+'.log' for n in [1,2,3]]:
  target=saved/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(out/rel,target)
 for a in json.loads((out/'inventory.json').read_text())['attachments']:
  target=saved/a['destination'];target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(out/a['destination'],target)
root=json.loads(Path('/private/tmp/problemarium-book-qa/frozen-54596d1/root-final-source-binding.json').read_text());assert root['pin']==pin and root['base']==base
result={'status':'PASS executed scope/preservation/Linux consumers; closure-record reads and final verdict pending','pin':pin,'baseline':base,'exact_five_changed_paths':changed,'deleted':sorted(deleted),'unchanged_existing_payloads_outside_scope':sum(n not in expected for n in final),'source_files':len(final),'all46accepted_products_bytes_modes_unchanged':True,'all_production_teaching_assets_scripts_and_test_inputs_unchanged':True,'full_contributor_history_prefix_retained':True,'build_commands_reader_encoding_and_limits_unchanged':True,'copyright_credits_and_software_license_preserved':True,'launcher_recovery_at_1_0_0':recover,'protected_refs':refs,'maintenance_attribution':metadata,'actual_linux_consumers':'428stable/420aliases/371refs/446figures/40local+2historical; all correct; full text exact prior Linux545','all_state_text_pages_exact_prior_linux':True,'reused_consumer_helper':str(helper),'helper_sha256':sha(helper),'supported_code_platform_scan':scan,'supporting_root_binding_sha256':sha('/private/tmp/problemarium-book-qa/frozen-54596d1/root-final-source-binding.json'),'root_witness_compared_after_own_proof':True}
(B/'source-and-consumer-summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['supported_code_platform_scan','maintenance_attribution','launcher_recovery_at_1_0_0','protected_refs']},indent=2))
