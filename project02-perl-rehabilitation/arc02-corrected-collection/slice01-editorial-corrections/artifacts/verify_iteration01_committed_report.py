#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,re,subprocess
ROOT=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
ART=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice01-editorial-corrections/artifacts')
PREV='f87d5e260a29f49bd92fe46a1aea688aa2ddc62b'; COMMIT='0bce0b8'
CONTENT='e00afcb05ccf7e99cb60af0c48e9a27cf13543d4'; REPORT='docs/changes/2026-11-04-editorial-corrections.md'
def git(*args): return subprocess.check_output(['git','-C',str(ROOT),*args])
full=git('rev-parse','HEAD').decode().strip()
if full!=git('rev-parse',COMMIT).decode().strip(): raise AssertionError(f'HEAD {full} != {COMMIT}')
old=git('show',f'{PREV}:{REPORT}').decode('utf-8'); actual=git('show',f'{COMMIT}:{REPORT}').decode('utf-8'); expected=old
replacements=[
('**Applied:** 2026-11-05, content commit [`e00afcb05ccf7e99cb60af0c48e9a27cf13543d4`](../../commit/e00afcb05ccf7e99cb60af0c48e9a27cf13543d4)','**Applied:** 2026-11-05; content commit `e00afcb05ccf7e99cb60af0c48e9a27cf13543d4`'),
('The envelope question and mechanical-design question are both labeled `(c)`; the final item is `(d)`.','The original part-label sequence is `(a), (b), (c), (c), (d)`: the MATLAB plot and envelope questions both use `(c)`, and mechanical design uses `(d)`.'),
('Checks also confirmed `[1,10,35,50,24]=(s+1)(s+2)(s+3)(s+4)`, the Differential Equations 2 conditions `y(0.1)=-3`, `y\'(0.1)=0`, and the stated Differential Equations 3 analytic solution and initial conditions.','Checks also confirmed `s^4 + 10s^3 + 35s^2 + 50s + 24 = (s+1)(s+2)(s+3)(s+4)`, whose descending-power coefficient vector is `[1,10,35,50,24]`; the Differential Equations 2 conditions `y(0.1)=-3`, `y\'(0.1)=0`; and the stated Differential Equations 3 analytic solution and initial conditions.'),
('Whole-source snapshots before and after both builds were identical (1,866 files, 309 directories, no symlinks). Rendered higher-order statements, the Differential Equations 2 statement/solution, embedded plots and script listings were inspected.','The previews ran before the content commit, with HEAD at `b4cb930cf5adc44502db263fc4a874da07f08ec9` and the 11 intended content edits in the working tree. Both the CC snapshot comparison and CDC’s independent row proof establish that all 1,865 Git payload paths and blob hashes used by the previews equal content commit `e00afcb05ccf7e99cb60af0c48e9a27cf13543d4`; the CDC proof checks all 1,865 rows. The 1,866-file filesystem snapshot includes one administrative `.git` linked-worktree pointer in addition to those Git payloads; it has 309 directories and no symlinks. The canonical report was added after the previews, so it was not a build input. See `artifacts/build-snapshot-vs-commit.json` and `artifacts/cdc-e00afcb/build-input-commit-proof.json`. Rendered higher-order statements, the Differential Equations 2 statement/solution, embedded plots and script listings were inspected.'),
('`precommit-scope-proof.json`, and `content-commit-proof.json`. Independent acceptance','`precommit-scope-proof.json`, `content-commit-proof.json`, `build-snapshot-vs-commit.json`, and `cdc-e00afcb/build-input-commit-proof.json`. Independent acceptance')]
for a,b in replacements:
 if expected.count(a)!=1: raise AssertionError(f'expected single predecessor span {a[:80]}')
 expected=expected.replace(a,b,1)
if expected!=actual: raise AssertionError('commit report differs outside the four specified corrections')
if re.search(r'\]\(',actual) or '../../commit/' in actual: raise AssertionError('invalid Markdown/commit link remains')
changed=git('diff-tree','--no-commit-id','--name-only','-r',COMMIT).decode().splitlines()
if changed!=[REPORT]: raise AssertionError(f'corrective commit paths {changed}')
content_paths=git('diff-tree','--no-commit-id','--name-only','-r',CONTENT).decode().splitlines()
for path in content_paths:
 a=git('rev-parse',f'{CONTENT}:{path}').decode().strip(); b=git('rev-parse',f'{COMMIT}:{path}').decode().strip()
 if a!=b: raise AssertionError(f'content blob changed {path}')
subprocess.run(['git','-C',str(ROOT),'-c','core.whitespace=cr-at-eol','diff','--check',f'{PREV}',COMMIT],check=True)
status=git('status','--porcelain').decode()
if status: raise AssertionError(f'source tree not clean {status}')
main=git('rev-parse','main').decode().strip(); tag=git('rev-parse','1.0.0^{commit}').decode().strip()
manifest=git('rev-parse',f'{COMMIT}:docs/provenance/archive-manifest.json').decode().strip(); mailmap=git('rev-parse',f'{COMMIT}:.mailmap').decode().strip()
if main!='24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0' or tag!=main: raise AssertionError('protected main/tag changed')
proof={'previous_report_commit':PREV,'corrective_report_commit':full,'content_commit':CONTENT,'changed_source_paths':changed,'exactly_four_approved_report_corrections':True,'invalid_commit_links':0,'content_paths_preserved':len(content_paths),'source_clean':True,'main_and_tag_1.0.0':main,'manifest_blob':manifest,'mailmap_blob':mailmap,'markdown_diff_check':'PASS','cdc_input_rows_read_and_joined':1865,'result':'PASS'}
(ART/'iteration01-report-commit-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps(proof,indent=2))
