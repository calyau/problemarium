# CC proposed closing report — Slice 01 first PDF

status: S1 accepted; S1-DOD satisfied; planning closure recorded
source-reference: frozen `408492de7f60b028e7458277dab1f5f833931f45`
accepted-source-head: `f064d5608baa88d46067a04cf62c7623bdd4c98c`
integrated-source-head: `699c8cdb4fd57a9b829095736d9660a6b177dca1`
merge-parent-main: `fc63ef9fc03a65a6cf740666341f5c5db5be926f`
source-branch: `release/2.0.x`
source-worktree: `/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-2.0.x`

This report preserves CC’s proposed-return evidence and records final acceptance and local integration below. Duncan explicitly accepted S1; CDC independently completed the f064d56 runtime, real-PDF/Perl, Mac/Linux, retarget, unsafe-boundary, and documentation review. All13 S1 rows are accepted/done. The main merge is local only; no protected ref or remote was changed. At this integration return, S2 had not begun; its initial prompt was subsequently issued at planning bb27238. Hosted CI was not triggered.

## Source commits and scope

The following are the three latest CC repair commits, each limited to authorized Rust/Cargo/build/test paths. Earlier core and parity implementation commits are their ancestors; this table is not the full source history:

| Commit | Purpose |
| --- | --- |
| `71d716e` | Descriptor-relative staging, snapshot reads/writes, rendering cwd, and post-publication identity checks. |
| `d95f4f617dc64e45ffe6e6eb1f14654b1a2cc2bc` | Portable file-mode conversion and source/publication race regression coverage. |
| `f064d5608baa88d46067a04cf62c7623bdd4c98c` | Current/legacy template directory, header, and placeholder symlink tests. |

No teaching content, M2 behavior, public API, dependency, runtime helper, or broader unsafe scope was added. The selected frozen-408 source witness is used by fresh fixtures and Perl/Rust comparisons; live `main` and release/1.1 were not treated as 408 oracles after the observed drift.

## Gates and platform evidence

### CC host run

Darwin arm64; rustc/cargo 1.95.0; pdfTeX TeX Live 2020; Poppler 26.04.0; Perl 5.44.0.

At f064d56, all passed:

- `cargo fmt --all -- --check`
- `cargo clippy --locked --offline --all-targets -- -D warnings`
- `cargo test --locked --offline` — 43 tests: 5 library unit, 16 build, 7 CLI, 15 output; zero ignored. The doctest harness ran zero doctests.
- `RUSTDOCFLAGS='-D warnings' cargo doc --locked --offline --no-deps`
- `cargo build --locked --offline --release`
- `git diff --check`

The host suite includes a fresh frozen-408 Perl/Rust two-specimen actual-TeX comparison and the current/legacy template marker comparison. The case-ambiguous duplicate filename test is Linux-only because this APFS volume folds case and cannot hold two separate case-variant entries.

### CDC independent run

CDC independently reproduced f064d56 on Mac and native Linux: 43 Mac tests and 45 Linux tests, zero ignored; fmt/check/strict all-target Clippy/rustdoc/release passed; unchanged parent-retarget version/pass probes passed. Linux was native aarch64, Rust 1.95, TeX Live 2022 in the prepared strict-case gate image, with native `/tmp`, UID 1000, network disabled, host objects/registry read-only, and `--init`. CDC-authored raw evidence is `artifacts/cdc-f064d56/mac/gates.log`, `artifacts/cdc-f064d56/mac/result.json`, `artifacts/cdc-f064d56/linux/container.log`, `artifacts/cdc-f064d56/linux/gates.json`, and `artifacts/cdc-f064d56/linux/command.json`. This is independent evidence reported by CDC, not a CC-run Linux result.

## Retarget, descriptor, and unsafe-boundary evidence

The unchanged external verifier `artifacts/cdc-initial-review/parent_retarget_probe.py` passed on the CC Mac release binary at d95f4f6 for both `version` and `pass` phases. Binary SHA-256: `4f0b0dc59bb51eac0c8375ad660f81b9fa447ab95da6238afdcaf9ce08138e94`. The exact 2-problem/18-entry fixture was `artifacts/cdc-reference/source`. Results:

- `/private/tmp/problemarium-p3-d95-mac-retarget-version/result.json`
- `/private/tmp/problemarium-p3-d95-mac-retarget-pass/result.json`

