#!/usr/bin/env python3
"""Bind Arc3's exact five-path tree delta and preserved products to Git objects."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

SOURCE=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
BASE='692659383ed977a87129d379873342c839b4c1fe'
FINAL='4b51208eea7a47f1772775b5aab9b857270cac08'
ALLOWED={b'Archive.bat',b'Autorunperl.bat',b'README.md',b'docs/BUILDING.md',b'docs/provenance/CONTRIBUTORS.md'}
ARC2=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice04-corrected-books')
READINESS=ARC2/'artifacts/source-readiness-and-allowlist.json'
COPY_MANIFEST=ARC2/'artifacts/phase-b-copy-manifest.json'

def tree(rev):
    raw=subprocess.check_output(['git','ls-tree','-rz','--full-tree',rev],cwd=SOURCE)
    result={}
    for entry in raw.split(b'\0'):
        if not entry: continue
        metadata,path=entry.split(b'\t',1)
        mode,objtype,oid=metadata.decode('ascii').split(' ')
        result[path]={'mode':mode,'type':objtype,'oid':oid}
    return result

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def blob(rev,path): return subprocess.check_output(['git','show',f'{rev}:{os.fsdecode(path)}'],cwd=SOURCE)

before=tree(BASE);after=tree(FINAL)
allpaths=set(before)|set(after)
diff=sorted(p for p in allpaths if before.get(p)!=after.get(p))
readiness=json.loads(READINESS.read_text())
products=json.loads(COPY_MANIFEST.read_text())['copies']
product_paths={os.fsencode(r.get('destination') or r.get('path')) for r in products}
selected_tex={os.fsencode(p) for p in readiness['selected_tex_paths']}
assets={os.fsencode(p) for p in readiness['selected_unique_asset_paths']}
exports={os.fsencode(r['source']) for r in readiness['export_map']}
runtime={os.fsencode(p) for p in ['Archive.pl','ArchiveNew.pl','lib/Problemarium/Builder.pm','archive/ArchiveHeader.tex','archivenew/ArchiveNewHeader.tex','archive/nosolution.tex','archivenew/nosolution.tex']}

mismatches=[]
for label,paths in [('saved_products_46',product_paths),('selected_teaching_tex_365',selected_tex),('selected_assets_439',assets),('canonical_export_sources_40',exports),('runtime_wrappers_modules_headers_messages',runtime)]:
 for p in sorted(paths):
  if p not in before or p not in after or before[p]!=after[p]:
   mismatches.append({'group':label,'path':os.fsdecode(p),'before':before.get(p),'after':after.get(p)})

product_worktree=[]
for row in products:
 rel=row.get('destination') or row.get('path')
 p=SOURCE/rel
 raw=p.read_bytes() if p.is_file() else None
 expected=row['sha256']
 mode=format(p.stat().st_mode&0o777,'04o') if p.exists() else None
 expected_mode=row.get('mode_octal')
 if expected_mode:
  expected_mode=format(int(expected_mode,8),'04o')
 if raw is None or sha_bytes(raw)!=expected or (expected_mode and mode!=expected_mode):
  mismatches.append({'group':'saved_product_worktree','path':rel,'sha256':sha_bytes(raw) if raw else None,'expected_sha256':expected,'mode':mode,'expected_mode':expected_mode})
 product_worktree.append({'path':rel,'sha256':sha_bytes(raw) if raw else None,'mode':mode})

historical=[]
for name in [b'Archive.bat',b'Autorunperl.bat']:
 old=before.get(name)
 tagoid=subprocess.check_output(['git','rev-parse',f'1.0.0^{{}}:{os.fsdecode(name)}'],cwd=SOURCE,text=True).strip()
 bytes1=blob('1.0.0^{}',name)
 expected_sha='415fd6795a0479fa26c30f3bf740fb74b067e14b6c66c2e6e576348249ccfe7b' if name==b'Archive.bat' else '9f10d86cf6e531005abdab2aa4273c30e060c21055ceefa927636aadcb50f291'
 historical.append({'path':os.fsdecode(name),'baseline_692_mode':old['mode'],'baseline_692_oid':old['oid'],'peeled_1_0_0_oid':tagoid,'peeled_1_0_0_sha256':sha_bytes(bytes1),'sha256_matches_pre_edit':sha_bytes(bytes1)==expected_sha,'absent_from_final_tree':name not in after})

ref_names=['main','origin/main','1.0.0^{}']
refs={r:subprocess.check_output(['git','rev-parse',r],cwd=SOURCE,text=True).strip() for r in ref_names}
status=subprocess.check_output(['git','status','--porcelain'],cwd=SOURCE,text=True)
result={
 'baseline':BASE,'final':FINAL,'source_status_clean':not status,'status_porcelain':status,
 'tracked_files_before':len(before),'tracked_files_after':len(after),
 'exact_changed_paths':[os.fsdecode(p) for p in diff],
 'exact_five_path_delta':set(diff)==ALLOWED,
 'unchanged_common_path_count':sum(1 for p in set(before)&set(after) if before[p]==after[p] and p not in ALLOWED),
 'preservation_groups':{'saved_products_46':len(product_paths),'selected_teaching_tex_365':len(selected_tex),'selected_assets_439':len(assets),'canonical_export_sources_40':len(exports),'runtime_wrappers_modules_headers_messages':len(runtime)},
 'group_mismatch_count':len(mismatches),'mismatches':mismatches,
 'product_worktree_records':product_worktree,
 'historical_launchers':historical,
 'protected_refs':refs,
 'expected_protected_ref': '24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0',
 'status':'PASS' if set(diff)==ALLOWED and not mismatches and not status and all(v=='24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0' for v in refs.values()) and all(r['sha256_matches_pre_edit'] and r['absent_from_final_tree'] for r in historical) else 'FAIL'
}
out=Path('/private/tmp/problemarium-arc3-mac-4b51208-run01/evidence/source-preservation-summary.json')
out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='product_worktree_records'},indent=2,ensure_ascii=False))
raise SystemExit(result['status']!='PASS')
