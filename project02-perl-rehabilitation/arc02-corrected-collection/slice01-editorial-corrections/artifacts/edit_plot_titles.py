#!/usr/bin/env python3
"""Recreate the three authorized PDF title edits from immutable source blobs."""
from __future__ import annotations
from copy import deepcopy
from datetime import datetime, timezone
from io import BytesIO
import hashlib, json, subprocess
from pathlib import Path
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ContentStream, TextStringObject, IndirectObject, StreamObject, DictionaryObject, ArrayObject, ByteStringObject

SOURCE=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x')
BASE='b4cb930cf5adc44502db263fc4a874da07f08ec9'
ART=Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice01-editorial-corrections/artifacts')
OUT=ART/'pdf-title-edits'
OUT.mkdir(parents=True,exist_ok=True)
CASES=[
 ('Problems/10-Differential-Equations/002-diff-eq-2/diff2fig1.pdf','+10dy/dt+1000y=0','+10dy/dt+10000y=0',1352,1344),
 ('Problems/10-Differential-Equations/002-diff-eq-2/diff2fig2.pdf','+10dy/dt+1000y=0','+10dy/dt+10000y=0',598,590),
 ('Problems/10-Differential-Equations/003-diff-eq-3/diff3plots.pdf','+200dy/dt+1000y=0','+200dy/dt+10000y=0',1009,347),
]
def git_blob(path):
 return subprocess.check_output(['git','-C',str(SOURCE),'show',f'{BASE}:{path}'])
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(x,seen=None):
 if seen is None: seen=set()
 if isinstance(x,IndirectObject):
  key=(x.idnum,x.generation)
  if key in seen: return ('cycle',)
  return canon(x.get_object(),seen|{key})
 if isinstance(x,StreamObject):
  return ('stream',canon(DictionaryObject({k:v for k,v in x.items()}),seen),bytes(x.get_data()))
 if isinstance(x,DictionaryObject):
  return ('dict',tuple((str(k),canon(v,seen)) for k,v in sorted(x.items(),key=lambda kv:str(kv[0]))))
 if isinstance(x,ArrayObject): return ('array',tuple(canon(v,seen) for v in x))
 if isinstance(x,TextStringObject): return ('text',str(x))
 if isinstance(x,ByteStringObject): return ('bytes',bytes(x).hex())
 if isinstance(x,bytes): return ('bytes',x.hex())
 if isinstance(x,bool): return ('bool',x)
 if isinstance(x,(int,float)): return ('number',float(x))
 if x is None: return None
 if isinstance(x,str): return ('string',x)
 return (type(x).__name__,str(x))
def canon_op(op):
 operands,operator=op
 return (tuple(canon(v) for v in operands),bytes(operator))

def inspect(reader):
 page=reader.pages[0]
 stream=ContentStream(page.get_contents(),reader)
 return page,stream