Both runs found no replacement-source census delta, no output publication, no artifact claims, and a retained path resolving to the actual moved stage with matching device/inode. The configured fake renderer is only a lifecycle oracle; it is not real-PDF evidence. CDC separately reproduced the unchanged version/pass retarget probes at final f064d56 on Mac and Linux. Its results are `artifacts/cdc-f064d56/mac/retarget-version.json`, `artifacts/cdc-f064d56/mac/retarget-pass.json`, `artifacts/cdc-f064d56/linux/retarget-version.json`, and `artifacts/cdc-f064d56/linux/retarget-pass.json`.

The production publication path checks the stage entry before `NOREPLACE`; after the atomic no-replace rename it opens the destination relative to the held parent with directory/no-follow flags and compares device/inode with the held stage. These are separate observations around the atomic rename, not a claim that arbitrary same-UID rebinding is serialized. Postcheck failure returns an error without artifact claims and does not delete or roll back a potentially externally rebound name. Direct private-function tests cover matching, missing, symlink, and replacement directories.

The requested actual-source unsafe-boundary compile-fail evidence was run after f064d56 in an isolated `git archive` copy, leaving the committed source clean. Evidence directory: `/private/tmp/problemarium-p3-f064-unsafe-boundary/`.

1. Baseline `cargo check --locked --offline --manifest-path /private/tmp/problemarium-p3-f064-unsafe-boundary/source/Cargo.toml --lib` exited 0.
2. A test-only nested module containing `unsafe {}` was appended to copied `src/directory.rs`, whose production module declaration inherits `#[forbid(unsafe_code)]` from `src/lib.rs`.
3. The same check exited 101 with `error: usage of an unsafe block` at the injected expression and identified the `#[forbid(unsafe_code)]` module declaration. No source checkout files were changed.

This supplements, but does not replace, CDC's earlier standalone adapter lint proof. The final source unsafe inventory remains: one `unsafe` registration block in `src/spawn.rs`, with the narrowly scoped function/block allowance; root deny and every non-adapter module, binary, build script, and integration-test root forbids unsafe. Unsafe operations in unsafe functions and undocumented unsafe blocks are denied. At the CC proposed-return timestamp, CDC's final source/lint-boundary review remained pending; CDC later completed that review as recorded below.

## CC proposed per-row evidence (statuses at initial handoff; superseded below)

| ID | CC proposed evidence | Remaining independent/reviewer gate |
| --- | --- | --- |
| S1-01 | `real_perl_and_rust_builds_match_the_408_two_specimen_pdf`: fresh two-topic/two-problem real-TeX comparison on Mac. | CDC final-commit reproduction and its PDF/render review. |
| S1-02 | `generate_only_returns_the_original_flat_json_envelope`; generate-only and library population tests run without TeX. | CDC final-commit reproduction. |
| S1-03 | Overlay false/zero/empty/list, cwd/source anchors, unknown/missing config, output collisions, current/legacy template preference/fallback and marker tests. | CDC review of exact config behavior/docs and final Linux reproduction. |
| S1-04 | `library_inventory_growth_keeps_logical_ids_separate_from_paths_and_never_needs_tex`, shared P+S alias ambiguity test, concurrent library builds. | CDC API/genericity review and final Linux reproduction. |
| S1-05 | Topic/attachment symlink and missing-primary guards; books ancestor; current and legacy template directory/header/placeholder symlink guards. Linux case ambiguity is cfg-gated to Linux. | CDC final source and Linux guard review. |
| S1-06 | Controlled source mutations during snapshot copy and rendering return `E_SOURCE_CHANGED`, publish nothing, and compare full path/bytes/mode/mtime census before and after; normal builds preserve the source census. | CDC final Linux reproduction. |
| S1-07 | Fresh Perl/Rust output comparison plus current/legacy marker-based driver byte comparisons, references, script role/hash and geometry assertions. | CDC visual/content review and final Linux comparison. |
| S1-08 | Missing/non-executable/relative renderer, child signal/nonzero, empty PDF, malformed geometry, bad final references, real pdflatex argv0, retained logs and no publication. | CDC final Linux failure matrix reproduction. |
| S1-09 | Empty/sentinel destination identity+bytes; distinct writers and same-fixture competition; parent/stage retarget and replacement; descriptor postcondition tests. Mac retarget verifier passed; CDC reports final Mac/Linux retarget probes passed. | CDC to attach exact final logs and independently reconcile publication backend/race coverage. |
| S1-10 | Flat JSON schema/status, bootstrap argument/format/help/version/`--` cases, config failures, BrokenPipe and other result-writer errors. | CDC final Linux/CLI review. |
| S1-11 | SIGINT/SIGTERM during render and version, direct-child wait/reap, descendant stop, successful/failure cleanup, retained evidence and no publication. | CDC final Linux cancellation reproduction. |
| S1-12 | Locked checks, strict Clippy, tests/doctest, rustdoc, release build; README/BUILDING/skill docs, CI workflow authoring and ignore updates are in source history. | CDC docs/copyright/history/CI source review. Hosted CI was not run because triggering is unauthorized. |
| S1-DOD | This report provides the CC handoff and evidence map; CDC’s independent f064d56 technical proof is complete. | Open: Duncan’s required S1-DOD review and any remaining Operator gate reconciliation. |

