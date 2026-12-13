# CC implementation — Arc2 Slice1 candidate book

Issued: 2026-12-13
Assignment: arc02-configured-collections/slice01-candidate-book/cc-prompt.md
Predecessor: none in this slice; accepted Arc1 docs6383dfb/runtime9e.
Reviewer: CDC /root/project03_cdc, OpenAI gpt-6.1-sol High.
Implementer: existing CC /root/project03_cdc/cc_slice01, OpenAI gpt-6-luna High.
No substitution/model question/new agent. Execute implementation, not another
readiness-only return. Existing Autonomous authority covers Arc2 corrections,
local commits and closure; final higher-scale composition judgment stays Duncan's.

## Outcome, baseline and ownership

Make staged check/build/generate-only work through the same library/CLI pipeline
without a user config. Render the actual candidate addition at
archivenew/ArchiveNew.pdf and compare it against a fresh immutablefc63 reference
on Mac/native strict Linux. Keep main unchanged and teach both current Rust
workflows. Read slice-plan/ledger: all8C1rows are binding and start open.

Source worktree /Users/oubiwann/lab/calyau/problemarium/.worktrees/release-2.0.x,
branch release/2.0.x, clean baseline6383dfbe942868a73f33643fa026afe98a95c7bc.
Planning worktree .worktrees/planning, orphanplanning. CDC owns its index and
commit; you may append only this slice's artifacts/execution-log.md and final
closing-report.md. No stage/commit planning. Exact source file allowlist:

- config/default.toml
- config/staged.toml (new embedded profile)
- src/config.rs
- src/discovery.rs
- tests/candidate.rs (new integration target)
- README.md
- docs/BUILDING.md
- docs/CLI.md
- docs/CONFIGURATION.md
- docs/PROJECT-HISTORY.md
- docs/skills/generate-pdf/SKILL.md
- docs/skills/generate-pdf/setup.md
- docs/skills/generate-pdf/troubleshooting.md

No blanket add or changes outside these13paths. New data examples can stay in
these guides/test-local fixtures. If an indispensable additional consumer needs
repair, report source evidence before mutation. Existing all-target CI already
runs the new target on both OS; no CI edit is required now. No dependency/lock/
public API or unsafe change. No teaching/saved-book/header edits, historical
code/oracle deletion, fixture migration, Arc3/M2/remote actions in this slice.
Protected main/release1.1fc63 and unrelated Project1/2 artifacts stay untouched.

## Required-reading manifest and intake

Skills root (resolvable local path):
/Users/oubiwann/Library/Application Support/ChatGPT-Profiles/personal/codex-home/skills
Read completely within each declared extent; recover tool truncation. Record
actual loaded text ranges separately from whole-population data queries in
artifacts/execution-log.md, with a concise source-cited contract readback BEFORE
dependent edits. Confirm active assignment and source/index ownership first.
Do not reinterpret a required-full file as a grep/summary. Existing identical
skill text genuinely retained in your context may be cited with its original
read extent; if unavailable after recovery, reload it. No receipt-only stop once
preflight is coherent; proceed under the user's existing authority.

1. Required-full: this prompt, slice-plan.md, ledger.md and parent arc-plan.md/
   ledger.md at the committed issuance state; applicable planning AGENTS.md,
   especially current Dec13 Arc1 acceptance/Arc2 authority. Superseded history is
   history, not a renewed no-Arc2/model/permission gate.
2. Required-section: project-plan.md Outcome/ConfirmedScope/SourceLayout/
   ProposedArchitecture/Milestones/ArcRoadmap/DoD/DocsIntegration and current
   Dec13 Rust-only direction/ConditionalRetirement/Arc2 authority. Project
   ledger: complete26row table. design.md RuntimeShape, InventoryAndDomain,
   ConfigurationContract including CurrentDefaults, Initial CLI and output proposal, Generation and rendering compatibility,
   Filesystem and publication guarantees, Rust craftsmanship and verification
   and Repository and documentation integration sections; M2 refinements are reference-only,
   with no source-writing/stub scope. Read exact section bounds from headings.
3. Required-full skill entrypoints: collaboration-framework/SKILL.md,
   project-management/guides/README.md, rust-guidelines/SKILL.md,
   work-verification/SKILL.md, testing/SKILL.md. Required-section: engineering-
   methods/guides/01-engineering-methodology.md RolesAndSharedInvariants,
   TwoContributor, AutonomousMode; 07-implementation-prompt-authoring.md
   RequiredReadingAndCCIntake/Readiness. Required-full PM guides01scales,
   02canonical,03planning,04closing,05closing,06confirmation (established layout
   and explicit authority already resolved). Required-full work-verification
   guides01ledger/03closure/05independent; testing01discipline/03gates.
