import hashlib,json,shutil,zipfile
from pathlib import Path
B=Path(__file__).resolve().parent;SL=B.parent.parent;PROJ=SL.parent.parent;R=Path('/private/tmp/problemarium-book-qa/p2-12-followup');E=PROJ/'arc02-corrected-collection/slice04-corrected-books/artifacts/fresh-review';sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();qa=json.loads((R/'root-output-qa.json').read_text());assert sha(R/'root-output-qa.json')=='b7a50d510cfa2ccd1bce69528b9309322c148598748b63beac88a989990ca9d5';assert sha(R/'root-output-qa.md')=='3d00c527a432cbfa4dbe29d6e2cf02164ba063913de1ffe7b9f703581ff9839b';assert qa['built_from']=='f213c60b304c3ef799f6cd1a566a82df3fa8996a';assert sha(qa['packet'])==qa['packet_sha256']
for r in qa['verified_files']:assert sha(r['path'])==r['sha256'] and Path(r['path']).stat().st_size==r['bytes']
expected=json.loads((E/'attachment-expectations.json').read_text());assert sha(E/'attachment-expectations.json')==qa['expected_map_sha256'];assert len(qa['payload'])==42
for r in expected:assert qa['payload'][r['expected_bundle_destination']]['sha256']==r['source_sha256']
assert sha(qa['zip'])==qa['zip_sha256']
with zipfile.ZipFile(qa['zip']) as z:
 assert {v.filename for v in z.infolist() if not v.is_dir()}==set(qa['payload'])
 for n,r in qa['payload'].items():assert hashlib.sha256(z.read(n)).hexdigest()==r['sha256'] and sha(Path(qa['relocated'])/n)==r['sha256']
pc=qa['pixel_comparison'];assert sha(pc['path'])==pc['sha256'];pixels=json.loads(Path(pc['path']).read_text());assert pixels['changed_pixel_pages']==pixels['changed_raw_text_pages']==[427];assert len(pixels['pixel_rows'])==683
for r in pixels['pixel_rows']:
 assert sha(r['new_png'])==r['sha256'];old=Path('/private/tmp/problemarium-book-qa/frozen-54596d1/main-layout-01/pages')/('page-'+str(r['page']).zfill(3)+'.png');assert sha(old)==r['old_sha256']
ui_record=qa['actual_ui'];assert sha(ui_record['path'])==ui_record['sha256'];ui=json.loads(Path(ui_record['path']).read_text());assert ui['status']=='PASS' and not ui['errors'] and len(ui['results'])==40
own={r['uri']:r for r in json.loads((B/'mac/main-uris.json').read_text())}
for r in ui['results']:
 a=next(a for a in expected if a['expected_bundle_destination']==r['target']);assert r['pass'] and r['sha256']==a['source_sha256'] and r['downloadName']==a['leaf'] and r['scope']==a['reference_scope'] and r['role']==a['role'] and r['page']==own[r['uri']]['page']
