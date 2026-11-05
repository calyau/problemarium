#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,re,subprocess
ROOT=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
ART=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice01-editorial-corrections/artifacts')
BASE='b4cb930cf5adc44502db263fc4a874da07f08ec9'; CONTENT='e00afcb05ccf7e99cb60af0c48e9a27cf13543d4'
rel='Problems/10-Differential-Equations/002-diff-eq-2/diff-eq-2.tex'
def show(rev,path): return subprocess.check_output(['git','-C',str(ROOT),'show',f'{rev}:{path}'])
orig=show(BASE,rel).decode('cp1252'); corrected=show(CONTENT,rel).decode('cp1252')
labels=lambda s:re.findall(r'\\item\[\(([a-e])\)\]',s)
orig_labels=labels(orig); corrected_labels=labels(corrected)
if orig_labels!=list('abccd') or corrected_labels!=list('abcde'): raise AssertionError((orig_labels,corrected_labels))
# Convolve coefficients in ascending-power form for the four factors.
poly=[1]
for c in (1,2,3,4):
 nxt=[0]*(len(poly)+1)
 for i,x in enumerate(poly): nxt[i]+=c*x; nxt[i+1]+=x
 poly=nxt
expected_ascending=[24,50,35,10,1]
if poly!=expected_ascending: raise AssertionError(poly)
# Read every row of the independent CDC structured proof and join against both
# the exact source snapshot and the actual content commit tree.
cdc=json.loads((ART/'cdc-e00afcb/build-input-commit-proof.json').read_text())
snap=json.loads((ART/'source-snapshot-before-previews.json').read_text())
snap_entries={x['path']:x for x in snap['entries'] if x['type'] in ('file','symlink')}
checks=cdc['checks']
if len(checks)!=1865 or len({x['path'] for x in checks})!=1865: raise AssertionError('CDC payload rows are incomplete or duplicated')
if cdc['commit']!=CONTENT or cdc['build_head_before_commit']!=BASE: raise AssertionError('CDC pin/readback mismatch')
if cdc['all_build_input_payloads_equal_committed_blobs'] is not True: raise AssertionError('CDC proof global result is not PASS')
if cdc['additional_snapshot_files']!=['.git (worktree pointer file)']: raise AssertionError('unexpected additional snapshot path')
for row in checks:
 x=snap_entries.get(row['path'])
 if not x or x['type']!='file' or x['sha256']!=row['sha256']: raise AssertionError(f'snapshot disagreement at {row["path"]}')
tree=subprocess.check_output(['git','-C',str(ROOT),'ls-tree','-r','-z',CONTENT])
gitrows={}
for ent in tree.split(b'\0'):
 if not ent:continue
 meta,path=ent.split(b'\t',1); mode,kind,oid=meta.split(b' '); name=path.decode('utf-8','surrogateescape')
 if kind!=b'blob': raise AssertionError(f'non-blob source entry: {name}')
 data=subprocess.check_output(['git','-C',str(ROOT),'cat-file','blob',oid.decode()])
 gitrows[name]=(mode.decode(),hashlib.sha256(data).hexdigest())
if set(gitrows)!={x['path'] for x in checks}: raise AssertionError('CDC rows do not cover exact Git tree path set')
for row in checks:
 if gitrows[row['path']]!=(row['git_mode'],row['sha256']): raise AssertionError(f'CDC row differs from commit blob: {row["path"]}')
proof={'baseline_statement':BASE,'corrected_statement_commit':CONTENT,'original_item_sequence':orig_labels,'corrected_item_sequence':corrected_labels,'polynomial_coefficients_descending':[1,10,35,50,24],'expanded_coefficients_ascending':poly,'identity':'s^4 + 10s^3 + 35s^2 + 50s + 24 = (s+1)(s+2)(s+3)(s+4)','cdc_proof_path':'artifacts/cdc-e00afcb/build-input-commit-proof.json','cdc_check_rows_read_and_joined':len(checks),'cdc_rows_unique':len({x['path'] for x in checks})==len(checks),'git_tree_payload_paths':len(gitrows),'all_cdc_rows_match_snapshot_and_e00_git_blob':True,'snapshot_files':cdc['snapshot_files'],'git_payload_files':cdc['git_payload_files'],'additional_snapshot_file':cdc['additional_snapshot_files'][0],'snapshot_directories':snap['directories'],'snapshot_symlinks':snap['symlinks'],'build_time_head':cdc['build_head_before_commit'],'committed_build_input_identity':cdc['commit'],'interpretation':cdc['interpretation'],'result':'PASS'}
(ART/'iteration01-input-proof-review.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps(proof,indent=2))
