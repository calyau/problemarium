"""Own new-main consumer/full raw-text comparisons; no staged build or global text normalization."""
import difflib,hashlib,importlib.util,json,shutil,subprocess,sys,unicodedata
from pathlib import Path
from pypdf import PdfReader
sys.dont_write_bytecode=True
B=Path(__file__).resolve().parent;SL=B.parent.parent;PROJ=SL.parent.parent;OLD=PROJ/'arc03-unix-only-workflow/slice01-retire-windows-launchers/artifacts/fresh-review';EXPECT=PROJ/'arc02-corrected-collection/slice04-corrected-books/artifacts/fresh-review';sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();run=json.loads((B/'linux/run-summary.json').read_text());pin=run['pin'];meta=json.loads((B/'private-export.json').read_text());src=Path(meta['source'])
packet_path=SL/'artifacts/cdc-review/production-release-f213c60.json';packet=json.loads(packet_path.read_text());assert packet['source_pin']==pin;macroot=Path(packet['output_root'])
for r in packet['frozen_regular_files']:
 p=macroot/r['path'];assert sha(p)==r['sha256'] and p.stat().st_size==r['bytes'],r
assert sha(macroot/'archive/Archive.pdf')==packet['pdf_sha256']=='1d7046fd7c9c3a7f241cb2588c72bd8acf157285440b8db1321e7fa9f38fc7af'
# Prior independently authored expectations remain read-only. Only target TeX SHA is separately overridden by own source proof.
helper=EXPECT/'check_actual_books.py';spec=importlib.util.spec_from_file_location('own_source_consumer',helper);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
summary={}
for platform,newroot,oldroot,olddata in [
 ('linux',Path(run['main_output']),Path(json.loads((OLD/'linux/run-summary.json').read_text())['main_output']),OLD/'linux'),
 ('mac',macroot,Path('/private/tmp/problemarium-arc3-mac-4b51208-run01/main-output'),OLD/'mac')]:
 out=B/platform;out.mkdir(exist_ok=True);check=mod.check('main',newroot,out,pin)
 for field in ['headings','aliases','references','uris','geometry-pages','body-goto-rectangles']:
  a=json.loads((out/('main-'+field+'.json')).read_text());z=json.loads((olddata/('main-'+field+'.json')).read_text())
  if field=='uris':
   for r in a+z:r.pop('target',None)
  assert a==z,(platform,field)
 for rel in ['Archive.tex','Archive.aux','Archive.out','Archive.toc','figure-geometry.tsv']:
  assert (newroot/'archive'/rel).read_bytes()==(oldroot/'archive'/rel).read_bytes(),(platform,rel)
 assert json.loads((newroot/'inventory.json').read_text())==json.loads((oldroot/'inventory.json').read_text())
 newreader=PdfReader(newroot/'archive/Archive.pdf');oldreader=PdfReader(oldroot/'archive/Archive.pdf');newpages=[p.extract_text() for p in newreader.pages];oldpages=[p.extract_text() for p in oldreader.pages];assert len(newpages)==len(oldpages)
 rows=[];diffs=[]
 for n,(a,z) in enumerate(zip(oldpages,newpages),1):
  rows.append({'page':n,'old_raw_text_sha256':hashlib.sha256(a.encode()).hexdigest(),'new_raw_text_sha256':hashlib.sha256(z.encode()).hexdigest(),'identical':a==z})
  if a!=z:
   ops=[]
   for tag,i,j,k,l in difflib.SequenceMatcher(None,a,z,autojunk=False).get_opcodes():
    if tag!='equal':ops.append({'operation':tag,'old':a[i:j],'new':z[k:l],'old_context':a[max(0,i-45):j+45],'new_context':z[max(0,k-45):l+45]})
   diffs.append({'page':n,'old_raw':a,'new_raw':z,'all_raw_operations':ops})
 changed=[r['page'] for r in rows if not r['identical']];assert changed==[427],(platform,changed)
 # NFKC is limited to filename witness assertions; full stored/raw comparisons stay untouched.
 assert 'diff2sol.m' in unicodedata.normalize('NFKC',oldpages[426]);assert 'diffplot1sol.m' in unicodedata.normalize('NFKC',newpages[426]);assert 'diff2sol.m' not in unicodedata.normalize('NFKC',newpages[426])
 assert 'diff2sol.m' in unicodedata.normalize('NFKC',newpages[431]),'Legitimate DiffEq2 script must remain'
 newtxt=out/'main-layout.txt';oldtxt=out/'baseline-main-layout.txt'
 for root,dest in [(newroot,newtxt),(oldroot,oldtxt)]:
  r=subprocess.run(['pdftotext','-layout',str(root/'archive/Archive.pdf'),str(dest)],capture_output=True,text=True);assert r.returncode==0,r.stderr
 oldlayout=oldtxt.read_text().split('\f');newlayout=newtxt.read_text().split('\f');layoutchanged=[n+1 for n,(a,z) in enumerate(zip(oldlayout,newlayout)) if a!=z];assert layoutchanged==[427]
 (out/'whole-book-layout.diff').write_text(''.join(difflib.unified_diff(oldtxt.read_text().splitlines(keepends=True),newtxt.read_text().splitlines(keepends=True),fromfile='own-prior-main',tofile='actual-new-main')))
 (out/'raw-page-text-hashes.json').write_text(json.dumps(rows,indent=2)+'\n');(out/'raw-page-differences.json').write_text(json.dumps(diffs,indent=2)+'\n')
 summary[platform]={'built_from':pin,'new_root':str(newroot),'old_actual_output_root':str(oldroot),'new_pdf_sha256':sha(newroot/'archive/Archive.pdf'),'old_pdf_sha256':sha(oldroot/'archive/Archive.pdf'),'pages':len(newpages),'raw_identical_pages':sum(r['identical'] for r in rows),'raw_changed_pages':changed,'layout_changed_pages':layoutchanged,'full_raw_differences_stored_without_normalization':True,'only_targeted_filename_queries_use_NFKC':True,'all_aux_out_toc_geometry_driver_bytes_exact_prior':True,'all_heading_alias_reference_action_rect_and_figure_page_bindings_exact_prior':True,'all40canonical_attachment_bytes_roles_leaves_unchanged':True,'all_unavailable_state_text_exact_prior':True,'complete_consumer':check}
 # Durable actual outputs, no duplicate13MB PDFs and no product replacement.
 saved=out/'main-products'
 for rel in ['inventory.json']+['archive/'+n for n in ['Archive.tex','Archive.aux','Archive.out','Archive.toc','figure-geometry.tsv','pdflatex-pass-1.log','pdflatex-pass-2.log','pdflatex-pass-3.log']]:
  dest=saved/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(newroot/rel,dest)
 for r in json.loads((newroot/'inventory.json').read_text())['attachments']:
  dest=saved/r['destination'];dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(newroot/r['destination'],dest)
 resultpath=out/'main-summary.json';r=json.loads(resultpath.read_text());r['status']='PASS main-only actual consumers; Arc4 final rootQA/report/saved-copy/closure pending';resultpath.write_text(json.dumps(r,indent=2)+'\n')
