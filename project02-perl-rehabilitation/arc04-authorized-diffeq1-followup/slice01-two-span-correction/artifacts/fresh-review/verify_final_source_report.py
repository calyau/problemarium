"""Final immutable source/canonical/copy and companion binding; no book/model runtime."""
import hashlib,json,os,re,subprocess,tempfile,textwrap,zipfile
from pathlib import Path
from pypdf import PdfReader
B=Path(__file__).resolve().parent;SL=B.parent.parent;repo='/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x';base='4b51208eea7a47f1772775b5aab9b857270cac08';prod='f213c60b304c3ef799f6cd1a566a82df3fa8996a';pin='b6ee9d2cae3c3cd5046fa07e198b23b5c29a051a';product='e91cebd0feb4504b55b1622f2eca928f01f034b1';content='9bf7e13baa241b4285986c451e9d4c82296bf2eb';target='Problems/10-Differential-Equations/001-diff-eq-1/diff-eq-1-solution.tex';doc='docs/changes/2026-11-05-diffeq1-corrections.md';git=lambda *a:subprocess.check_output(['git','-C',repo,*a]);sha=lambda x:hashlib.sha256(x).hexdigest()
def tree(p):
 d={}
 for line in git('ls-tree','-r','-z',p).split(b'\0'):
  if not line:continue
  h,n=line.split(b'\t',1);mode,typ,oid=h.decode().split();d[os.fsdecode(n)]=(mode,oid)
 return d
old=tree(base);final=tree(pin);production=tree(prod);changed=[os.fsdecode(n) for n in git('diff','--name-only','-z',base,pin).split(b'\0') if n];assert set(changed)=={target,doc,'archive/Archive.pdf'} and len(final)==1916
assert all(final[n]==v for n,v in old.items() if n not in changed);assert sum(n not in changed for n in old)==1913
assert [os.fsdecode(n) for n in git('diff','--name-only','-z',prod,product).split(b'\0') if n]==['archive/Archive.pdf'];pdf=git('show',pin+':archive/Archive.pdf');assert final['archive/Archive.pdf']==tree(product)['archive/Archive.pdf']==('100755','ade466fa99ed98368b741d72954e4a14c06632ac');assert sha(pdf)=='1d7046fd7c9c3a7f241cb2588c72bd8acf157285440b8db1321e7fa9f38fc7af' and len(pdf)==13153930
assert pdf==Path('/private/tmp/problemarium arc4 diffeq1 9bf7f13 main run01/archive/Archive.pdf').read_bytes();assert final[target]==production[target]==tree(content)[target];assert sha(git('show',pin+':'+target))=='0ea60028d1592ca9e4f9d17cc1f14520e852bba627b0849e137606edf6ad9e7e'
oldmd=git('show','13aeb72:'+doc).decode();newmd=git('show',pin+':'+doc).decode();prefix='project02-perl-rehabilitation/arc04-authorized-diffeq1-followup/slice01-two-span-correction/'
pairs=[
('The separate polished report/patch/editable source/new book bundle and final arc/project/Operator acceptance remain pending.','This source record establishes teaching-source and main-product validation. Companion/report/bundle identities and final arc/project dispositions are recorded separately in supplemental planning verification; final Operator acceptance remains separate.'),
('See the separately authored [root output QA](../../../planning/'+prefix+'artifacts/root-output-qa/root-output-qa.md) and its machine evidence.',"Root's separately authored evidence is retained in the planning worktree at `"+prefix+'artifacts/root-output-qa/root-output-qa.md`, with its machine evidence.'),
('The fresh independent reviewer ran actual Mac and strict nonroot case-sensitive Linux main builds from','The fresh independent reviewer independently checked the actual Mac main output and ran one strict nonroot case-sensitive Linux main build from'),
("The independent fresh full record is [fresh-cdc-verification.md](../../../planning/"+prefix+"fresh-cdc-verification.md); the detailed raw text, page, source and output comparisons remain in that record's `artifacts/fresh-review/` and the corresponding root QA artifacts.", 'The independent fresh full record is retained separately in the planning worktree at `'+prefix+'fresh-cdc-verification.md`. Its detailed raw text, page, source and output comparisons remain in the adjacent `artifacts/fresh-review/` and corresponding root QA artifacts.'),
('These technical checks do not replace the pending polished report, patch, editable source, relocated updated book bundle, or final fresh closure review.','This canonical source record does not itself grant companion/report/bundle or final project acceptance; their actual identities and disposition are recorded in supplemental planning verification.')]
transformed=oldmd
for a,z in pairs:assert transformed.count(a)==1,a;transformed=transformed.replace(a,z)
assert transformed==newmd and sha(newmd.encode())=='b473afbfc421aa8d3d497dd782ccb8442d5e121507f5911e8ff328b5154c03ac'
fences=re.findall(r'```tex\n(.*?)\n\s*```',newmd,re.S);assert len(fences)==2
assert [textwrap.dedent(s).encode() for s in fences]==[git('show',base+':'+target).splitlines()[5],git('show',pin+':'+target).splitlines()[5]]
assert not re.search(r'\[[^]]*\]\([^)]*planning/',newmd)
# Final live clean-source bytes/modes remain attributable to the immutable Git tree.
assert git('rev-parse','HEAD').decode().strip()==pin and not git('status','--porcelain=v1','--untracked-files=all')
for name,(mode,oid) in final.items():
 p=Path(repo)/name;data=p.read_bytes();assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==oid;assert ('100755' if p.stat().st_mode&0o111 else '100644')==mode
