# Slice 2 CC closing report — complete main readiness and parity

**CC handoff disposition:** CC proposed this implementation for independent CDC review. The later final CDC acceptance is recorded at the end of this report and supersedes the proposed status below; the original per-row proposed table is preserved as the CC handoff record.

## Candidate

- Source worktree: `/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-2.0.x`
- Branch: `release/2.0.x`
- Candidate: `2e5ec8302601301f284b063b1b8bdd6da52399bb` (`feat(builder): add readiness check and current-main parity`)
- Integration parent: `699c8cdb4fd57a9b829095736d9660a6b177dca1`, whose parents are accepted S1 `f064d56` and current main `fc63ef9`.
- Final source status check: clean. The candidate commit contains the 15 source/docs/workflow paths enumerated in the execution log; no planning paths were staged or committed.
- S1 remains pinned to 408 and its fresh Perl oracles use immutable archive 408. S2 uses a separate fresh archive at fc63. Current-main teaching files are unchanged from S1's accepted baseline; the attachment ordering change is in Rust discovery behavior only.

## Implementation and corrections

The candidate adds a read-only `check` library/CLI operation with actual selected TeX version and seven package queries, cancellation and process-group cleanup, source/input census checks, and operation-specific text/JSON results. Check does not create a staging directory or generated output. Build and check share executable selection. Local generated output is restricted to a new physical child under source `builds/`, disjoint from selected input/template trees; external output and no-replace publication remain available.

Full-main comparison exposed a real attachment-order mismatch: globally sorting paths moved `Eqblockedspringssol.m` before `eqpos.m`, unlike Perl's per-record problem-script, solution-script, movie order. Rust now preserves the Perl order, with a mixed-case regression and full ordered 40-entry comparison.

The first post-merge full-suite attempt failed in the S1 real-PDF comparison: live `Archive.pl`/`Builder.pm` had advanced to fc63, so they no longer met that test's 408 witness. The retained log does not contain the failing function name or process exit code. Separately, source review found three other S1 oracle sites that also called live `Archive.pl` while described as pinned; there is no captured evidence those three failed. All four S1 Perl oracle sites now use a fresh immutable 408 archive, while S2 uses a separate fresh fc63 archive. This corrected the oracle source; it did not change builder behavior.

## CC verification

Final host commands and results are recorded in `artifacts/execution-log.md`. On the macOS host, all passed:

- `cargo fmt --all -- --check`
- `cargo check --locked --offline --all-targets`
- `cargo clippy --locked --offline --all-targets -- -D warnings`
- `RUSTDOCFLAGS='-D warnings' cargo doc --locked --offline --no-deps`
- `cargo build --locked --offline --release`
- `cargo test --locked --offline` — 58 tests passed (5 unit, 18 build, 20 CLI, 15 output), 0 failed, 0 ignored; 0 doctests.

The full-main test creates a fresh archive of fc63 and compares Perl with Rust using the same real TeX engine. It verifies 213 ordered problem records and preserved Perl fields, 438 figure entries, all 40 ordered export records and copied/source bytes, driver bytes, extracted `pdftotext -layout`, geometry bytes, dynamic Perl-derived page count, and unchanged source census (1,927 files). It passed.

A separate retained manual full-main render gives independently inspectable files at `/private/tmp/problemarium-p3-s2-cc-cNPqXN`. The fresh Perl input archive is `source/`; actual outputs are `perl/` and `rust/`; the Rust envelope is `rust.json`. `pdfinfo` reports 683 pages for each. `cmp` passed for `archive/Archive.tex`, `archive/figure-geometry.tsv`, `perl.txt` versus `rust.txt` (1,105,732 bytes each), and `perl.urls` versus `rust.urls` (43 lines including the heading, 42 URI rows). Both builds report 213 problems, 20 topics, and 40 attachments. The generated Rust artifact SHA-256 values are in `rust.json`.

CDC reports the independent exact-candidate Mac/native Linux matrix passed: Mac 58 tests and native Linux 60 tests, zero ignored; fmt, check, strict Clippy, tests, docs, release, and both original retarget probes passed on each platform. Linux-only non-UTF-8 PATH coverage passed there. Raw results are `/private/tmp/problemarium-p3-cdc-s2-ek26kqr6/mac/result.json`, `mac/gates.log`, `mac/probes/version/result.json`, `mac/probes/pass/result.json`, `linux/evidence/gates.json`, `linux/evidence/retarget-version.json`, and `linux/evidence/retarget-pass.json` (Linux container transcript: `linux/container.log`). CDC also reports its independent full-main semantic/order and URI comparisons passed. Its final raster-difference/visual figure inspection and source/docs row review remain in progress. Hosted CI was authored but not remotely triggered.

## Bubble-up to the arc

The delivered increment at `2e5ec83` and integration at `699c8cd` add the full-main Rust builder readiness check and local `source/builds/<child>` workflow while retaining the accepted S1 baseline. Two concrete reconciliation findings were addressed within this slice: attachment records must keep Perl's per-record role order, and historical S1 comparisons must read immutable 408 while the current-main comparison reads immutable fc63. The full-main readiness/check workflow and local-build boundary are now covered by implementation, docs, tests, and the authored CI job. No missing S2 acceptance row was identified; all ten existing rows are mapped below. S3 portable-reader work and the full-platform/reader responsibilities remain with their already assigned downstream owners. No additional slice is proposed by this CC handoff.

## Per-row proposed disposition at CC handoff (historical)

