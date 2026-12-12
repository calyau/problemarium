# Slice2 — Complete main and reconciled local workflow

status: closed
plan-version: 1.0
source-reference: fc63ef9fc03a65a6cf740666341f5c5db5be926f
integration-base: 699c8cdb4fd57a9b829095736d9660a6b177dca1
source: /Users/oubiwann/lab/calyau/problemarium/.worktrees/release-2.0.x
assignment: cc-prompt.md

## Outcome and authority

Deliver the actual full-main Rust PDF, inventory, figure geometry and40 canonical
exports, compared with fresh Perl at fc63ef9. Reconcile the user-authorized
current-main local output/environment-readiness behavior. S1's13 rows are
accepted at f064d56 against408; its proof is immutable historical evidence.
S1 passed Duncan review explicitly. CDC6.1 Sol High / CC6 Luna High continue
under Arc1 Autonomous authority, with separate implementation and verification.
No new model/permission gate. S2 has independent CDC acceptance; Arc1's Duncan
review and higher-scale composition gates remain binding. No Arc2/M2, teaching
edits, new dependency families, broader unsafe, remote CI/push/tag/publication,
protected ref changes or Rust→main merge.

## Reconciliation and source observations

The authorized main→Rust merge699c8cd has parents f064d56 andfc63ef9. Sole
setup.md conflict retained Rust runtime instructions and the corrected current
README anchor. Current main adds Mac PATH/re-exec Perl bootstrap, read-only
--check, allowed checkout-local builds/ children and location-independent docs.
Problems/ProblemsNew/books have no delta408→fc63. The new Perl bootstrap does
not install software. Rust adapts the useful environment/source check and TeX
lookup, not interpreter selection: a compiled binary needs no Rust/Cargo/Git/
Perl runtime. S1 tests stay frozen408; full-main oracles explicitly usefc63.

CDC inspected main Builder::_check_environment, run, _canonical_output and
Bootstrap::prepare; t/check.t and local-output t/build.t; Rust main::Command/run/
envelopes, output::build/canonical_target/census, Config/Inventory/validation,
render::resolve_executable/executable_version/terminate_group and spawn adapter.
Fresh CDC immutable fc63 archive Perl build passed20topics/213problems/40exports,
1927 source files unchanged bytes/modes/mtimes. This is reference preparation,
not Rust acceptance. Source teaching counts/683 host pages are derived witnesses,
never production constants. Every state/role/reference/figure must be compared,
not merely totals.

## Binding behavior: local output

Keep external new outputs. Also allow new destinations strictly below the
physical source-root/builds directory, at least one child component. Reject
source root itself, builds itself, builds-other, other checkout descendants,
parent traversal/symlink resolution into teaching inputs, any existing target,
and any destination within a selected collection/template input directory even
when those are configured beneath builds. The chosen local output subtree must
be disjoint from selected inputs; reserved builds is for generated output.
Resolve actual components before containment decisions using canonical_target,
then use the existing held-parent/Directory/NOREPLACE pipeline unchanged. No
unsafe/new platform primitive is needed. Rejection precedes parent creation;
source census concerns selected input/template trees, not the permitted derived
builds subtree. Keep source bytes/modes/mtimes, no-replace, private snapshots,
retained real paths, process groups and source-change detection.

## Binding behavior: readiness check

Expose `problemarium check [--collection main] [--source-root ROOT]
[--config FILE] [--pdflatex EXECUTABLE]`, with existing global --format text/json.
Use Clap enum subcommand; reject --output/--generate-only with argument2 before
writes. Check loads identical presence-based config, discovers and validates
selected source including readable templates/references/encoding, then probes
selected pdflatex --version and sibling kpsewhich for geometry,graphicx,amssymb,
verbatim,float,amsmath,hyperref .sty files. Require successful nonempty version
and each successful nonempty package lookup; failures name executable/package.
No render passes, output directory, driver, snapshot, log or build-record writes.
No source/environment/caller-cwd mutation. It is readiness, not a PDF claim.
The external selected tools are trusted version/package query executables;
read-only means Problemarium performs no writes, not an OS sandbox guarantee.

