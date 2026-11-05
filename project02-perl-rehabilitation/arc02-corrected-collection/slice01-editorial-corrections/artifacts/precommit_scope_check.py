#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,re,subprocess
from pathlib import Path
ROOT=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
ART=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice01-editorial-corrections/artifacts')
BASE='b4cb930cf5adc44502db263fc4a874da07f08ec9'
TEXT=[
'Problems/03-Higher-Order-Systems/001-structure-higher/structure-higher.tex',
'Problems/03-Higher-Order-Systems/002-structure-higher/structure-higher.tex',
'Problems/10-Differential-Equations/002-diff-eq-2/diff2sol.m',
'Problems/10-Differential-Equations/003-diff-eq-3/diff3sol.m',
'Problems/10-Differential-Equations/002-diff-eq-2/diff-eq-2.tex',
'Problems/10-Differential-Equations/002-diff-eq-2/diff-eq-2-solution.tex',
'archive/Auxfiles/diff2sol.m','archive/Auxfiles/diff3sol.m']
PDFS=['Problems/10-Differential-Equations/002-diff-eq-2/diff2fig1.pdf','Problems/10-Differential-Equations/002-diff-eq-2/diff2fig2.pdf','Problems/10-Differential-Equations/003-diff-eq-3/diff3plots.pdf']
expected=set(TEXT+PDFS)
head=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()
if head!=BASE: raise AssertionError(f'base head changed {head}')
changed=subprocess.check_output(['git','-C',str(ROOT),'diff','--name-only'],text=True).splitlines()
if set(changed)!=expected or len(changed)!=len(expected): raise AssertionError(f'changed path scope mismatch: {changed}')
proof=json.loads((ART/'source-span-proof.json').read_text())
for rel in TEXT:
 actual=(ROOT/rel).read_bytes(); expected_sha=proof['text_paths'][rel]['expected_sha256']
 if hashlib.sha256(actual).hexdigest()!=expected_sha: raise AssertionError(f'text bytes differ from counted expected result {rel}')
# Both downloadable canonical copies equal their current Auxfiles copies.
for a,b in [(TEXT[2],TEXT[6]),(TEXT[3],TEXT[7])]:
 if (ROOT/a).read_bytes()!=(ROOT/b).read_bytes(): raise AssertionError(f'canonical/Aux mismatch {a} {b}')
for rel in [TEXT[0],TEXT[1]]:
 t=(ROOT/rel).read_bytes()
 if t.count(b'+ a_1 {d x\\over dt} + a_0')!=1 or b'+ a_2 {d^2 x\\over dt^2} + a_0' in t: raise AssertionError(f'higher-order derivative result wrong {rel}')
for rel,count,old,new in [(TEXT[2],2,b'+10dy/dt+1000y=0',b'+10dy/dt+10000y=0'),(TEXT[3],1,b'+200dy/dt+1000y=0',b'+200dy/dt+10000y=0'),(TEXT[6],2,b'+10dy/dt+1000y=0',b'+10dy/dt+10000y=0'),(TEXT[7],1,b'+200dy/dt+1000y=0',b'+200dy/dt+10000y=0')]:
 t=(ROOT/rel).read_bytes()
 if t.count(old)!=0 or t.count(new)!=count: raise AssertionError(f'title coefficient count wrong {rel}')
st=(ROOT/TEXT[4]).read_bytes().decode('cp1252')
labels=re.findall(r'\\item\[\(([a-e])\)\]',st)
if labels!=list('abcde'): raise AssertionError(f'statement labels {labels}')
sol=(ROOT/TEXT[5]).read_bytes().decode('cp1252')
if sol.count('\\item')!=5 or '$t=0.1$s' not in sol or '$t=.01$s' in sol or 'No solution to this part is preserved in the source archive.' not in sol: raise AssertionError('solution items/time/unavailable statement wrong')
for rel in PDFS:
 artifact=ART/'pdf-title-edits'/Path(rel).name
 if hashlib.sha256((ROOT/rel).read_bytes()).digest()!=hashlib.sha256(artifact.read_bytes()).digest(): raise AssertionError(f'source PDF differs from generated actual artifact {rel}')
# Protected history and record identities.
main=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','main'],text=True).strip()
tag=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','1.0.0^{commit}'],text=True).strip()
manifest=subprocess.check_output(['git','-C',str(ROOT),'rev-parse',f'{BASE}:docs/provenance/archive-manifest.json'],text=True).strip()
mailmap=subprocess.check_output(['git','-C',str(ROOT),'rev-parse',f'{BASE}:.mailmap'],text=True).strip()
if main!='24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0' or tag!=main: raise AssertionError('main/tag moved')
if manifest!='7eab28c7375264e1dece03d8ee24873e887ba614' or mailmap!='8b41c514cbac9ff6935f650c36f20ecc1f9d5655': raise AssertionError('protected blob moved')
subprocess.run(['git','-C',str(ROOT),'-c','core.whitespace=cr-at-eol','diff','--check'],check=True)
result={'base_head':head,'changed_paths':changed,'changed_path_count':len(changed),'text_expected_blobs_match':True,'canonical_aux_identity':True,'pdf_artifact_sha_matches_source':True,'main':main,'tag_1.0.0':tag,'manifest_blob':manifest,'mailmap_blob':mailmap,'git_diff_check':'PASS (core.whitespace=cr-at-eol; required by preserved CRLF inputs)','result':'PASS'}
(ART/'precommit-scope-proof.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
