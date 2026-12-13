# Slice3 — Portable main consumer and reader acceptance

status: independently closed after Rust-only documentation correction
plan-version: 1.5
original-consumer-source: 2e5ec8302601301f284b063b1b8bdd6da52399bb
current-source: 6383dfbe942868a73f33643fa026afe98a95c7bc
runtime-correction-source: 9e5c26346af9ec19948403b9d37f0b3ef0e8ad8c
reference: fc63ef9fc03a65a6cf740666341f5c5db5be926f
source-worktree: /Users/oubiwann/lab/calyau/problemarium/.worktrees/release-2.0.x
assignment: cc-prompt-iteration04.md

## Capability and authority

Deliver complete main consumer books generated natively on Mac and strict-case
Linux, relocate each PDF with its40downloads, and actually click/download every
local action in the documented supported viewer. Include full real-TeX
interruption/source/old-output preservation at consumer scale. S1/S2 are accepted;
S2 source2e5ec83 is the unchanged integration pin. This is an evidence/artifact
slice; no product code change is planned or authorized opportunistically.

Same CDC6.1Sol High / CC6Luna High, Arc1 Autonomous authority. No new per-slice
Operator gate. CDC independently accepts S3 after its own reproduction. CDC then
assembles Arc1 closure; the existing fresh-independent-context OR Operator
composition gate is fulfilled through Duncan review, not by CDC self-signoff.
No extra agent is authorized. Do not open Arc2/M2, publish/push/tag/PR, change
protected refs or silently repin teaching source. Exactly-one approved unsafe
adapter and all accepted runtime contracts remain.

## Reused source and substrate

S2 independent Mac58/Linux60 plus all fmt/check/Clippy/rustdoc/release, original
retarget/failure/race/source/cancel cases are accepted at the exact same runtime
source. Retain these results with scope; no reason to rerun an unchanged whole
regression matrix merely to package a consumer. New point-of-use checks below
remain required. S2 already proves full same-engine semantic/geometry/export/
all683-page raster equality on Mac; native real full corpus comparison is in
both suites. S3 retains new actual native artifacts and reader delivery.

Use installed Rust/Cargo1.95.0 and real TeX/Poppler. Linux image is immutable
sha256:d9f8e1e8df6af46453ebb95cb2762dcf45106dd4606b6a2def06c97ad4b219d0
(tag problemarium/p3-rust-tex:1.95.0-bookworm-gates). Use container-native /tmp
for checkout, Cargo target, source fixtures and behavioral outputs; UID1000,
--init, --network none, texmf_casefold_search=0. Git objects/registry may be
host-mounted read-only; exported evidence is a separate writable mount. Reuse
S2 native setup shape, not host worktree .git pointers or Mac build artifacts.
No daemon/image mutation, package pull/install or new browser is needed.

The proven viewer is /private/tmp/problemarium-p3-viewer-2xq_at8_/pdfjs,
official PDF.js6.5.438 zip SHA256
fcbe9ba21d9911843e3502adc178a7f549a524a4055f887bedc942e5490c6ba1.
Helper /private/tmp/problemarium-p3-viewer-2xq_at8_/check_bundle.mjs uses Node,
Playwright1.62.1 and installed isolated headless Chrome; preparation.json records
provenance/explicit executablePath. Record actual versions on each run.
Do not vendor the viewer or add builder runtime dependencies.

## Native consumer recipe and exact oracles

