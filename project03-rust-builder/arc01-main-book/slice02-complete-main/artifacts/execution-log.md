# Slice2 execution log

CDC preflight2026-12-12: S1 explicitly accepted and closed (planningfa83a33).
Main/release1.1 fc63ef9; local source merge699c8cd clean with parents f064d56,
fc63ef9. CDC owns planning/design/independent verification; same CC owns product.
update_running_summary/create_worktree unavailable; existing worktrees reused.
User-authorized current-main semantic sync is reflected in the slice plan;
exact one adapter remains the only unsafe boundary. No unresolved design gate.

CDC source/guidance investigation is summarized precisely in slice-plan.md;
complete prompt-authoring and closing rules were refreshed; exact Rust CLI
rules and cached Clap derive example were loaded. S1 reusable safety APIs remain
source-checked. New API uses existing primitives, no dependency change.
Fresh immutable fc63 Perl reference: /private/tmp/problemarium-p3-s2-reference-c_y23etv,
20topics/213problems/40exports,1927 sourcefiles unchanged bytes/modes/mtimes;
reference.json/source-census.json record commands and observed result. This is
reference preparation, not Rust acceptance. CC must complete manifest/readback
and record exact first compile and fullmain result here.

## CC intake and first compiler checkpoint

I read the issued `cc-prompt.md` (98 lines), the complete `slice-plan.md` (192 lines), all 10 ledger rows, and the required project/arc/design contract sections listed by the prompt. I also read `planning/AGENTS.md` and the specified collaboration-framework, project-management, engineering-methods, work-verification, testing, and Rust CLI guidance sections. S1-DOD was accepted by Duncan and closed at planning `fa83a33`; this S2 task starts from the clean source merge `699c8cd` on `release/2.0.x`, with main `fc63ef9` and accepted S1 parent `f064d56`. CDC owns planning and independent verification; CC owns product source/index.

Contract readback in my words: add a read-only `check` operation that shares configuration, discovery, validation, executable selection, cancellation and process cleanup with build; it queries the selected TeX engine and the seven required packages without creating a stage or publishing anything. Preserve build's existing JSON/text result and safety model. Permit local generated output only under a physical `source/builds/<child>` subtree and only when disjoint from selected collection/template inputs; retain external output support and the existing held-directory/NOREPLACE publication guarantees. Keep docs and authored CI in the allowlist, avoid triggering hosted CI, and compare a fresh real-TeX Rust full-main render to the immutable current-main Perl reference with complete ordered semantic records, 40 ordered exports, driver, extracted text, geometry, source preservation and explicit allowable additive fields. No dependency or public-behavior changes beyond this plan are authorized.

Source-grounded S2 observation: current `src/discovery.rs::attachment_records` constructs each problem's entries in problem-script, solution-script, movie order, then globally sorts the resulting records by destination. The frozen current-main `lib/Problemarium/Builder.pm::_attachments` (lines 111-114) iterates each record's problem scripts, solution scripts, then movies and appends in that order without a global sort. CDC's fresh fc63 comparison found this changes the ordered export map at index 1 (`eqpos.m` precedes `Eqblockedspringssol.m` in Perl, while Rust sorts the latter first); the set and copied bytes match. I will remove the incompatible global reorder and cover the mixed-case role ordering in a focused regression and the full 40-entry comparison. CDC's separate pre-S2 full-main baseline is at `/private/tmp/problemarium-p3-s2-reference-c_y23etv` and is not CC acceptance evidence.

First requested compiler checkpoint: `cargo check --locked --offline --all-targets` in the clean `699c8cd` source worktree; exit 0 (1.10s, Cargo finished dev profile). No source edits had been made at this checkpoint.

## Implementation checkpoints

