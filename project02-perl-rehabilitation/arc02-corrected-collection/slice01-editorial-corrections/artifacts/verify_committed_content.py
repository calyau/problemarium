#!/usr/bin/env python3
from __future__ import annotations
from copy import deepcopy
from io import BytesIO
import hashlib,json,subprocess
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream,TextStringObject,IndirectObject,StreamObject,DictionaryObject,ArrayObject,ByteStringObject
ROOT=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
ART=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice01-editorial-corrections/artifacts')
BASE='b4cb930cf5adc44502db263fc4a874da07f08ec9'; COMMIT='e00afcb05ccf7e99cb60af0c48e9a27cf13543d4'
TEXT=[
'Problems/03-Higher-Order-Systems/001-structure-higher/structure-higher.tex',
'Problems/03-Higher-Order-Systems/002-structure-higher/structure-higher.tex',
'Problems/10-Differential-Equations/002-diff-eq-2/diff2sol.m',
'Problems/10-Differential-Equations/003-diff-eq-3/diff3sol.m',
'Problems/10-Differential-Equations/002-diff-eq-2/diff-eq-2.tex',
'Problems/10-Differential-Equations/002-diff-eq-2/diff-eq-2-solution.tex',
'archive/Auxfiles/diff2sol.m','archive/Auxfiles/diff3sol.m']
PDFS=['Problems/10-Differential-Equations/002-diff-eq-2/diff2fig1.pdf','Problems/10-Differential-Equations/002-diff-eq-2/diff2fig2.pdf','Problems/10-Differential-Equations/003-diff-eq-3/diff3plots.pdf']
EXPECTED=set(TEXT+PDFS)
def blob(rev,path): return subprocess.check_output(['git','-C',str(ROOT),'show',f'{rev}:{path}'])
def sha(b): return hashlib.sha256(b).hexdigest()
def swap(data,old,new,count,label):
 n=data.count(old)
 if n!=count: raise AssertionError(f'{label}: expected {count}, found {n}')
 return data.replace(old,new)
def canon(x,seen=None):
 if seen is None: seen=set()
 if isinstance(x,IndirectObject):
  key=(x.idnum,x.generation)
  if key in seen: return ('cycle',)
  return canon(x.get_object(),seen|{key})
 if isinstance(x,StreamObject): return ('stream',canon(DictionaryObject({k:v for k,v in x.items()}),seen),bytes(x.get_data()))
 if isinstance(x,DictionaryObject): return ('dict',tuple((str(k),canon(v,seen)) for k,v in sorted(x.items(),key=lambda kv:str(kv[0]))))
 if isinstance(x,ArrayObject): return ('array',tuple(canon(v,seen) for v in x))
 if isinstance(x,TextStringObject): return ('text',str(x))
 if isinstance(x,ByteStringObject): return ('bytes',bytes(x).hex())
 if isinstance(x,bytes): return ('bytes',x.hex())
 if isinstance(x,bool): return ('bool',x)
 if isinstance(x,(int,float)): return ('number',float(x))
 if x is None: return None
 if isinstance(x,str): return ('string',x)
 return (type(x).__name__,str(x))
def cop(op): return (tuple(canon(x) for x in op[0]),bytes(op[1]))
head=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()
if head!=COMMIT: raise AssertionError(f'HEAD {head} != expected {COMMIT}')
changed=subprocess.check_output(['git','-C',str(ROOT),'diff-tree','--no-commit-id','--name-only','-r',COMMIT],text=True).splitlines()
if set(changed)!=EXPECTED or len(changed)!=11: raise AssertionError(f'commit scope {changed}')
text_rows=[]
for path in TEXT:
 orig=blob(BASE,path); expected=orig
 if path.startswith('Problems/03-Higher'):
  expected=swap(expected,b'+ a_2 {d^2 x\\over dt^2} + a_0',b'+ a_1 {d x\\over dt} + a_0',1,path)
 elif path.endswith('diff2sol.m'):
  expected=swap(expected,b'+10dy/dt+1000y=0',b'+10dy/dt+10000y=0',2,path)
 elif path.endswith('diff3sol.m'):
  expected=swap(expected,b'+200dy/dt+1000y=0',b'+200dy/dt+10000y=0',1,path)
 elif path.endswith('diff-eq-2.tex'):
  expected=swap(expected,b'\\item[(c)]\r\nAt what time',b'\\item[(d)]\r\nAt what time',1,path+' envelope label')
  expected=swap(expected,b'\\item[(d)]\r\nDesign a mechanical',b'\\item[(e)]\r\nDesign a mechanical',1,path+' mechanical label')
 elif path.endswith('diff-eq-2-solution.tex'):
  expected=swap(expected,b'$t=.01$s',b'$t=0.1$s',1,path+' time')
  expected=swap(expected,b'\r\n\r\n\\item One physical system',b'\r\n\r\n\\item No solution to this part is preserved in the source archive.\r\n\r\n\\item One physical system',1,path+' unavailable part')
 actual=blob(COMMIT,path)
 if actual!=expected: raise AssertionError(f'committed text bytes differ from exact expected edit: {path}')
 text_rows.append({'path':path,'original_sha256':sha(orig),'committed_sha256':sha(actual),'bytes_outside_exact_spans_identical':True})
