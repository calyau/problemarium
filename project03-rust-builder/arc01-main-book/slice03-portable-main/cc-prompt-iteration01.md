# S3 iteration01 — Rust-first product documentation correction

assignment: arc01-main-book/slice03-portable-main/cc-prompt-iteration01.md
predecessor: cc-prompt.md (accepted evidence-only consumer assignment)
issued: 2026-12-12
reviewer: CDC /root/project03_cdc, gpt-6.1-sol High
implementer: existing CC /root/project03_cdc/cc_slice01, gpt-6-luna High
source: release/2.0.x, clean2e5ec8302601301f284b063b1b8bdd6da52399bb
reference: fc63ef9fc03a65a6cf740666341f5c5db5be926f

## Outcome, authority and unresolved rows

Execute this docs implementation correction and return a scoped source commit
for independent CDC review. Duncan explicitly requested reworking the docs for
the new software after reviewing Arc1. This reopens S3-07/S3-DOD's documentation
portion and A1-07; it does not invalidate accepted runtime/native/UI evidence.
No new arc/feature or source-content change. Existing Arc Duncan gate remains
pending. Same exact selected models/roles; no new agents/model question.

The product entry path currently teaches Perl: README clones1.1/installsPerl/
runsArchive.pl; BUILDING and the generation skill/setup/troubleshooting largely
repeat it. CLI opens with slice/pin mechanics and mixes comparison dependencies
into setup. Actual src/main.rs exposes build/check and isolated schema1 JSON;
config/default.toml provides only main. PROJECT-HISTORY still calls Rust planned.
MAINTENANCE's replacement/import tools are real and remain separate Perl/Python
commands. These are concrete documentation gaps, not an unknown product defect.

Source worktree /Users/oubiwann/lab/calyau/problemarium/.worktrees/release-2.0.x.
Planning worktree /Users/oubiwann/lab/calyau/problemarium/.worktrees/planning.
CC exclusively owns source edits/index/commit; CDC planning and independent
review. Protect all unrelated dirty/untracked Project1/2 planning artifacts.
No runtime/config-default/lockfile/toolchain/CI change, teaching bytes/modes/
mtime, saved books, assets, old/, or revision-pinned correction/provenance edit.
No push/tag/PR/merge/publication, Arc2/M2, dependency or unsafe expansion.

## Required reading and intake

Read bounded outputs completely, recovering truncation. In the existing
artifacts/execution-log.md append a compact intake: source/assignment identity,
text extents vs query coverage, contract readback and changed scope. No new
receipt bureaucracy. Proceed after coherent intake under current authority.

1. Required-full: this prompt, sibling slice-plan.md and ledger.md at the
   forthcoming planning handoff commit; planning AGENTS.md (current authority).
2. Required-section: project-plan.md sections Outcome, Documentation and
   repository integration, Arc1 docs correction checkpoint; arc-plan.md final
   docs correction checkpoint. Earlier accepted runtime contracts remain frozen;
   parent future-arc packaging/configuration plans do not authorize features.
3. Required-full source2e5: README.md; docs/BUILDING.md, CLI.md, MAINTENANCE.md,
   PROJECT-HISTORY.md; docs/skills/generate-pdf/{SKILL.md,setup.md,troubleshooting.md}.
   Read the actual text rather than headings/grep. Other docs are unchanged;
   inspect links and inherited meaning when connecting to them.
4. Required-full source2e5: config/default.toml, src/main.rs, src/config.rs,
   src/error.rs; execute actual --help/build --help/check --help. src/lib.rs,
   check.rs/output.rs/discovery.rs/collection.rs are conditional sections if a
   reference claim needs details beyond those files; load before asserting it.
5. Required-section of installed rust-guidelines guides/13-documentation.md:
   complete DC-08 (motivating examples), DC-14 (plain prose); complete CLI-31 in
   guides/14-cli-tools/05-configuration.md (precedence). Root:
   /Users/oubiwann/Library/Application Support/ChatGPT-Profiles/personal/codex-home/skills/rust-guidelines/.
   Entrypoint SKILL.md and CLI guides README already apply; reload any needed
   contract not reliably available. These guide doc clarity, not runtime edits.
6. Required-section engineering-methods guides/07-implementation-prompt-authoring.md
   Required reading and CC intake, Corrective iterations; project-management
   guides/02-canonical-planning-worktree.md Slice iteration filenames and preservation,
   guides/03-planning-top-down.md Issuing and executing an iteration. Same skills
   parent directory. Prior prompts/accepted proof are reference-only provenance;
   do not reinterpret them as an instruction to rerun full matrices.

## Binding product design and recommended file recipe

