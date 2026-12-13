# Problemarium planning

Planning lives on orphan branch `planning` in `.worktrees/planning`.
Project directories use `projectNN-<slug>`; audit artifacts live in
`project01-legacy-assessment/slice01-full-audit/artifacts/`.
This follows Duncan's explicit request for the collaboration-framework planning
worktree setup (2026-11-02). Do not edit or commit imported source during audit.
Do not create `original` or tag `1.0.0` until contributor confirmation.
Audit findings are doer-attested; no independent acceptance is implied.

## Current release and follow-on planning

Contributor confirmation was received and `1.0.0` published on 2026-11-04 at
`24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0`. The earlier hold was satisfied
for that tag; no `original` branch was created. Further history rewrites and
release publication need their own instruction.

Project 2 uses `project02-perl-rehabilitation/project-plan.md` and its sibling
`ledger.md` in this same planning worktree. It is a planning-only draft for
current-Perl compatibility, two PDF regenerations around the known bug fixes,
and Windows support removal. No implementation arc is active or assigned.

## Project 2 execution authorization

Duncan enabled Autonomous Mode for Project 2 on 2026-11-04: CDC OpenAI
`gpt-6.1-sol` high; CC OpenAI `gpt-6-luna` high. Source branch is
`release/1.1.x`, worktree `.worktrees/release-1.1.x`; planning stays here.
Local implementation/review/commits are authorized. Main merges, release tags,
pushes and publication remain separately gated. The prior planning-only status
is superseded by project-plan version 1.1; existing audit evidence remains unchanged.

## Project 3 planning

Duncan authorized drafting the Rust builder plan on 2026-11-30, including actual
pdflatex PDF generation. Reuse the established orphan planning branch/worktree
under project03-rust-builder, with project-plan.md, design.md, and ledger.md.
This followed the repository's existing projectNN convention. That initial
Project 3 draft status was superseded by the Arc 1 execution authority below.
Project 2 execution/model selections remain scoped to Project 2.

## Arc 1 execution authority — 2026-12-12

Duncan instructed review of the first-slice plan followed by implementation in
Autonomous Mode, and explicitly selected OpenAI `gpt-6.1-sol` High for CDC
and OpenAI `gpt-6-luna` High for CC. No substitutions are authorized. This
execution instruction supersedes the earlier Project 3 planning-only/draft
entry gates. The reviewed M1 contracts and all ledger obligations govern.

The authorized endpoint is **Arc 1 main-book builder**, including its slices,
corrections, independent verification, scoped local commits, closure and CDC
retrospectives. Arc 2, M2, teaching-source changes, pushes, merges, tags and
publication remain outside this execution authority. David's content assessment
and Duncan's final acceptance remain separate pending owner judgments.

Source: `release/2.0.x` at
`/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-2.0.x`, created from
`408492de7f60b028e7458277dab1f5f833931f45` after live worktree/branch checks.
The create_worktree tool is unavailable; Git worktree add was used explicitly.
Main and release/1.1.x remain read-only references. Planning stays on the orphan
`planning` branch in its established worktree. Unrelated Project 1/2 artifacts
and the dirty Project 2 phase-status.json are protected and excluded from commits.

Two contributors: CDC context `/root/project03_cdc` owns design, planning/index
and independent source/evidence review; the separately selected CC context owns
implementation/source index, self-checks and proposed-done evidence. CDC does
not author implementation repairs. Slice verification uses `cdc-verification.md`;
independent higher-scale composition and Operator gates remain binding. CC may
append its intake/results under the named slice artifacts/execution-log.md;
CDC serializes planning commits around completed log writes.

Initial reviewed versions: project 1.3, design 2026-12-12, Arc 1/Slice 1 1.2.
CDC accepts their routine technical choices for execution: Rust 1.95.0/2024,
selected published direct dependencies with committed lockfile, explicit Confyg
single-layer adaptation, private snapshots and safe rustix NOREPLACE. The actual
lockfile/check and Mac/Linux backend runs remain required implementation evidence.
Observable contract changes return to Duncan through CDC before dependent work.
No remote CI is triggered; existing CI push effects are not authorized here.

The compact current preflight and reading record are in
`arc01-main-book/slice01-first-pdf/artifacts/execution-log.md`. Issued prompts
are immutable; corrections use numbered sibling prompts. No budgets or model
selections need to be requested again within this unchanged authority.

## Project 3 live reference drift

On2026-12-12 separately owned main/release1.1 advanced tofc63ef9. Duncan then
explicitly selected finishing Project3 Slice1 against frozen408492d before
reconciling current main and source integration ahead of Slice2. Follow the
project plan's Operator baseline sequencing decision; do not use live wrappers
as408 oracles or silently repin the dedicated Rust worktree.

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

