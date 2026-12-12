# Slice 1 — First Rust PDF

slice: slice01-first-pdf
arc: arc01-main-book
project: project03-rust-builder
status: closed
created: 2026-11-30
revised: 2026-12-12
plan-version: 1.5
source-reference: 408492de7f60b028e7458277dab1f5f833931f45
planning-base: eb8f4bf
implementation-authority: Duncan Autonomous Mode 2026-12-12; Arc 1 only

## Outcome and scope

The public Rust command renders an ordinary main archive made from two
existing problems to a checked PDF with a working solution-script export.
Generate-only and machine output work through the same command. A later
slice establishes full-main coverage.

Recommended first-slice specimens at the reference pin:

| Topic/problem | Title | Written solution | Figures | Exports |
| --- | --- | --- | --- | --- |
| 01-1st-Order-Systems/001-First-Order | First Order Time Constant | absent | Amp-Time.pdf | none |
| 10-Differential-Equations/001-diff-eq-1 | Differential Equations 1 | nonempty | diffplot1.pdf, diffsystem.pdf, splane1.pdf | diffplot1sol.m, solution role |

Prepare a disposable archive with the exact bytes of those two complete
directories plus books/main/ArchiveHeader.tex and books/main/nosolution.tex.
Use that current template layout for the primary fixture. Derive a separate
earlier-layout variant by relocating the same templates to archive/.
The author inspected all selected paths and found no probref or extra
input/include dependencies in their statement/solution files. The first line
of diff-eq-1.tex is %Differential Equations 1. Its SHA-256 is
9af8e8ea887e66133eb714aef092d945a5513f8bc17b93b56aec8fb87dfd0113.
The solution script SHA-256 is
ae7487c83371ec26adf6616cb334c0cd1721d4fcb56885664ec43974ae010ada.
Recheck fixture bytes at intake.

This fixture has two topics, two problems, one nonempty/one absent solution,
four selected figure files, and one exported script. Derive page count from
the actual Perl build on the selected TeX installation. Do not bake an
unexecuted page count into the test.