proof={'baseline':BASE,'pypdf_version':'6.10.0','outputs':[]}
for rel,old,new,expected_count,expected_index in CASES:
 original=git_blob(rel)
 reader=PdfReader(BytesIO(original))
 if len(reader.pages)!=1: raise AssertionError(f'{rel}: original page count {len(reader.pages)}')
 source_page,source_stream=inspect(reader)
 ops=deepcopy(source_stream.operations)
 matches=[]
 for i,(operands,operator) in enumerate(ops):
  if operator==b'Tj' and any(isinstance(v,TextStringObject) and old in str(v) for v in operands):
   matches.append(i)
 if len(ops)!=expected_count or matches!=[expected_index]:
  raise AssertionError(f'{rel}: operations {len(ops)} matches {matches}')
 before_ops=[canon_op(op) for op in ops]
 before_resources=canon(source_page['/Resources'])
 before_media=tuple(float(v) for v in source_page.mediabox)
 before_crop=tuple(float(v) for v in source_page.cropbox)
 before_meta={str(k):str(v) for k,v in (reader.metadata or {}).items()}
 original_producer=before_meta['/Producer']
 # Clone before editing, then edit the writer-owned page's content stream.
 writer=PdfWriter()
 writer.clone_document_from_reader(reader)
 writer_page=writer.pages[0]
 writer_stream=ContentStream(writer_page.get_contents(),writer)
 writer_ops=deepcopy(writer_stream.operations)
 operands,operator=writer_ops[expected_index]
 changed=[]
 for j,value in enumerate(operands):
  if isinstance(value,TextStringObject) and old in str(value):
   if old not in str(value): raise AssertionError('lost target')
   operands[j]=TextStringObject(str(value).replace(old,new,1)); changed.append(j)
 if operator!=b'Tj' or len(changed)!=1: raise AssertionError(f'{rel}: edited operands {changed}')
 writer_stream.operations=writer_ops
 writer_page.replace_contents(writer_stream)
 # Record the actual maintenance event while retaining the original producer.
 now=datetime.now(timezone.utc).strftime('D:%Y%m%d%H%M%SZ')
 writer.add_metadata({'/ModDate':now,'/Producer':'pypdf 6.10.0 (Problemarium title-only maintenance)','/ProblemariumOriginalProducer':original_producer})
 out=OUT/Path(rel).name
 with out.open('wb') as f: writer.write(f)
 actual=out.read_bytes()
 check=PdfReader(BytesIO(actual))
 if len(check.pages)!=1: raise AssertionError(f'{rel}: output page count {len(check.pages)}')
 check_page,check_stream=inspect(check)
 after_ops=[canon_op(op) for op in check_stream.operations]
 if len(after_ops)!=len(before_ops): raise AssertionError(f'{rel}: operation count changed')
 changed_ops=[i for i,(a,b) in enumerate(zip(before_ops,after_ops)) if a!=b]
 if changed_ops != [expected_index]: raise AssertionError(f'{rel}: changed ops {changed_ops}')
 # Verify exactly approved title substring changed in the serialized artifact.
 old_targets=[]; new_targets=[]
 for i,(args,operator) in enumerate(check_stream.operations):
  if operator==b'Tj':
   for arg in args:
    if isinstance(arg,TextStringObject):
     if old in str(arg): old_targets.append(i)
     if new in str(arg): new_targets.append(i)
 if old_targets or new_targets != [expected_index]: raise AssertionError(f'{rel}: actual title targets old={old_targets} new={new_targets}')
 if tuple(float(v) for v in check_page.mediabox)!=before_media or tuple(float(v) for v in check_page.cropbox)!=before_crop: raise AssertionError(f'{rel}: page boxes changed')
 after_resources=canon(check_page['/Resources'])
 if after_resources != before_resources: raise AssertionError(f'{rel}: decoded resource graph changed')
 after_meta={str(k):str(v) for k,v in (check.metadata or {}).items()}
 for key in ['/Author','/Creator','/CreationDate','/Title']:
  if before_meta.get(key)!=after_meta.get(key): raise AssertionError(f'{rel}: metadata {key} changed')
 if after_meta.get('/ProblemariumOriginalProducer')!=original_producer: raise AssertionError(f'{rel}: original producer not retained')
 if after_meta.get('/ModDate')!=now: raise AssertionError(f'{rel}: ModDate not current maintenance timestamp')
 if rel.endswith('diff3plots.pdf'):
  args,operator=check_stream.operations[222]
  if operator!=b'Tj' or str(args[0])!='-1000': raise AssertionError('legitimate axis tick operation 222 changed')
 proof['outputs'].append({'path':rel,'artifact_path':str(out),'original_sha256':sha(original),'output_sha256':sha(actual),'operation_count':len(ops),'target_index':expected_index,'changed_operation_indices':changed_ops,'old_title_hits_after':old_targets,'new_title_hits_after':new_targets,'media_box':before_media,'crop_box':before_crop,'decoded_resources_equal':True,'retained_metadata':{k:before_meta.get(k) for k in ['/Author','/Creator','/CreationDate','/Title']},'original_producer_retained_as':after_meta['/ProblemariumOriginalProducer'],'updated_moddate':after_meta['/ModDate'],'output_producer':after_meta['/Producer'],'diff3_axis_control':str(check_stream.operations[222][0][0]) if rel.endswith('diff3plots.pdf') else None})
 print(json.dumps(proof['outputs'][-1],ensure_ascii=False))
(ART/'pdf-operator-proof.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False)+'\n')
