import hashlib,json,subprocess
from pathlib import Path
src=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
art=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc04-authorized-diffeq1-followup/slice01-two-span-correction/artifacts/cdc-review')
def git(*a):return subprocess.check_output(['git',*a],cwd=src)
def tree(ref):
 out={}
 for row in git('ls-tree','-r','-z',ref).split(b'\0'):
  if row:
   meta,name=row.split(b'\t',1); mode,kind,blob=meta.split();out[name]=(mode,kind,blob)
 return out
baseline='4b51208eea7a47f1772775b5aab9b857270cac08'; final=git('rev-parse','HEAD').decode().strip()
old,new=tree(baseline),tree(final)
allowed={b'Problems/10-Differential-Equations/001-diff-eq-1/diff-eq-1-solution.tex',b'docs/changes/2026-11-05-diffeq1-corrections.md',b'archive/Archive.pdf'}
changed={p for p in old.keys()|new.keys() if old.get(p)!=new.get(p)}
assert changed==allowed,changed
assert not git('status','--porcelain');assert git('branch','--show-current').strip()==b'release/1.1.x'
assert len(old)==1915 and len(new)==1916
unchanged=sum(p in new and new[p]==r for p,r in old.items());assert unchanged==1913
for p,(mode,kind,blob) in new.items():
 data=(src/Path(p.decode('utf-8','surrogateescape'))).read_bytes()
 assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest().encode()==blob
 assert ((src/Path(p.decode('utf-8','surrogateescape'))).stat().st_mode & 0o111 !=0)==(mode==b'100755')
expected={b'archive/Archive.pdf':'1d7046fd7c9c3a7f241cb2588c72bd8acf157285440b8db1321e7fa9f38fc7af',b'Problems/10-Differential-Equations/001-diff-eq-1/diff-eq-1-solution.tex':'0ea60028d1592ca9e4f9d17cc1f14520e852bba627b0849e137606edf6ad9e7e'}
for p,sha in expected.items():assert hashlib.sha256((src/p.decode()).read_bytes()).hexdigest()==sha;assert new[p][0]==b'100755'
refs={r:git('rev-parse',r).decode().strip() for r in ['main','origin/main','release/1.0.x','1.0.0^{}','1.0.0']}
for r,v in refs.items():assert v==('5fd3b0b2cfb4c0b86d70edfa8a284c0acce23b01' if r=='1.0.0' else '24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0')
record={'baseline':baseline,'final_pin':final,'source_status':'clean','tracked_files':len(new),'unchanged_baseline_records':unchanged,'exact_changed_paths':[p.decode() for p in sorted(changed)],'all_actual_worktree_payload_hashes_and_executable_modes_match_git':True,'expected_sha256s':{p.decode():v for p,v in expected.items()},'protected_refs':refs,'prior_saved_products_unchanged_except_checked_main':True,'all_staged_downloads_assets_M_drivers_inventories_unchanged_by_complete_tree_comparison':True,'status':'PASS actual owning source/product binding; final companion/fresh/closure separate'}
(art/'final-source-binding.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2))
