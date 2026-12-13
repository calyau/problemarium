# Rust book builder architecture

status: active M1; M2 remains proposed
created: 2026-11-30
revised: 2026-12-12
project: project03-rust-builder
related: [project-plan.md, ledger.md]

## Runtime shape

The application follows a simple pipeline.

```text
clap arguments + confyg TOML
             |
     validated configuration
             |
 discovery -> collection inventory -> reference and input validation
             |
       document generation
             |
 staging + pdflatex + final checks
             |
   publish completed output
             |
    structured build result
```

A single Cargo package has src/main.rs, src/lib.rs, and focused modules.
The CLI owns argument parsing, configuration/logging setup, output formatting,
and exit mapping. Library code owns the operation and returns domain results.

Proposed modules are config, collection, discovery, validation, latex, render,
and output. Keep helpers beside their domain responsibility. Split a module
only when its responsibilities or size justify it. Core collection types
have no dependency on clap parsing, logger initialization, or process exit.

Use Rust 2024, with a concrete supported compiler and MSRV selected against the
actual dependency graph before assignment. Commit Cargo.lock for the application.
Start with synchronous filesystem and child-process operations. Additional
runtime machinery needs a demonstrated workload.

## Inventory and domain types

The domain hierarchy is Collection -> Topic -> Problem. Topic is the canonical
term for what Duncan previously also called a category; problem means one
exercise with its statement and associated solution/assets. No extra problem-set
entity is required. Collection contains ordered topics and problems, exact source paths, figures,
attachments, and reference mappings. ProblemId identifies a problem within
a collection independently of its display title. Distinguish filesystem
locations from reference identifiers.

Use Path/PathBuf and OsStr/OsString at filesystem and executable boundaries.
Read teaching inputs as bytes and decode according to explicit configuration.
Preserve Windows-1252 and LF/CRLF/CR behavior for the legacy profile. Reject
unsupported conversions with path and encoding context. Do not silently
recode the archive or replace invalid bytes.

SolutionState has Absent, Placeholder, and Nonempty cases with the current
classifier's documented semantics. Store attachment roles explicitly. Keep
validation findings separate from solution state. Observed content does not
establish mathematical review or correctness.

The generation inventory is a concrete reusable result, so future list/status
commands can consume it without invoking pdflatex or parsing CLI text. Collection
membership and file roles cover today's facts. Future pedagogical types or
review states require explicit metadata and definitions.

Retain the existing reference namespace and unique legacy aliases in the default
profile. The default derives compatibility keys from existing collection/topic/
problem names. Configured physical locations map to those logical keys, allowing
relocation without breaking references. Do not introduce persistent UUIDs,
a catalog database, or rewrite existing references for M1. Keep logical identity
separate from the resolved physical path in the inventory/API. The maintenance
contract below defines update/replacement semantics; persistent authored-ID and
move/retirement storage choices are held for M2 review.

## Configuration contract

Use confyg with a typed serde configuration. Use clap derive for typed arguments
and closed choices. Arc 1's first-slice plan records proposed
published versions and source-checked API details. User-selected twyg supplies logging through the log facade.

The default TOML codifies all current document structure and conventions:

- Named collections map main to Problems and staged to ProblemsNew.
- Discovery rules describe relative nesting, topic/problem keys, displayed
  names, ordering, numeric prefixes, ignored entries, and stem extraction.
- File rules describe primary and optional solution candidates, case-insensitive
  matching with ambiguity errors, figure matching, attachment extensions,
  exclusions, and problem/solution script role conventions.
- Template settings name an ordered list of source directories plus header and
  placeholder paths within the selected directory. Current books/ paths and
  earlier archive/archivenew fallbacks are data in the shipped TOML. Source
  encoding and reference compatibility namespaces are explicit.
- Output settings describe book directory, driver/PDF names, download paths,
  inventory and geometry locations, and relative-link bases.
- Rendering settings describe executable selection, the default three passes,
  and supported diagnostic/figure-fit settings.

The source-root has an explicit anchor. Proposed behavior is current directory
when supplied implicitly, or the path provided by --source-root. An explicitly
selected configuration file is resolved relative to the caller's working
directory. Paths declared inside it are anchored to the selected archive root
for document inputs and to the output workspace for generated files. Template
paths have the same declared input anchor. Document this rule and test it from
unrelated working directories.

