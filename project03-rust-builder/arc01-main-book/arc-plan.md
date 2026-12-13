# Arc 1 — Main book through the Rust CLI

arc: arc01-main-book
project: project03-rust-builder
status: closed; explicitly accepted by Duncan 2026-12-13
created: 2026-11-30
revised: 2026-12-13
plan-version: 1.16
source-reference: fc63ef9fc03a65a6cf740666341f5c5db5be926f
planning-base: eb8f4bf

## Capability

Run problemarium build on the maintained main collection and obtain the full
PDF, its generated inputs, inventory, geometry, and canonical downloads. The
CLI reads TOML, reports machine results, preserves input, and publishes only
a complete output to a destination it can atomically claim.

The integration destination is release/2.0.x at6383dfb; runtime9e5c263 and
original consumer/native/UI proof2e5ec83 retain their separate pins. All three slices are
independently accepted; final Arc composition/Duncan review remains pending.

## Inputs and applicability

Consume the Project 3 [plan](../project-plan.md), [design](../design.md), and
[project ledger](../ledger.md). Source observations below refer to the exact
reference commit `fc63ef9` for S2 onward. Main and release/1.1.x are clean and
aligned there; accepted S1 retains its frozen408 reference. The original
planning-base identifies earlier draft provenance, not current source.

Builder.pm is the compatibility implementation. Its discovery and reference
model, driver, attachment exporter, renderer, final checks, and symlink guard
are relevant. Both t/build.t and t/book.t are behavioral witnesses. Use
books/main/ArchiveHeader.tex and books/main/nosolution.tex as maintained teaching
rendering dependencies, preserving their credits. Carry `_template_dir` behavior:
prefer books/main, accept archive only when the preferred directory is absent,
and reject a symlinked books ancestor. Both source layouts produce the same
archive/ output workspace; P/S reference namespaces remain Problems.

