# Project 3 — Rust book builder

name: Rust book builder
project: project03-rust-builder
status: active
created: 2026-11-30
revised: 2026-12-13
plan-version: 1.16
owner: Duncan McGreggor
content-owner: David Trumper
target-version: 2.0.0
source-reference: fc63ef9fc03a65a6cf740666341f5c5db5be926f
integration-base: 699c8cdb4fd57a9b829095736d9660a6b177dca1
accepted-s1-reference: 408492de7f60b028e7458277dab1f5f833931f45
historical-reference: 3eb0f94f2d207ebc06c48daa6dccd09af14ee9cd
planning-branch: planning
planning-worktree: /Users/oubiwann/lab/calyau/problemarium/.worktrees/planning
depends-on: [selected 1.1.x source snapshot, external TeX installation]
blocks: [acceptance of the Rust 2.0 builder]
related: [project02-perl-rehabilitation]

## Outcome

David or his LLM can run a downloadable Rust CLI against the existing archive
and generate the complete main book or the book of candidate additions, through
actual pdflatex execution to a checked PDF with usable downloads. TOML describes the document
layout, with the current organization supplied as the default configuration.
The same library inventory can later serve list and status commands.

Arc1 is formally accepted/closed by Duncan on December13. Arc2 configured
collections and conditional retirement is active under the same selected
Autonomous arrangement; Arc3 remains unassigned. [The architecture](design.md) records
implementation choices. [The ledger](ledger.md) distinguishes completed main
criteria from shared/future obligations.

## Confirmed scope and boundaries

Duncan selected Rust, clap, confyg, twyg, fully configurable document paths,
and an initial feature set limited to the maintained book builder's work.
On November 30 he confirmed that the first Rust version must invoke pdflatex
and deliver PDFs, and authorized drafting this plan.

The initial delivery covers both maintained Perl entrypoints, including their
generate-only option, collection discovery, ordering, exact filename handling,
reference identities and aliases, solution states, figures, script roles,
download exports, inventories, rendering diagnostics, and output safeguards.
The deferred concurrent-publication requirement is included.

Duncan clarified on December 12 that a problem is an individual exercise and
category means topic. The domain hierarchy is Collection -> Topic -> Problem;
there is no additional problem-set grouping. He authorized focused maintenance
API planning and this planning commit, with builder parity as the first milestone.

The design now specifies proposed contracts for adding problems and topics,
updating an existing exercise, replacing it with a different exercise, and
previewing/validating/applying changes through shared Rust APIs. Their
implementation follows builder parity. List/status, retirement, moves,
duplicate review and standalone topic/selection builds retain later delivery
owners. Semantic duplicate analysis and subset reference policy remain separate
work. The historical import and literal replacement utilities are outside this port.

Teaching content remains David's, with the confirmed student, faculty, TA,
and tooling credits retained. Mathematical changes and source-notice questions
remain with their established owners.

## Reference inputs and scope of comparison

The selected engineering reference and proposed integration base are main at
`408492de7f60b028e7458277dab1f5f833931f45`. Main and release/1.1.x are
clean and aligned at this revision, as checked on December 8. Create the eventual
Rust source worktree from this lineage. The earlier `3eb0f94` pin remains a
historical symlink-regression/compatibility witness, not the starting checkout.

The teaching trees Problems/ and ProblemsNew/ have no changes between those
pins. The four maintained header/placeholder files and both saved inventories
are byte-identical after relocation. Current `_template_dir` selection and its
`books` ancestor guard are additional builder behavior to port.

### Source layout and generated workspace

| Role | Main | Candidate additions (`staged` key) |
| --- | --- | --- |
| Teaching source / logical reference namespace | `Problems/` / `Problems` | `ProblemsNew/` / `ProblemsNew` |
| Preferred maintained templates and saved products | `books/main/` | `books/staged/` |
| Earlier source-template fallback | `archive/` | `archivenew/` |
| Fresh output PDF, relative to output workspace | `archive/Archive.pdf` | `archivenew/ArchiveNew.pdf` |
| Fresh downloads, relative to output workspace | `archive/Auxfiles/<topic>/<problem>/<filename>` | `archivenew/Auxfiles/<topic>/<problem>/<filename>` |
| Saved inventory, relative to source checkout | `books/main/inventory.json` | `books/staged/inventory.json` |

