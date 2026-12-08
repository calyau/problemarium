# Rust book builder architecture

status: proposed
created: 2026-11-30
revised: 2026-12-08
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

Collection contains ordered topics and problems, exact source paths, figures,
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
a catalog database, or rewrite existing references for this port. A future
editing design can add stable authored identities and migration rules separately.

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
Future edits can produce updated source inputs through a separate service.
Standalone rendering will need an explicit selection and external-reference
policy. None of those future designs changes the generator's inventory contract
implicitly.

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

### 2026-12-08

Reconciled the current source pin, books/ template preference and earlier-layout
fallback, ancestor guards, unchanged generated paths, and inherited docs/CI.
The existing Rust package/pipeline and later-command boundaries are retained.
