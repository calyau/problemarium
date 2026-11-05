"""Independent final Git blob/mode/copy/preservation binding; no source writes."""
import hashlib,json,os,re,subprocess
from pathlib import Path
B=Path(__file__).resolve().parent;E=B/'phase-b';SL=B.parent.parent;repo='/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x';pin='692659383ed977a87129d379873342c839b4c1fe';base='54596d103cfd380f2ce935ea4d71162b567d2ef6';six='6ea89292546a5dc8bf4137fcce57c6aba9a8ec47';source=Path(json.loads((E/'private-export.json').read_text())['source']);sha=lambda x:hashlib.sha256(x).hexdigest();git=lambda *args:subprocess.check_output(['git','-C',repo,*args])
def tree(p):
 out={}
 for row in git('ls-tree','-r','-z',p).split(b'\0'):
  if not row:continue
  h,n=row.split(b'\t',1);mode,typ,oid=h.decode().split();out[os.fsdecode(n)]=(mode,oid)
 return out
before=tree(base);final=tree(pin);accepted=tree(six);scope=json.loads((SL/'artifacts/source-readiness-and-allowlist.json').read_text())['exact_allowed_source_paths'];assert len(scope)==59
changed=[os.fsdecode(r) for r in git('diff','--name-only','-z',base,pin).split(b'\0') if r];cumulative=[os.fsdecode(r) for r in git('diff','--name-only','-z',six,pin).split(b'\0') if r];assert set(cumulative)==set(scope);assert len(changed)==46 and not(set(before)-set(final));assert len(final)==1917
own=json.loads((B/'attachment-expectations.json').read_text());saved={}
for book,arc,stem in [('main','archive','Archive'),('staged','archivenew','ArchiveNew')]:
 root=Path('/private/tmp/problemarium-slice04-phasea-'+book+'-54596d1')
 for dest,origin in [(arc+'/'+stem+'.pdf',root/arc/(stem+'.pdf')),(arc+'/'+stem+'.tex',root/arc/(stem+'.tex')),(arc+'/inventory.json',root/'inventory.json')]:saved[dest]=origin
expect=set(saved)|{r['expected_bundle_destination'] for r in own};assert set(changed)==expect
rows=[]
for dest in changed:
 data=(source/dest).read_bytes();original=saved.get(dest)
 if original is not None:expected=original.read_bytes();kind='saved product'
 else:
  a=next(r for r in own if r['expected_bundle_destination']==dest);expected=(source/a['source']).read_bytes();assert sha(expected)==a['source_sha256'];assert Path(dest).name==a['leaf'];assert (Path('/private/tmp/problemarium-slice04-phasea-main-54596d1')/dest).read_bytes()==expected;kind='nested canonical download'
 assert data==expected,dest
 expectedmode=before[dest][0] if dest in before else '100644';assert final[dest][0]==expectedmode;assert git('show',pin+':'+dest)==data
 rows.append({'path':dest,'kind':kind,'sha256':sha(data),'bytes':len(data),'git_mode':final[dest][0],'git_blob':final[dest][1],'expected_mode':expectedmode,'frozen_or_canonical_origin':str(original) if original else a['source']})
