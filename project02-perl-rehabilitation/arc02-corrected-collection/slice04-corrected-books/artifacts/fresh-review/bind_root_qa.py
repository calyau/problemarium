"""Bind root-owned actual UI/layout proof; do not claim root's image/click work as ours."""
import hashlib,json,zipfile,shutil
from pathlib import Path
B=Path(__file__).resolve().parent;p=Path('/private/tmp/problemarium-book-qa/frozen-54596d1');sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest();x=json.loads((p/'root-output-qa.json').read_text());assert x['built_from']=='54596d103cfd380f2ce935ea4d71162b567d2ef6'
assert sha(p/'root-output-qa.md')=='fd4cce4e9590a54cd9649fd7e78bf649f28555563c3e1ccb9f17f4a0de573ab8';assert sha(p/'root-output-qa.json')=='3ec2e7fa0886ddbeb3503c76ca6eabc63d1287197169e8b9c5c9d054e069a658'
for r in [x['inputs_and_zip_proof'],x['viewer']]:
 path=r.get('path',r.get('record'));assert sha(path)==r['sha256']
for r in x['reading_size_144dpi']['records']:assert sha(r['path'])==r['sha256']
comp=json.loads(Path(x['all_page_visual_coverage']['comparison']).read_text());assert sha(x['all_page_visual_coverage']['comparison'])==x['all_page_visual_coverage']['comparison_sha256'];pages=0
for book,v in comp.items():
 for r in v['page_comparisons']:
  f=p/(book+'-layout-01')/'pages'/('page-'+str(r['page']).zfill(3 if book=='main' else 1)+'.png');assert sha(f)==r['final_sha256'];pages+=1
 assert [r['page'] for r in v['page_comparisons'] if r['identical']]==v['identical_pages'];assert [r['page'] for r in v['page_comparisons'] if not r['identical']]==v['changed_pages']
proof=json.loads((p/'input-and-relocation-proof.json').read_text());payload=proof['payload'];assert len(payload)==42;expected=json.loads((B/'attachment-expectations.json').read_text());assert len(expected)==40
for a in expected:assert payload[a['expected_bundle_destination']]['sha256']==a['source_sha256']
assert sha(proof['zip'])==proof['zip_sha256']=='2469349dc57bb1cf8ebad68bddb78b7b1b987c9360709d27eab27a28a3fc29f3'
with zipfile.ZipFile(proof['zip']) as z:
 names={v.filename for v in z.infolist() if not v.is_dir()};assert names==set(payload)
 for name,r in payload.items():assert hashlib.sha256(z.read(name)).hexdigest()==r['sha256'];assert sha(Path(proof['relocated'])/name)==r['sha256']
ui=json.loads(Path(x['viewer']['record']).read_text());assert ui['status']=='PASS' and not ui['errors'];assert len(ui['results'])==40
actual=json.loads((B/'actual-final-mac/main-uris.json').read_text());actual={r['uri']:r for r in actual if r['uri'].startswith('Auxfiles/')}
for r in ui['results']:
 assert r['pass'];a=next(a for a in expected if a['expected_bundle_destination']==r['target']);assert r['sha256']==a['source_sha256'] and r['downloadName']==a['leaf'] and r['scope']==a['reference_scope'] and r['role']==a['role'];assert r['page']==actual[r['uri']]['page'];assert r['bytes']==Path(payload[r['target']]['source']).stat().st_size
out=B/'root-qa-binding';out.mkdir(exist_ok=True)
for src in [p/'root-output-qa.md',p/'root-output-qa.json',p/'actual-viewer-01/viewer-results.json',p/'input-and-relocation-proof.json',p/'exact-page-comparison.json']:shutil.copyfile(src,out/src.name)
result={'status':'PASS root-attributed final actual UI/layout gate accepted and independently identity-bound','reviewer_of_binding':'/root/project02_arc01_review','actual_image_and_UI_reviewer':'root','pin':x['built_from'],'root_record_sha256':sha(p/'root-output-qa.md'),'root_json_sha256':sha(p/'root-output-qa.json'),'all_final60dpi_PNGs_hashed':pages,'all144dpi_PNGs_hashed':len(x['reading_size_144dpi']['records']),'actual_UI_download_records_against_own_map':40,'ZIP_and_relocated_payloads_hashed':42,'limits':x['limits']+[x['viewer']['limits']],'full_independent_phaseB_Arc2_acceptance':'PENDING'}
(out/'binding-summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
