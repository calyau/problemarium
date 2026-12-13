# S3 iteration04 — Rust-only active documentation

assignment: arc01-main-book/slice03-portable-main/cc-prompt-iteration04.md
predecessor: cc-prompt-iteration03.md
issued: 2026-12-13
source: clean764e3bfdbc92365d9b5ad54727dec7f424436125, runtime9e5c263
reviewer: CDC /root/project03_cdc, selected gpt-6.1-sol High
implementer: existing CC /root/project03_cdc/cc_slice01, selected gpt-6-luna High

## Changed user direction and deliverable

Duncan explicitly directs a Rust-only 2.0 product: nothing written in Perl or
referencing it. Actual code deletion is conditionally authorized after BOTH
main and candidate-additions PDF parity, with original branches available for
reference. Main parity is verified; candidate parity remains open in future
Arc2. This assignment is immediate docs-only cleanup, NOT code/oracle/CI removal
or Arc2 implementation. The project plan now records the exact post-parity
fixture/coverage/CI/purge sequence (P3-21/22 open). No new permission gate was
added for the eventual authorized deletion, nor any David math-review condition.

This explicitly supersedes iteration01's separate guide/dual-workflow retention
and the exact-README-byte policy only where removing language-specific references
requires edit. Preserve confirmed people, teaching copyright/rights, original
notices' substance, teaching-correction facts and current scientific questions.
No new licensing conclusion. Earlier precise historical runs stay truthful in
prior branches/orphan planning, never rewritten as Rust-produced evidence.

Output: current README/docs/LLM/old README index with no language-specific names,
legacy command/file references or old-workflow crosslinks, even negative mentions
such as “does not require Perl”. Delete the separate guide and retired immutable
command/import records, not relocate them elsewhere in the current product tree.
No Runtime/CLI/config/default/dependency/unsafe/test/CI or teaching payload change.
No models/agents, Arc2/M2 execution, push/tag/PR/protected merge/publication.

## Required reading and intake

Use complete bounded reads/recover truncation. Append compact source identity,
loaded extents versus query coverage, and a contract readback to existing
artifacts/execution-log.md. Proceed under unchanged CDC/CC authority after
coherent intake, not another model/permission question.

Required-full: this prompt; current sibling slice-plan.md and ledger.md. Required
sections: planning AGENTS.md Arc1 execution authority, approved one-adapter scope,
and Rust-only product direction Dec13; project-plan.md Rust-only product direction
and Conditional retirement implementation boundary; design.md Rust-only retirement
transition; project ledger P3-20/21/22/A2/A3; arc-plan.md Dec13 policy checkpoint.
Superseded dual-workflow paragraphs are historical, not current instructions.

Required-full source764e: all12 docs to edit listed below and all4 docs to delete.
Read the current source/scientific question records docs/MATLAB.md and
provenance/HISTORICAL-ISSUES.md to preserve their meaning; neither needs an edit.
Required-data: inspect every Markdown file under docs plus README.md/old/README.md
for language names, code filename suffixes, retired-file links and any newly
introduced crosslink/anchor. Inspect complete results, not a sample. Use broad
case-insensitive searches plus semantic classification: “hyperlink” is not a
language reference. Final active Markdown must contain zero actual language/
legacy-file/command/old-guide references, not merely a new redirect.

Required-data source764e: read the existing retired-doc-witnesses.json in
artifacts/rust-only-transition; verify each deletion's original Git blob/SHA
against764e and the recorded protectedfc63 witness (guide exists only in2.0
history). Query all references to deleted paths before editing. Current .pl/.pm/
.t code, Rust oracle tests, CI, old payloads and raw import manifest/helper remain
unchanged now; no need to read/modify all old implementation for this doc pass.

Required-section of actual source: tests/common/mod.rs fixture/cli helpers,
all process-command sites in src plus tests/cli.rs and tests/output.rs; all
#[cfg(test)] module command sites. Confirm the new documented selectors are
actual Rust-only targets and what Git/tar/TeX/shell tools they use. Source APIs
and behavior stay9e; use actual executable help to verify unchanged commands.