Proposed precedence is embedded defaults, archive-root problemarium.toml,
explicit --config file, supported prefixed environment overrides, then explicitly
provided CLI flags. A missing explicitly requested file is an error. Missing
optional archive config uses defaults. CLI defaults must not overwrite values
loaded from TOML. Report effective settings relevant to reproduction in the
build record. Reject unknown fields, invalid templates, ambiguous matches,
duplicate destinations, and input/output overlap.

Keep collection definitions keyed by name where practical, making override
intent clear. Confyg 0.3.0 source inspection found that its merger skips false/zero/empty
scalars and merges arrays by index. Load each source separately through Confyg,
then recursively overlay tables in Problemarium, replacing any present scalar
or array. Test collection addition/disabling and explicit empty/false values. The environment mapping must have a declared supported
key set with tests for nested fields and underscores.

The schema must support changing nesting depth and filenames, including a layout
with source files, figures, and scripts in separate configured locations.
Provide explicit path overrides when a discovery convention cannot identify
an existing input. Fully configurable document structure means discovery,
validation, rendering, and output all consume resolved paths. Replacing just
Problems with another root name is insufficient.

Select a bounded declarative matcher/template grammar before Arc 1 assignment.
It must express current prefixes and stems, named collection/topic/problem keys,
optional nesting, explicit overrides, and output interpolation. Diagnose invalid
captures and escaping. Configuration selects behavior through data and named
policies. It does not execute arbitrary configuration code.

Default headers currently embed Problems, ProblemsNew, and Auxfiles. Adapt
maintained rendering templates so these paths are supplied from resolved
configuration. Teaching-source bytes remain unchanged. Enforce this using
alternate-layout fixtures with preserved logical keys and equivalent content.

### Current defaults and earlier source layouts

At source pin `408492d`, main uses root/namespace Problems, preferred template
directory books/main, then archive as its earlier-layout fallback. The staged
collection uses ProblemsNew, preferred books/staged, then archivenew. The
`staged` key and directory name stay; describe its contents to readers as
candidate additions to the main collection.

In each collection, `template_dirs` is an ordered list relative to source-root;
`header` and `placeholder` are relative to the one selected directory. Main
defaults are `["books/main", "archive"]`, `ArchiveHeader.tex`, `nosolution.tex`;
staged defaults are `["books/staged", "archivenew"]`, `ArchiveNewHeader.tex`,
`nosolution.tex`. Inspect path components without following symlinks. Check
existing ancestors of the configured candidates, including books, before
selection. Choose the first existing candidate and require it to be a real
directory with both required files. Only absence allows fallback: a malformed,
incomplete, unreadable or symlinked preferred directory fails. Never mix a
header from one candidate with placeholder text from another. Resolve once,
record the selected directory and consume that same choice in the snapshot.

Only the selected header/placeholder are runtime template inputs. Saved PDFs,
drivers, inventories and saved download copies under books/ are comparison
artifacts; do not discover problems from them or copy the whole books/ tree
into a build snapshot.

Output defaults remain archive/Archive.tex and archive/Archive.pdf for main,
archivenew/ArchiveNew.tex and archivenew/ArchiveNew.pdf for staged, each with
its own nested Auxfiles tree and workspace-root inventory.json. These are
workspace-relative paths, not paths below books/. Saved inventories under
books/ retain those original output bases. old/ is historical material outside
default discovery/template selection. The project plan's layout table is the
source-to-output mapping; alternate-layout acceptance must exercise both sides.

## Initial CLI and output proposal

```sh
problemarium build --collection main --source-root /path/to/archive --output /path/to/new-output
problemarium build --collection staged --source-root /path/to/archive --output /path/to/new-output
problemarium build --collection main --source-root /path/to/archive --output /path/to/new-output --generate-only
problemarium build --config /path/to/layout.toml --collection main --output /path/to/new-output --format json
```

PDF generation is the default. --generate-only publishes driver, inventory,
and downloads and explicitly reports that rendering was skipped. --pdflatex
accepts an executable path or PATH lookup, retaining the current capability.
--help and --version are discoverable without loading archive content.

Use text and JSON formats with documented schema_version and stable error
codes. JSON stdout contains one complete result for success or a selected
machine-mode error. Logs, progress, and TeX child output are routed to stderr,
log files, or retained pass logs. Explicit JSON selection also covers argument
and config failures whenever the format option itself can be recognized.
Document bootstrap-error fallback when the format option is invalid.

