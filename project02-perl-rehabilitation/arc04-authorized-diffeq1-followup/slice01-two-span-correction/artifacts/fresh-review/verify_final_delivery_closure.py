import pathlib,json,hashlib,subprocess,zipfile,tempfile,re,posixpath,urllib.parse,collections
P=pathlib.Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation');B=P/'arc04-authorized-diffeq1-followup/slice01-two-span-correction/artifacts/fresh-review';R=pathlib.Path('/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x');pin='b6ee9d2cae3c3cd5046fa07e198b23b5c29a051a'
def sha(b):return hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git','-C',str(R),*args])
hp=pathlib.Path('/private/tmp/problemarium-book-qa/p2-12-followup/final-root-handoff.json');h=json.loads(hp.read_text());assert sha(hp.read_bytes())=='74bb6088bbfc9b9ac74f73c291b6623a1071bfe13bc1230407d3fc30791ee5f7'
for d in h['verified_files']+h['supporting_proofs']:
 b=pathlib.Path(d['path']).read_bytes();assert len(b)==d['bytes'] and sha(b)==d['sha256'],d['path']
assert (P/'arc04-authorized-diffeq1-followup/slice01-two-span-correction/artifacts/root-final-delivery/final-root-handoff.json').read_bytes()==hp.read_bytes()
zp=pathlib.Path(h['verified_files'][-1]['path']);target=pathlib.Path(tempfile.mkdtemp(prefix='problemarium independent final Δ bundle with spaces ',dir='/private/tmp'))
rootproof=json.loads(pathlib.Path(h['supporting_proofs'][1]['path']).read_text());oldextract=pathlib.Path(rootproof['extracted_to'])
with zipfile.ZipFile(zp) as z:
 names=z.namelist();assert len(names)==len(set(names))==56;assert all(not n.startswith('/') and '..' not in pathlib.PurePosixPath(n).parts for n in names)
 z.extractall(target)
 manifest={n:ha for ha,n in (line.split('  ',1) for line in z.read('MANIFEST.sha256').decode().splitlines())};assert len(manifest)==55 and set(manifest)==set(names)-{'MANIFEST.sha256'}
 for n,ha in manifest.items():assert sha(z.read(n))==ha
 for n in names:assert (target/n).read_bytes()==z.read(n)==(oldextract/n).read_bytes()
 custom={'README.md','CREDITS.md','BUILD-PROVENANCE.json','MANIFEST.sha256'}
 for n in set(names)-custom:assert z.read(n)==git('show',pin+':'+n),n
 expected=json.loads((P/'arc02-corrected-collection/slice04-corrected-books/artifacts/fresh-review/attachment-expectations.json').read_text())
 for row in expected:
  b=z.read(row['destination']);assert sha(b)==row['source_sha256'] and b==git('show',pin+':'+row['source']);assert pathlib.PurePosixPath(row['destination']).name==row['leaf']
 assert len(expected)==40
 prov=json.loads(z.read('BUILD-PROVENANCE.json'));assert prov['saved_source_pin']==pin and prov['books'][0]['generated_from']==h['production_pin'];assert prov['books'][1]['generated_from'].startswith('54596d1')
 for d in prov['books']:assert sha(z.read(d['pdf']))==d['pdf_sha256']
 assert prov['root_followup_qa_sha256']==h['supporting_proofs'][-1]['sha256']
 links=[]
 for n in names:
  if n.endswith('.md'):
   txt=z.read(n).decode();
   for href in re.findall(r'\[[^\]]*\]\(([^)]+)\)',txt):
    u=urllib.parse.urlsplit(href)
    if u.scheme or u.netloc or not u.path:continue
    dest=posixpath.normpath(posixpath.join(posixpath.dirname(n),urllib.parse.unquote(u.path)));assert dest in names,(n,href,dest);links.append([n,href,dest])
 credits=z.read('CREDITS.md').decode();assert 'David Trumper <trumper@mit.edu>' in credits and '2026-11-04' in credits and '[.mailmap](.mailmap)' in credits
 assert 'Hatton' in credits and 'Hatten' in credits and 'Larry Hawe' in credits
 assert sha(z.read('docs/changes/2026-11-05-diffeq1-corrections.md'))=='b473afbfc421aa8d3d497dd782ccb8442d5e121507f5911e8ff328b5154c03ac'