## Corrections and material failures retained

The implementation history includes these observed issues and repairs; earlier failing attempts remain evidence and are not hidden by the final pass:

- Initial canonicalizing of `pdflatex` changed argv0 to `pdftex` and broke format selection. The selected executable basename is now retained while resolving an absolute callable path; the real symlink-name test passes.
- Initial renderer input omitted the copied archive header before declarations. Driver generation now uses the selected header/template bytes; fresh real-TeX comparison passes.
- Initial physical output normalization applied `..` before symlink resolution, allowing a link-plus-dotdot destination to escape the intended containment check. Component-wise physical resolution is covered by the CLI regression.
- Initial cleanup could leave TERM-ignoring descendants after successful or failed direct-child exit. Owned renderer groups are now stopped/reaped on success, error, and cancellation; tests cover descendants and signals.
- Initial build records omitted actual compiler/TeX versions and effective collection settings. Compiler identity is embedded at build time; rendered builds record observed TeX version/configuration.
- Initial inventory alias counts treated P/S candidates separately. The inventory now uses the shared candidate pool and agrees with generated driver/preflight.
- Undefined CP1252 bytes were initially accepted as Unicode controls. Selected text conversion now rejects undefined bytes losslessly, while raw-copy payloads remain byte-preserving; line ending and Perl comparisons pass.
- Initial user-configurable destinations could collide with generated files or provenance. Layout validation now rejects generated/template/snapshot/attachment/log/PDF/geometry/inventory/build-record overlaps before private writes; positive renamed paths pass.
- Path-based snapshot discovery/validation and attachment reads were replaced with held-root readers; stage identity recovery no longer uses stale path fallback.
- Parent retargeting originally allowed renderer/version work and writes under a rebound source pathname. The approved private child `fchdir` adapter and descriptor-relative staging/writes now keep work bound to held directories; Mac/Linux barrier probes pass.
- Stage basename replacement originally could publish a symlink/replacement directory. A held-entry precheck, atomic `NOREPLACE`, and post-rename destination identity verification now reject the tested replacement cases without rollback.
- Strict Clippy caught lint priority, mode conversion, test mutability, permission-literal, and test unwrap issues during incremental work. They were corrected narrowly; final strict Clippy passes on Mac and CDC reports Linux.

An early incorrect full-main fixture attempt and a Linux permission ordering issue were kept separate from acceptance evidence; the decisive 408 fixture is exactly two problems/eighteen source entries. The pre-repair `92a60ce` suite and `71d716e` Linux run are checkpoints only; final evidence is at or independently reproduced from f064d56.

## CC proposed-return pending gates (historical state at initial handoff)

- CDC’s independent f064d56 runtime, platform, real-PDF/Perl, retarget, and actual-source unsafe-boundary checks are complete; canonical results are listed above. All13 ledger statuses remain open pending authorized row disposition and Duncan’s S1-DOD review.
- Duncan’s S1-DOD review remains the pending acceptance gate. Operator/CDC should reconcile any retained “then Duncan review” wording with the authorized Autonomous Mode workflow before changing ledger status.
- Hosted CI was authored and source-checked but not remotely triggered; remote triggering is unauthorized and is not reported as a pass.
- No S2 has started. Arc1 completion and the post-S1 main-to-Rust reconciliation/sync remain authorized subject to S1 acceptance and the applicable gate. No merge, push, release, or publication was performed.

## CDC disposition after CC handoff (historical before Duncan acceptance)

CDC independently completed final source/lint/docs review and marked S1-01..12
done after this CC return. At that point S1-DOD remained open for Duncan review.
The tables above preserve that proposed-return state; cdc-verification.md and
ledger.md record the independent disposition and later formal acceptance below.


## Final accepted disposition — 2026-12-12

Duncan reviewed the delivered S1 result and explicitly accepted it: “This looks
great! Let’s keep going!” Formal planning closure is recorded at `fa83a33`.
CDC’s final independent verification is in
[`cdc-verification.md`](cdc-verification.md); it confirms Mac/Linux gates,
fresh real-TeX Perl comparison, relocated PDF.js click, actual-source unsafe
compile-fail, and retarget probes. All13 slice rows are done at frozen-408
source f064d56. This accepted table supersedes the historical CC proposed
return disposition above while preserving that record.