1. Revalidate source2e5 clean and referencefc63 objects; compile locked release
binary natively before runtime isolation. Extract fc63 via Git archive into a
new task-owned data source without .git/Cargo metadata. Record binary hash,
compiler/TeX/tool versions and commands. No production Git lookup is permitted.
2. Run actual binary `check`, full `build`, and generate-only on each OS with
PATH=/nonexistent; use absolute selected pdflatex for check/render. Generate-only
selects a deliberately missing renderer and must succeed rendered=false with
no PDF claim. The machine still has build/test tools installed; this proves
no runtime lookup, not that those tools are physically absent.
3. Exercise supported checkout-local output as source/builds/<new-child> for
the full rendered book. Source preservation observes all original tracked fc63
file bytes/modes/mtimes plus selected Problems/books input directories; the
new derived builds subtree and its parent's expected directory mtime change
are allowed. Do not call the entire root unchanged when creating builds/.
External output compatibility is already independently accepted in S2.
4. Fresh same-engine Perl reference per platform must agree on all ordered213
semantic input records, states/refs/aliases,40export metadata/bytes, complete
driver/text/geometry and derived page count. Reuse the S2 comparison method;
allow only its explicitly documented additive Rust fields. Actual PDF URI map
must resolve all40local exports; retain the two historical absolute URLs and
do not visit them. Inputs/existing output sentinels remain intact.
5. Interrupt separate full real-TeX release builds with SIGINT and SIGTERM on
each OS. Observe a nonempty actual pdflatex pass log in the owned private stage
and a running owned renderer, then signal the builder. This is a real-engine
case, not fake-PDF acceptance. Expect130/143, E_CANCELLED, no requested completed
output/artifact claims, actual locatable retained stage/log, renderer/group
stopped/reaped and selected inputs/prior sentinel bytes/inode unchanged. Poll
owned PID/stage only, use bounded waits, never signal unrelated processes. No
production hook or source modification is needed. Reuse unchanged S2 race/
retarget failure evidence rather than rebuilding that machinery.

## Relocation and actual reader check

Copy PDF, nested Auxfiles40files and optional root inventory/build-record from
each successful native workspace into a new consumer bundle outside original
workspace/source, e.g. `relocated consumer/{mac,linux}/archive/Archive.pdf`.
No source symlink/snapshot is required by the consumer. Verify copied bytes,
roles/names/hashes against fresh frozen source/Perl records; inventories stay
historical workspace metadata, not source discovery authority.

Derive page/URI records from each actual final PDF using existing pypdf3.4.1 in
the prepared image. Forty relative actions map bijectively to the40exports;
two absolute HTTP citations are preserved and excluded from download clicks.
Build one helper config per platform, each with exactly one book:

- bundleRoot: relocated consumer absolute path; viewerRoot: prepared pdfjs path.
- books:[{pdf:'mac/archive/Archive.pdf' (or linux), pages:actual count,
  links:[{page:actual 1-based page,uri:actual PDF URI,
  target:'mac/archive/Auxfiles/...' (or linux),scope:source problem/P-or-S,
  role:source role,sha256:expected frozen-source bytes}]}].

Run `node HELPER CONFIG OUT_NEW_DIR` separately for Mac-generated and
Linux-generated books. OUT_NEW_DIR must not exist. Separate calls avoid the
existing helper's screenshot basename collisions when two books are both
Archive.pdf. Inspect the helper, not just its summary: it configures docBaseUrl
at webviewerloaded to the loaded PDF URL, serves loopback only, blocks external
requests, locates real DOM annotation links, clicks, and checks downloaded
filename/bytes/hash. Require40actual successful downloads for each book,
no unexpected viewer errors, no off-bundle resolution. A URL listing/hash-only
check cannot replace UI interaction. Retain results plus useful selected views;
all temporary screenshots need not be committed.

The browser runs on the prepared Mac host and reads BOTH natively generated
PDFs. This proves configured reader portability of each output, not a native
Linux GUI/browser claim. No Preview/file:///arbitrary-reader promise, remote
publication, mathematical review or MATLAB/Octave execution is made.

## Files, evidence and return

No product-source edits. If an actual failure requires a runtime or docs repair,
report precise witness to CDC before edits; CDC issues a preserved numbered
correction with concrete scope. Local private runner/config mechanics are
implementation discretion within these oracles; no new test framework needed.

Append intake/commands/results to existing artifacts/execution-log.md. Actual
native consumer PDFs/downloads are durable outputs under artifacts/ by default;
large targets/workspaces/viewer distribution remain temporary. Record hashes,
paths, copy/relocation boundaries, actual versions and limitations. Do not copy
all S2 datasets into this slice: link their unchanged evidence. Commit planning
only through CDC's explicit allowlist, not from CC.