Reuse cancellation and owned process-group cleanup for every version/package
probe, including successful or failed direct exit with descendants and INT/TERM.
Both streams must drain while child runs so pipe capacity cannot hang check;
retain necessary diagnostics in memory, not source/output logs. Use read-only
held `/` as child cwd with the existing approved bind_child_cwd adapter, so probe
cwd never points at teaching inputs; parent cwd is unchanged. No new unsafe
site/helper executable/public spawn API. Reuse existing rendering errors/stage
and cancellation codes130/143; source/config errors retain their existing codes.
Keep exact adapter lint/lifetime/FD rules from accepted S1.

On macOS only, when a bare selected executable is absent from PATH, try the
same basename under /Library/TeX/texbin as a fallback. PATH candidates retain
precedence and explicit absolute/relative paths remain authoritative. Never
mutate process PATH, install/reexec, or canonicalize away pdflatex's basename.
Use the same resolver for check/build; kpsewhich must be beside selected TeX.
Do not add independent package lookup fallback that could mix distributions.

Recommended small shared library API (names/fields binding):
`pub fn check(config: &Config, cancel: &Cancellation)
 -> Result<CheckResult, ProblemariumError>`;
`CheckResult` owns public collection:String, source_root:PathBuf,
counts:BuildCounts, pdflatex:PathBuf, tex_version:String, packages:Vec<String>.
packages lists verified .sty names in the declared order. Counts use validated
inventory topic/problem totals and scripts+movies, as output::build already does.
No environment printing in library. CLI alone serializes/prints. New module may
be check.rs with #[forbid(unsafe_code)]. Reuse discover/validate and census
before/after probes to return E_SOURCE_CHANGED for observed concurrent input
changes; do not create a private snapshot merely for check.

JSON check uses schema_version1 and original flat result fields, operation
'check', outcome success/error, rendered:false, output:null, artifacts:[],
counts, diagnostic, retained_stage:null. On success add ready:true and
environment:{builder_version,compiler,pdflatex,tex_version,packages}; compiler
comes from existing BUILD_RUSTC_VERSION. On error ready:false and environment:null;
counts may be null until discovery succeeds. Errors after selected check retain
operation check, including malformed check arguments; preserve existing build
argument/error behavior and -- delimiter semantics. Any preparse operation
recognition is limited to result routing, never a replacement for Clap parsing.
Text success names actual tool/version, packages, counts and readiness. Keep
logs/diagnostics off JSON stdout; retain existing ExitCode/BrokenPipe behavior.
Other stdout failures must not falsely report 'published output' for check.

## Full-main implementation and comparison

Start with a coherent compile after wiring small interfaces; do not wait for
all docs/tests. Fix discovered full-corpus bugs generically in existing
collection/discovery/validation/latex/render/output modules, with a discriminating
regression. Do not patch teaching input or encode expected IDs/counts in product.
Any contract discrepancy comes to CDC with actual witness before changing policy.

Add a default real integration test (e.g. tests/main_book.rs) that extracts the
fc63 source and current Perl entrypoint/Bootstrap/Builder via git archive into
one disposable source, then invokes fresh Perl and actual Rust command with
new outputs and same selected pdflatex. Git/tar/Perl/Poppler are test tooling,
not binary runtime requirements. Keep the S1 PIN408 fixtures untouched.
Compare all213 ordered input semantic objects, every solution state, scoped
P/S keys and shared aliases, headings, driver bytes, full pdftotext -layout,
all geometry records and references; preserve every Perl field/value and name
allowed additive Rust fields (not blanket 'ignore differences'). Compare all40
exported destination/name/role/source/hash/bytes, actual copied files and driver
relative link actions. Derived population/page totals must agree between fresh
runs. No rendering skip/ignored acceptance test when required tools missing.