The JSON result carries operation, collection, source/output locations, counts,
artifact paths, rendered/skipped state, and structured diagnostics. Paths whose
bytes cannot be represented in JSON strings need a lossless representation
or an explicit unsupported-input diagnostic. Inventory remains deterministically
ordered and uses documented source/output path bases. Include a compatibility
projection for comparing Perl inventories, ignoring new provenance fields and
JSON object key order.

Proposed exits are 0 for success, 2 for CLI misuse, and 1 for operational
failure, with cancellation exits 130/143 and precise machine error codes for config, inputs, rendering, and
destination conflicts. Normal Rust control flow returns ExitCode so buffers
and guards run. Handle expected filesystem and configuration failures with
Result and context. Keep typed library errors and map them to CLI diagnostics.

Future list/status commands attach to the inventory/validation stage.
The proposed maintenance service below consumes that same inventory, identity,
path resolution and validation model; clap delegates to its Rust operations.
Standalone rendering will need an explicit selection and external-reference
policy. None of those future designs changes the generator's inventory contract
implicitly.

## Maintenance API refinements

These are December 12 proposals for review, with builder parity remaining M1.
M2 is a follow-on maintenance milestone. The contracts guide M1 boundaries;
source-writing APIs, commands and transaction storage are not M1 deliverables.
Use the existing package/library; introduce a maintenance module when a real
operation lands, without speculative traits, a database or unused API stubs.

### Operations and logical identity

| Proposed operation | Intent and invariants |
| --- | --- |
| AddProblem | Add an exercise under an existing TopicId, including its statement and explicitly supplied solution/assets. Reject identity/path/case collisions; preserve existing problems and ordering keys. |
| AddTopic | Create a topic together with at least one problem in the same validated batch. The current builder rejects empty active topics; do not publish an intermediate empty topic. |
| UpdateProblem | Revise the same exercise under its existing ProblemId. The caller selects this intent; the tool does not infer semantic sameness. Unspecified files remain unchanged; removals must be explicit. Preserve scoped reference IDs and account for affected legacy aliases. |
| ReplaceProblem | Introduce a different exercise with a fresh ProblemId and explicit disposition of the original. Preview incoming references and resolve them deliberately; never reuse an old identity or silently redirect references to different mathematics. Unsupported retirement/reference handling blocks application. |

TopicId is collection-qualified; ProblemId additionally scopes its topic.
Problem/solution reference roles remain separate from exercise identity.
Neither a title nor a raw PathBuf is a substitute for these domain keys. Preserve the existing compatibility keys in
M1. A title change is not automatically a new identity. A physical move must
not redefine identity implicitly; moves remain disabled until an explicit
mapping/migration policy is reviewed. No UUID migration is required now.

All operations use effective TOML and the shared path resolver. A discovery
regex cannot uniquely specify how to create a directory. M2 must define explicit
creation path/file templates, constrained by discovery rules and checked by
round-trip discovery. Preview proposes available keys/order slots; an apply-time
collision fails instead of renumbering existing topics/problems. State/role
classification stays shared with generation. Imported teaching bytes, encoding,
asset roles and credits are preserved; no silent recoding or generated solutions.

### Shared Rust API and change lifecycle

Recommended future public shape, deliberately uncompiled and not an assignment
to add these symbols in M1:

```rust
pub fn plan_changes(snapshot: &ArchiveSnapshot, request: &MaintenanceRequest)
    -> Result<ChangePlan, MaintenanceError>;
pub fn validate_changes(snapshot: &ArchiveSnapshot, plan: ChangePlan)
    -> Result<ValidatedChangePlan, MaintenanceError>;
pub fn apply_changes(root: &Path, plan: ValidatedChangePlan)
    -> Result<ApplyResult, MaintenanceError>;
```

MaintenanceRequest contains concrete operation requests, including batches.
ArchiveSnapshot combines the existing inventory/validation model with a source
fingerprint, effective configuration and exact input/asset hashes. ChangePlan
owns the declared operations and proposed content; validation alone constructs
a ValidatedChangePlan with private fields. Constructors enforce domain invariants. Prefer
concrete request/result/error types and narrow visibility; do not expose clap,
confyg, twyg or arbitrary JSON values as the domain API.