for a,b in [(TEXT[2],TEXT[6]),(TEXT[3],TEXT[7])]:
 if blob(COMMIT,a)!=blob(COMMIT,b): raise AssertionError(f'committed canonical/Aux bytes differ {a} {b}')
pdf_rows=[]
cases=[(PDFS[0],'+10dy/dt+1000y=0','+10dy/dt+10000y=0',1352,1344),(PDFS[1],'+10dy/dt+1000y=0','+10dy/dt+10000y=0',598,590),(PDFS[2],'+200dy/dt+1000y=0','+200dy/dt+10000y=0',1009,347)]
for path,old,new,nops,idx in cases:
 orig_r=PdfReader(BytesIO(blob(BASE,path))); out_b=blob(COMMIT,path); out_r=PdfReader(BytesIO(out_b))
 if len(orig_r.pages)!=1 or len(out_r.pages)!=1: raise AssertionError(f'{path}: page count')
 op=orig_r.pages[0]; np=out_r.pages[0]
 os=ContentStream(op.get_contents(),orig_r); ns=ContentStream(np.get_contents(),out_r)
 if len(os.operations)!=nops or len(ns.operations)!=nops: raise AssertionError(f'{path}: op count')
 if [i for i,(a,oper) in enumerate(os.operations) if oper==b'Tj' and any(isinstance(x,TextStringObject) and old in str(x) for x in a)] != [idx]: raise AssertionError(f'{path}: original title index')
 diffs=[i for i,(a,b) in enumerate(zip(map(cop,os.operations),map(cop,ns.operations))) if a!=b]
 if diffs!=[idx]: raise AssertionError(f'{path}: changed operators {diffs}')
 if canon(op['/Resources'])!=canon(np['/Resources']): raise AssertionError(f'{path}: resources')
 if tuple(map(float,op.mediabox))!=tuple(map(float,np.mediabox)) or tuple(map(float,op.cropbox))!=tuple(map(float,np.cropbox)): raise AssertionError(f'{path}: boxes')
 om={str(k):str(v) for k,v in (orig_r.metadata or {}).items()}; nm={str(k):str(v) for k,v in (out_r.metadata or {}).items()}
 for k in ['/Author','/Creator','/CreationDate','/Title']:
  if om.get(k)!=nm.get(k): raise AssertionError(f'{path}: metadata {k}')
 if nm.get('/ProblemariumOriginalProducer')!=om.get('/Producer'): raise AssertionError(f'{path}: original producer provenance')
 if path==PDFS[2] and (ns.operations[222][1]!=b'Tj' or str(ns.operations[222][0][0])!='-1000'): raise AssertionError('axis tick changed')
 artifact=ART/'pdf-title-edits'/Path(path).name
 if sha(out_b)!=sha(artifact.read_bytes()): raise AssertionError(f'{path}: committed blob differs from actual generated PDF proof input')
 pdf_rows.append({'path':path,'original_sha256':sha(blob(BASE,path)),'committed_sha256':sha(out_b),'page_count':len(out_r.pages),'operation_count':nops,'only_changed_operation':[idx],'resources_equal':True,'media_and_crop_boxes_equal':True,'author_creator_creationdate_title_equal':True,'original_producer_retained':nm['/ProblemariumOriginalProducer'],'axis_tick_1000_unchanged':path==PDFS[2]})
subprocess.run(['git','-C',str(ROOT),'-c','core.whitespace=cr-at-eol','diff','--check',f'{COMMIT}^',COMMIT],check=True)
status=subprocess.check_output(['git','-C',str(ROOT),'status','--porcelain'],text=True)
if status: raise AssertionError(f'source worktree not clean: {status}')
main=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','main'],text=True).strip(); tag=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','1.0.0^{commit}'],text=True).strip()
manifest=subprocess.check_output(['git','-C',str(ROOT),'rev-parse',f'{COMMIT}:docs/provenance/archive-manifest.json'],text=True).strip(); mailmap=subprocess.check_output(['git','-C',str(ROOT),'rev-parse',f'{COMMIT}:.mailmap'],text=True).strip()
proof={'baseline':BASE,'commit':COMMIT,'changed_paths':changed,'changed_path_count':len(changed),'text_blobs':text_rows,'canonical_aux_byte_identity':True,'pdf_blobs':pdf_rows,'source_worktree_clean':True,'main':main,'tag_1.0.0':tag,'manifest_blob':manifest,'mailmap_blob':mailmap,'committed_diff_check':'PASS with cr-at-eol','result':'PASS'}
(ART/'content-commit-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps({'commit':COMMIT,'changed_path_count':len(changed),'text_blob_count':len(text_rows),'pdf_blob_count':len(pdf_rows),'clean':True,'protected_main_tag':main,'result':'PASS'},indent=2))