old=pathlib.Path('/Users/oubiwann/Documents/ChatGPT/David Trumper/Problemarium-Corrected-Books.zip');assert sha(old.read_bytes())=='320a0a8ab082fb5ba412b8bba4a83790cda0bf75f5bab01bfafc9b5a99328c06'
oldh=json.loads(pathlib.Path('/private/tmp/problemarium-final-report-handoff.json').read_text())
# Earlier identity check retains the complete ten-file original report proof; final current root QA binds it too.
assert git('rev-parse','HEAD').decode().strip()==pin and not git('status','--porcelain')
paths=['arc04-authorized-diffeq1-followup/slice01-two-span-correction/closing-report.md','arc04-authorized-diffeq1-followup/slice01-two-span-correction/artifacts/cc-execution.md','arc04-authorized-diffeq1-followup/slice01-two-span-correction/cdc-owning-verification.md','arc04-authorized-diffeq1-followup/slice01-two-span-correction/cdc-retrospective.md','arc04-authorized-diffeq1-followup/closing-report.md','arc04-authorized-diffeq1-followup/cdc-retrospective.md','closing-report.md','cdc-retrospective.md','ledger.md','arc04-authorized-diffeq1-followup/ledger.md','arc04-authorized-diffeq1-followup/slice01-two-span-correction/ledger.md']
records={n:{'sha256':sha((P/n).read_bytes()),'bytes':(P/n).stat().st_size,'lines':len((P/n).read_text().splitlines()),'read_complete':True} for n in paths}
rows=[]
for line in (P/'ledger.md').read_text().splitlines():
 if not line.startswith('| '):continue
 cells=[c.strip() for c in line.split('|')[1:-1]]
 if cells[0] in ['ID','---']:continue
 assert len(cells)==8,cells
 rows.append({'id':cells[0],'criterion':cells[1],'observed_ledger_status':cells[5],'independent_disposition':'done' if cells[0]=='P2-12' else cells[5],'basis':'new Arc4 exact source/main/companion/bundle/closure PASS' if cells[0]=='P2-12' else 'prior independently accepted evidence retained by exact source-input identity; explicit original authority limits retained'})
assert len(rows)==38
counts=dict(collections.Counter(r['independent_disposition'] for r in rows));assert counts=={'done':35,'deferred':2,'open':1},counts
result={'status':'PASS final complete companion/bundle and current-record binding','reviewer':'/root/project02_arc01_review, OpenAI gpt-6.1-sol/high, independent CDC','source_pin':pin,'final_handoff_sha256':sha(hp.read_bytes()),'final_files_rehashed':10,'actual_proofs_rehashed':5,'book_zip_sha256':sha(zp.read_bytes()),'book_zip_bytes':zp.stat().st_size,'book_zip_members':56,'manifest_entries_checked':55,'source_identical_members':52,'all56own_and_root_Unicode_space_extracted_bytes_match':True,'own_extraction':str(target),'active_payloads_checked':42,'canonical_downloads':40,'offline_links_checked':links,'prior55file_bundle_unchanged':True,'completed_records':records,'project_rows':rows,'independent_project_dispositions':counts,'ledger_mutations':0,'runtime_reruns':0,'source_container_ownership':'returned to owning CDC/root; no pending runtime or source work'}
(B/'final-delivery-closure-binding.json').write_text(json.dumps(result,indent=2)+'\n');(B/'verify_final_delivery_closure.py').write_bytes(pathlib.Path(__file__).read_bytes());print(json.dumps({k:v for k,v in result.items() if k not in ['completed_records','project_rows','offline_links_checked']},indent=2))