# Verify all remaining selected teaching inputs/assets against earlier own expectations, changing only the authorized target identity.
target='Problems/10-Differential-Equations/001-diff-eq-1/diff-eq-1-solution.tex'
for r in json.loads((EXPECT/'selected-tex-identities.json').read_text()):assert sha(src/r['path'])==('0ea60028d1592ca9e4f9d17cc1f14520e852bba627b0849e137606edf6ad9e7e' if r['path']==target else r['expected_final_sha256'])
for r in json.loads((EXPECT/'asset-metadata-expectations.json').read_text())['assets']:assert sha(src/r['path'])==r['sha256']
summary['status']='PARTIAL PASS source/doc and actual ownLinux/Mac main output gates; not final Arc4 or product/report acceptance';summary['Mac_packet_sha256']=sha(packet_path);summary['Mac_regular_files_verified']=len(packet['frozen_regular_files']);summary['selected_input_proof']='364unchanged teaching files plus exact authorized target; all439selected assets and all M/download/code/test/staged bodies unchanged';summary['reruns']='one Linux main only; no staged/tests/parser/numerical';(B/'main-output-comparison-summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps({k:({f:v for f,v in x.items() if f!='complete_consumer'} if isinstance(x,dict) else x) for k,x in summary.items()},indent=2))