1. README.md: retain collection-focused About and its history link. Preserve
   EXACT Copyright and credits section through the License heading, all source
   notices and license wording. Lead use with unreleased Rust main-book builder,
   available in the supplied local2.0 source checkout; no fictitious published
   release, remote2.0 clone, cargo install/download binary URL. Minimal source
   quickstart: cd /path/to/problemarium; cargo build --locked --release;
   ./target/release/problemarium check --source-root "$PWD"; choose new
   PROB_OUTPUT="$PWD/builds/main-$(date +%Y%m%d-%H%M%S)"; build --output;
   show PDF and adjacent Auxfiles path. Run each step after success. Mention
   compiled runtime vs source build prerequisites and link setup/details.
   Keep beginner route free of source pins/slice/review mechanics. Preserve
   educational repository layout/saved-book interpretation and history links.
2. docs/BUILDING.md: Rust-first book lifecycle and artifacts: read-only check,
   real render, generate-only honest noPDF, new physical source/builds child or
   external output, no overwrite, symlink/input census/retained evidence, private
   snapshot (do NOT inherit Perl source symlink claim for Rust), inventory path
   bases, source vs saved historical workspace records, absent/placeholder/
   nonempty solution semantics, stableIDs and alias ambiguity, figure fit,
   portable PDF+40downloads and tested PDF.js docBaseUrl/loopback limits.
   Existing useful explanations must survive. Link separately labelled Perl
   guide. Supported Rust scope is main only on Mac/Linux; no Windows promise.
3. docs/CLI.md: product reference first, all actual flags/defaults/anchors and
   path bases, build/check differences, JSON schema1 envelope fields/nullability
   and stream discipline, exits0/1/2/130/143, help/version plain evenJSON,
   BrokenPipe behavior, no accidental plan-process narrative in intro. Include
   useful text and JSON examples. Link config and diagnostic guide.
4. docs/CONFIGURATION.md (new): actual complete supported schema/default field
   reference linked to config/default.toml. Layer precedence embedded -> optional
   source-root/problemarium.toml -> explicit --config (callerCWD) -> FOUR supported
   PROBLEMARIUM_* vars -> explicit --pdflatex. Tables merge recursively; scalars
   and arrays replace. False overrides by presence; unknown keys/env names,
   invalidregex/captures/types/encoding/passes fail. No generic arbitrary-env or
   XDG/autoinstall promise. PROB_OUTPUT is only shell variable passed as --output.
   Cover every collections.main field/topic_display, render/output/logging,
   six required named captures and template/download capture differences,
   relative/no-parent-traversal paths, windows-1252 only, first existing complete
   template directory/no mixing/fallback only absent/symlink ancestor guard,
   supported logger values/booleans, output pattern braces escaping. Explain
   selected configkey main differs identity_namespace Problems. Full schema is
   present for future profiles, but staged/substantially alternate-layout parity
   remains future work; don't advertise it as supported. Provide a valid small
   overlay using render.passes=3/logging.level="warn" and invocation with explicit
   --config. Do not change defaults to make examples work.
5. docs/skills/generate-pdf/setup.md: three distinct prerequisite routes:
   source build (pinnedRust/Cargo1.95), compiled runtime (TeX+adjacentkpsewhich,
   seven packages for check/render; noTeX generate-only), development comparison
   (Git/tar/Perl/Poppler plus archived408/fc63 objects). No Perl install in ordinary
   Rust runtime path; no pretend release availability. Reuse installedTeX; show
   actual tool checks/macOS bare-name fallback PATHfirst /Library/TeX/texbin;
   explicit path authoritative. Link official installation docs rather than
   invent unverified current package-manager commands; if retaining/adding such
   commands, verify them against official primary sources/local CLI. Reference
   dev tests truthfully, including checkout history prerequisite; no full suite
   rerun needed for this docs-only correction.
6. docs/skills/generate-pdf/SKILL.md: Rust-first practical LLM workflow/source
   selection/readiness/main render/verification/handoff, no slice/pin narrative
   in product path. Use PROB_OUTPUT consistently, preserve user source edits,
   fresh outputs, reported actual checks/limits. Distinguish compiled command
   from Cargo wrapper, missingTeX generate-only vs actualPDFrequest, check creates
   no workspace, final result envelope/artifact hashes/logs and sharing. Link
   Perl guide for explicit staged/1.1 requests. No Rust staged/list/status/writer
   claim and no automatic installation/saved-book replacement/remote action.
7. docs/skills/generate-pdf/troubleshooting.md: concrete Rust symptom/code/action
   guide for all actual ErrorCode variants, diagnostics stage/path/cause/retained
   stage/path_bytes_hex and TeX firsterror logs. E_CONFIG unknownenv/profile/
   precedence, E_INPUT exactcase/symlink/templatecomplete, E_ENCODING supported
   text/path boundaries, E_SOURCE_CHANGED fresh stable source retry, E_RENDER
   missingtool/package/nonzero/finalrefs, E_OUTPUT_EXISTS new path including
   races, E_PUBLICATION_UNSUPPORTED supportednative backend, E_CANCELLED130/143
   noartifact realretainedlogs, E_IO/E_LOGGING/E_ARGUMENT actions. Explain failure
   beforestaging can havenoretainedstage; never inferpublicationfromexistence
   aftererror. Retain useful PDF/inventory/viewer diagnosis and separate Perl link.