## Current execution checkpoint — S2 accepted

S2 is independently closed at2e5ec8302601301f284b063b1b8bdd6da52399bb, all10
rows done, no deferrals or new Operator gate. Canonical verification/retrospective
and full683-page PDF+40downloads are under arc01-main-book/slice02-complete-main.
Mac58/nativeLinux60 plus fresh full semantic/raster/URI proof passed. S3 remains
the next authorized Arc1 slice for actual native consumer artifacts and all40
relocated reader downloads per platform, followed by arc composition/Duncan
review. Prior S2-open checkpoint wording records the earlier assignment state.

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

## Rust-only docs independently accepted — 2026-12-13

Iteration04/source6383dfb is independently accepted; runtime9e and original
native/consumer/UI2e evidence retain their pins. Active14-file docs cleanup,
62links/2anchors,43limited tests and1936protected-file preservation pass; see
[CDC verification](project03-rust-builder/arc01-main-book/slice03-portable-main/cdc-verification.md#rust-only-docs-correction--2026-12-13).
S3-07/DOD and A1-07/08 are reclosed; all three slices/eight arc technical rows
are done. Only A1-DOD/P3-A1 Duncan composition review remains. P3-21/22 stay
OPEN for future both-parity fixture/CI replacement and already-authorized
whole-product retirement. Actual code/oracles/CI remain unchanged now; no new
deletion gate, Arc2 runtime work or remote action. This acceptance supersedes
earlier transition-pending checkpoints.

## Operator Arc1 acceptance and Arc2 authority — 2026-12-13

Duncan explicitly accepted the assembled Arc1 result: “Awesome :-D Arc 1 looks
good! Let's move on to Arc 2 (if we're ready for arc 2 already?): candidate-book
parity, alternate layouts, then removing all Perl code and dependencies as
planned. Same Autonomous Mode and models!” This closes A1-DOD/P3-A1 and Arc1
at docs6383dfb/runtime9e, with original2e native/PDF/reader and frozen408 S1
proof retained at their original pins. All slice/arc retrospective duties are
complete. The previous pending-Arc1/no-Arc2 statements are historical and now
superseded only by this explicit new direction.

Authorized endpoint is Arc2 configured collections plus validated fixture/CI
migration and whole-product retirement, including implementation/corrections,
independent verification, scoped local commits, closure and CDC retrospectives.
Reuse release/2.0.x (baseline6383dfb), orphan planning and the exact selected
OpenAI CDC gpt-6.1-sol High / CC gpt-6-luna High, with CDC design/planning/index
and independent acceptance, CC source/index/self-check ownership. No model
substitution, extra contributor, new deletion-permission gate or David math-
assessment prerequisite. Retain exactly-one approved private Unix adapter and
all source/snapshot/cancellation/no-replace guarantees. Preserve people/rights,
unique teaching material, unresolved content decisions and historical evidence.
No Arc3 packaging, M2 runtime, push/tag/PR/publication/protected merge.

Arc2 plan/ledger and its first open set live under
arc02-configured-collections/slice01-candidate-book. Same canonical evidence/
iteration/retrospective conventions apply. CDC independently accepts slices;
CDC assembles fresh native composition, and Duncan retains the framework's
higher-scale composition review at Arc2 endpoint. No per-slice Operator gate.

## Arc2 C1 independently accepted — 2026-12-13

C1 all8 rows and A2-01/P3-02/04 are done at d65da85. Final independent69/71
Mac/nativeLinux gates and fresh full both-book comparisons pass. CC source is
clean; runtime/profile config, docs and original source safeguards compose.
The snapshot-root mapping failure remains OPEN for C2; current issued prompts
remain immutable. Same selected CDC/CC continue the already-authorized Arc2
sequence, with independent slice acceptance and final Duncan composition gate.
No premature retirement, new contributor/model, Arc3/M2 or remote action.

## Arc2 C2 assignment — 2026-12-13

Current assignment is project03-rust-builder/arc02-configured-collections/
slice02-alternate-layouts/cc-prompt.md (recipe in sibling slice-plan.md v1.0).
Entry source d65da85; all11 child rows open. Additive complete configured paths,
including the exact retained snapshot-root/provenance failure and declared
separate asset safety, are authorized within Arc2. No fixture-oracle retirement
yet. Same selected CDC/CC/ownership and exactly-one adapter; no new unsafe/deps/
public maintenance API/remote action or routine Operator slice gate.