Fresh inventory remains `inventory.json` at the output workspace root. Saved
inventories retain their historical workspace-relative destination fields;
never resolve those fields from books/main or books/staged. The new source
locations do not rename generated paths or reference namespaces. Select one
complete template directory, preferring the current layout and falling back
only when it is absent, as specified in the design.

Historical manuals, unused inputs, superseded products and flat downloads
are under old/. They are not discovery roots or maintained templates. Use
old/README.md for the move map; preserve revision-qualified historical paths.
The earlier no-old/-deletion statement is superseded only for precisely
identified software/manual/reference payloads by the Dec13 conditional
retirement boundary below; unique teaching material remains preserved.

Observed at planning time, rather than imposed as permanent collection limits:

| Collection | Topics | Problems | Nonempty solutions | Placeholders | Absent solutions | Downloads |
| --- | --- | --- | --- | --- | --- | --- |
| Main | 20 | 213 | 134 | 16 | 63 | 40 |
| Candidate additions (`staged`) | 1 | 1 | 0 | 1 | 0 | 0 |

The saved main PDF SHA-256 is
`1d7046fd7c9c3a7f241cb2588c72bd8acf157285440b8db1321e7fa9f38fc7af`.
The staged SHA-256 is
`8ceae940854d75f45f90a8921d6287cf57ab15d7477bb6c998c47c467f0f66a7`.
They identify existing products. They are not required hashes for new PDFs
produced by another toolchain.

Main inputs are `Archive.pl`, `ArchiveNew.pl`, `lib/Problemarium/Builder.pm`,
the maintained headers/placeholders and saved inventories under books/, and
`t/build.t` and `t/book.t` at the source-reference pin. Source paths are
relative to the selected checkout. Also consume `docs/BUILDING.md`,
`docs/skills/generate-pdf/` (including setup and troubleshooting), README.md,
`docs/PROJECT-HISTORY.md`, old/README.md, .gitignore and .github/workflows/ci.yml.
These define the current user workflow, path bases, preservation boundaries,
and inherited CI; do not recreate them from the November plan.

### Existing post-cleanup PDF evidence

The December 8 Perl verification built both books from
`b27d41d7008ed6997f4667c408a0970cbd1c9366`, through three real pdflatex
passes. The only subsequent change through the current reference is the removal
of a personal section from docs/PROJECT-HISTORY.md. Builder and teaching inputs
therefore match this evidence. The local
[verification record](</Users/oubiwann/Documents/ChatGPT/David Trumper/Problemarium Verification 2026-12-08/verification.json>)
and its adjacent PDFs/logs are existing baseline evidence, not portable project
fixtures. Their availability and both PDF hashes were rechecked for this refresh.

| Fresh Perl product | Pages | Problems / downloads | SHA-256 |
| --- | --- | --- | --- |
| Main | 683 | 213 / 40 | `448883ce36e2dd5e6219f2ef0ccee2d269ca62a078e930cd466bab5f194f0d65` |
| Candidate additions | 6 | 1 / 0 | `a42d1b4db87c8ce92d4ddf2fc4d35c8099a66759e99bd7481cc21e3cce412eb5` |

Drivers matched saved bytes; inventories matched semantically; all 40 download
hashes matched. Text, destinations/actions and page geometry were compared;
all 689 pages were raster-compared at 60 dpi. Only each cover's date changed.
Selected pages were visually reviewed at 144 dpi. All 1,925 tracked source
files retained bytes/modes/mtimes through those builds. These are recorded Perl
results, not independent Rust acceptance or a fresh viewer-click/MATLAB check.
Rust still needs fresh Perl/Rust comparisons at its selected source revision.
Date differences require an explicit comparison rule, not arbitrary snapshots.