| ID | Accepted disposition | Primary evidence |
| --- | --- | --- |
| S1-01 | Done — actual two-specimen PDF rendered and compared with frozen-408 Perl. | `real_perl_and_rust_builds_match_the_408_two_specimen_pdf`; `cdc-verification.md` S1-01. |
| S1-02 | Done — generate-only completes without TeX and reports no PDF. | `generate_only_returns_the_original_flat_json_envelope`; `cdc-verification.md` S1-02. |
| S1-03 | Done — presence-based config values, source/cwd anchors, and current/legacy template preference/fallback are covered. | `tests/cli.rs`; template selection/marker tests; `cdc-verification.md` S1-03. |
| S1-04 | Done — generic read-only inventory growth, identities/roles/states, alias consistency, and concurrent library builds are covered. | `library_inventory_growth_keeps_logical_ids_separate_from_paths_and_never_needs_tex`; `cdc-verification.md` S1-04. |
| S1-05 | Done — source/template symlink, missing-primary, permission, and case-ambiguity guards are independently verified. | `tests/build.rs` source/template guard matrix; `cdc-verification.md` S1-05. |
| S1-06 | Done — controlled copy/render source changes fail with `E_SOURCE_CHANGED`; full census and no-publication checks pass. | `tests/output.rs` source-change tests; `cdc-verification.md` S1-06. |
| S1-07 | Done — generated driver, export, references, geometry, solution role/hash, and current/legacy templates match the required observations. | `tests/build.rs` real PDF/template tests; `cdc-verification.md` S1-07 and visual/PDF.js evidence. |
| S1-08 | Done — renderer availability, execution, signal, PDF, geometry, and reference failures retain actionable evidence without publication. | `renderer_failure_matrix_retains_context_without_publication`; `cdc-verification.md` S1-08. |
| S1-09 | Done — Mac/Linux NOREPLACE, empty/sentinel races, distinct writers, parent/stage retarget and destination identity checks pass. | `artifacts/cdc-f064d56/{mac,linux}/retarget-*.json`; `cdc-verification.md` S1-09. |
| S1-10 | Done — CLI schema/status, format/bootstrap/help/argument behavior, log isolation, and writer failures pass. | `tests/cli.rs`, `tests/output.rs`; `cdc-verification.md` S1-10. |
| S1-11 | Done — SIGINT/SIGTERM version/pass cancellation, direct-child wait, descendant cleanup, and no-publication behavior pass. | `tests/output.rs` cancellation/cleanup tests; `cdc-verification.md` S1-11. |
| S1-12 | Done — locked Rust gates, docs, authored/source-reviewed Mac/Linux TeX CI, and history/credits review pass. Hosted CI was not remotely triggered. | Host/CDC gate records; `cdc-verification.md` S1-12. |
| S1-DOD | Done — CDC independently reproduced the increment and Duncan accepted it. | `cdc-verification.md` Operator acceptance; planning closure `fa83a33`. |

## Accepted artifact inventory and Arc1 bubble-up

The S1 evidence inventory is retained under `artifacts/`: CC source history and
this report; `execution-log.md`; CDC’s frozen Perl reference and Linux reference
fixtures; initial-review/failing-binary evidence; pre-repair checkpoint records;
and final `cdc-f064d56/{mac,linux}` gates, real-PDF/Perl artifacts, relocated
PDF.js consumer/viewer results, unsafe-boundary proof, and version/pass retarget
results. The independent verifier record is `cdc-verification.md`. The isolated
CC actual-source unsafe check is `/private/tmp/problemarium-p3-f064-unsafe-boundary/`
and did not modify the product checkout.

Arc1 bubble-up: S1’s held-directory ownership, no-follow traversal, owned child
cwd, source-change detection, atomic no-replace publication, and separate
pre/post identity observations are accepted implementation constraints for
subsequent Arc1 slices. S1 remains frozen at 408; the locally integrated main
parent is fc63ef9, and the teaching roots have no diff against it. The merge
commit is `699c8cdb4fd57a9b829095736d9660a6b177dca1`. Before S2, reconcile the
merged checkout-local `builds` output and environment-readiness/bootstrap
semantics with the Rust CLI design and issue the S2 initial prompt. Current main
changes are now present in the release worktree, but no S2 behavior was authored
here. Arc1 completion and this post-S1 main-to-Rust synchronization remain
authorized subject to their recorded gates. S2 has not started; no push, tag,
publication, Rust-to-main sync, Arc2, or M2 work was performed.