CC closing-report.md maps all8rows, gives artifact inventory and named Bubble-up
to the arc. CDC independently reproduces fresh native consumer workflows and
all80reader actions, reviews exact source/evidence and closes S3 with its own
verification/retrospective. Arc1 then has a separate composition run/walk,
closure/retro and Duncan gate; no automatic next-arc advancement.

## Closure checkpoint — 2026-12-12

All eight rows independently accepted at2e5ec83 after native consumer, full
real-engine interruption and80actual reader downloads; CC return/bubble-up and
CDC retrospective reviewed. See cdc-verification.md. No source change or
deferral. Existing Arc composition/Duncan gate remains separately pending.

## Rust-first docs correction checkpoint — 2026-12-12

Duncan explicitly requested reworking documentation for the new software. The
focused correction belongs to S3 consumer handoff (S3-07/DOD) and Arc A1-07,
not a new feature arc or Arc3 packaging dispatch. Current assignment:
arc01-main-book/slice03-portable-main/cc-prompt-iteration01.md (Project3-relative),
predecessor accepted cc-prompt.md. It changes only README/current product docs,
adds an actual configuration reference and separately labelled Perl guide.
Same CDC6.1SolHigh/CC6LunaHigh on release/2.0.x; no new model/agent/remote action.
Runtime2e5/native/UI/consumer evidence is retained unchanged. Source docs get a
new commit and independent executable-example/link/anchor/content review; docs
acceptance is open until that correction passes. Exactcredits/teaching/history
records remain protected. ArcDOD Duncan review remains pending, Arc2/M2 closed
to execution. Ordinary source-build/compiled-runtime/development prerequisites
are separated, with main-only unreleased product scope and no fake downloads.

## Assignment history

| Assignment | Date | Predecessor / reason | Disposition |
| --- | --- | --- | --- |
| cc-prompt.md | 2026-12-12 | Initial portable consumer evidence | Accepted at2e5ec83; original evidence retained |
| cc-prompt-iteration01.md | 2026-12-12 | cc-prompt.md; explicit Duncan Rust-first docs request | Accepted docs base95cdb17, incorporated and independently verified in final764e |
| cc-prompt-iteration02.md | 2026-12-12 | cc-prompt-iteration01.md; restore explicit approved download grammar | Accepted runtime9e5c263 by independent CDC63/65 and public workflow proof |
| cc-prompt-iteration03.md | 2026-12-12 | cc-prompt-iteration02.md; preserve Duncan candidate-additions wording | Accepted docs764e3bf by independent exact one-row/static review |
| cc-prompt-iteration04.md | 2026-12-13 | cc-prompt-iteration03.md; explicit Rust-only product direction supersedes retained dual-workflow docs | Accepted6383dfb; future retirement conditional |

## Approved-grammar correction checkpoint — 2026-12-12

Docs-only source candidate95cdb17118ac2441c904acf238a0635b3c16279f is committed
and clean. Independent CDC static review confirms82local targets across18docs
(including references and2anchors), exact README legal/credit suffix and an
unchanged runtime/default/toolchain/CI/teaching Git tree. Executable current
workflow proof will be finalized at the grammar-repaired integration pin.

Review exposed a concrete accepted-grammar defect: config parses escaped
download templates but export generation uses chained substitutions. Public
2e generate-only with {{topic}} emits {03-Higher-Order-Systems} instead of
literal {topic}. S1 recipe249/258–269 defines the same grammar for those values;
this is not silently deferred. Standing user Arc1 correction/local-commit
authority covers restoring that explicit behavior; no new permission or policy
exception is needed. A1-03 configuration and S3-07/DOD remain open until proof.

Current assignment: arc01-main-book/slice03-portable-main/cc-prompt-iteration02.md,
predecessor iteration01, source baseline95cdb17/runtime2e. CC retains parsed
TemplatePart data and expands once through BOTH original/snapshot consumers;
all path/source/publication/unsafe/dependency/API boundaries remain. Existing
main TeX macros remain: S1 expressly assigns alternate-layout macro adaptation
to Arc2, which is not authorized here. Real escaped-export generation and
default real-TeX/export regression prove their distinct claims. Immutable2e
consumer/80UI evidence stays pinned and unchanged; current source proof is
separate. ArcDOD Duncan review remains pending; no remote action or Arc2/M2.