- Removed `src/discovery.rs::attachment_records`' destination sort after comparing it with fc63 `lib/Problemarium/Builder.pm::_attachments`; added `tests/build.rs::attachment_inventory_keeps_legacy_role_order_when_names_sort_differently`. Focused test: 1 passed, 0 failed.
- Added `src/check.rs` and the public `check`/`CheckResult` API; shared executable resolution, same process-group owner/cancellation path, fallible concurrent stdout/stderr readers, held `/` child cwd, seven sibling `kpsewhich` lookups, selected-input census before/after, and selected-header cp1252 decoding. CLI success/error routing is operation-aware; check errors carry no readiness environment, stage, output or artifacts. Explicit non-UTF8 TeX paths produce E_ENCODING before JSON serialization. Final check cancellation is examined after its final source census.
- Updated output location policy to permit only a new physical child under source `builds/`, while rejecting all other source descendants and output/input-tree overlaps before parent creation. External paths and existing no-replace publication path remain supported.
- `cargo check --locked --offline --all-targets` passed at the first coherent library API and again after CLI/output wiring. Strict `cargo clippy --locked --offline --all-targets -- -D warnings` passed after removing an overlapping module lint attribute and applying the compiler's precise fixes.
- `cargo test --locked --offline --test cli`: 16 passed, 0 failed. Coverage includes check success/no source byte changes, actual `/` working directory for version plus all seven package queries, stderr-only/empty version failure, empty package lookup, malformed header encoding, source mutation during a query (E_SOURCE_CHANGED), malformed check flags and no build-only options, PATH candidate and Mac fallback, INT/TERM cancellation with a TERM-ignoring descendant, local relative/spaced builds output, invalid checkout destinations and collection/template overlaps.
- `cargo test --locked --offline --test build fresh_current_main_and_rust_builds_match_full_semantics_and_real_pdf -- --exact --nocapture`: passed, 47.66s. Test freshly archives fc63ef9, verifies 1927 files before/after, runs Perl and Rust with the same real TeX engine, compares all 213 ordered input records and Perl fields, 438 figures, all 40 ordered attachment records and copied/source bytes, driver bytes, Perl-derived page count, full `pdftotext -layout`, and geometry bytes. Earlier CDC full-main reference observed 683 pages; this test derives the fresh Perl page count and requires Rust equality rather than freezing it.

Current docs changed: `README.md`, `docs/CLI.md`, `docs/BUILDING.md`, `docs/skills/generate-pdf/SKILL.md`, `docs/skills/generate-pdf/setup.md`, and CI's full-history comment. Hosted CI was not triggered.

## Full host gates and frozen-reference correction

The first full-suite attempt failed in the S1 real-PDF comparison because post-merge `Archive.pl` and `Builder.pm` were fc63 while the test's pinned-408 witness expected 408. The retained log does not preserve that failing function name or cargo process exit code. Source review separately found three other S1 oracle sites also used live `Archive.pl` while described as pinned; no failure is claimed for those three. I changed all four S1 Perl comparison sites to use a fresh immutable `git archive 408492d` checkout (and retain the exact wrapper/Builder hash witness); the S2 full-main test continues to use a separate fresh fc63 archive. The corrected S1 PDF test and three other focused S1 parity tests passed.

Final current host results:

- `cargo fmt --all -- --check`: pass.
- `cargo check --locked --offline --all-targets`: pass.
- `cargo clippy --locked --offline --all-targets -- -D warnings`: pass.
- `RUSTDOCFLAGS='-D warnings' cargo doc --locked --offline --no-deps`: pass.
- `cargo build --locked --offline --release`: pass.
- `cargo test --locked --offline`: pass, unit5 + build18 + CLI20 + output15 + doctests0; no ignored tests. The full-main test rendered 213/20/40 from immutable fc63 Perl/Rust inputs with the same TeX and passed ordered inventory/export, full driver/text/geometry, page-count, and source census comparisons.