4. Required-section Rust: guides/11-anti-patterns.md AP-09/AP-25 plus full
   summary/reminders; guides/14-cli-tools/05-configuration.md CLI-31 completely.
   Apply critical ownership/typed error/unsafe boundaries from entrypoint. No
   need new domain/dependency selections. Confyg sample merges that discard
   false/zero/empty are unsuitable here: preserve our presence-based adapter.
5. Required-full source: config/default.toml, src/config.rs, src/collection.rs,
   src/validation.rs, tests/common/mod.rs, new target when authored, all eight
   allowlisted current Markdown documents. Required-section src/discovery.rs
   discover_inner/discover_problem/capture_values/expand_template/interpolate/
   capture plus SourceAccess/file guards used by them; src/main.rs CLI and
   run/config request constructors; src/check.rs full; src/latex.rs full;
   src/output.rs build_after_discovery/validate_output_layout/config-record
   consumers. Tests/build.rs complete helper definitions and full current-main
   real-TeX comparator/template-selection tests; tests/cli.rs current readiness/
   selected-key-vs-namespace/lifecycle guards. Read remaining callers if editing
   their contract; do not alter held descriptor or process/publication modules.
6. Required-full reference: ArchiveNew.pl, Builder.pm _dirs/_display/_idcheck/
   _stem/_scan_collection/_driver/run definitions and their needed helper
   semantics; books/staged/ArchiveNewHeader.tex/nosolution.tex, complete actual
   ProblemsNew/New/014-R13 text files. Required-data: enumerate EVERY candidate
   file, exact filenames/bytes/modes/mtimes/hash, all inventory states/refs/
   figure/download roles in fresh reference; inspect current/full-main baseline
   and source witnesses. No existing saved PDF alone is Rust acceptance.
7. Required-source API query: pinned regex1.12.3 Captures::name/as_str semantics
   in local Cargo registry; existing config layer_from_str/overlay/Confyg
   patterns. No new API/dependency is needed. Conditional: further Rust chapter
   only when changed concern needs it; don't touch unsafe/concurrency as a side
   effect. Reference-only original2e consumer proof; don't edit/relabel it.

## Resolved design and recipe

Binding: same public ConfigRequest/load→discover→validate→build/check APIs,
error envelope/exits and source/snapshot/publication/cancellation guarantees.
Only add profile configuration and a narrow private policy field. Paths and
reference namespaces remain separate. Recommended implementation:

1. src/config.rs: add EMBEDDED_STAGED include_str!(../config/staged.toml).
   Immediately after parsing embedded common defaults, if request.collection is
   exactly staged, recursively overlay the staged embedded TOML using existing
   layer_from_str/overlay. Only THEN load archive-root optionalfile, explicit
   file, declaredenv and explicitCLI layers in existing order. No runtime path
   lookup of the shipped profile, no extra configuration file requirement.
   Selecting namespace/root ProblemsNew does NOT select this profile; only key
   staged does. Main embedded layer/defaults are unchanged except new flag.
   Arbitrary configured collections retain existing explicit-config behavior.
2. Add collection.validate_order_identifiers: bool with serde default true for
   old external profiles, explicittrue in config/default.toml main. Staged is
   false. Preserve unknown-field rejection and explicitfalse overlay, including
   optional/explicit user reenabling true. for_snapshot clones the effective
   policy and selected paths; don't reconstruct it from collection names.
3. config/staged.toml declares complete candidate collection settings equivalent
   to main file/encoding/role rules, with root/namespace ProblemsNew;
   template_dirs=[books/staged,archivenew], header ArchiveNewHeader.tex,
   placeholder nosolution.tex, topic_display.remove_order_prefix=false and
   hyphens_to_spaces=true. Output book_dir archivenew,
   driver archivenew/ArchiveNew.tex, pdf archivenew/ArchiveNew.pdf,
   inventory inventory.json, downloads
   archivenew/Auxfiles/{topic}/{problem}/{filename},
   geometry archivenew/figure-geometry.tsv, snapshot_root ProblemsNew.
   This overlay is lower precedence than every user layer, including output.
4. Default staged directory pattern (one TOML literal string):

   ^(?P<topic>(?P<topic_order>)(?P<topic_name>[^/]+))/(?P<problem>(?P<problem_order>(?:[0-9][^/]{0,3})?)(?P<stem>[^/]*))$

   Existing named captures remain present; empty orders are intentional. For
   numeric-leading problems, the historical stem removes the first4characters
   (or all available characters if shorter); other names retain the whole name.
   topic_order empty, topic_name wholepathcomponent; stage order capture is the
   consumed prefix, not a numeric sort key. Byte-lexical sort already matches
   the reference. Main pattern/meaning stays unchanged.
   CDC actually compiled a disposable pinned-regex probe: New/014-R13→R13,
   New/Alpha→Alpha, New/014-Another→Another, Other-Topic/9abcThing→Thing,
   New/1→empty; all order captures are present. This is design evidence only,
   not the product implementation or its acceptance. Preserve safe filename
   interpolation and malformed/missing input diagnostics.