Planning and validation are read-only against the source. They produce a stable,
ordered preview of created/updated/removed files, before/after hashes, identities,
solution/asset states, ordering and reference impacts, plus blocking findings.
Validate the entire proposed population using shared discovery/reference checks,
including cross-problem references and case ambiguity. Unresolved reference
analysis blocks destructive changes rather than treating unknown impact as safe.
A typed validated plan does not prove that disk state is still current.

Application verifies its root, configuration, original census and imported
payload hashes against the validated plan before writing. Serialize cooperating
writers and recheck inside that boundary; stale or conflicting input fails
without overwriting it. Input/asset snapshots keep application tied to the
reviewed content. Detect unsupported paths/encodings and reject source symlinks
using the existing input policy. Do not claim protection against arbitrary
uncooperative concurrent filesystem writers without a mechanism and proof.

M2 must provide a recoverable whole-batch source transaction: validation failure
writes nothing to the archive; an apply failure/interruption reports whether
nothing changed, recovery is required, or the operation already completed.
Retain the original bytes and recovery evidence until completion is established.
A retry identifies the same reviewed operation, returns its existing receipt
when completed, and never duplicates an addition or silently overwrites a
partial application. Bind retries to the same plan/content fingerprint.
Retry dispatch consults a matching completion receipt before treating its own
previous changes as a stale baseline or validating a fresh addition. Report
later state drift without replaying that completed operation. Incomplete state
enters recovery rather than starting an unrelated new application.

The builder's no-replace publication of a new output directory does not supply
this multi-file source transaction. Durable journal/receipt representation,
commit/recovery protocol, writer coordination, crash guarantees and supported
filesystem boundaries require design review and failure tests before M2 dispatch.
That protocol must also define how readers/builders detect an active or incomplete
source transaction and wait/refuse a snapshot until a coherent state is available.
Applying a source change and building a PDF are separate results. Rebuild through
the existing build API afterward; a render failure must not imply sources were
reverted. No automatic Git commit, saved-book overwrite or publication is implied.

### Human and LLM experience

The CLI is an adapter over these same Rust operations. List/status and preview
reuse inventory with no TeX requirement. Offer noninteractive batch requests,
explicit plan selection/application, deterministic JSON with schema version and
structured diagnostics, and readable text previews. Validation errors identify
the operation, domain key, file, reason and correction needed. Apply results
name changed files/identities, before/after fingerprints and a recovery/receipt
location when applicable. Keep logs off machine stdout and document retryability.
Command spellings, preview serialization, exact schema/error variants and how a
serialized plan is revalidated are M2 review items; an LLM-supplied JSON plan is
never trusted as an already validated Rust value.

### Future maintenance acceptance scenarios

These are pending M2 runtime scenarios, not extra M1 implementation rows or
claims of execution. The follow-on planner must map every ID to its own ledger.
Run positive workflows through both direct Rust calls and the CLI, using the
default layout and a materially different configured layout. Include source
preservation, exact assets/encoding, stable references and a fresh post-apply PDF.

| ID | Scenario | Required observable result |
| --- | --- | --- |
| MNT-01 | Add a problem to an existing topic. | Preview the intended new files/ID; apply once; rediscover it and render its statement, solution state and exact downloads; unrelated bytes/keys remain unchanged. |
| MNT-02 | Add a populated topic. | Validate topic and initial problems together; complete collection generation includes the new heading/order and problems; no empty active topic or renumbered existing entries. |
| MNT-03 | Update an exercise. | Scoped ID stays unchanged; only declared content/assets change; incoming references and affected legacy aliases resolve as previewed. |
| MNT-04 | Replace an exercise with a different one. | Fresh ID, explicit original disposition and reference impacts; unresolved incoming references block apply; the completed plan never silently reuses the old ID. |
| MNT-05 | Submit a batch with a missing figure, duplicate ID or case collision. | Whole proposed population fails validation with per-operation findings; archive remains byte/mode/mtime unchanged. |
| MNT-06 | Change source, config or an import asset after preview; compete with another writer. | Apply detects stale/conflicting state, publishes no conflicting edits, and preserves the other writer's files; a new preview is required. |
| MNT-07 | Fail or interrupt apply, then recover/retry. | Original content remains recoverable; state is truthful; repeated application of the same completed request creates no duplicates and yields the same completion identity. |
| MNT-08 | Compare direct Rust and LLM CLI workflows. | Same planned effects, validation findings and apply outcome; clean JSON, useful text/docs, no TeX needed for inspection, and apply/render failures reported separately. |

