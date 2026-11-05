#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,subprocess
ROOT=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
ART=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice01-editorial-corrections/artifacts')
REV='e00afcb05ccf7e99cb60af0c48e9a27cf13543d4'
snap=json.loads((ART/'source-snapshot-before-previews.json').read_text())
actual={x['path']:x for x in snap['entries'] if x['type'] in ('file','symlink')}
tree=subprocess.check_output(['git','-C',str(ROOT),'ls-tree','-r','-z',REV])
expected={}
for ent in tree.split(b'\0'):
 if not ent: continue
 meta,path=ent.split(b'\t',1); mode,kind,oid=meta.split(b' '); rel=path.decode('utf-8','surrogateescape')
 expected[rel]={'mode':mode.decode(),'type':kind.decode(),'oid':oid.decode()}
missing=sorted(set(expected)-set(actual)); extra=sorted(set(actual)-set(expected)); mismatches=[]
for rel,item in expected.items():
 if rel not in actual: continue
 if item['type']=='blob':
  data=subprocess.check_output(['git','-C',str(ROOT),'cat-file','blob',item['oid']])
  h=hashlib.sha256(data).hexdigest()
  if actual[rel]['type']!='file' or actual[rel].get('sha256')!=h:
   mismatches.append({'path':rel,'git_sha256':h,'snapshot_sha256':actual[rel].get('sha256'),'snapshot_type':actual[rel]['type']})
 elif item['type']=='commit':
  mismatches.append({'path':rel,'issue':'unexpected submodule'})
if missing or extra!=['.git'] or mismatches: raise AssertionError({'missing':missing,'extra':extra,'mismatches':mismatches})
proof={'snapshot_record':'source-snapshot-before-previews.json (after-previews snapshot has same canonical hash)','preview_source_state':'worktree changes subsequently committed without further content edits','content_commit':REV,'git_tree_entry_count':len(expected),'snapshot_file_or_symlink_entry_count':len(actual),'extra_path':'.git','extra_path_interpretation':'administrative linked-worktree pointer file, not a project source path; excluded from Git tree','missing_git_paths':missing,'blob_mismatches':mismatches,'git_paths_byte_identity':'all exact Git-tree blob contents SHA256-match the build-time snapshot','build_time_head':'b4cb930cf5adc44502db263fc4a874da07f08ec9','result':'PASS'}
(ART/'build-snapshot-vs-commit.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps(proof,indent=2))