5. src/discovery.rs discover_inner: guard only duplicate topic_order and
   problem_order validation with the effective named policy. Do not bypass
   topic/path agreement, empty topic rejection, logical ID checks, symlink/file/
   encoding/reference/figure safety or deterministic ordering. No hard-coded
   collection branches here. Snapshot discovery consumes the same settings.
   No change to latex/output required for default candidate header/snapshot
   alignment. Fully alternative TeX paths remain for slice02, clearly open.
6. tests/candidate.rs: use public library/CLI and existing common helpers; small
   local archived-reference/Poppler utilities may mirror build.rs. No production
   hooks or general new harness. Archive immutablefc63 with actionable missing
   Git/TeX/tool errors, compare fresh candidate and exact Rust candidate on same
   engine. Use task-owned output outside source, complete source census.
   Required equality: ordered input compatibility fields/topic/stem/title/
   solution state/figure/reference aliases, allattachments/roles/names/hashes,
   driver bytes, geometry records, extracted full PDF text, page counts and
   actual URI actions; derive baseline, expected current1/1/0 and6pages. Candidate
   has one figure, placeholder solution; never invent absent/mathematical answers.
7. Add discriminating synthetic candidates, copied/modified ONLY in disposable
   fixtures: unprefixed topic/problem, hyphen display, numeric-leading and short
   stem cases, sameprefix distinct paths accepted, lexical opposing names,
   absent/placeholder/nonempty solutions, cross-topic stable/unique/ambiguous
   aliases, problem/solution scripts/movie roles and exact exportedbytes. Main
   duplicate numeric IDs must still reject. Test profilefalse/defaulttrue and
   usertrue; selectedkey versus namespace; output overlay precedence and unknown/
   disabled selection. Include no-write check and no-TeX generate-only/noPDF.
8. Candidate template current preference + absence-only fallback and no mixing,
   existing incomplete/header/placeholder/books-ancestor symlinks reject with
   no publication. Preserve all current failure/cancel/source/race/retarget
   tests unchanged. Full real main/408 regressions run because shared config/
   discovery changed. If a new finding invalidates prior guarantees, report it
   and repair the causal boundary within this contract, not a weaker test.
9. Update allowlisted active Rust docs to both current collections, staged
   commands/default output/settings/profile-before-user precedence and named
   validation flag. Keep beginner main quickstart useful, exact creditbody and
   separate notices/rights, About/history, candidate-additions-to-main wording,
   PROB_OUTPUT and current no-release qualification. No language-specific legacy
   references/negative mentions or claims of alternate layouts/retirement. Keep
   selected development command explicitly limited; if candidate target needs
   additional prerequisites, document them truthfully rather than hiding it in
   the focused selector. Do not publish or fabricate binary install commands.

Local discretion: helper names, test organization and concise doc layout within
these paths, preserving all observable decisions. No new API/lifecycle/fallback
policy or scope may be selected silently.

## Gates, evidence and return

Use Rust1.95 locked toolchain/deps. Existing native CI selects cargo test all.
Run cargo fmt --all -- --check; cargo check --locked --all-targets;
cargo clippy --locked --all-targets -- -D warnings;
RUSTDOCFLAGS='-D warnings' cargo doc --locked --no-deps;
cargo test --locked; cargo build --locked --release.
Run focused candidate tests early once coherent; don't wait for docs to compile.
Then full Mac/nativeLinux gates, actual same-engine comparison. Linux gates
image problemarium/p3-rust-tex:1.95.0-bookworm-gates immutable digest
d9f8e1e8df6af46453ebb95cb2762dcf45106dd4606b6a2def06c97ad4b219d0.
Verify availability; copy source into container-owned/tmp/volume, UID1000,
case-sensitive, networknone with task-owned target; host bind target/fixtures
are not native evidence. Git objects must resolve for existing oracles; compiler
runtime binary remains Git-free. Coordinate Docker ownership, don't stop engine.

Keep commands/exits/denominators/failures/readback in existing slice execution
log, concise substantive checkpoints to CDC. Preserve actual output paths/hash
identities needed by reviewer. No fake skipped green when substrate fails;
report exact blocker. Candidate full PDF plus selected rendered-page review is
required now; final bothbook/allactions reader proof belongs finalArc slice.
No autoaction on protectedrefs/push/CI is authorized. Check diff/allowlist/source
census and commit exact source paths locally once final gates pass, before long
report expansion. Stop source mutation after candidatecommit.

Return exact sourceSHA/cleanstate, actual versions/counts, every C1row proposed
status/evidence, readback and affected code quality review, temporary/durable
artifact inventory and Bubble-up to Arc2 (delivered scope, findings, silent-drop
comparison). Write closing-report.md only when returning actual work. CDC will
independently inspect/reproduce, accept or issue immutable numbered corrections.
