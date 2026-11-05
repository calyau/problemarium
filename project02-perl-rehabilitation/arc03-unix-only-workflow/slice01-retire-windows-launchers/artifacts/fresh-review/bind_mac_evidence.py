"""Read-only independent binding of actual CC Mac execution, not a claimed fresh Mac build."""
import hashlib,importlib.util,json,subprocess,sys
from pathlib import Path
sys.dont_write_bytecode=True
B=Path(__file__).resolve().parent;SL=B.parent.parent;P=SL.parent.parent/'arc02-corrected-collection/slice04-corrected-books/artifacts/fresh-review';sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();idx=json.loads((SL/'artifacts/mac-build-evidence-index.json').read_text());assert idx['source_pin']=='4b51208eea7a47f1772775b5aab9b857270cac08'
for r in idx['detailed_evidence_files']:
 p=SL/r['path'];assert p.exists() and sha(p)==r['sha256'] and p.stat().st_size==r['bytes'],r['path']
evidence=Path('/private/tmp/problemarium-arc3-mac-4b51208-run01/evidence');run=json.loads((evidence/'run-summary.json').read_text());assert run['source_head']==idx['source_pin'] and run['casefold_setting']=='0' and run['source_snapshots_equal'];assert json.loads((evidence/'source-before.json').read_text())==json.loads((evidence/'source-after.json').read_text());assert run['source_entry_types_before']=={'dir':343,'file':1916}
for r in run['runs']:
 assert r['exit_code']==0
 for stream in ['stdout','stderr']:
  p=evidence/(r['label']+'.'+stream+'.bin');assert sha(p)==r[stream+'_sha256']
helper=P/'check_actual_books.py';spec=importlib.util.spec_from_file_location('own_consumer_for_Mac',helper);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);out=B/'mac';out.mkdir(exist_ok=True)
for book in ['main','staged']:
 r=idx[book];pdf=Path(r['verification_pdf']);assert sha(pdf)==r['verification_pdf_sha256'];mod.check(book,r['output'],out,idx['source_pin'])
 txt=out/(book+'-text.txt');p=subprocess.run(['pdftotext','-layout',str(pdf),str(txt)],capture_output=True,text=True);assert p.returncode==0,p.stderr;assert txt.read_bytes()==(P/'actual-final-mac'/(book+'-text.txt')).read_bytes()
 # All actual heading, reference, URI/page and figure bindings remain unchanged.
 for name in ['headings','aliases','references','uris','geometry-pages']:
  a=json.loads((out/(book+'-'+name+'.json')).read_text());old=json.loads((P/'actual-final-mac'/(book+'-'+name+'.json')).read_text())
  if name=='uris':
   for v in a+old:v.pop('target',None)
  assert a==old,(book,name)
result={'status':'PASS actual CC Mac execution identity and fresh independent PDF consumer reassessment','pin':idx['source_pin'],'actual_build_executor':'CC hostMac; this reviewer inspected outputs and bound recorded execution','all_indexed_artifacts_verified':len(idx['detailed_evidence_files']),'mac_snapshot_entries':2259,'mac_snapshot_files_including_dotgit_administrative_pointer':1916,'mac_payload_files':1915,'mac_directories':343,'mac_snapshots_equal':True,'both_public_commands_exit_zero':True,'mac_casefold':0,'full_extracted_text_exact_accepted545Mac':True,'all_actual_ref_state_action_geometry_bindings_exact_accepted545Mac':True,'index_sha256':sha(SL/'artifacts/mac-build-evidence-index.json'),'source_preservation_attempt_history':'Two retained checker attempts report FAIL solely for numerically identical octal mode strings (0755 versus0o755, then0755 versus755). Final indexed preservation summary reports PASS; own Git/blob/mode proof independently passes all46. These are checker-format failures, not source mutations.'};(B/'mac-binding-summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