The check test matrix additionally verifies missing pdflatex/kpsewhich, nonzero package query, stderr-only/empty version, empty package output, >pipe-capacity stdout+stderr with correct first version line, relative config plus file→environment→CLI precedence, held `/` cwd, in-flight source mutation, cancellation/process cleanup, text/JSON behavior, and malformed template encoding. Linux-only non-UTF8-PATH and `/dev/full` behaviors are present in the suite but remain pending CDC's native Linux execution. Hosted remote CI remains untriggered.

Updated CLI setup requirements now name `git`, `tar`, and full history including committed 408492d/fc63ef9 for the test archives; none is a built-command runtime dependency. `docs/CLI.md` and the Rust-specific skill/setup paragraphs distinguish Cargo build-time tools from TeX runtime tools.

## Candidate handoff and retained full-main render

Candidate source commit: `2e5ec8302601301f284b063b1b8bdd6da52399bb` (`feat(builder): add readiness check and current-main parity`). The source worktree `/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-2.0.x` is clean at handoff. This commit includes the explicit 15-path source/docs/workflow allowlist; no planning files were staged or committed.

A separate CC full-main run is retained at `/private/tmp/problemarium-p3-s2-cc-cNPqXN/`: fresh fc63 source archive in `source/`, Perl products in `perl/`, Rust products in `rust/`, and the Rust envelope in `rust.json`. The real-TeX outputs both contain 683 pages. Direct comparisons passed for `archive/Archive.tex`, `archive/figure-geometry.tsv`, full `pdftotext -layout` output (1,105,732 bytes each), and `pdfinfo -url` listings (42 URI rows each, identical). The Rust envelope reports success for `main`, 213 problems, 20 topics, and 40 attachments; artifact SHA-256 values are retained in `rust.json`. The full test also verifies the 1,927-file source census and ordered Perl/Rust semantics.

CC wrote `closing-report.md` with the ten-row proposed disposition map. Every ledger row remains open pending CDC's final independent review. CDC later reported its exact-candidate Mac/native Linux gates and retarget probes passed; raw paths and limits are recorded in the independent checkpoint below. CDC retains full raster/visual and final source/docs review. Hosted CI was not triggered. No source edits are planned absent a concrete independent failure.

## Independent CDC platform checkpoint

CDC reports the exact candidate `2e5ec8302601301f284b063b1b8bdd6da52399bb` passed on Mac (58 tests) and native Linux (60 tests), zero ignored. On both, fmt, check, strict Clippy, test, docs, release, and original version/pass retarget probes passed; CDC additionally reports the Linux non-UTF-8 PATH case passed. Raw evidence: `/private/tmp/problemarium-p3-cdc-s2-ek26kqr6/mac/result.json`, `mac/gates.log`, `mac/probes/version/result.json`, `mac/probes/pass/result.json`, `linux/evidence/gates.json`, `linux/evidence/retarget-version.json`, `linux/evidence/retarget-pass.json`, and `linux/container.log`. CDC additionally reports independent full-main semantic/order, export, and URI comparisons passed. Its full-PDF raster/visual and final source/docs row review remain in progress. These results do not close ledger rows or S2-DOD by themselves; ledger remains open pending CDC's recorded final review.

## CDC independent accepted result

At2e5ec83: Mac58/nativeLinux60, zeroignored, allfmt/check/strictClippy/doc/release
and unchanged retarget version/pass probes passed. Fresh retained full Perl/Rust
builds/check:213/20/40, all683 page rasters identical, all42 actual URI actions
equal (40downloads+2unvisited externalURLs),2281 source entries/1927files unchanged
bytes/modes/mtimes. Actual Rust check/build pass PATH=/nonexistent with absolute
TeX. Selected pages207/208/214/464/502 visually fit/legible. Exact results and
actual consumer PDF+40files copied under artifacts/cdc-2e5ec83. Full per-row
source/docs/return/bubble-up review and CDC retrospective complete; all10 rows
closed without deferral. Existing Arc1/Duncan gate retained; S3 not yet accepted.