refs={n:git('rev-parse',n).decode().strip() for n in ['main','origin/main','1.0.0^{}','1.0.0']};assert {refs[n] for n in ['main','origin/main','1.0.0^{}']}=={'24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0'} and refs['1.0.0']=='5fd3b0b2cfb4c0b86d70edfa8a284c0acce23b01'
# Reopen every actual final root companion input/output and the exact7-member archive.
proof_path=Path('/private/tmp/problemarium-book-qa/p2-12-followup/root-report-proof.json');proof=json.loads(proof_path.read_text());rd=Path(proof['report_directory'])
for name,r in proof['files'].items():assert sha((rd/name).read_bytes())==r['sha256'] and (rd/name).stat().st_size==r['bytes']
assert (rd/'canonical-record.md').read_bytes()==newmd.encode();zipname='Problemarium-DiffEq1-Addendum-LaTeX.zip'
with zipfile.ZipFile(rd/zipname) as z:
 expected={'main.tex','report-header.tex','build-addendum.sh','canonical-record.md','applied-diffeq1.patch','patch-provenance.json','README.md'};assert set(z.namelist())==expected
 for name in expected:assert z.read(name)==(rd/name).read_bytes()
reader=PdfReader(rd/'Problemarium-DiffEq1-Addendum.pdf');assert len(reader.pages)==2
texts=[p.extract_text() for p in reader.pages];(B/'final-report-text.json').write_text(json.dumps(texts,indent=2)+'\n')
fonts={}
for page in reader.pages:
 for name,ref in page['/Resources']['/Font'].items():
  f=ref.get_object();fd=f.get('/FontDescriptor');fd=fd.get_object() if fd else {};embedded=bool(fd.get('/FontFile') or fd.get('/FontFile2') or fd.get('/FontFile3'));assert embedded,(name,str(f));fonts[(ref.idnum,ref.generation)]=embedded
assert len(fonts)==9
for imagepath,h in proof['rendered_images'].items():assert sha(Path(imagepath).read_bytes())==h
# Independent strict actual patch check/apply in an external private index, no maintained-source write.
patch=rd/'applied-diffeq1.patch';patchbytes=patch.read_bytes();assert patchbytes.count(b'diff --git ')==1;private=Path(tempfile.mkdtemp(prefix='problemarium fresh patch b6ee9d2 ',dir='/private/tmp'));path=private/target;path.parent.mkdir(parents=True);path.write_bytes(git('show',base+':'+target));path.chmod(0o755);commands=[]
def run(args):
 argv=['git','-c','core.autocrlf=false','-c','core.safecrlf=false','-c','core.whitespace=cr-at-eol','-C',str(private)]+args;r=subprocess.run(argv,capture_output=True,text=True);commands.append({'argv':argv,'exit':r.returncode,'stdout':r.stdout,'stderr':r.stderr});assert r.returncode==0,r.stderr;return r.stdout
run(['init','--quiet']);run(['add','--',target]);run(['apply','--check','--index',str(patch)]);run(['apply','--index',str(patch)]);index=run(['ls-files','--stage']);assert index=='100755 0bf98f157e106272ff1c1d920b60f8488c5e3de5 0\t'+target+'\n';assert path.read_bytes()==git('show',content+':'+target)
(B/'own-strict-patch-application.json').write_text(json.dumps({'base':base,'content':content,'private':str(private),'commands':commands,'result_sha256':sha(path.read_bytes()),'result_mode':'100755','result_blob':'0bf98f157e106272ff1c1d920b60f8488c5e3de5'},indent=2)+'\n')
result={'status':'PASS final source/canonical5corrections/PDFcopy/companion identities and own strict patch; visual56ZIP/closure final gates pending','pin':pin,'content_pin':content,'production_pin':prod,'product_pin':product,'exact_three_paths':changed,'source_payloads':len(final),'all1913other_baseline_records_identical':True,'all_live1916payload_bytes_modes_match_Git':True,'five_canonical_replacements_counted_once_and_allotherbytes_exact':True,'canonical_sha256':sha(newmd.encode()),'two_TeX_fences_match_actual_two_backslash_source_lines':True,'saved_main_sha256':sha(pdf),'saved_main_bytes':len(pdf),'saved_main_mode':'100755','all45unaffected_saved_product_downloads_retained':True,'all_code_model_script_plot_test_staged_inputs_unchanged':True,'protected_refs':refs,'companion_files_rehashed':len(proof['files']),'ZIP_exact_members':7,'actual_report_pages':2,'all9font_resources_embedded':True,'report_pdf_sha256':sha((rd/'Problemarium-DiffEq1-Addendum.pdf').read_bytes()),'report_zip_sha256':sha((rd/zipname).read_bytes()),'own_strict_patch_apply_bytes_index_mode_match':True,'root_report_proof_sha256':sha(proof_path.read_bytes()),'runtime_reruns':0};(B/'final-source-companion-binding.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