Source census must cover all selected trees and template paths bytes/modes/mtimes
before/after. Test generation into local builds on a disposable source copy,
also existing local output and competing-writer protections. The actual fresh
full book is a deliverable; retain PDF with Auxfiles plus inventories/geometry/
comparison/log summaries. Full raster comparison and visual review belong to
CDC; full-main cross-platform/relocated all-download UI composition remains S3.
S2 still runs all changed small-behavior regressions on Mac/native Linux.

## Files, guidance and proof

Permitted product paths: src/*.rs (new check.rs permitted), tests/*.rs,
tests/common/**, docs/CLI.md, docs/BUILDING.md, existing docs/skills/generate-pdf/**,
README.md, .github/workflows/ci.yml, .gitignore. Cargo manifests/lock/toolchain and
spawn.rs should remain unchanged absent a concrete CDC-reviewed necessity.
No changes to imported teaching/history/About/copyright/credit records or Perl
implementation beyond the completed main merge. Preserve all existing checks.
Docs lead with checkout-local PROB_OUTPUT="$PWD/builds/..." after cd to checkout;
external output remains supported. Explain Rust check, default TeX fallback,
read-only limits and compiled runtime independence; preserve corrected Perl
documentation without substituting its command spelling into Rust examples.

Applied Rust guidance (entrypoint already loaded; exact chapters required):
CLI-05 MUST/CLI-10 SHOULD (argument parsing sections) → Clap Check variant;
CLI-16 MUST/55 SHOULD/56 SHOULD (CLI error handling) →0/1/2/130/143 and
ordinary cleanup/pipe handling; CLI-27 MUST → JSON isolation;
CLI-31 MUST → existing presence adapter reused, not guideline sample merge;
CLI-34 SHOULD/35 MUST → actual CLI positive/negative/conflict/env/cwd tests.
Cached Clap4.6.10 derive_ref/augment_subcommands.rs source confirms enum derive;
std1.95 Command API and existing rustix group/Directory adapter stay as source-
checked in S1. Public API ownership/errors follow accepted concrete owned types.
Do not apply unrelated completions/manpage/runtime recommendations as scope.

Required gates: fmt; check all-targets; strict locked Clippy all-targets;
locked tests (including real fullmain and retained S1); RUSTDOCFLAGS=-Dwarnings
rustdoc/no-deps; release; authored diff whitespace. Run native Mac and Linux
for changed behavior (CDC owns independent Linux reproduction). Hosted CI is
source-authored only, no triggering. Include check positive/missing/bad/empty
version/package/tool, no-render/write census, large stdout/stderr query, CLI
conflicts/logging, config selection/anchors, INT/TERM+descendants, Mac minimal
PATH fallback and override priority. Include local-build positive and negative
physical symlink/dotdot/prefix/configured-input overlaps, existing/sentinel and
competing destination safety without weakening accepted retarget/source oracles.

## Return and acceptance

Append concise intake/commands/failures in artifacts/execution-log.md, use actual
commits and scoped source index. CC writes closing-report.md mapping every
ledger row and Bubble-up to the arc plus artifact inventory. CDC independently
checks candidate commit, full-main rendered differences/figures and changed
behavior, then writes cdc-verification.md and retrospective. Source commits
and useful small results go canonical; large temporary targets/PNG trees stay
task-owned temp with hashes/limits recorded. No new artifact bureaucracy.

Version1.0: follows accepted S1 and explicitly authorized current-main sync;
adds semantic readiness and local builds requirements before fullmain acceptance.

## Accepted result

All10 rows independently done at2e5ec83; see cdc-verification.md and
cdc-retrospective.md. No deferrals/no-ops or new Operator gate. Full-main
artifact is artifacts/cdc-2e5ec83/mac/consumer. S3 reader/native artifact
composition and existing Arc1/Duncan review remain their named owners.