8. docs/PERL.md (new): coherent labelled maintained1.1 main/staged/reference route
   consolidating useful displaced Perl instructions: actual Archive.pl/New.pl
   --check/build/generate-only/options/Perl5.44 bootstrap/knownpublicationrace,
   source symlink rebuild limitation, relative paths/fresh output/PROB_OUTPUT,
   officialsetupreferences, comparison-only relation toRust. Do not silently
   erase supported staged capability or suggest it was ported. Local Perl
   commands only for explicit Perl workflow; no need to rerun expensive PerlPDF
   for docs-only relocation; verify wrappers --help/source existing API safely.
9. docs/MAINTENANCE.md: label retained replacement/import tooling explicitly
   Perl/Python separate from current Rust build-only CLI; preserve its real
   dryrun/apply/recovery commands/semantics. docs/PROJECT-HISTORY.md: replace
   planned-onlyRust milestone with implementedunreleased main/check/generate-only
   and pending configuredcollections/packaging/maintenance; preserve historical
   dated records, attribution and About/history separation. Other MATLAB,
   provenance, changes records and old/ remain byte-for-byte unchanged.

Local discretion: product headings, wording, which repeated prose to centralize
with reliable links, exact diagnostic/example formatting. Bindings above settle
scope/claims; report actual contradictions before product edits outside it.
No new API/resources/performance changes apply to this docs-only task.

## Verification, allowed commit and return

Use existing executable/fixtures/tools; no new permanent test framework. Retain
compact commands/results in existing execution-log.md (artifacts/docs-iteration01
only if a useful real output needs persistence). Required proof:

- Actual CLI help matches every option/default; configuration table covers every
  default key and actual validators. Parse and execute the supplied overlay.
- Run the new source-build command, check and generate-only with missingTeX;
  run real fullmain render via the documented Rust path to a NEW task-owned
  output, inspect rendered flag/PDF/artifacts/counts/sourcecensus/status. Prior
  213/20/40 and683 pages are contextual expected current population, not a
  hardcoded runtime invariant. No full58/60matrix/80UI rerun for unchangedcode.
- Exercise useful documented error examples (existingoutput, invalidconfig,
  missingrenderer/check), parse realJSON/codes and preserve expected exits.
- Check local Markdown paths AND anchors across README/docs/old README including
  links moved between docs, plus all newly added references. Account for reference
  style/anglebrackets/code fences. Preserve existing evidence not recode it.
- Compare exact README credit+License slice with2e; verify allowed diff is only
  named docs and no runtime/default/teaching/provenance/old/CI changes. Avoid
  mechanical claims from a search-only absence check; actualworkflow must pass.

Source allowlist (stage these explicit files only): README.md, docs/BUILDING.md,
CLI.md, CONFIGURATION.md, PERL.md, MAINTENANCE.md, PROJECT-HISTORY.md,
docs/skills/generate-pdf/SKILL.md, setup.md, troubleshooting.md (last two in that
same generate-pdf directory). No docs blanket add. Commit after coherent checks
with a product-focused message, then return commit, source status, changed-path
list and actual command outcomes. Stop source mutations for independent CDC.

Planning: append intake/commands/results to existing artifacts/execution-log.md;
append iteration01 proposed row/bubble-up section to existing closing-report.md.
Do not stage/commit planning files; CDC serializes that commit. Preserve all
prior accepted records, prompts and consumer bytes; do not regenerate/replace
S3 durable deliveries for docs-only work. Map S3-07/DOD and A1-07 explicitly;
report no guessed results and no falsely attributed inherited proof.

## CDC author readiness

ActualREADME/build/CLI/skill/setup/troubleshooting/maintenance/history, full
src/main/config/error/defaults and executedhelp were inspected at2e5. Root's
assessment was confirmed against source. DC-08 motivates usable testedexamples;
DC-14 keeps entry guidance plain; CLI-31 requires exactprecedence, applied from
actualpresence-based overlay ratherthan genericcrate assumptions. This recipe
preserves runtime/resources/lifecycle and useful Perl guidance while changing
only doc entry/organization. Rejected quick redirect leaves users onPerl;
rejected broad featurearc inventsscope; rejected fakebinarydownloads misstates
availability. Real documentedexecution and semanticreadback discriminate them.
No design/prerequisite ambiguity remains before dispatch.