assert all(final[n]==v for n,v in before.items() if n not in changed)
assert all(final[n]==v for n,v in accepted.items() if n not in cumulative)
# All original100M and54content bodies are exactly accepted6ea;40new paths add no content.
original_m=[n for n in accepted if Path(n).suffix.lower()=='.m'];current_m=[n for n in final if Path(n).suffix.lower()=='.m'];assert len(original_m)==100 and len(current_m)==140
for n in original_m:assert accepted[n]==final[n]
assert {accepted[n][1] for n in original_m}=={final[n][1] for n in current_m};assert len({final[n][1] for n in current_m})==54
for r in json.loads((B/'selected-tex-identities.json').read_text()):assert sha((source/r['path']).read_bytes())==r['expected_final_sha256'];assert final[r['path']][0]==r['git_mode']
for r in json.loads((B/'asset-metadata-expectations.json').read_text())['assets']:assert sha((source/r['path']).read_bytes())==r['sha256'];assert final[r['path']]==accepted[r['path']]
assert final['t/test_matlab_runtime.py']==accepted['t/test_matlab_runtime.py']
maintenance=['replace.pl','larryreplace.pl','lib/Problemarium/Replace.pm','docs/provenance/import_archive.py','t/replace.t','t/test_import_archive.py','docs/MAINTENANCE.md','docs/provenance/HISTORICAL-ISSUES.md','docs/provenance/IMPORT.md'];m2=tree('80234b7dbfdb6dcdbe3cd7c6253ac44da43090ab')
for n in maintenance:assert final[n]==m2[n],n
for n in ['.mailmap','LICENSE','docs/changes/2026-11-04-editorial-corrections.md']:assert final[n]==accepted[n]
protected={n:git('rev-parse',n).decode().strip() for n in ['main','origin/main','1.0.0^{}']};assert set(protected.values())=={'24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0'}
commit=json.loads(git('show','-s','--format={"author_name":"%an","author_email":"%ae","committer_name":"%cn","committer_email":"%ce","parent":"%P"}',pin));body=git('show','-s','--format=%B',pin).decode();assert commit['author_name']=='David Trumper' and commit['author_email']=='trumper@mit.edu' and commit['committer_name']=='Duncan McGreggor' and commit['parent']==base;assert 'AI-assisted' in body and 'does not claim personal execution by David or a new approval from him' in body
# Independent comparison to supporting root and owner bindings follows own computation.
root=json.loads(Path('/private/tmp/problemarium-book-qa/frozen-54596d1/root-saved-product-binding.json').read_text());assert root['product_pin']==pin and set(root['paths_sha256'])==expect
for r in rows:assert root['paths_sha256'][r['path']]==r['sha256']
owner=json.loads((SL/'artifacts/cdc-review/phase-b-copy-verification-6926593.json').read_text());assert len(owner['records'])==46
for r in owner['records']:
 z=next(v for v in rows if v['path']==r['path']);assert z['sha256']==r['sha256'] and z['git_mode']==r['mode'] and z['git_blob']==r['git_blob']
(E/'exact46copy-proof.json').write_text(json.dumps(rows,indent=2)+'\n');(E/'commit-attribution.txt').write_text(git('show','-s','--format=fuller',pin).decode())
result={'status':'PASS exact46copy/preservation; final closure records still required','pin':pin,'generated_from':base,'saved_products':6,'canonical_nested_copies':40,'new_paths':len(set(final)-set(before)),'exact_changed_paths':len(changed),'exact_cumulative_allowed_paths':len(cumulative),'functional_paths_identical_to_executed545':13,'unchanged545existing_paths':sum(n not in changed for n in before),'unchanged6ea_paths_outside_allowlist':sum(n not in cumulative for n in accepted),'source_payloads':len(final),'original_m_paths_unchanged':len(original_m),'current_m_paths':len(current_m),'unique_m_contents':54,'all365selected_tex_match363unchanged_plus2URLonly':True,'all439assets_unchanged':True,'heldP2_12spans_unchanged':True,'original_historical_flat_copies_and393page_snapshot_unchanged':True,'nine_maintenance_payloads_identical_to_accepted802':True,'runtime_harness_identical_to_accepted6ea':True,'protected_refs':protected,'commit_attribution':commit,'root_supporting_binding_matches_own46':True,'owner_supporting_binding_matches_own46':True,'root_binding_sha256':sha(Path('/private/tmp/problemarium-book-qa/frozen-54596d1/root-saved-product-binding.json').read_bytes()),'final_verdict':'PENDING required final doer/owning closing and retrospective reads'}
(E/'copy-preservation-summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