Preserve current reference namespaces, original teaching bytes and credits.
No teaching-source edits are included. Additional synthetic fixture variants
exercise placeholder/ambiguity, malformed input, precedence, and failure paths.
Current full-main/staged, non-default discovery layouts and downloadable binary
packaging retain their later owners. General discovery must not special-case
the two examples. The canonical hierarchy is Collection -> Topic -> Problem.
The [maintenance contract](../../design.md#maintenance-api-refinements) is
future M2 context: this M1 slice implements no source-writing APIs/commands,
ChangePlan stubs, new identity store or extra grouping entity.

## Baseline inspection and compatibility witnesses

The inspected source checkout is main at
`/Users/oubiwann/lab/calyau/problemarium`, pinned to `408492d`. The
release/1.1.x worktree is aligned at that pin. The earlier `3eb0f94` snapshot
is retained as a historical witness, not a checkout to use for implementation.
No Cargo package exists there. Source additions will land on the proposed
release/2.0.x branch after approval and source worktree creation.

Revision-qualified source witnesses at that pin:

| Source and symbols | Current behavior used by this slice |
| --- | --- |
| Archive.pl and ArchiveNew.pl | Public wrappers choose main/staged and call shared run. |
| lib/Problemarium/Builder.pm: _dirs, _files, _matches, _select, _idcheck, _stem, _title, _solution_state | Sorted discovery, exact-case ambiguity, numeric IDs, stems, first-line title, and solution state. |
| Same file: _tex_uncomment, _figmaps, _figtex, _check_source_symlinks, _template_dir, _scan_collection | Comment/figure behavior, input and template ancestor guards, whole-directory preference/fallback, population inventory. |
| Same file: _reference_model, _driver, _attachments, _preflight_probrefs | Stable IDs, title aliases, P/S order, exports, probref checks. |
| Same file: _publish_geometry, _check_final_references, _run_latex, run, _canonical_output | Geometry, final references, child execution, current template copying, staging/output boundary. |
| books/main/ArchiveHeader.tex and books/main/nosolution.tex | Current scoped labels, figure fit, and absent/placeholder wording. |
| books/main/inventory.json | Saved population and two selected rows; attachment destinations retain original workspace-relative bases. |
| t/build.t | Public encoding/case/output/symlink/executable cases, books/main driver equality, books ancestor rejection and both collections' current/earlier template fixtures. |
| t/book.t | Rendered scoped reference/fit/state tests using maintained books/main templates in earlier-layout fixtures. |
| .gitignore and .github/workflows/ci.yml | Existing worktree/target exclusions and Perl-only syntax/replacement/generate-only CI. |
| README.md, docs/BUILDING.md, docs/skills/generate-pdf/, docs/PROJECT-HISTORY.md and old/README.md | Current public workflow, output bases, setup/reader limits and documentation/history separation. |

Symbols identify the inspected pin without stale line ranges. The December 8
refresh rechecked the builder delta, selected specimen hashes, relocated template
and inventory byte equality, and unchanged Problems/ProblemsNew trees against
`3eb0f94`. The [project baseline record](../../project-plan.md#existing-post-cleanup-pdf-evidence)
links completed Perl PDF checks from `b27d41d`; the sole later history edit
leaves its builder inputs unchanged. This evidence does not close Rust rows.

## Proposed toolchain and dependency selection

Use Rust 1.95.0, edition 2024, and declare rust-version 1.95.
The installed rustc/cargo versions were observed during planning. This is a
proposal to avoid claiming support for untested older compilers. Check the
resolved Cargo.lock against this version before dependent implementation.
Proposed first targets are aarch64-apple-darwin on the observed Mac and
aarch64-unknown-linux-gnu on a real case-sensitive Linux runtime. Confirm runtime
availability at dispatch. Other architectures can be added through the packaging
arc with explicit runtime coverage.

The following published source versions were available in the local Cargo
registry. Use these direct versions for the first lockfile. Record the actual
resolution; do not call them the latest releases.

| Dependency | Version | Purpose or feature selection |
| --- | --- | --- |
| clap | 4.6.10 | derive, typed command/format choices |
| confyg | 0.3.0 | one-source TOML/environment loading |
| twyg | 0.6.3 | application logging |
| log | 0.4.29 | logging facade used by twyg |
| serde | 1.0.228 | derive for configuration and result data |
| serde_json | 1.0.151 | result/inventory serialization |
| toml | 0.9.12 | value overlay, compatible with confyg's 0.9 requirement |
| thiserror | 2.0.18 | contextual library errors |
| encoding_rs | 0.8.35 | explicit Windows-1252 decode/encode |
| sha2 | 0.10.9 | selected-input and export SHA-256 |
| regex | 1.12.3 | declarative discovery/capture grammar |
| tempfile | 3.26.0 | private sibling staging |
| rustix | 1.1.4 | fs and process features for safe system operations |
| signal-hook | 0.3.18 | cancellation flags |
| assert_cmd, dev only | 2.2.2 | actual binary tests |

Prefer ordinary compatible version requirements with Cargo.lock committing
the selected exact versions. Transitive resolution must satisfy Rust 1.95.
Generate the lockfile as normal implementation setup. An unavailable version
or incompatible resolution is a reported preflight issue, not permission to
change public behavior or select another crate family.

Source APIs inspected in the published registry:

- confyg 0.3.0 src/conf/confygery.rs has new, add_str, add_file, add_env,
  and build<T>, all returning Result. merge_all starts from its first source.
- src/conf/merger.rs skips false/zero/empty scalar overrides and merges arrays
  by index. Problemarium must supply the overlay semantics described below.
- twyg 0.6.3 OptsBuilder has output, level, coloured and build.
  twyg::setup returns Result<Logger>.
- rustix 1.1.4 fs::renameat_with accepts old/new directory descriptors,
  paths, and RenameFlags::NOREPLACE. Apple maps this to RENAME_EXCL and
  Linux maps it to RENAME_NOREPLACE. The source exposes both targets.
- signal-hook 0.3.18 flag::register sets an Arc<AtomicBool>. rustix provides
  process::kill_process_group. Standard CommandExt::process_group supplies
  the child group boundary.

These are source/API observations. No prototype was compiled or filesystem
backend run during this planning task. First-slice acceptance requires real
execution of the selected operations on both operating systems.

## Contract and implementation decisions

All decisions below are proposals for Duncan's review. After approval,
the observable contracts are binding. Private helper names and loop/writer
organization remain local implementation discretion.

### Command and results

The command is problemarium build with --collection main, --source-root ROOT,
--output NEW_DIR, optional --config FILE and --pdflatex EXECUTABLE,
--generate-only, and global --format text|json. Collection defaults to main,
source root to the caller's working directory, output is required, PDF is the
default operation. An unknown/disabled collection is an input error.

Do not add problem-selection or status subcommands in this slice. The ordinary
source-root fixture demonstrates a book build, not a new selection API.

Use try_parse so the CLI owns diagnostics and returns ExitCode. Help/version
succeed without archive/config access. In JSON mode, write one JSON envelope
and newline to stdout. Human diagnostics and twyg output use stderr; child
stdout/stderr go directly to per-pass files.

The envelope has schema_version=1, operation="build", outcome="success"|"error",
collection, rendered, output, artifacts, counts, diagnostic, and retained_stage.
rendered is true or false on success and null on failure. Nonapplicable values
are null and artifact lists are empty on failure.
counts has topics, problems, and attachments when discovery completed.
artifacts contain role, workspace-relative path, and SHA-256 after completion.
A diagnostic has code, stage, message, path, and cause. Stage values are
arguments, configuration, discovery, snapshot, generation, rendering, publication
and reporting. Paths are absolute for source/error context and relative to
output for artifacts. path is a Unicode string when representable and null
otherwise, with path_bytes_hex as the lossless supplementary field.

Use codes E_ARGUMENT, E_CONFIG, E_INPUT, E_SOURCE_CHANGED, E_RENDER,
E_OUTPUT_EXISTS, E_PUBLICATION_UNSUPPORTED, E_CANCELLED, E_IO,
E_LOGGING and E_ENCODING. Errors use exit 2 for argument misuse, 130 for
SIGINT cancellation, 143 for SIGTERM cancellation, otherwise 1.
Successful operations/help/version exit 0.

To choose the error formatter after clap rejects arguments, inspect raw
arguments only for exact --format json/text or --format=json/text before
a literal --. Use the last valid occurrence for bootstrap formatting. Missing
or invalid format values fall back to text. This bootstrap decision never
changes clap's validity result or runs the build. Test conflicting repeated
options and the -- delimiter explicitly.

### Types and entry points

One Cargo package has thin main.rs plus lib.rs. The library exports
load_config, discover, validate, and build via a small API. Keep CLI types
private to the binary. Suggested signatures, as uncompiled design sketches:

```rust
pub fn load_config(request: &ConfigRequest) -> Result<Config, ConfigError>;
pub fn discover(config: &Config) -> Result<Inventory, InputError>;
pub fn validate(inventory: Inventory) -> Result<ValidatedInventory, InputError>;
pub fn build(request: &BuildRequest, cancel: &Cancellation)
    -> Result<BuildResult, BuildError>;
```

Inventory owns ordered Topic/Problem records. ProblemId is a validated
reference key, not a filesystem path. SolutionState and AttachmentRole are
enums. ValidatedInventory is constructible only through validation.
BuildRequest owns effective configuration and rendering mode. BuildResult
owns the artifact and summary data. Cancel state is a small library type
whose binary integration is installed by signal-hook.

Named library errors retain std::error::Error source chains and path/phase
context. Error-to-envelope conversion lives in the application layer.
Use private fields where they protect invariants and document the narrow
public API. Do not expose clap, confyg, or twyg objects in core signatures.
Keep each logical topic/problem key separate from its resolved physical path;
legacy reference keys remain unchanged. Reuse this inventory for later
inspection/change planning, without adding the proposed M2 writer symbols.

### Configuration grammar and merge

Embed one authoritative config/default.toml with include_str. A byte-equality
test checks the distributed file against that embedded default.

The TOML structure has schema_version, collections keyed by collection name,
and render, output and logging tables. Reject unknown fields with serde validation.
A collection has enabled, root,
identity_namespace, directory_pattern, exclude_directory_pattern,
topic_display, primary_template, solution_template, encoding,
script_extensions, movie_extensions, exclude_attachment_pattern,
solution_script_pattern, template_dirs, header and placeholder. Output has
book_dir, driver, pdf, inventory, downloads, geometry and snapshot_root.
File-valued output paths are relative to the workspace root.
book_dir is archive by default, driver is archive/Archive.tex, pdf is
archive/Archive.pdf, inventory is inventory.json, downloads is the interpolation
template archive/Auxfiles/{topic}/{problem}/{filename}, geometry is
archive/figure-geometry.tsv, and snapshot_root is Problems. Render has pdflatex and passes.
Logging has level and coloured. Supported modes are explicit enums.

Default main root is Problems and identity namespace is Problems.
The directory regex matches the entire relative problem-directory path:

```text
^(?P<topic>(?P<topic_order>[0-9]{2})-(?P<topic_name>[^/]+))/(?P<problem>(?P<problem_order>[0-9]{3})-(?P<stem>[^/]+))$
```

Use {topic}, {problem}, {stem}, {filename}, {topic_name}, {topic_order} and
{problem_order} as the only interpolation keys. Regex matching uses named
captures as shown, and unknown or unavailable keys fail at configuration
validation. Each named capture is a single logical component. Validate numeric prefix
uniqueness within topic/collection as Perl does. Sort by raw relative path
bytes, matching the legacy default. Default directory exclusions are hidden
components and lower-case x prefixes. Default attachment exclusions are
case-insensitive x prefixes. Directory/template patterns must validate before
source scanning. Unknown captures and absolute/parent traversal results fail.

The template grammar is literals and {capture} substitution, with {{
and }} for literal braces. Primary is {stem}.tex, optional solution is
{stem}-Solution.tex, case-insensitively selected with ambiguity failure.
The source title follows the existing first-line cp1252 behavior.
topic_display uses the captured topic_name with hyphens converted to spaces.
Reference identity uses the namespace plus captured topic/problem, preserving
the current default keys. In Slice 1 figures and downloads are found beside
their owning primary file. Arc 2 owns explicitly separate asset directories
and per-record overrides.

Default output paths are archive/Archive.tex, archive/Archive.pdf,
inventory.json at workspace root, archive/Auxfiles/{topic}/{problem}/{filename},
archive/figure-geometry.tsv and Problems for the input snapshot.
The collection's template_dirs defaults to ["books/main", "archive"], header to
"ArchiveHeader.tex" and placeholder to "nosolution.tex". Template directories
resolve from source-root; header/placeholder resolve within the selected one.
Check existing candidate ancestors (including books) without following links,
then select the first existing candidate. It must be a real directory containing
both files; malformed/incomplete/unreadable/symlinked candidates fail rather
than falling through. Only a missing preferred directory permits fallback.
Record the one resolved choice and snapshot it; never mix directories or change
selection midway. Each configured relative file path must stay below that
directory. These fields express the current/earlier source layouts in data,
while output paths above remain unchanged. Arc 2 supplies staged defaults
["books/staged", "archivenew"], ArchiveNewHeader.tex and nosolution.tex and
proves both layouts with that collection.
The full alternative-layout extension must add fields to this typed schema
rather than hidden renderer constants.

Apply embedded defaults, optional ROOT/problemarium.toml, explicit --config,
supported environment overlay, and explicit CLI values in that order.
Use a fresh Confygery for each layer and deserialize that single source to
toml::Table. Recursively overlay tables in Problemarium, replacing any
present scalar or array wholesale, including false, zero, empty strings,
and empty arrays. Then deserialize and validate the resulting Config.
This avoids changing the upstream crate. Do not layer through Confyg's
multi-source merger or use truthiness to mean "option supplied".

Supported initial env overrides are PROBLEMARIUM_RENDER_PDFLATEX,
PROBLEMARIUM_RENDER_PASSES, PROBLEMARIUM_LOGGING_LEVEL and
PROBLEMARIUM_LOGGING_COLOURED. Use confyg's single environment source with
declared render/logging sections. Unknown PROBLEMARIUM_ variables fail with
E_CONFIG. Validate scalar types explicitly. Tests use child-process
environment injection rather than mutating process-wide environment in Rust
2024. Collection and path overrides are provided in TOML in this slice.

Config and CLI paths are relative to caller cwd when selecting files/root.
Document paths inside config resolve relative to source root, generated
paths relative to the output workspace. Build inputs retain their original
byte encodings. Initial directory/config path values require valid UTF-8
and return E_ENCODING with raw path hex for non-UTF-8 input. Do not use
lossy conversion to select paths or pass process arguments. This is an explicit
supported-input boundary, with a later decision needed before adding support
for arbitrary non-UTF-8 document path configuration.

### Snapshot, generation, rendering, publication

The recommended sequence for build is:

1. Validate arguments, effective config, logical roots and absent final output.
   Canonicalize existing ancestors and reject outputs inside the source or
   its configured input roots before creating any output ancestors. Create
   missing output parents only after that check, revalidate their physical
   ancestry, and open the parent as an owned directory handle. Staging and
   publication use that same parent handle.
2. Resolve the complete template directory once using the above guard and
   fallback policy. Snapshot only selected header/placeholder inputs, not saved
   products or exports from books/. Walk selected input without following links.
   Record exact relative paths,
   file kinds, modes, mtimes and hashes. Copy the selected collection and
   templates into a private sibling stage, with original bytes. Check each
   source entry's identity and content before/after copying. A second census
   detects added/removed/changed entries.
3. Discover and validate from the private copies. All later TeX figure and
   script reads use that snapshot. Copying source metadata is unnecessary for
   rendering, but original source metadata must remain intact.
4. Write the inventory, exports and driver. Reuse the maintained header at
   its configured output path, preserving scope/fit behavior. Resolve every
   input and export through inventory rather than constructing hidden roots.
   In this first slice the copied Problems directory keeps existing header
   paths valid. Arc 2 adapts path-dependent macros for alternative layouts.
5. If rendering, resolve the executable before child chdir and run the
   current three passes. Use Command arguments for -no-shell-escape,
   -halt-on-error, -interaction=nonstopmode, and the driver name. Each pass
   writes one log. Check child status, final references, nonempty PDF and
   geometry framing. A figure-free input still produces a header-only TSV.
6. Check cancellation and rescan the original selected input. Compare against
   the recorded pre-build census. Changed source fails with E_SOURCE_CHANGED.
   The snapshot prevents TeX from reading later source edits.
7. Finish artifact hashes/provenance, then publish with
   rustix::fs::renameat_with using the opened parent descriptor, staging and
   destination basenames, and RenameFlags::NOREPLACE. EEXIST/ENOTEMPTY maps to
   E_OUTPUT_EXISTS. Unsupported filesystem/OS flags map to
   E_PUBLICATION_UNSUPPORTED. Every other failure propagates with context.
   No plain-rename fallback is permitted.
8. Return the success record only after publication. The published snapshot
   remains a real directory so generate-only inputs can subsequently render
   coherently. This deliberately replaces Perl's generated source symlink.
   Explain the extra source copies in BUILDING.md.

For generation, translate _scan_collection, _reference_model, _driver,
_attachments and the relevant comment/title/figure helpers into readable
Rust modules. Preserve observed behavior and sorting. Do not execute the
Perl generator from production Rust. Perl remains a test/reference tool.

Register SIGINT/SIGTERM to separate atomic flags in the binary and pass
Cancellation to the build. The renderer starts each child in its own process
group. Poll try_wait with a short sleep while checking flags. On cancellation,
send SIGTERM to that owned group, wait up to two seconds, then SIGKILL if still
alive and reap the direct child. Guard cleanup covers other early returns.
Skip subsequent passes and publication. Cancellation before publication is
a failed operation; once atomic publication succeeds the operation succeeded.
Log/evidence paths survive. No background child is left after a returned error.

This strategy detects ordinary concurrent edits. It does not promise
transactional isolation against an unrelated writer changing files after the
last census. Snapshot contents are the exact inputs consumed by TeX.

### Artifact and inventory contract

Keep Perl-compatible inputs, attachments, reference namespace and alias policy
fields in inventory.json, adding schema_version=1 and build metadata.
References and file roles must match a fresh Perl fixture build.
The default artifact paths use the same source/output bases as Perl.

Add build-record.json for source/input hashes, effective config, tool versions,
selected generator revision/version, rendered state and artifacts. Its artifact
hash list excludes the build record itself to avoid a recursive hash. The final
CLI envelope can include the build record's completed hash. It serves
reproduction and error diagnosis. Do not require Git at runtime. Record a source
Git pin only when provided/observed; hashes remain authoritative for arbitrary
archive directories.

Serialize stable ordered arrays and sort map keys. Encode titles as Unicode
in new JSON while preserving original text bytes in teaching inputs. Compare
Perl text fields through their declared legacy encoding rather than copying
an incorrectly decoded JSON string. Errors to represent undecodable bytes
must include a lossless hex witness. Script-export bytes remain identical.

## Proposed files and implementation recipe

Paths below are relative to the eventual source worktree. Add only the files
actually needed, using these responsibilities. Existing Perl and teaching
files are read-only witnesses in this slice.

1. Add Cargo.toml, Cargo.lock, rust-toolchain.toml, src/main.rs and src/lib.rs.
   Wire clap BuildArgs/OutputFormat, config initialization, twyg stderr output,
   cancellation registration, one library build call and one result writer.
   Use rust-version 1.95 and source package version 2.0.0-dev. Forbid unsafe
   code except the one Operator-approved private child-cwd adapter described
   in the bounded Unix spawn exception below; configure its closed lint scope
   and the other selected named lints.
2. Add config/default.toml and src/config.rs. Implement independent Confyg layer
   reads, replacement overlays, typed validation, regex/template compilation,
   complete-directory template selection/ancestor guards, explicit anchors
   and CLI-presence handling. Resolve Config before output
   writes. Test false/zero/empty/list overrides and missing explicit files.
3. Add src/collection.rs, src/discovery.rs and src/validation.rs. Implement the
   concrete owned inventory, namespace/roles/states, exact-case selection,
   reference aliases and preflight checks from the named Perl symbols.
   Add direct library tests proving inventory/validation never invokes TeX.
4. Add src/output.rs and src/latex.rs. Own staging, input census/snapshot,
   deterministic writing and canonical attachment copies. Preserve current
   P/S driver order and header behavior. Keep filesystem snapshots separate
   from domain inventory and record their path/hash relation.
5. Add src/render.rs and integrate the sequence above. Test actual three-pass
   pdflatex and fixture failures. Use the checked safe rustix API for final
   publication and explicit source-change/cancellation boundaries.
6. Add tests/common/mod.rs plus tests/cli.rs, tests/build.rs and tests/output.rs.
   Construct the specimen from the selected checkout's committed byte contents
   in a temporary tree with books/main templates, and verify the selected pin
   before reading expectations. Derive earlier-layout and preference/failure
   variants without touching the reference checkout.
   Additional fixture content belongs in test setup, with clear ownership.
   A test fixture renderer may use a small test-only executable/helper when
   needed for deterministic barriers, exit/signals and fake PDFs. It must not
   introduce test hooks in production behavior.
7. Extend README.md with Rust development entrypoints and docs/BUILDING.md with
   its command, supported inputs, dependencies, snapshot output and errors.
   Document the JSON envelope and configuration in those existing docs or a
   focused docs/CLI.md if their size justifies it. Extend the existing
   docs/skills/generate-pdf/SKILL.md, setup.md and troubleshooting.md for this
   supported Rust increment while retaining applicable Perl instructions and
   their whole-book scope. Keep Rust's initial two-problem fixture clearly
   separate from full-main support until Slice 2. Use PROB_OUTPUT in new shell
   examples. Preserve README's About/history link, exact copyright/credits,
   docs/provenance records and old/README.md; do not restore personal history.
   Inherit .gitignore's existing /.worktrees/ and /target/ rules.
8. Extend .github/workflows/ci.yml with locked Rust fmt/check/Clippy/test/doc
   checks and required real-pdflatex specimen/failure tests on macOS and strict
   case-sensitive Linux (texmf_casefold_search=0). Provision explicit TeX
   prerequisites in those jobs. Retain the existing Perl job. CI must run the
   real-TeX tests, not satisfy them with a skip or generate-only pass. Record
   actual runtime/target coverage; workflow authoring alone proves no CI run.
   Local changes are authorized only after dispatch; remote workflow execution
   follows separately authorized publication.

Compiler/API details in these sketches were read from published local source,
but the proposed code shapes have not been compiled. Before dependent edits,
record a successful lockfile/toolchain check. Public behavior changes require
review, while private helper factoring inside these responsibilities is local.

## Acceptance-to-test mapping

[The slice ledger](ledger.md) gives exact observable criteria and owners.
These named tests should be implementation tests with fixtures, not a separate
verification framework.

- cli_help_and_format runs the actual binary, including invalid config,
  unknown arguments, repeated format options and -- handling. Parse JSON
  stdout and assert exit/codes and empty build artifacts on failure.
- config_overlay_values uses false replacing true, zero replacing nonzero,
  empty string replacing nonempty, and empty array replacing a list. Assert
  the final raw overlay value and its later domain-validation outcome.
  Zero render passes must be rejected, demonstrating replacement occurred.
- real_two_problem_pdf compares the Rust output with a fresh Perl build of the
  same fixture and same pdflatex. Assert two topics/two problems, absent/nonempty
  states, four figures and one solution-role script with matching hash.
  Compare extracted text/heading order/ref targets, geometry rows and PDF
  actions. Inspect rendered pages for caption/figure/solution legibility.
- library_population_growth constructs disposable variants with an extra problem
  under an existing topic and a new topic with a problem, then calls the same
  discovery/validation library without TeX. Assert derived counts/order/keys,
  asset/solution roles and source-census preservation during those calls. Detect
  duplicate prefixes using input_guards. Keep fixture creation in test setup;
  no product writer API or special selector is part of this test. Arc 2 repeats
  growth coverage with a non-default layout under P3-16.
- generate_only proves TeX can be absent, the snapshot/driver/inventory/export
  are complete, and rendered=false with no PDF claim.
- template_layout_compatibility builds the real fixture with current books/main
  and earlier archive templates, comparing both with fresh Perl generation.
  It tests preferred selection when both exist, missing preferred fallback,
  incomplete preferred failure with no file mixing/fallback, malformed preferred
  path and symlinks at books, books/main, header and placeholder. Assert unchanged
  archive/ output paths and Problems reference namespace. Synthetic template
  markers distinguish which directory was selected; counts alone cannot prove it.
- input_guards exercises symlink attachment/topic/template, missing primary,
  case ambiguity, inside-source/aliased output, source changes during copy
  and rendering, and non-UTF-8 path/config diagnostics.
- render_failures supplies missing/relative executable, nonzero/signal child,
  empty PDF, malformed geometry and bad final references. Assert pass logs,
  code/stage, retained stage, original source and old product preservation.
- publication_conflicts applies the inherited empty/sentinel/two-writer
  specification with IPC barriers. Verify the safe backend on macOS and Linux
  and fail acceptance if either is unavailable. Run parent-handle/path-alias
  cases so success means publication in the validated parent.
- interrupt_render uses the fixture process group and actual CLI SIGINT/SIGTERM,
  proving direct child reaping, no continuing fixture descendant, retained
  evidence and no output publication.
- normal_cleanup checks successful build and stdout BrokenPipe outcomes
  without leaving processes or locks. A BrokenPipe while writing a successful
  result returns 0 quietly. A failed build retains its original nonzero exit
  even if its result pipe is closed. Other output-write failures return 1
  and identify any already published output on stderr. Never roll back a
  successfully published directory because reporting failed.

Use assert_cmd for CLI tests and standard library tests for private operations.
The test runner sets child env instead of mutating the Rust process env.
Keep real-TeX tests explicitly required with their prerequisites. Missing tools
cannot produce an accepted pass through a skipped test.

## Commands and reviewer reproduction

Commands are future execution recipes, run from the approved source worktree.

```sh
cargo fmt --all --check
cargo check --locked --all-targets
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked
cargo test --locked --doc
RUSTDOCFLAGS="-D warnings" cargo doc --locked --no-deps
cargo build --locked --release
```

The existing Perl CI remains a reference gate. New Rust jobs execute these
checks with the documented real TeX prerequisites and explicit required tests.

The behavioral suite runs fixture renders, failure/race/cancellation tests and
source-preservation checks through the actual binary. Run applicable filesystem
backend and behavioral checks on macOS and strict case-sensitive Linux, with
texmf_casefold_search=0 for TeX on Linux. Record exact tool versions and commands.
A cross compile alone is insufficient for publication acceptance.

The reviewer independently starts from the source commit, prepares a fresh
fixture/output, runs real rendering and relevant failure/race cases, checks the
entire slice ledger, and distinguishes direct results from CC attestation.
Full-main, all-download reader UI and standalone-layout claims retain later
owners. This slice is a mergeable development increment after acceptance.

## Evidence, return and authority

Execution uses release/2.0.x / .worktrees/release-2.0.x, with CDC gpt-6.1-sol High
and CC gpt-6-luna High as selected by Duncan. Initial cc-prompt.md and numbered
refinements were issued and are immutable. Intake and actual execution are in
artifacts/execution-log.md. Current independent verdict is cdc-verification.md;
S1-01 through S1-12 are done at f064d56, with S1-DOD awaiting Duncan review.

The default evidence home is this slice's artifacts/. Use execution-log.md
there for intake/readback, commands, failures and result summaries once
implementation starts. Save actual source/Perl/Rust hashes and render comparison
outputs when needed to reproduce the checks. Independent execution has its own
provenance in cdc-verification.md; closing-report.md is the CC return.

The implementation return must name the exact source commit, scoped paths,
commands with exits, every slice criterion's disposition, actual platform
coverage, differences from the reference, evidence paths, and remaining limits.
Commit explicit source filenames. Retain useful records and unrelated edits.
Stop for a source-pin change, incompatible dependency behavior, contract
conflict, scope expansion or unavailable required runtime.

## Historical author readiness before execution

Source and crate APIs were inspected as named above. This packet contains the
observable contract, recommended implementation, source mapping, failure
lifecycle, test oracles and guidance application. Runtime implementation has
not been executed. The source branch, implementation authority, contributor
selection and Duncan's approval of these proposals are pending.

| Guideline | Applied decision and reason | Proof route |
| --- | --- | --- |
| PS-02 SHOULD, PS-03 MUST | Thin binary and one library in one package preserve testability without a multi-crate split. | Library inventory test and actual CLI test. |
| API-40 SHOULD | Concrete owned inventory and requests keep the current pipeline readable. | API/code review and direct library call. |
| TD-02/03 SHOULD | Paths and validated identity types prevent accidental path/title/reference substitution. | Constructor/error tests and scoped ID comparison. |
| EH-04 MUST, EH-08 MUST | Named errors with source context make failed inputs and child renders actionable. | Failure envelopes and error-chain inspection. |
| CLI-27 MUST | Logs/child output cannot corrupt machine results. JSON diagnostics are an explicit output mode. | Parsed stdout with logging enabled and failing renderer. |
| CLI-55 SHOULD | Return ExitCode so cleanup paths run. | Interrupted/failed child and output tests. |
| CLI-34 SHOULD | Exercise the actual command and filesystem. | assert_cmd plus real pdflatex and safe-rename runs. |
| AP-09 AVOID; AP-43 CONSIDER | Expected user failures use Result; use concrete domain modules because this pipeline needs no generic framework. | Clippy, review, and negative fixture tests. |

## Version History

### 1.2 — 2026-12-12

Clarified the domain hierarchy, read-only reuse and identity/path separation;
added a focused library population-growth oracle under S1-04. Builder parity
stays first; maintenance request/preview/apply implementation and all MNT runtime
scenarios stay in M2. All 13 slice rows remain open and the prompt unissued.


### 1.1 — 2026-12-08

Rebased draft assumptions onto `408492d`; selected books/main fixture templates,
kept archive/ generated paths, specified complete-directory fallback and books
ancestor rejection, refreshed symbol witnesses and current docs/CI/ignore work.
Preserved specimen hashes, source content, later feature owners and all 13 open
slice rows. The prompt is still unissued; no Rust execution is attested.


### 1.0 — 2026-11-30

Drafted for review with concrete source specimens, dependency/API observations,
configuration overlay semantics, safe publication, coherent snapshots and
observable test oracles. This is planning, not an issued implementation task.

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

## Assignment history

Current assignment: `cc-prompt-iteration02.md`, refinement 02, issued 2026-12-12.

| Prompt | Date | Predecessor | Reason | Disposition |
| --- | --- | --- | --- | --- |
| cc-prompt.md | 2026-12-12 | none | Authorized first Rust PDF implementation after CDC baseline/contract review | superseded during initial implementation; obligations retained |
| cc-prompt-iteration01.md | 2026-12-12 | cc-prompt.md | Restore original CLI envelope, ExitCode, output error and formatter contracts identified in initial source review | superseded during ongoing refinement; obligations retained |
| cc-prompt-iteration02.md | 2026-12-12 | cc-prompt-iteration01.md | Implement Operator-approved one-adapter exception and complete descriptor-bound staging/retained-evidence correction | active |

CDC readiness: source Builder.pm, full teaching macros/wrappers, current docs,
selected specimen text and census, existing tests and dependency APIs inspected.
The plan supplies a viable synchronous implementation spine and discriminating
CLI/config/template/source-change/race/cancellation oracles. Context packet size
is substantial but bounded; preserve correction headroom and report a real
coherence/sizing issue before any scope reduction. Rust guideline examples that
use truthiness/default comparison do not override exact presence-based merging.
A supported output parent moving during a build must not redirect publication;
use the same verified handle and test path/alias replacement explicitly.

## CDC intake clarification — Confyg environment source

Published Confyg0.3 env::scan calls std::env::vars() and serializes values into
unescaped single-quoted TOML. CC confirmed that unrelated non-UTF8 variables
can panic and apostrophes/newlines can make otherwise valid supported values
unparseable. Preserve the exact declared environment names/types/precedence;
these dependency mechanics do not authorize weakening those observable rules.
The recommended scanner call is private implementation guidance, not a mandate
to expose its panic/escaping defects. A narrow adapter may enumerate vars_os,
select exact PROBLEMARIUM_ names, diagnose supported non-UTF8 values losslessly,
build the render/logging table with safe TOML serialization, and load that
complete source through one fresh Confygery.add_str/build. Recursive overlay
stays presence-based. No process environment mutation or subprocess loader.
Test supported quoted/newline text, false/zero, unknown names and an unrelated
non-UTF8 variable. Record this private deviation in CC's return. This clarification
changes no user-visible contract, acceptance row, crate selection or slice scope;
issued cc-prompt.md remains preserved.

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

## Historical pending parent-handle safety amendment — 2026-12-12

This pre-decision entry is superseded by the Operator approval below; it records
the original hold and does not impose a current implementation hold.

CDC independently reproduced staging writes through a retargeted output-parent
pathname despite final publication rejection. The current no-unsafe requirement
and all acceptance rows remain unchanged and open; staging/spawn edits are held.
The concrete proposed exception, exact private adapter/lint scope, actual
Mac/Linux API proof, retained-path handling and mandatory production return are
in [the scoped review](artifacts/cdc-initial-review/parent-handle-amendment.md).
Status: pending Operator decision, not issued to CC. This is a proposed narrow
policy change, not an accepted implementation or a new runtime dependency.

## CDC legacy text-decoding clarification — 2026-12-12

The explicit design requirement to reject unsupported text conversions and never
replace invalid bytes governs undefined Windows-1252 text bytes. The Microsoft
[CP1252 mapping hosted by Unicode](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP1252.TXT)
marks exactly 81, 8D, 8F, 90 and 9D undefined. Reject these only when converting
a selected text input under the legacy Windows-1252 profile, with E_ENCODING,
input path and a lossless byte/offset witness in the diagnostic. Preserve the
existing path_bytes_hex meaning for non-UTF-8 paths; text-byte hex belongs in
the diagnostic message/cause, not that path field. Do not reject, decode or
recode raw byte-copy-only PDFs, EPS, movies or downloaded scripts on this basis.

This clarifies the approved unsupported-conversion boundary; it is not an
assertion that Perl rejects the same malformed title. The independently run
frozen408 Perl witness publishes with warnings and a literal \x81 escape,
whereas the current Rust candidate publishes U+0081. The Rust result silently
accepts an undefined Windows-1252 text byte. Exact observations are preserved
in artifacts/cdc-initial-review/cp1252-title-decoding.json. Positive valid-byte
CP1252 and LF/CRLF/CR equivalence must remain tested against fresh pinned Perl.

CDC audited the actual active decoded main text at frozen408: 213 primary
files, 150 selected existing solutions and the maintained selected header,
364 files / 559519 bytes in total, contain none of those five undefined bytes.
The path/hash/offset census is artifacts/cdc-initial-review/
cp1252-active-text-census.json. Binary/download payloads were excluded. No
archive bytes or metadata were changed. Test every undefined byte, including
header/body/title conversion paths, proving E_ENCODING, no publication,
source preservation and truthful diagnostics; retain valid profile behavior.
At the time of this clarification the parent/spawn amendment was separately
pending; the subsequent Operator approval below resolved that hold.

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

Version 1.4 records the approved bounded exception; no criterion is closed.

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