| Row | CC proposed evidence/disposition | Remaining independent gate |
| --- | --- | --- |
| S2-01 | Deliberate integration at `699c8cd` with S1 `f064d56` and main `fc63ef9` parents; accepted S1 remains pinned to 408; source commit is `2e5ec83`; history and oracle correction are documented above and in the execution log. | CDC verifies merge/docs/history reconciliation and teaching-tree identity. |
| S2-02 | Full-main regression compares all 213 ordered records, 438 figure entries, semantic states/fields, aliases and scoped refs, plus all 40 ordered export records and bytes against fresh fc63 Perl. | CDC reports its independent full-main semantic/order and export comparison passed; the remaining final row walkthrough is pending. |
| S2-03 | Fresh real-TeX Perl/Rust full-main output: 683 pages each; exact driver, text, geometry, and URL listing comparisons passed. Retained outputs and SHA-256 inventory are in `/private/tmp/problemarium-p3-s2-cc-cNPqXN`. | CDC reports independent URI/action checks passed. Raster differences and visual figure inspection remain pending; source/docs row review is also still in progress. |
| S2-04 | CLI tests cover positive local `source/builds/<child>`, external output, no-replace behavior, existing destinations, unsafe root/builds-other/dotdot/symlink paths, and selected collection/template overlaps. | CDC's exact-candidate Mac/Linux suite passed; final row walkthrough of source-preservation boundaries remains pending. |
| S2-05 | CLI suite covers no-write/no-source-mutation check, selected tool/package probes, missing/nonzero/empty/stderr-only/large output cases, malformed header encoding, and source mutation during query. Check result has no generated output or readiness environment on failure. | CDC reports native Linux non-UTF-8 PATH coverage and both platform suites passed; final row walkthrough remains pending. |
| S2-06 | Config default/file/environment/CLI precedence, executable selection and Mac fallback, JSON/text envelopes, argument conflicts, help/version behavior, and non-UTF-8 executable-path diagnostics are implemented and covered. | CDC's exact-candidate Mac/Linux suites passed; final row walkthrough remains pending. |
| S2-07 | Existing retarget and publication protections are retained; check cancellation covers INT/TERM with a TERM-ignoring descendant; source-change guard and process cleanup are covered. No new unsafe boundary or dependency was added. | CDC's exact-candidate version/pass parent-retarget probes and native platform matrix passed; raw results are listed above. |
| S2-08 | README, CLI/build docs, Rust skill/setup docs, and CI workflow were updated; build-time Cargo/Git/tar requirements are separated from built runtime. Perl docs/history remain. No hosted workflow was triggered. | CDC reviews docs/CI and the retained Perl instructions. |
| S2-09 | All six host gates listed above passed with locked/offline dependencies, warnings denied for Clippy and rustdoc, and no ignored tests. | CDC reports Mac58 and native Linux60 tests, with fmt/check/strict Clippy/docs/release and retarget probes passing; raw gate results are listed above. |
| S2-DOD | Candidate and reproducible CC evidence are ready for independent review; no row is self-closed. | CDC completes the remaining raster/visual and source/docs review, walks all rows, records any bubble-up and retrospective, then closes or issues a correction. |

## Artifact inventory and limits

- Contract, readback, implementation history, exact host gates, and test-oracle correction: `artifacts/execution-log.md`.
- Fresh fc63 Perl baseline preparation: `artifacts/perl-reference-preparation.json`; full command/comparison artifacts from the initial comparison are retained as `artifacts/initial-full-main-command.json` and `artifacts/initial-full-main-comparison.json`.
- CC's actual full-main outputs: `/private/tmp/problemarium-p3-s2-cc-cNPqXN/` (disposable local evidence; listed contents above).
- CDC's accepted candidate evidence: `cdc-verification.md`, `cdc-retrospective.md`, and `artifacts/cdc-2e5ec83/` (platform gates, retargets, full comparison, raster/URI evidence, and retained consumer PDF/download tree). The CDC verification records the complete row disposition.
- Remote hosted CI was not run. The manual CC outputs under `/private/tmp` are retained for this review but are not committed artifacts.


## Final accepted disposition — CDC review

CDC independently accepted candidate `2e5ec8302601301f284b063b1b8bdd6da52399bb` and closed all ten ledger rows (S2-01 through S2-09 and S2-DOD). This acceptance supersedes the earlier CC-proposed table while preserving it as the implementer handoff record. See [CDC verification](cdc-verification.md) for the complete evidence and row dispositions, and [CDC retrospective](cdc-retrospective.md) for process findings.

CDC's fresh actual build/check and Perl comparison passed: all 213 semantic records, ordered 40 exports, driver, extracted text, geometry, and 42 URI actions matched; the PDF has 683 pages and all 683 page PNGs are identical. CDC also visually checked pages 207, 208, 214, 464, and 502 for fit and legibility. Mac (58 tests) and native Linux (60 tests) gates passed with zero ignored tests, along with the retarget probes. The actual accepted [consumer PDF](artifacts/cdc-2e5ec83/mac/consumer/archive/Archive.pdf), [consumer reproduction notes](artifacts/cdc-2e5ec83/mac/consumer/README.md), [full comparison](artifacts/cdc-2e5ec83/mac/comparison.json), [raster comparison](artifacts/cdc-2e5ec83/mac/raster-comparison.json), [URI comparison](artifacts/cdc-2e5ec83/mac/uri-comparison.json), [Mac result](artifacts/cdc-2e5ec83/mac/result.json), and [Linux gates](artifacts/cdc-2e5ec83/linux/gates.json) are canonical planning artifacts.

No additional Operator gate or S2 slice is required. The source worktree remains clean at the accepted candidate. S3 retains the assigned portable-reader work, native Mac/Linux relocated consumer proof, and Arc1 composition/review; S2's PDF structure and actions do not stand in for those checks.