Guidance already applied: Rust DC-08/14 (motivating executable examples/plain
prose), CLI-31 (actual config precedence); engineering-methods prompt intake/
Corrective iterations; project-management preservation/iteration and tracked
plan-change rules; work-verification Evidence During Correction Review and
testing Proportionate Proof. Skill root remains
/Users/oubiwann/Library/Application Support/ChatGPT-Profiles/personal/codex-home/skills.
Load any binding extent no longer reliably available. No new crate/API is used.

## File recipe and exact scope

Modify ONLY these12 paths:
README.md; docs/BUILDING.md; docs/CLI.md; docs/CONFIGURATION.md;
docs/MAINTENANCE.md; docs/PROJECT-HISTORY.md;
docs/skills/generate-pdf/SKILL.md; docs/skills/generate-pdf/setup.md;
docs/skills/generate-pdf/troubleshooting.md;
docs/provenance/CONTRIBUTORS.md; docs/provenance/SOURCE-NOTICES.md;
old/README.md.

Delete ONLY these4 Markdown documents:
docs/PERL.md; docs/provenance/IMPORT.md;
docs/changes/2026-11-04-editorial-corrections.md;
docs/changes/2026-11-05-diffeq1-corrections.md.
Their exact source witnesses are in the existing planning JSON. Do not copy,
rename or rewrite their old command/evidence bodies into another product file.
Do not delete raw manifest/helper, actual .pl/.pm/.t, CI or old manual/code files.
The16-path allowlist is exhaustive; source changes beyond it require a concrete
finding before they land. Source/index/local commit belong to CC, planning to CDC.

1. README: remove separate-guide link, legacy replacement/import operational
   bullet, old-workflow labels in candidate directory/output explanations, and
   language-specific license filename examples. Keep About/history separation,
   the exact confirmed contributor/copyright body and all people. License keeps
   the MIT-file statement PLUS original notices/acknowledgements/separate terms;
   remove the filename examples only, do not assert MIT overrides those terms.
   Keep books/staged description exactly “Templates and saved PDF/driver/inventory
   for candidate additions to the main collection.” Candidate input exists, but
   current Rust still supports main only. Do not imply candidate generation works.
   Preserve working Rust quickstart, PROB_OUTPUT/PROB_BIN and no fake release.
2. BUILDING/CLI/CONFIGURATION: remove dual-workflow sections/links and all language
   names, including negative runtime claims. State supported main-only capability
   and candidate/alternate-layout boundary plainly. Keep actual checked/rendered/
   generate-only/JSON/config/retained-stage/source/no-overwrite contracts and
   literal download grammar. Current main TeX paths remain; no new feature claim.
3. SKILL/setup/troubleshooting: Rust-only workflow and positive prerequisites;
   no fallback to old builders/manuals. Runtime uses selected TeX tools when
   rendering/checking; source build uses pinnedRust/Cargo. Do not list an old
   interpreter even as “not required”. Keep expected diagnostics and reader limits.
   Replace full cargo test development advice with the truthful LIMITED command:
   cargo test --locked --lib --test cli --test output
   Document Git/tar for pinned source fixtures and selected TeX/standard process
   tools as actually needed. Say these targets are NOT complete migration
   acceptance: additional reference-comparison coverage is being converted to
   preserved fixtures and remains a separately tracked acceptance requirement.
   Do not advertise cargo test/all-target tests as currently interpreter-free.
   Complete current migration commands/dependencies remain truthful in planning.
4. MAINTENANCE: retire the legacy command manual. A short current page explains
   current Rust build/check are read-only with respect to teaching inputs; source
   writing/problem/topic maintenance is not yet implemented. No Rust replacements,
   writer stubs or invented commands. Link current build/CLI/scientific/source-
   question records as useful; no current import/replacement instructions.
5. PROJECT-HISTORY: truthful language-neutral history, not a story that Rust
   authored1.0/1.1. Earlier archive publishing tools/attribution and teaching roots
   remain historical facts; Rust is the unreleased2.0 main/check/generate-only
   milestone. Remove active links to retired command/import records and raw
   legacy tooling. Keep teaching correction facts: two higher-order statements'
   first-derivative coefficient; DiffEq2/3 equation titles; DiffEq2 part labels,
   0.1s annotation and explicitly absent answer; DiffEq1 missing plus and correct
   diffplot1sol.m name. Detailed dated proof stays in historical commits/planning.
   Keep current MATLAB and unresolved source-question/notice links. Do not imply
   David personally performed the maintenance or all mathematics was certified.