M1 covers only reusable read-only inventory and population-driven discovery:
P3-16, A1-03 and S1-04. Its disposable fixture growth tests cannot close any
MNT scenario. Semantic duplicate review, general moves/retirement and standalone
selection rendering remain later capabilities, with no generic mutation engine
or plugin system introduced in advance.

### Guideline application and held decisions

| Rust guidance | Application and proof route |
| --- | --- |
| API-37 / TD-03 SHOULD | Distinct domain keys and resolved paths; constructor and reference-preservation tests, without freezing a storage representation. |
| API-39 MUST | Validate complete requests/population at the boundary; MNT-05 proves no partial archive edits. |
| API-40 / API-46 SHOULD | Concrete library requests/results/errors separate from CLI/config/logging types; direct-Rust/CLI parity in MNT-08 and API review. |
| AP-09 AVOID / AP-43 CONSIDER | Recoverable failures return context; use concrete modules rather than a speculative generic mutation framework. |
| DC-05 MUST | Rustdoc names conflict, stale-plan, validation, partial/recovery and retry conditions, exercised by MNT-05/06/07/08. |

Duncan and the planning contributor own M2's held decisions: creation templates
and key allocation; original/retired identity representation and reference
migration; durable preview/receipt and source transaction/recovery mechanisms.
Resolve them in the follow-on implementation plan before assigning source writes.
M1 may proceed after its own review without implementing those mechanisms.

## Generation and rendering compatibility

Preserve current ordering, exact selected filename case, title interpretation,
P/S reference scopes, legacy-alias ambiguity handling, figure matching, solution
messages, script listings, script/movie roles, canonical download bytes, and
relative download behavior. Preserve final heading destinations and numbering
semantics. Include both ordinary and solution scripts in their intended sections.

Use deterministic writers accepting std::io::Write where useful. Rendering
uses Command with separate arguments, an explicit working directory, selected
executable resolution before chdir, no shell expansion, -no-shell-escape,
-halt-on-error, and -interaction=nonstopmode. Capture each of the default three
passes. A failing/signaled child is an operation failure. A successful exit
requires a nonempty PDF and final reference checks.

Carry forward detection of undefined references, multiply defined labels, and
duplicate PDF destinations. Preserve the figure-fit behavior and geometry
report with validated record framing. Inspect the existing mixed-format,
rotated, tall, and wide figures. Build records identify the source pin/input
hashes, configuration, generator version, and toolchain needed for reproduction.

A Rust executable supplies the generator. PDF production still needs an
external pdflatex/TeX installation and the existing required packages and fonts.
Missing dependencies receive an actionable diagnostic. The CLI does not
install system dependencies as a side effect.

## Filesystem and publication guarantees

Reads preserve source paths, bytes, modes, and timestamps. Reject symlinks in
selected source collections and template paths, including configured template
ancestors such as books, as the current Perl guard does. Include
configured external assets in the declared input boundaries and preservation
checks. Reject ambiguous or colliding output paths and paths escaping their
declared roots. Resolve source/output aliases before making output directories.

Use private staging outside source roots and require an absent final destination.
Render from a coherent input population. Validate input identities through
generation so concurrent source changes cause a diagnostic instead of a mixed
book. Arc 1 proposes a private byte-preserving input snapshot, including
TeX's figure/listing reads, with original-input census checks before publication.

Publish with an operation that atomically refuses an existing destination.
The startup check plus ordinary directory rename is insufficient. Arc 1 proposes rustix::fs::renameat_with and RenameFlags::NOREPLACE,
verified in published source for Apple/Linux. Actual backend and race tests on
both platforms are required for first-slice acceptance. Keep any platform-specific operations behind a small, documented
boundary and prefer maintained safe interfaces.

Carry the existing [publication acceptance specification](../project02-perl-rehabilitation/rust-port-acceptance.md)
into actual automated tests. Use barriers to reproduce a new empty destination,
a destination with a sentinel, and two concurrent valid builds. Exactly one
writer may publish, with complete unmixed outputs.

Failure preserves source and existing products and reports the retained staging
and pass-log locations. Stage retention is intentional and documented. On
cancellation, terminate and reap owned pdflatex children before finalizing
the operation. Exercise interruption and normal resource cleanup.

## Rust craftsmanship and verification