Carry forward these existing records without duplicating their evidence:

- [Concurrent publication acceptance](../project02-perl-rehabilitation/rust-port-acceptance.md).
- [Project 2 verification](../project02-perl-rehabilitation/cdc-verification.md).
- `docs/provenance/HISTORICAL-ISSUES.md` and
  `docs/provenance/SOURCE-NOTICES.md` in the release checkout.

David's assessment of the content fixes and final Project 2 Operator
acceptance remain open. Planning and reference-driven engineering can consume
the concrete source snapshot. Any later approved content changes require an
explicit reference update and affected comparison rerun. Final acceptance of
the Rust teaching collection must use the content revision Duncan selects.

## Proposed architecture and initial CLI

One Cargo package contains a thin clap application and a library for
configuration, discovery, validation, LaTeX generation, rendering, and
publication. It starts with synchronous code and concrete domain types.

The proposed public operation is `problemarium build`, with collection,
source-root, output, config, pdflatex, generate-only, and output-format options.
Examples and exact spellings are in the design. Build defaults to PDF
production. The library exposes inventory and validation results for reuse by
future read-only commands.

Configuration controls source discovery and generated document paths,
including paths used by TeX and downloads. Shipping defaults and the documented
file are generated from or checked against one authoritative configuration.
Every behavior lands with its public command integration, documentation,
focused tests, and independent review.

## Milestones and maintenance readiness

| Milestone | Scope and acceptance boundary | Owner and entry |
| --- | --- | --- |
| M1 — Builder parity | This project's three arcs deliver complete main/candidate PDFs, configurable layouts, safe output, reusable read-only inventory/validation, and local binaries. Existing project/arc/slice ledgers remain its implementation gates. | Project 3, subject to the existing review/implementation authority gates. |
| M2 — Maintenance APIs | A follow-on 2.0.x milestone adds topic/problem creation, explicit update/replacement requests, preview/validation/application, batch recovery and shared CLI/library behavior. The design's MNT scenarios are its acceptance seeds, not M1 implementation requirements. | Duncan and the planning contributor select the follow-on scope and open its implementation plan/ledger after M1 acceptance and maintenance-design review. No maintenance implementation assignment is issued here. |