## Final wording correction checkpoint — 2026-12-12

Runtime candidate9e5c263 is clean, CC Mac63/nativeLinux65 gates passed; CDC
independent exact-commit reproduction is active. Iteration03 changes only the
README books/staged description to Duncan's retained candidate-additions-to-
the-main-collection wording. It gets a separate source commit; runtime proofs
remain9e and immutable consumer proofs remain2e. No repeated runtime matrix
for the prose-only descendant; pending independent and Duncan gates remain.

## Corrected final closure — 2026-12-12

All eight rows are closed. Final source764e3bf, runtime9e5c263, docs base95cdb17;
original consumer/native/UI proof remains2e5ec83. The explicit S3-07 verification
wording now permits only recorded authorized docs/grammar corrections and
preserves exact credits/historical records while updating the current milestone.
It does not prohibit the subsequently authorized corrections or silently drop
source integrity. See cdc-verification.md#docs-and-approved-grammar-corrections.
ArcDOD Duncan review remains pending; no next-arc or remote action.

## Rust-only product direction — 2026-12-13

Duncan explicitly directed: “we're completely dropping Perl” and “nothing
written in Perl, nothing referencing Perl”; actual code is deleted once PDF
generation parity holds, with old branches available for reference. This
supersedes earlier dual-workflow/reference-documentation retention policy.

Immediate authorized work is current README/docs/LLM cleanup on release/2.0.x:
remove even negative language mentions, legacy filenames/commands/crosslinks
and the separate PERL guide; no replacement legacy manual elsewhere in the
product tree. Retire exact dated command/import records from current docs,
preserving their prior-branch/planning witnesses and truthful teaching/history/
rights summaries. People, teaching facts, source terms and unresolved scientific
questions remain; no new licensing conclusion. Exact prior README bytes are
superseded only where removing the language-specific references requires it.

Actual .pl/.pm/.t code, current CI, Rust comparison oracles, raw historical
manifest/helper and old payloads remain unchanged in this turn. Main parity is
verified; candidate-additions/staged parity remains open in Arc2. This turn
authorizes no Arc2 runtime or fixture-migration implementation. Current full
regression requirements remain truthful in planning, not falsely advertised as
interpreter-independent in user/developer operational docs.

Future Arc2 execution must establish both PDF parities, capture/review preserved
content/hash/semantic fixtures and replace all retained acceptance/CI coverage,
then execute the already-authorized whole-product retirement. No new deletion
permission or David mathematical review is required. Existing substantive
quality and composition gates remain; no disabled-test or dropped-coverage
shortcut. Unique teaching material is not deleted merely because it is under
old/. Git history/orphan planning evidence remains truthful and outside the
product-tree purge. Arc3 verifies pure-Rust source/package/consumer delivery.

Same selected CDC gpt-6.1-sol High and CC gpt-6-luna High, existing worktrees
and source/index ownership. Source baseline764e3bf/runtime9e; protectedfc63
refs and unrelated Project1/2 dirt remain preserved. Current assignment:
arc01-main-book/slice03-portable-main/cc-prompt-iteration04.md. No new models,
agents, push/tag/PR/protected merge/publication or M2 implementation.

## Rust-only docs independently accepted — 2026-12-13

Iteration04/source6383dfb is independently accepted; runtime9e and original
native/consumer/UI2e evidence retain their pins. Active14-file docs cleanup,
62links/2anchors,43limited tests and1936protected-file preservation pass; see
[CDC verification](cdc-verification.md#rust-only-docs-correction--2026-12-13).
S3-07/DOD and A1-07/08 are reclosed; all three slices/eight arc technical rows
are done. Only A1-DOD/P3-A1 Duncan composition review remains. P3-21/22 stay
OPEN for future both-parity fixture/CI replacement and already-authorized
whole-product retirement. Actual code/oracles/CI remain unchanged now; no new
deletion gate, Arc2 runtime work or remote action. This acceptance supersedes
earlier transition-pending checkpoints.