Apply the local Rust Guidelines with these concrete decisions:

| Guidance | Application |
| --- | --- |
| PS-01, PS-02, PS-05 | Conventional Cargo package, thin main, limited library visibility. |
| API-03, API-04, API-40 | Path and writer interfaces where useful, concrete types before abstractions. |
| TD-02, TD-03, TD-06 | Validated IDs/paths, enums for solution/role/render state. |
| EH-04, EH-08, EH-12 | Typed library errors, propagation, source/config/process context. |
| AP-09, AP-12, AP-25, AP-43 | Review panics, unnecessary ownership copies, recoverable failures, and excessive generics. |
| CLI-21, CLI-27, CLI-31, CLI-55 | Explicit machine format, clean streams, tested precedence, cleanup on return. |
| CLI-34, CLI-37, CLI-38 | Test the actual binary, failed operations, and disposable filesystem fixtures. |
| CG-L-02, CG-L-06, CG-F-01 | Targeted lint settings, strict Clippy checks, formatting checks. |

Use twyg as requested instead of adopting the guide's default logging frontend.
Select its stderr/file output explicitly and test logging does not contaminate
JSON stdout. Configuration and logs remain application concerns. Avoid
introducing extension traits, dynamic dispatch, custom macros, async tasks,
or Cargo feature switches without a current need.

At implementation time, record and run cargo fmt --all --check,
cargo check --locked --all-targets, cargo clippy --locked --all-targets -- -D warnings,
cargo test --locked, and rustdoc/doctests. Test the declared MSRV and selected
stable toolchain. Include feature combinations only when actual features exist.
Document public behavior, useful examples, Errors sections, and the supported
TeX environment. Review dependency features and licenses, retaining existing
third-party and teaching-source notices.

Tests use small fixtures for focused failures and the actual corpus for full
comparisons. With the same corpus, headers, engine, and fonts, compare drivers
and export bytes wherever possible. For PDFs compare extracted content,
reference destinations, page ordering, geometry, and downloads. Use rendered
page comparisons with a declared normalization/tolerance and visual review of
differences. Require explained differences rather than arbitrary new snapshots.
Do not demand byte-identical PDFs across different TeX versions.

A relocated consumer bundle must retain the PDF and its matching downloads.
Repeat actual download actions under the documented reader configuration and
verify downloaded bytes. Record viewer limits and inherited warnings. Successful
rendering does not certify mathematics or native MATLAB/Simulink execution.

## Repository and documentation integration

Start from the selected cleaned main lineage, with its README, docs/ and LLM
build skill, source notices, historical move map, CI and .gitignore. Extend
existing instructions with Rust usage and configure examples with PROB_OUTPUT.
Retain the reader-focused About, project-history link and exact README credits.
Keep personal material deliberately removed from public history out of new docs.
Do not restore old paths in user instructions or reinterpret paths within
revision-pinned provenance/correction records as current physical locations.

Extend .github/workflows/ci.yml with locked Rust fmt/check/Clippy/test/doc checks
and real-TeX specimen runs on macOS and strict case-sensitive Linux in Slice 1.
Keep existing Perl checks while it is the comparison tool. Required TeX tests
must execute in those jobs; a generate-only pass is not rendering evidence.
Whole-book and packaged-binary coverage grows with the owning later slices/arcs.
Keep /.worktrees/ and /target/ ignored and the orphan planning tree separate.

## Design review decisions

The architecture and initial command/schema choices above are proposals.
Duncan's confirmed requirements are Rust/clap, confyg/twyg, configurable document
layout with current defaults, eventual inventory-based list/status room, and
initial complete builder parity through PDF generation.

The first-slice plan now proposes the configuration grammar, schema/error fields,
input consistency strategy, publication backend, tool/dependency versions and
initial target architecture choices. Review these proposals before issuing the
prompt, and resolve its exact dependency lockfile during setup. Distinguish the read-only content reference from
David's pending assessment when accepting final outputs.

## Arc 1 design refinement

The [first-slice contract](arc01-main-book/slice01-first-pdf/slice-plan.md)
supplies the proposed command/envelope, configuration grammar/overlays,
Rust 1.95.0 and dependency selection, snapshots, process cancellation, and
safe publication sequence. These refine the draft for Duncan's review.
The [arc ledger](arc01-main-book/ledger.md) keeps full-main and later-platform
obligations distinct from the first specimen's acceptance.

