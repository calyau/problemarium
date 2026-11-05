#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,re,subprocess
ROOT=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
ART=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice01-editorial-corrections/artifacts')
BASE='f87d5e260a29f49bd92fe46a1aea688aa2ddc62b'; CONTENT='e00afcb05ccf7e99cb60af0c48e9a27cf13543d4'
REPORT='docs/changes/2026-11-04-editorial-corrections.md'
HEAD=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()
if HEAD!=BASE: raise AssertionError(f'expected frozen predecessor {BASE}, got {HEAD}')
before=subprocess.check_output(['git','-C',str(ROOT),'show',f'{BASE}:{REPORT}'])
after=(ROOT/REPORT).read_bytes(); expected=before
replacements=[
(b'- **Applied:** 2026-11-05, content commit [`e00afcb05ccf7e99cb60af0c48e9a27cf13543d4`](../../commit/e00afcb05ccf7e99cb60af0c48e9a27cf13543d4)',b'- **Applied:** 2026-11-05; content commit `e00afcb05ccf7e99cb60af0c48e9a27cf13543d4`'),
(b'The envelope question and mechanical-design question are both labeled `(c)`; the final item is `(d)`.',b'The original part-label sequence is `(a), (b), (c), (c), (d)`: the MATLAB plot and envelope questions both use `(c)`, and mechanical design uses `(d)`.'),
(b'Checks also confirmed `[1,10,35,50,24]=(s+1)(s+2)(s+3)(s+4)`, the Differential Equations 2 conditions `y(0.1)=-3`, `y\'(0.1)=0`, and the stated Differential Equations 3 analytic solution and initial conditions.',b'Checks also confirmed `s^4 + 10s^3 + 35s^2 + 50s + 24 = (s+1)(s+2)(s+3)(s+4)`, whose descending-power coefficient vector is `[1,10,35,50,24]`; the Differential Equations 2 conditions `y(0.1)=-3`, `y\'(0.1)=0`; and the stated Differential Equations 3 analytic solution and initial conditions.'),
(b'Whole-source snapshots before and after both builds were identical (1,866 files, 309 directories, no symlinks). Rendered higher-order statements, the Differential Equations 2 statement/solution, embedded plots and script listings were inspected.',b'The previews ran before the content commit, with HEAD at `b4cb930cf5adc44502db263fc4a874da07f08ec9` and the 11 intended content edits in the working tree. Both the CC snapshot comparison and CDC\xe2\x80\x99s independent row proof establish that all 1,865 Git payload paths and blob hashes used by the previews equal content commit `e00afcb05ccf7e99cb60af0c48e9a27cf13543d4`; the CDC proof checks all 1,865 rows. The 1,866-file filesystem snapshot includes one administrative `.git` linked-worktree pointer in addition to those Git payloads; it has 309 directories and no symlinks. The canonical report was added after the previews, so it was not a build input. See `artifacts/build-snapshot-vs-commit.json` and `artifacts/cdc-e00afcb/build-input-commit-proof.json`. Rendered higher-order statements, the Differential Equations 2 statement/solution, embedded plots and script listings were inspected.'),
(b'`precommit-scope-proof.json`, and `content-commit-proof.json`. Independent acceptance',b'`precommit-scope-proof.json`, `content-commit-proof.json`, `build-snapshot-vs-commit.json`, and `cdc-e00afcb/build-input-commit-proof.json`. Independent acceptance')]
for old,new in replacements:
 if expected.count(old)!=1: raise AssertionError(f'expected exact single baseline text: {old[:70]!r}')
 expected=expected.replace(old,new,1)
if expected!=after: raise AssertionError('report has changes outside the four approved corrections')
text=after.decode('utf-8')
if re.search(r'\]\(',text) or '../../commit/' in text: raise AssertionError('report contains a Markdown link/invalid commit link')
for fragment in ['(a), (b), (c), (c), (d)','s^4 + 10s^3 + 35s^2 + 50s + 24 = (s+1)(s+2)(s+3)(s+4)','descending-power coefficient vector is `[1,10,35,50,24]`','HEAD at `b4cb930cf5adc44502db263fc4a874da07f08ec9`','all 1,865 Git payload paths and blob hashes','1,866-file filesystem snapshot includes one administrative `.git` linked-worktree pointer','artifacts/cdc-e00afcb/build-input-commit-proof.json']:
 if fragment not in text: raise AssertionError(f'missing correction {fragment}')
changed=subprocess.check_output(['git','-C',str(ROOT),'diff','--name-only'],text=True).splitlines()
if changed!=[REPORT]: raise AssertionError(f'expected only report source path, changed={changed}')
paths=subprocess.check_output(['git','-C',str(ROOT),'diff-tree','--no-commit-id','--name-only','-r',CONTENT],text=True).splitlines()
for rel in paths:
 if subprocess.check_output(['git','-C',str(ROOT),'rev-parse',f'{CONTENT}:{rel}'],text=True).strip()!=subprocess.check_output(['git','-C',str(ROOT),'rev-parse',f'{HEAD}:{rel}'],text=True).strip(): raise AssertionError(f'content blob changed since e00: {rel}')
proof=json.loads((ART/'iteration01-input-proof-review.json').read_text())
if proof['result']!='PASS' or proof['cdc_check_rows_read_and_joined']!=1865: raise AssertionError('input proof readback absent/fail')
subprocess.run(['git','-C',str(ROOT),'-c','core.whitespace=cr-at-eol','diff','--check'],check=True)
result={'predecessor':BASE,'content_commit':CONTENT,'report_path':REPORT,'report_changed_only_by_four_exact_corrections':True,'no_markdown_or_invalid_commit_links':True,'changed_source_paths':[REPORT],'content_commit_blob_count':len(paths),'all_content_blobs_still_equal_e00':True,'cdc_input_rows_reviewed':1865,'diff_check':'PASS','result':'PASS'}
(ART/'iteration01-report-proof.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