6. CONTRIBUTORS: make a truthful current summary of confirmed people, Hatton/
   Hatten mapping, original source-credit and reconstructed-history boundaries.
   Remove old language-specific filename tables/launcher references and import
   helper links; detailed original witnesses remain in historical versions. Do
   not relabel old tools Rust-authored or invent file authorship/contact evidence.
7. SOURCE-NOTICES: replace language-specific filenames/crosslinks with generic
   historical-tool identification only. Preserve the Rainer notice's public-domain
   wording/conditions concerning commercial use/resale/source availability as
   distinct from repository MIT, WITHOUT a new legal conclusion. Preserve exact
   source-register labels, ActivLab citation distinctions and owner-disposition
   scope. People/rights are not discarded to satisfy a text scan.
8. old/README: it is an actively linked index, so remove “Fresh Perl outputs...”
   and any current old-tool command guidance. Keep the truthful move map and
   historical saved-workspace path semantics. Main Rust support is current;
   books/staged names candidate additions, not a delivered second Rust workflow.
   Do not delete any unique old teaching payload or manual/code this turn.

Local discretion: language-neutral headings/prose and how repeated old links are
centralized/removed. No API/lifecycle/resource change applies. No new permanent
checker or artifact tree; use existing tools/log and a compact real output only
when it resolves a concrete proof need.

## Checks, commit and return

- Review exact16-path diff; preserve all actual implementation/tests/CI/raw
  metadata/manual/code payloads and all teaching bytes/modes/mtimes. Verify
  retired docs match the preserved witness identities; no history rewrite.
- Scan the ENTIRE active Markdown population and all links/anchors/reference
  definitions after deletions, not only touched lines. Zero actual language/
  old-code filenames/commands/guide links. Report raw manifest/helper/tests/CI/
  old payload residuals separately as conditionally retained, not “tree is clean”.
- Confirm all contributor names/copyright body exact and license paragraph differs
  only by permitted reference removal; SOURCE-NOTICES terms/facts preserved.
  Crosscheck historical teaching summary against original records, not guesswork.
- Execute the newly documented limited Rust command (all actual selected tests,
  zero failed/ignored), actual check/help and a simple existing generate-only
  invocation if its text changed. Inspect process sites/option syntax. A private
  PATH-first failing interpreter sentinel may supplement the source check; it is
  not a production hook or physical absence claim. Do not run old commands in
  userdocs or silently treat these limited targets as full parity acceptance.
- Retain existing runtime9e Mac63/Linux65 and full683/native/80UI/default/grammar
  evidence under correction-review rules: no runtime/default/teaching/engine
  change. Do not repeat the full matrix/Octave/all-page/browser proof for prose.
  The existing Rust quickstart command body can retain its actual point-of-use
  proof if unchanged; otherwise exercise the changed command as appropriate.

Commit the exact16 source paths only, after coherent checks. No blanket add,
no source/runtime/.github edits, no remote action or saved-book replacement.
Append intake/commands/denominators/results to existing execution-log.md and an
iteration04 proposed S3-07/DOD/A1-07/08/bubble-up to closing-report.md, with no
planning stage/commit. Return source SHA, clean status, actual selected checks,
scan scope, preserved people/rights/history and conditional residuals. Stop
source mutations for independent CDC verification.

## CDC readiness

Live764e/ee749fc and protectedfc63 are verified. Current active docs, notices,
scientific/source questions, retired records, crosslinks, source/process test
sites and CI were inspected. Exact retired witnesses have pinned Git/hash
identity. The source informed16-path recipe separates current docs from frozen
oracles and conditional retirement, preserving positive Rust instructions and
historical meaning. The explicit new user direction resolves the earlier policy
conflict; no routine decision/model/permission question remains. New operational
selectors have meaningful executable oracles and disclosed limited scope; no
false whole-suite/interpreter-free or completed staged/parity claim is allowed.