The [maintenance contract](design.md#maintenance-api-refinements) fixes the
architectural direction now: domain intent is independent of clap and physical
layout; logical identity is distinct from title/path; preview precedes writes;
application rechecks its source baseline. It also names decisions held for M2,
including creation templates, retirement/identity storage and recoverable source
transactions. These do not block M1's read-only builder work.

M1 must demonstrate discovery/validation of added problems and a new populated
topic in disposable fixtures without production hard-coded populations, source
mutation or TeX dependence. This proves useful inventory reuse, not an editing
API. Do not add maintenance commands, source-writing methods or placeholder
implementations to the first slice. Keep the existing source/content pin,
reference compatibility and David-owned decisions unchanged.

## Arc roadmap

[Arc1](arc01-main-book/arc-plan.md) is accepted/closed.
[Arc2](arc02-configured-collections/arc-plan.md) and its
[first slice](arc02-configured-collections/slice01-candidate-book/slice-plan.md)
govern current execution. Issued prompts remain immutable. Arc3 stays roadmap-
level/unassigned; project acceptance remains open.

| Arc | Usable capability and intended destination | Required inputs |
| --- | --- | --- |
| arc01-main-book | Build the complete main PDF through the Rust CLI, including default TOML, inventory, attachments, JSON results, actual rendering, and safe publication. Deliver source, user docs, and tests on the eventual 2.0 development branch. | Reviewed design and ledger, selected source/content pin, selected dependency/toolchain versions, execution authority and contributor assignments. |
| arc02-configured-collections | Build the staged collection through the same pipeline and build equivalent fixtures from substantially different configured directory layouts. Complete the layout contract across discovery, TeX, downloads, and output. After both book parities and replacement-fixture/CI validation, execute the authorized whole-product Perl retirement (P3-21/22); deliver on the same development branch. | Independently accepted Arc 1 pipeline and its default-layout comparison. |
| arc03-distributable-builder | Provide locally built release binaries and install/use instructions for macOS and Linux. Demonstrate both complete books using those binaries in clean consumer locations, verify product/package/test trees contain no Perl code or oracle references, and independently verify project composition. | Accepted Arc 1 and Arc 2 capabilities, selected target architectures, available real runtimes and pdflatex dependencies. |

Arc 1 should be split into reviewable slices that each render a real, useful
input population. Its first increment may be a small existing topic fixture
through the public command, followed by complete-main compatibility. Its arc
exit requires the full main book. Detailed assignments must preserve all
project criteria and fit implementation plus correction/review headroom.

Arc 3 owns packaging and clean-consumer usability. Validation, documentation,
and safety implementation occur in the arcs where each behavior first lands.
For example, main builds already require source preservation and race-safe
publication in Arc 1.

## Definition of done

This is M1's definition of done. M2 remains a separately planned follow-on;
its runtime MNT scenarios cannot be marked passed by an M1 builder test.


The Rust executable produces complete main and staged PDFs from the selected
source pin on macOS and strict case-sensitive Linux. Comparison covers source
selection, order, headings, references, solution states, figures, attachment
bytes/roles, and reader usability. The alternate-layout fixtures prove that
the configuration controls the entire document path pipeline.

Generation preserves source bytes and metadata. Failed and competing builds
preserve existing destinations. Machine output, error codes, diagnostics,
retained failure evidence, build provenance, and documented TeX prerequisites
are usable by an agent. Rust checks pass on the selected supported toolchains.

All ledger rows have explicit dispositions, independently reproduced evidence,
and the required composition review. Duncan gives final acceptance. Distribution
artifacts can be prepared locally before any separately authorized publication.

## Workflow and authority

Planning reuses the established orphan planning branch and worktree, following
the existing projectNN naming convention. This project uses project03-rust-builder.
Its draft documents are project-plan.md, design.md, and ledger.md. The design
exists to review architecture and compatibility decisions before implementation.

Only planning is currently authorized for Project 3. Project 2's Autonomous
Mode model assignments were scoped to Project 2. Project 3 contributor
assignments and any Autonomous Mode selection will be recorded when execution
is authorized. The default future arrangement is the framework's
Two-Contributor Workflow with independent acceptance.

Proposed future source branch/worktree names are release/2.0.x and
release-2.0.x, starting from the selected main integration base. The earlier
`3eb0f94` source pin remains a historical compatibility witness. These are proposals
for review. Plan approval, source worktree creation, implementation execution,
final acceptance, and publication are distinct decisions.

Slice and arc plans and ledgers follow the existing canonical layout. Issued
prompts are preserved and numbered on follow-up. Source commits list explicit
files. Reviewers independently reproduce substantive acceptance evidence.
Conflicts in content, compatibility, safety, or scope return to Duncan.
Merges, tags, remote pushes, public binaries, and releases need their own
authorization, including inspection of automatic pipeline effects.

## Decisions to settle before the first implementation assignment

1. Review the proposed command spellings, source/config path resolution,
   reference compatibility, JSON/error contract, and layout grammar.
2. Review Arc 1's proposed Rust 1.95.0 toolchain, pinned direct dependency
   sources, target choices, config adapter, and rustix no-replace mechanism.
   Resolve the actual Cargo.lock at setup and prove the backend on the required
   platforms before acceptance.
3. Confirm the refreshed engineering pin `408492d` for implementation intake.
   If David's assessment is pending, retain that named deferral; engineering
   comparison does not accept the mathematics. Reconcile any later source drift
   explicitly before dispatch or comparison.
4. Confirm the source branch/worktree and implementation/reviewer arrangement.
   Prepare the first arc and slice open sets before assignment.

The maintenance contract is also proposed for review. Before M2 dispatch,
Duncan and the planning contributor must resolve its listed source-transaction,
identity/retirement, creation-layout and serialized-preview decisions and map
MNT-01 through MNT-08 into the follow-on ledger. M1 does not select or implement
those mechanisms incidentally.

These are named implementation-entry decisions. The draft can be reviewed
and refined without resolving every later slice.

## Documentation and repository integration

Retain README's collection-focused About and its one-line project-history link.
History/provenance belongs in docs/PROJECT-HISTORY.md and docs/provenance/;
preserve copyright and credits exactly unless Duncan authorizes a change.
Do not restore the removed personal friendship section. Rust usage should
extend the existing build docs and LLM generation skill, with setup and
troubleshooting kept consistent. The earlier requirement to keep Perl reference
instructions usable in the active docs is superseded by the Dec13 Rust-only
product direction below; exact prior evidence remains in history/planning.
Use `PROB_OUTPUT` in new shell examples; it is a shell variable, not a Rust
configuration environment key.

The inherited .gitignore already excludes /.worktrees/ and /target/. Keep it
and keep planning/evidence artifacts off the source branch. Existing CI checks
Perl syntax/replacement tests and generate-only main/candidate builds on Linux;
it does not certify rendering. Slice 1 will add locked Rust checks and required
real-TeX specimen coverage on macOS/Linux, retaining Perl checks while Perl
remains a reference. Later slices extend this to the complete corpora; Arc 3
owns distribution checks. Local preparation does not authorize publication.

## Version History

### 1.3 — 2026-12-12

Recorded Duncan's topic/problem terminology and focused maintenance contracts,
identity/update/replacement rules, proposed shared library lifecycle and MNT
acceptance scenarios. Preserved builder parity as M1 across the existing three
arcs; source-writing APIs belong to follow-on M2. All 24 project rows remain
open; P3-16 now explicitly verifies read-only population growth and reusable
identity/path boundaries. Updated Arc 1 and the unissued first-slice packet.


### 1.2 — 2026-12-08

Reconciled current main/release integration at `408492d`, the books/ and old/
moves, complete-directory legacy template fallback and symlink guards, unchanged
workspace/reference paths, current docs/skill/CI/ignore rules, and the existing
post-cleanup Perl PDF verification. Refreshed Arc 1, Slice 1, the unissued prompt
and all acceptance mappings. All 24 implementation rows remain open.

### 1.1 — 2026-11-30

After Duncan requested the initial planning commit, eb8f4bf preserved version
1.0. Added the Arc 1 roadmap/ledger and first-slice implementation packet for
review, with concrete source specimens and configuration/publication decisions.
The original 24 project criteria remain open and keep their owners.

### 1.0 — 2026-11-30

Initial draft after Duncan narrowed the first Rust delivery to current builder
functionality and confirmed PDF production through pdflatex. Records configurable
layout, future list/status reuse, the selected crates, and the previously
deferred publication-race acceptance. No implementation criteria are closed.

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

### 1.4 — 2026-12-12 execution entry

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

### 1.5 — 2026-12-12 external drift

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

### 1.6 — 2026-12-12 sequencing resolved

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

### 1.7 — 2026-12-12 next-slice sync authority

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

Version 1.8 records the approved bounded exception; no criterion is closed.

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

Version1.10: accepted S1; reconciled verifiedfc63 source/workflow semantics for
S2 under explicit user sync authority. No new project scope or remote action.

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

## Conditional retirement implementation boundary

Arc2 sequence: retain the historical executable only while independently
comparing both full books; capture and validate main/candidate reference content,
ordered inventory/reference/solution states, driver/text/geometry/URI/export
hashes and source identities. Convert Rust comparison tests to versioned
teaching/content/hash/semantic fixtures whose exact historical provenance stays
in prior branches/planning; do not relabel old generated evidence Rust-authored.
Map every current test/CI obligation to equivalent Rust/fixture coverage. Builder
and source-preservation guarantees may not disappear. Old maintenance/import
capabilities not promised by Rust M1 retire explicitly with their tools/tests;
this does not authorize inventing M2 replacement APIs to preserve an obsolete
command. Any still-promised uncovered behavior keeps the quality gate open.

After BOTH main and candidate full-PDF parity plus meaningful replacement
fixture/CI validation, execute deletion under Duncan's existing conditional
authorization, without another permission or mathematics gate. Keep alternate-
layout acceptance obligations intact. Retirement is not limited to wrappers:

- Inventory all tracked .pl/.pm/.t and extensionless/shebang helpers, including
  root Archive/ArchiveNew/replacement programs, lib/Problemarium and old helpers.
- Replace historical executable lookups/extractions/names/messages in Rust
  tests/build.rs and shared fixtures with the captured data oracles; keep
  positive/negative/source/race/cancellation/real-TeX coverage and denominators.
- Remove obsolete CI interpreter installs, setup action, syntax/prove/generation
  jobs and implicit test prerequisites only after replacement Rust+real-TeX CI
  checks validate both corpora. Do not disable/ignore tests to make a green run.
- Inspect old/Documentation .tex/PDF manuals, old generated logs/drivers/books,
  docs references, source/template tool comments, archived metadata and nested
  archives. Retire software/manual/reference payloads precisely; preserve unique
  teaching data, source notices and relevant scientific/source-question records.
- Retire the current raw import manifest and import helper/reference tests
  (docs/provenance/archive-manifest.json, import_archive.py and
  t/test_import_archive.py) or preserve only genuinely current, language-neutral
  fixtures with reviewed scope. Original exact records stay in prior branches/
  planning; do not rewrite their facts to fake an originally Rust-only import.
- Scan the complete tracked product/package tree, documentation text and
  relevant extracted PDF/archive text for actual language/code/oracle references.
  Classify real references rather than deleting innocent words such as hyperlink
  or entire old/ directories. Verify no residual code, commands, metadata links
  or dependency lookup remains and both current Rust books/tests/CI still work.

Arc3 then proves local packages/binaries and both full books from clean consumer
locations with only documented Rust build/TeX runtime prerequisites; no retired
interpreter/code/oracle is required by consumers or the complete validation
suite. Installed OS tools are not claimed physically absent merely from PATH
proof. No remote publishing action is implied by this roadmap change.

Version1.15 (2026-12-13): direct Operator Rust-only direction, surfaced during
Arc1 documentation handoff. Replaces dual-workflow active documentation now;
adds conditional Arc2 retirement/P3-21/22 and Arc3 pure-Rust product checks.
No current runtime/CI/code deletion or new execution arc is authorized.

## Rust-only docs independently accepted — 2026-12-13

Iteration04/source6383dfb is independently accepted; runtime9e and original
native/consumer/UI2e evidence retain their pins. Active14-file docs cleanup,
62links/2anchors,43limited tests and1936protected-file preservation pass; see
[CDC verification](arc01-main-book/slice03-portable-main/cdc-verification.md#rust-only-docs-correction--2026-12-13).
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

Version1.16 (2026-12-13), Arc1 owner acceptance/Arc2 entry: close A1-DOD/P3-A1,
activate candidate parity→alternate layouts→fixture/CI replacement→conditional
retirement, preserving all26project IDs and Arc3/M2 boundaries. The new Arc2
execution authority supersedes earlier planning-only/no-Arc2 statements.

## Arc2 candidate checkpoint — 2026-12-13

C1 is independently accepted at d65da858335e402b03553108e2a6286147463ea1,
Mac69/nativeLinux71 and fresh candidate6/main683-page reference proof.
P3-02/04 and A2-01 close; all8 child rows done. Next configured-layout design
retains the exact snapshot-root failure/provenance repair and source-current
fixture migration including tests/candidate.rs. Whole-product retirement awaits
validated fixtures/CI; Arc3/M2/remote actions remain outside current authority.