assert sha('/Users/oubiwann/Documents/ChatGPT/David Trumper/Problemarium-Corrected-Books.zip')==qa['prior_book_zip_sha256']=='320a0a8ab082fb5ba412b8bba4a83790cda0bf75f5bab01bfafc9b5a99328c06'
oldreport=json.loads(Path('/private/tmp/problemarium-final-report-handoff.json').read_text())
for n,r in oldreport['files'].items():assert sha(n)==r['sha256']
out=B/'root-qa-binding';out.mkdir(exist_ok=True)
for p in [R/'root-output-qa.md',R/'root-output-qa.json',Path(pc['path']),Path(ui_record['path'])]:shutil.copyfile(p,out/p.name)
result={'status':'PASS root-attributed actual visual/40UI gate independently identity-bound; final report/saved-copy/Arc4 still pending','production_pin':qa['built_from'],'root_actual_image_UI_executor':'root','binding_reviewer':'/root/project02_arc01_review','frozen_regular_files_rehashed':53,'all_new683_and_old683PNG_hashes_checked':True,'unchanged_PNG_pages':682,'changed_PNG_pages':[427],'root_human144dpi_pages':[426,427,428,429,430],'UI_rows_bound_to_own_original_source_map':40,'ZIP_and_relocated_payloads':42,'all_original10editorial_companion_files_and_priorbookZIP_unchanged':True,'root_json_sha256':sha(R/'root-output-qa.json'),'root_md_sha256':sha(R/'root-output-qa.md'),'limits':qa['limits']};(out/'binding-summary.json').write_text(json.dumps(result,indent=2)+'\n')
record='''# Fresh independent CDC — authorized DiffEq1 followup

**Technical partial PASS:** exact authorized source and applied-source canonical record, actual main-only Linux composition, complete actual Mac/Linux output comparison, and separately attributed root visual/configured-reader QA pass. Production pin **f213c60b304c3ef799f6cd1a566a82df3fa8996a**; teaching commit **9bf7e13baa241b4285986c451e9d4c82296bf2eb**; baseline **4b51208eea7a47f1772775b5aab9b857270cac08**. This permits the exact checked Mac mainPDF copy after owning/root handoff. **Final saved-copy/canonical/report/bundle/closing acceptance is PENDING, not prefilled.**

Reviewer `/root/project02_arc01_review`, same explicitly user-approved OpenAI gpt-6.1-sol/high context. Prior three arcs, reports, root bookZIP and all evidence remain at their accepted pins; Duncan's new authorization supersedes P2-12's hold only for these exact two spans. P2-12 remains open until actual final acceptance; P2-DODOperator and PUB/P2-05deferrals stay separate.

## Independent source/record basis

Before reading the doer contract, independently extracted immutable4btarget and derived exact one-count byte replacements at old126/line6 and701/line28. Actual9bfresult matches1,420→1,425bytes(+5), SHA0ea60028d1592ca9e4f9d17cc1f14520e852bba627b0849e137606edf6ad9e7e, Gitblob0bf98f157e106272ff1c1d920b60f8488c5e3de5, mode100755, all36CRLFs/terminalCRLF and allotherbytes. The inverse recovers the complete original. [Own proof](artifacts/fresh-review/source-proof.json).

Read complete new arc/child plans/ledgers/prompt/source-contract/proposed addendum/current authority rows, original and actual changed teaching source, unchanged complete statement/script, actual content/document commits and canonical addendum, all complete CC production/readback and owning partial review/handoff. Direct Git resolution confirms corrected actualf213pin; the earlier relayed nonexistent SHA was a transcription correction before this run, not a source change or rebuild. Actual canonical addendum is source-applied/output-pending and truthfully separates Duncan approval, David teaching credit and AI-assisted execution. No personal David approval inferred.

Own immutable export binds all1,916files/modes: only targetTeX and new canonical addendum differ from4b, all1,914otherbaseline records exact. At this reviewed production pin savedmain remains old3a5dbytes, deliberately not updated. All scripts/plots/assets/code/tests, saved drivers/inventories, staged and40downloads are unchanged. Only the target selected-TeX SHA expectation is adapted; original expectation datasets/evidence are read-only. The unchanged expression y=10e^-6e^-2t has y'=-2y, hence500y'+1000y=0 and y(-3)=10. No model/numerical/script execution or parameter change was needed.

## One actual main-only Linux composition

Executed exactly one public Archive.pl→three realTeXpasses atf213, nonroot65534, copied case-sensitive source with spaces, explicitcasefold0, networknone/no mounts, Perl5.44/TeX2025dev. Main683pages; PDFsha21da541e218d53777b2f0874693a1eb3e4fbdf282ff59d5ecd0c02a61826c047. All2,259source entries(1,916files+343directories) retain path/type/mode/nsmtime/length/hash before/after. [Actual commands/streams/output/source snapshot](artifacts/fresh-review/linux/run-summary.json). No staged build,234tests,154parser, driver/callback/model/plot rerun or source mutation.

Own independent complete actual-PDF checker passes main426stable/418uniquealiases/fourambiguoussuppressed,371reference owners/anchors,445strict post-options complete figure rows(52reduced),213/20/150states134nonempty/16placeholder/63absent,40canonical targets/roles/leaves/bytes and two historicalURLs. Allheading/rawalias/ref/action/rectangle/figurepage bindings are exact priorLinux. Driver,aux,out,toc,geometry are byte-identical; inventory objects equal. Allunavailable-state messages remain exact. Matching actual outputs/40attachments/threepasslogs retained underlinux/main-products; verificationPDF remains private and is not installed over accepted source.

## Complete old/new output comparison and affected page

Independently rehashed all53Macreleasefiles and actual new1d7046fd7c9c3a7f241cb2588c72bd8acf157285440b8db1321e7fa9f38fc7afPDF, then reran own full consumer check on it. Compared each of683raw pages separately to own accepted same-platform Arc3outputs: exactly682raw-identical, only427changed on **both** platforms. Every raw operation is accounted: insertion` + ` in the substitution and`2`→`plot1` inside the prose filename. Full raw per-page texts/differences/hashes remain unnormalized; NFKC is limited to filename witness queries for Macffligature. Legitimate DiffEq2diff2sol.m remains432. [Full comparison](artifacts/fresh-review/main-output-comparison-summary.json).

Aux/out/toc/445geometry/driver bytes, all371reference and42URI/page/rectangle/40target bindings are exact priorMac; inventory objects equal. Plot/script remain unchanged. The text/tree baseline for each platform is its actual fresh4bverification run; the accepted saved545/3a5Mac main is separately bound for root pixel QA, avoiding mislabeled oldPDF-byte parity. Personally viewed own actual Mac+Linux427renders: plus and correctdiffplot1sol.m visible, pole/initialcondition/threshold unchanged, equation/figure/caption/footer clear. [Mac image](artifacts/fresh-review/mac/main-427.png), [Linux image](artifacts/fresh-review/linux/main-427.png).

## Root actual visual/UI QA — separately attributed

Read complete rootMD/JSON and independently executed all identity/map checks. Root rendered all683actual newmain pages, with682exactoldPNGcarry and only427changed; personally inspected actual144dpi426–430 plusold427; no newclipping/overlap, sparse429inherited. Root actually clicked/downloaded40/40 in officialPDF.js6.5.438/loopbackHTTP/docBaseUrl/attachment configuration, noJSerrors. Unchanged staged6pagePDF was opened, not rebuilt. These interactions remain attributed to root, not fabricated as this reviewer's work.

Own binding rehashes all53frozen files, all683new+683oldPNG records, all40UI rows against separately source-derived canonical leaves/hashes/roles/scopes/actualpages,42ZIP/extracted payloads, original10editorialcompanion files and original55filebookZIP unchanged. [Bound root record](artifacts/fresh-review/root-qa-binding/root-output-qa.md), [binding](artifacts/fresh-review/root-qa-binding/binding-summary.json). Full-size human/root and own affected-page inspection are distinct from pixel/semantic checks. No universalreader/nativeMATLAB/allmath/bbox claim.

## Partial disposition and ownership

F1-01/02source-record andF1-03/04production/preservation obligations have actual positive evidence; final F1-05/06,Arc4 and P2-12acceptance remain open until exact checked savedmain copy, final truthful canonical record, separate finalized root2pagePDF/editableLaTeX/onefilepatch/newZIP and complete closing/retrospective/currentpin reads. Earlier fivepage report/ZIP and original bookZIP remain frozen; this supplemental record does not rewrite their historical acceptance.

Technical main/source/output PASS supports only the exact checked MacPDF1d7046… copy under the explicit root/owning handoff, with its100755mode. Container ownership returned to owningCDC/root after the sole actual build and full comparisons; no further container work claimed. No source/ledger/rootreport edits, push/tag/merge/publication or extra authorization inferred.
'''
(SL/'fresh-cdc-verification.md').write_text(record)
arc='''# Supplemental Arc4 independent review — technical partial result

**Technical source/main-output PASS at productionf213c60b304c3ef799f6cd1a566a82df3fa8996a; FINAL ARC ACCEPTANCE PENDING.** Same user-approved fresh OpenAI gpt-6.1-sol/high reviewer`/root/project02_arc01_review`.

Exact teaching9bf/0ea6two-span/CRLF/mode/inverse proof and truthful applied-source canonical addendum pass. One actual strictnonrootLinux main-only3pass build and complete independent Mac/Linux consumers pass683pages; all2,259Linuxsourceentries unchanged. Both platforms have682raw-identical pages and exactly intended two raw text operations on427; all refs/states/actions/geometry/40targets and actual auxiliary/driver bytes unchanged. Root actual683pixel/144dpi426–430/40configuredUI QA is separately attributed and independently identity-bound.

[Complete phased fresh record](slice01-two-span-correction/fresh-cdc-verification.md) links actual source/commands/snapshots/full raw text/difference/consumer/page images and rootbindings. Only currenttargetTeX SHA changed in source expectations; staged/scripts/plots/downloads/tests/code and prior reports remain exact. No unrelated staged/test/parser/model rerun.

A4-01/02have actual positive technical evidence, but exact savedmain copy/final canonical metadata/report/patch/newbundle and complete closing/retrospective/currentpin gates still govern all final rows. A4-03andfinalP2-12acceptance are explicitly pending; no ledger row self-closed. Technical PASS permits only exact accepted Mac1d7046… copy after root/owner handoff, not final source/report/Operator acceptance. P2-DODOperator/PUB/P2-05remain separate; original three arc verdicts and fivepage report/ZIP/originalbookZIP stay historical/frozen. Container ownership returned; no source/ledger/rootreport mutation or publication.
'''
(SL.parent/'cdc-verification.md').write_text(arc);(B/'phase-status.json').write_text(json.dumps({'production_pin':qa['built_from'],'technical_source_main_output':'PASS','root_actual_visual_UI':'PASS separately attributed and independently bound','saved_copy_final_canonical_report_patch_bundle_closure':'PENDING','final_Arc4_or_P2_12_acceptance':False,'container':'returned to owningCDC/root','no_staged_test_parser_model_reruns':True},indent=2)+'\n');print('technical partial record and bounded arc status written; final acceptance pending')
