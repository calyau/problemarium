#!/usr/bin/env python3
"""Apply only prompt-authorized exact byte spans from the immutable baseline."""
from __future__ import annotations
import hashlib, json, subprocess
from pathlib import Path

SOURCE = Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
BASE = 'b4cb930cf5adc44502db263fc4a874da07f08ec9'
ART = Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice01-editorial-corrections/artifacts')

def blob(path: str) -> bytes:
    return subprocess.check_output(['git','-C',str(SOURCE),'show',f'{BASE}:{path}'])

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def replace_count(data: bytes, old: bytes, new: bytes, label: str, expected_count: int, counts: dict[str,int]) -> bytes:
    count=data.count(old)
    if count != expected_count:
        raise ValueError(f'{label}: expected {expected_count} exact spans, got {count}')
    counts[label]=count
    return data.replace(old,new)

specs: dict[str, list[tuple[bytes,bytes,str]]] = {
'Problems/03-Higher-Order-Systems/001-structure-higher/structure-higher.tex': [(b'+ a_2 {d^2 x\\over dt^2} + a_0',b'+ a_1 {d x\\over dt} + a_0','first-derivative term',1)],
'Problems/03-Higher-Order-Systems/002-structure-higher/structure-higher.tex': [(b'+ a_2 {d^2 x\\over dt^2} + a_0',b'+ a_1 {d x\\over dt} + a_0','first-derivative term',1)],
'Problems/10-Differential-Equations/002-diff-eq-2/diff2sol.m': [(b'+10dy/dt+1000y=0',b'+10dy/dt+10000y=0','title strings',2)],
'Problems/10-Differential-Equations/003-diff-eq-3/diff3sol.m': [(b'+200dy/dt+1000y=0',b'+200dy/dt+10000y=0','title',1)],
'archive/Auxfiles/diff2sol.m': [(b'+10dy/dt+1000y=0',b'+10dy/dt+10000y=0','title strings',2)],
'archive/Auxfiles/diff3sol.m': [(b'+200dy/dt+1000y=0',b'+200dy/dt+10000y=0','title',1)],
}
expected: dict[str,bytes]={}; details={}
for path, edits in specs.items():
    before=blob(path); after=before; counts={}
    for old,new,label,count in edits:
        after=replace_count(after,old,new,label,count,counts)
    expected[path]=after
    details[path]={'baseline_sha256':sha(before),'expected_sha256':sha(after),'replacement_counts':counts,'lf_count_before':before.count(b'\n'),'lf_count_after':after.count(b'\n'),'crlf_count_before':before.count(b'\r\n'),'crlf_count_after':after.count(b'\r\n'),'bytes_before':len(before),'bytes_after':len(after)}

statement='Problems/10-Differential-Equations/002-diff-eq-2/diff-eq-2.tex'
before=blob(statement); after=before; counts={}
after=replace_count(after,b'\\item[(c)]\r\nAt what time',b'\\item[(d)]\r\nAt what time','envelope part label',1,counts)
after=replace_count(after,b'\\item[(d)]\r\nDesign a mechanical',b'\\item[(e)]\r\nDesign a mechanical','mechanical part label',1,counts)
expected[statement]=after
details[statement]={'baseline_sha256':sha(before),'expected_sha256':sha(after),'replacement_counts':counts,'lf_count_before':before.count(b'\n'),'lf_count_after':after.count(b'\n'),'crlf_count_before':before.count(b'\r\n'),'crlf_count_after':after.count(b'\r\n'),'bytes_before':len(before),'bytes_after':len(after)}

solution='Problems/10-Differential-Equations/002-diff-eq-2/diff-eq-2-solution.tex'
before=blob(solution); after=before; counts={}
after=replace_count(after,b'$t=.01$s',b'$t=0.1$s','time annotation',1,counts)
anchor=b'\r\n\r\n\\item One physical system'
insert=b'\r\n\r\n\\item No solution to this part is preserved in the source archive.\r\n\r\n\\item One physical system'
after=replace_count(after,anchor,insert,'explicit unavailable part (d)',1,counts)
expected[solution]=after
details[solution]={'baseline_sha256':sha(before),'expected_sha256':sha(after),'replacement_counts':counts,'lf_count_before':before.count(b'\n'),'lf_count_after':after.count(b'\n'),'crlf_count_before':before.count(b'\r\n'),'crlf_count_after':after.count(b'\r\n'),'bytes_before':len(before),'bytes_after':len(after)}

# Exact expected-byte inputs are ready before the first source write.
for path, after in expected.items():
    target=SOURCE/path
    target.write_bytes(after)
    actual=target.read_bytes()
    if actual != after: raise AssertionError(f'write verification failed: {path}')
    details[path]['working_tree_sha256']=sha(actual)
    details[path]['exact_expected_bytes']=actual == after

# Canonical downloadable scripts and historical Aux copies remain byte-identical.
for left,right in [
('Problems/10-Differential-Equations/002-diff-eq-2/diff2sol.m','archive/Auxfiles/diff2sol.m'),
('Problems/10-Differential-Equations/003-diff-eq-3/diff3sol.m','archive/Auxfiles/diff3sol.m')]:
    if expected[left] != expected[right]: raise AssertionError(f'canonical/Aux differ: {left} {right}')

(ART/'source-span-proof.json').write_text(json.dumps({'baseline':BASE,'text_paths':details,'canonical_aux_byte_identity':True},indent=2)+'\n')
print(json.dumps({'baseline':BASE,'text_paths':details,'canonical_aux_byte_identity':True},indent=2))