The [project baseline record](../project-plan.md#existing-post-cleanup-pdf-evidence)
links the December 8 Perl builds and explains their applicability to this pin.
Use them for comparison context; Rust requires fresh execution. The source
corpus and moved templates are unchanged from the original planning witness.

Project 2 independent acceptance is evidence for its recorded source revision.
The later symlink commit has its own regression proof. Rust acceptance requires
fresh Rust execution. David's content assessment remains with David via Duncan.
Engineering comparisons can use the named reference, and any later accepted
content revision must be explicitly incorporated.

## Slice roadmap

| Slice | Delivered capability | Dependencies and later consumers |
| --- | --- | --- |
| slice01-first-pdf | The actual Rust command renders a small archive made from two existing problems, with one absent solution, four figure assets, one solution script, generate-only, JSON diagnostics, configuration overlays, snapshots, and atomic publication. | Current source and local published crate sources inspected in its plan. Supplies the working pipeline to Slice 2. |
| slice02-complete-main | The same command processes all 213 current main problems, including every solution state, global alias ambiguity, cross-topic reference, current file-role convention, and figure/geometry case. Compare with a fresh Perl build of fc63ef9; adapt its safe checkout-local builds output and environment readiness to Rust. | Accepted Slice 1 and authorized main sync699c8cd. Supplies the complete main artifact to Slice 3 and Project Arc 2. |
| slice03-portable-main | The complete main workflow works on real macOS and strict case-sensitive Linux. Relocated output has usable downloads under the documented viewer configuration, and failures/interruption preserve source and prior products. | Accepted complete-main capability. Delivers portable main generation and acceptance evidence for later configured-collection and packaging arcs. |

Slice 1's archive is a disposable test input with ordinary main-layout paths.
It does not add a product command for selecting individual problems or topics.
Discovery stays population-driven. Production code never branches on fixture
IDs, expected counts, titles, hashes, or a test-mode environment variable.

Each slice includes applicable integration, docs, tests, source preservation,
review, and its actual artifact. The platform-specific tests start when the
publication and rendering code land in Slice 1. Slice 3 verifies complete-book
portability and reader delivery, including remaining platform failures.
The full main build is the Arc 1 exit, rather than a claim implied by the
two-problem demonstration.

Slice 1 also extends the existing CI with locked Rust and real-TeX specimen
jobs on macOS/Linux, preserving current Perl checks. Update existing build docs
and the LLM generation skill alongside Rust usage; keep README About/history
boundaries and copyright/credits intact. /.worktrees/ and /target/ are already
ignored. Historical old/ material is outside default discovery and stays preserved.

## Maintenance boundary

The project [maintenance contract](../design.md#maintenance-api-refinements)
uses Collection -> Topic -> Problem. This arc belongs to M1 builder parity.
It supplies a read-only reusable inventory with logical keys separate from
physical paths. Slice 1's library fixtures demonstrate added problems and a
new populated topic without hard-coded populations or TeX; Arc 2 extends the
layout coverage. Fixture setup is test code, not a source-editing product API.
Add/update/replace, validated change plans, source transactions and MNT runtime
scenarios belong to follow-on M2. Do not implement speculative writer stubs,
new identity storage or extra commands in this arc.

## Acceptance and project traceability

[The arc ledger](ledger.md) maps all relevant project rows to owner slices.
P3-05 remains owned by Arc 2, which proves complete alternate-layout behavior.
P3-02 and P3-19 remain the staged and packaged-binary obligations in later arcs.
P3-04/06/07/09/10/13/16/17/20 retain their additional later-arc coverage.

At arc close, independently rebuild main from the accepted integration pin,
reconcile every applicable project row, compare the complete artifact against
the selected Perl reference, and inspect scoped source/history/credits.
A child test pass is not an arc composition verdict.

## Technical decisions proposed for review

The first slice specifies one Cargo package, Rust 1.95.0/2024, the initial
TOML grammar, JSON envelope, private snapshots, and rustix no-replace rename.
These choices were implemented and independently accepted in S1, including
actual Mac/Linux backend probes and the bounded approved child-cwd adapter.

A concrete Confyg caveat was found. Its published 0.3.0 merger ignores false,
zero, and empty string overrides and merges array entries by index.
Use Confyg once per source layer, then apply Problemarium's documented overlay
contract. This is a local configuration adapter, with regression tests. Do
not modify Confyg or silently inherit its merge semantics.

The first slice's detailed contracts are authoritative proposals for Arc 1.
Any implementation-time change to observable behavior returns to Duncan before
being treated as a new contract.

## Workflow and artifacts

Use the established planning hierarchy and per-scale ledgers. The first slice
open set is [slice-plan.md](slice01-first-pdf/slice-plan.md),
[ledger.md](slice01-first-pdf/ledger.md), and the draft
[cc-prompt.md](slice01-first-pdf/cc-prompt.md).

CDC and CC are assigned under the recorded 2026-12-12 authority. The initial
prompt and numbered refinements were issued and remain immutable. S1 engineering
verification is complete at f064d56; Duncan review remains pending before
next-slice synchronization/dispatch. Ordinary private helper choices remain
implementer discretion within the reviewed contract.

Durable slice evidence defaults to the owning slice's artifacts/ directory.
Use an existing execution log for intake and command results, plus actual
comparison outputs needed for reproduction. Preserve independent runs distinctly.
Do not create closing/verification documents until work exists to close.

## Version History

### 1.2 — 2026-12-12

Carried the clarified topic/problem model and M1/M2 boundary into Arc 1.
A1-03 now explicitly requires generic read-only inventory growth and identity/
path separation; source-writing contracts remain follow-on work. All nine
arc rows stay open with the same owners.


### 1.1 — 2026-12-08

Updated the integration/reference pin, current template locations, earlier-layout
fallback and ancestor rejection, output-path distinction, baseline evidence and
docs/CI integration. Slice 1's fixture now uses books/main, with separate earlier-
layout regression variants. All nine arc rows remain open.


### 1.0 — 2026-11-30

Drafted after Duncan requested Arc 1 and its first slice for review. The first
slice covers the whole generation path on real specimens. Later slices own
whole-population and portable consumer acceptance. All rows remain open.

## Execution entry — 2026-12-12

The project plan's Arc 1 execution authority supersedes this document's older
draft-only entry wording. Source branch/worktree and exact role/model selections
are now established there. All existing acceptance rows remain open pending
actual implementation and independent verification. No behavior/scope is weakened.

### 1.3 — 2026-12-12 execution entry

Recorded Duncan's selected Autonomous Mode roles, dedicated source worktree,
Arc 1 endpoint and CDC review of the first-slice packet. Earlier proposals now
govern this authorized execution; recorded engineering/content acceptance gates
remain distinct.

## Observed external reference drift — 2026-12-12

During Slice1 implementation, separately owned main and release/1.1.x advanced
cleanly to fc63ef9fc03a65a6cf740666341f5c5db5be926f. The intervening commits
add Bootstrap/check/setup behavior, location-independent build instructions and
an inside-checkout builds/ output policy. Teaching trees and books are unchanged.
Neither CDC nor CC authored these commits. Preserve that owner work.

The selected execution/reference/integration pin remains408492d; release/2.0.x
still starts there. No repin/merge or observable policy adoption is authorized.
Stop using live main/release1.1 wrappers as408 oracles; new Bootstrap can have
host setup effects. A complete read-only git archive408 source oracle is at
/private/tmp/problemarium-p3-408492d-reference-rr6zt81x/source, with adjacent
reference.json and selected wrapper/library/template hashes. It serves old-pin
comparisons; no runtime Git or source-writing API is added to the product.

Root has asked Duncan whether to finish Slice1 at408 then reconcile before
Slice2, or amend the plan/baseline now. Until answered, useful old-contract
Slice1 fixes/review continue; advancement into Slice2 and any current-main-parity
claim are held. Prior408 records remain applicable only with their original
source/hash/census provenance, not relabelled as new-main evidence.

### 1.4 — 2026-12-12 external drift

Slice1 observed independently advanced main/release1.1 behavior. Retained the
selected408 execution pin, isolated an immutable oracle, and held affected
next-slice/current-main claims pending Duncan's explicit baseline decision.

## Operator baseline sequencing decision — 2026-12-12

Duncan explicitly selected: **finish Slice1 at408492d, then reconcile before
opening/dispatching Slice2**. This resolves the earlier pending sequencing
question. No repeat confirmation is required for that choice. Slice1 keeps its
frozen408 source/generator comparison and outside-source-output contract;
new-main behavior is not retroactively applied to its evidence or criteria.

After Slice1 acceptance, CDC must inspect the then-current main delta and prepare
concrete reconciliation of docs, behavior, acceptance and source integration
before Slice2 is opened. Surface any material unresolved design decision through
the existing Operator route; do not silently adopt it. Arc1 remains the endpoint,
with no publication/push/merge/tag or M2/Arc2 authority added. Source ownership,
model selections, current refinement01 and all open acceptance rows are unchanged.

### 1.5 — 2026-12-12 sequencing resolved

Recorded Duncan's explicit finish-Slice1-at408 choice and mandatory concrete
reconciliation before Slice2. Preserved old-pin evidence and unchanged S1 scope.

## Operator next-slice synchronization authority — 2026-12-12

Duncan further directed that the newer behavioral change be synchronized for
the next slice, with corrected documentation/workflow intent carried forward.
Commands will differ in Rust; preserve semantic intent instead of mechanically
copying Perl spellings or interpreter-bootstrap requirements.

After frozen408 Slice1 completes, CDC/CC are authorized to synchronize the
then-current main **into release/2.0.x locally**, with deliberate plan/criteria
reconciliation before Slice2. Revalidate latest main at that boundary, preserve
owner changes and resolve conflicts without overwriting unrelated work. The
prior no-merge boundary is superseded only for this source-to-dedicated-Rust
synchronization. Merging Rust into protected branches, pushes, tags and
publication remain unauthorized. No extra confirmation is needed merely for
this requested sync; surface material unresolved contract choices.

### 1.6 — 2026-12-12 next-slice sync authority

Duncan explicitly authorized syncing then-current main into the dedicated Rust
branch after Slice1, carrying corrected behavioral/documentation intent without
mechanically porting Perl-only commands/bootstrap. Preserved the frozen S1 gate
and all protected-branch/publication limits.

## Operator-approved bounded Unix spawn exception — 2026-12-12

Duncan explicitly selected “Allow the one audited adapter” after reviewing the
original no-unsafe recipe and the concrete parent-handle amendment/proof. This
approves exactly one private pre_exec registration whose child closure only
calls rustix::process::fchdir on a captured owned directory fd and converts raw
errno without allocation. The proposal's one-function lint allowance and
mandatory descriptor-relative filesystem correction are approved together.
Every other module/binary/build-script/test remains forbidden to use unsafe;
no broader unsafe, dependency, helper executable, public API or runtime change
is authorized. The exact scope and proof remain in Slice1 artifacts/
cdc-initial-review/parent-handle-amendment.md. Numbered refinement02 governs
implementation. Earlier pending-only notes describe the pre-decision state.

All original acceptance obligations remain, including actual Mac/Linux retarget,
retained-path identity, success/failure/cancellation/descendant/publication and
source-census cases, real TeX and fresh pinned Perl comparison, and independent
reproduction at the final source commit. All ledger rows stay open. S1 stays
pinned to408492d; the separately authorized main→Rust synchronization and
semantic reconciliation occur after S1 acceptance, before S2. Arc1 remains the
endpoint; remote actions, Arc2 and M2 remain unauthorized.

Version 1.7 records the approved bounded exception; no criterion is closed.

## S1 independent review checkpoint — 2026-12-12

CDC independently verified S1-01 through S1-12 at source f064d56; see the
slice cdc-verification.md and cdc-retrospective.md. S1-DOD remains open for
Duncan review. No slice/arc closure, main synchronization or S2 dispatch is
claimed. Earlier all-open/planning-only/pending-proposal statements are dated
history superseded by the recorded execution and approval decisions.

The publication destination no-overwrite operation is atomic. Stage identity
checks before and after it are separate observations; arbitrary same-UID
namespace mutation is not serialized. The private staging namespace is owned
by the builder. On observed substitution, return an error without artifact
claims or unsafe rollback; retained paths must identify the held directory.

## Operator acceptance and formal closure — 2026-12-12

Duncan reviewed the delivered S1 result and explicitly accepted it: “This looks
great! Let's keep going!” This satisfies S1-DOD's Duncan review. All13 slice
rows are done at f064d5608baa88d46067a04cf62c7623bdd4c98c against frozen408492d.
S1 is closed; its original evidence and prior pending-review checkpoint remain
historical records. The authorized Arc1 CDC/CC arrangement continues unchanged.
Before S2, synchronize verified current main into release/2.0.x locally and
reconcile checkout-local builds output plus environment-readiness/bootstrap
semantics. No Perl runtime/bootstrap requirement is imposed on the Rust binary.
No push, tag, publication, Rust→main, Arc2 or M2 is authorized.

## Current-main reconciliation — S2 entry

Duncan accepted S1 on2026-12-12 and instructed continuation. Source integration
699c8cdb4fd57a9b829095736d9660a6b177dca1 merges f064d56 with verified
mainfc63ef9fc03a65a6cf740666341f5c5db5be926f. S2 reference isfc63ef9; S1
remains accepted against408. No teaching-content delta. Source branch remains
release/2.0.x; protected main/release1.1 are untouched.

The revised Rust contract permits fresh physical checkout builds/ child outputs
disjoint from selected input/template trees, retaining external outputs and all
held-parent/no-replace/source-preservation obligations. It adapts current-main
--check/bootstrap essence as read-only `problemarium check`, selected TeX/package
readiness, same config and macOS TeX fallback. It does not add Perl interpreter
bootstrap, automatic installation or Rust/Cargo/Git/Perl runtime dependencies.
Exact API/result/lifecycle/negative-case contract is in
arc01-main-book/slice02-complete-main/slice-plan.md (relative to project root).
This is the explicitly authorized semantic reconciliation, not an accidental
behavior change. The exactly-one approved unsafe adapter remains closed.

S2 ledger10 rows are open; current assignment is its cc-prompt.md. No new
Operator gate is added for S2; independent CDC review closes it. Existing Arc1
Duncan/composition gates remain. Full-main portability/reader composition is S3;
Arc2/M2 and publication/protected-branch changes remain unauthorized.

Version1.9: S1 closure exposed the promised source-sync boundary; incorporate
Duncan-authorizedfc63 local builds/check workflow and current source pin before
S2. Preserve S1 acceptance and S3/full-arc gates.

## S2 accepted and S3 entry

S2 independently accepted at2e5ec8302601301f284b063b1b8bdd6da52399bb: all10rows,
Mac58/Linux60, full213/40/683-page parity, safe local builds and read-only check.
No additional slice or structural roadmap change is required. S3 retains actual
full native consumer bundles, all40relocated reader actions per platform and
arc composition. Reuse unchanged safety/gate evidence; do not infer browser or
complete portability acceptance from structural URI equality alone.

Version1.10: S2 bubble-up accepts complete-main/current-workflow scope, records
attachment ordering and immutable oracle correction; S3 boundary unchanged.

## S3 dispatch checkpoint

Accepted runtime2e5ec83/referencefc63; S3 evidence-only consumer plan/ledger and
cc-prompt.md are issued under arc01-main-book/slice03-portable-main. Same selected
CDC/CC continue; no source change is assigned; no additional reviewer context was commissioned.
Native Mac/Linux full workflows and real full-engine interruption plus actual
40download UI checks for each output use existing substrate. The prepared
Mac PDF.js/Chrome reader tests both native-generated PDFs; no native LinuxGUI
claim or universal Preview/file reader promise. Arc1 remains the endpoint,
with final Operator composition review after concrete complete handoff.

## Arc 1 engineering endpoint — 2026-12-12

S1/S2/S3 are independently closed (13/10/8 rows). Runtime remains clean
2e5ec8302601301f284b063b1b8bdd6da52399bb against current referencefc63ef9;
frozen408 S1 evidence is preserved. Native full-book consumer proof,80actual
reader downloads and separate actual integrated check/generate-only/render
composition passed on Mac/Linux. Final closure/retrospective and reconciled
ledgers are in arc01-main-book (relative to the Project3 root).

Arc1 is engineering complete/proposed-done. A1-DOD and P3-A1 remain open solely
for the existing Duncan composition review, attributed in closing-report.md.
No additional reviewer context was commissioned; Duncan owns that recorded
gate. No Arc2/M2, push/tag/publication or Rust-to-protected merge is authorized.
Prior assignment/open-row paragraphs are historical checkpoints; current tables
and this endpoint disposition govern.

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

## Corrected final engineering endpoint — 2026-12-12

Final source764e3bfdbc92365d9b5ad54727dec7f424436125; runtime implementation and
independent executable proof9e5c26346af9ec19948403b9d37f0b3ef0e8ad8c; initial
Rust-first docs95cdb17118ac2441c904acf238a0635b3c16279f. All S3 rows and A1-03/07
are independently reclosed after the expressly authorized docs/approved-grammar
corrections: Mac63/nativeLinux65, all Cargo gates, literal README real683-page
workflow/config/errors, original40-export brace reproducer, current42URI maps,
exact credits and complete local navigation. The README-only final descendant
changes no executable input; current source is clean. Source-referencefc63 and
frozen408 S1 are unchanged. Canonical proof: S3 cdc-verification.md, section
Docs and approved grammar corrections. Original2e final consumer/80UI/full-
engine interruption and visual proof remain immutable and honestly pinned.

All three slices and Arc technical rows are done. A1-DOD/P3-A1 remain open
solely for the existing Duncan composition review of this assembled corrected
result. No extra reviewer context was commissioned. Arc2/M2, packaging, remote
actions and protected-branch changes remain unauthorized. Earlier pending-
correction paragraphs are historical checkpoints, not current holds.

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

Version1.15 (2026-12-13), S3 iteration04: user explicitly replaces dual-workflow
docs with Rust-only active guidance. Record conditional future retirement in
project plan/ledger; no Arc2 implementation begins here.

## Rust-only docs independently accepted — 2026-12-13

Iteration04/source6383dfb is independently accepted; runtime9e and original
native/consumer/UI2e evidence retain their pins. Active14-file docs cleanup,
62links/2anchors,43limited tests and1936protected-file preservation pass; see
[CDC verification](slice03-portable-main/cdc-verification.md#rust-only-docs-correction--2026-12-13).
S3-07/DOD and A1-07/08 are reclosed; all three slices/eight arc technical rows
are done. Only A1-DOD/P3-A1 Duncan composition review remains. P3-21/22 stay
OPEN for future both-parity fixture/CI replacement and already-authorized
whole-product retirement. Actual code/oracles/CI remain unchanged now; no new
deletion gate, Arc2 runtime work or remote action. This acceptance supersedes
earlier transition-pending checkpoints.

## Formal close — 2026-12-13

Duncan explicitly accepted Arc1 (“Arc 1 looks good!”) and authorized Arc2.
All9arc rows, all3slices and required retrospectives are complete at source
6383dfb/runtime9e with original evidence pins retained. No scope-as-delivered
omission remains in Arc1. See closing-report.md; prior pending notes are history.

Version1.16 (2026-12-13): formal Arc1 composition acceptance by Duncan; all9rows closed and Arc2 handoff authorized.