## Reading references

The project uses the selected [clap](https://docs.rs/clap/latest/clap/),
[confyg](https://github.com/oxur/confyg), and
[twyg](https://github.com/oxur/twyg) libraries. Verify their selected release
APIs when recording dependencies for implementation.

The Rust practice source is the local
[Rust Guidelines skill](</Users/oubiwann/Library/Application Support/ChatGPT-Profiles/personal/codex-home/skills/rust-guidelines/SKILL.md>).
Its project structure, API/type/error, CLI configuration/output/testing,
and Cargo lint/documentation guides inform the concrete choices above.

## Revision history

### 2026-12-12

Clarified Collection -> Topic -> Problem and added focused maintenance API,
identity, preview/apply, batch recovery, UX and acceptance contracts for review.
Builder parity remains M1; source-writing implementation follows in M2. No
persistent-ID migration, extra grouping concept or speculative API stubs added.


### 2026-12-08

Reconciled the current source pin, books/ template preference and earlier-layout
fallback, ancestor guards, unchanged generated paths, and inherited docs/CI.
The existing Rust package/pipeline and later-command boundaries are retained.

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

## Rust-only retirement transition — 2026-12-13

Duncan's latest product direction supersedes retaining a live reference
implementation or language-specific guide in the final product. Current
retirement mechanics and complete conditional scan/coverage checklist are
authoritative in project-plan.md, Conditional retirement implementation boundary.
Before deleting executables, capture meaningful content/hash/semantic and real
PDF fixtures at actual source/engine pins, independently verify them against
both reference books, and migrate comparisons without dropping coverage or
claiming captured historical output was produced by Rust. Preserve original
provenance outside the product tree. The schema/library/CLI behavior is unchanged
in this docs-only turn; no writer APIs, ID store or maintenance stub is added.

## Arc2 candidate profile implementation decision — 2026-12-13

Arc1 is accepted; authorized Arc2 now implements the existing both-collection
contract. Common embedded defaults plus config/staged.toml selected by the
request key staged precede every user/file/env/CLI layer; source root/namespace
never selects a profile. No runtime profile-file lookup or second pipeline.
A named validate_order_identifiers collection bool defaults true for prior
profiles, maintrue/stagedfalse; lexical ordering, path/ID/reference/source safety
remain shared. Staged retains nonnumeric topic/problem names and the historical
numeric-leading four-character stem removal through the declarative matcher.
The exact matcher/path/output/precedence and discriminating tests are in the
Arc2 first-slice open set. Current main defaults and explicit overlay behavior
are preserved; default candidate headers already match ProblemsNew/Auxfiles.
Full separated-asset/nesting/TeX/output configuration lands in slice02, not
inferred from default candidate parity. This is an implementation refinement
of the approved Configuration contract, not M2/new public API/dependency/unsafe.

### Candidate default registration correction — 2026-12-13

The earlier Arc2 implementation refinement placed the full staged definition
in a selected overlay. Independent C1 review proved that is incomplete for
strict Config.collections whole-map deserialization: a valid partial override
of unused staged settings breaks main. Superseding that location choice only,
config/default.toml defines BOTH full shipped collection tables; the selected
config/staged.toml overlay contains only candidate output defaults before all
user layers. Unselected roots/templates remain uninspected, typed schema stays
strict, and changing main settings does not mutate staged settings. C1's new
bidirectional/unknown-field controls and fresh native proof govern acceptance.

## Arc2 complete resolved-path recipe — 2026-12-13

C1 accepted at d65da85. The existing full configurable-path contract is now
concretized in arc02-configured-collections/slice02-alternate-layouts/slice-plan.md
v1.0: optional named recursive discovery, logical captures, declared extra
input roots and source-root-anchored location templates, explicit exceptional
problem paths, an original/private held input map, resolved TeX filesystem
tokens and PDF-parent-relative encoded export URIs. Inventory provenance remains
original; only private access paths rebase. All source/check/snapshot/overlap/
publication/lifecycle invariants remain. Existing default schema is compatible;
unknown fields stay strict. No new unsafe/dependency/public maintenance API.
Generated driver syntax adapts mechanically with explicit ordered call/path
assertions and unchanged complete same-engine PDF/content/geometry/export/ref
comparisons. Historical original witnesses remain immutable; their later
fixture migration is separately reviewed before authorized retirement.
