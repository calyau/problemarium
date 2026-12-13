# S3 — Portable main consumer: CC proposed closeout

## Proposed disposition

**CC proposes the S3 evidence rows complete on source pin `2e5ec8302601301f284b063b1b8bdd6da52399bb`, compared with teaching reference `fc63ef9fc03a65a6cf740666341f5c5db5be926f`.** The `release/2.0.x` source worktree is clean at that pin. This was evidence-only: no product-source edits, no source commit, no planning staging/commit, and no remote action. The ledger remains open for independent CDC row closure.

| ID | CC proposed evidence | Disposition |
| --- | --- | --- |
| S3-01 | Native locked release builds and actual check, full render, and generate-only passed on Mac and Linux. Tool and binary identities, exact commands, result counts and source identity are recorded in `artifacts/cc-results/mac/evidence/commands.json`, `artifacts/linux/commands.json`, and both platform version records. | Proposed done |
| S3-02 | Fresh same-engine Perl/Rust runs agree on all 213 ordered records and Perl fields, 20 topics, 438 figure entries, 40 ordered export bytes, driver, full extracted text, geometry, and actual page count (683 on each OS). PDFs contain 40 local links plus two unchanged historical MIT citations. Source censuses each contain 2,280 entries / 1,927 files and match before/after excluding the permitted `builds` subtree. | Proposed done |
| S3-03 | Each CC native output was relocated off source with its PDF and exactly 40 nested assets. Exact CC-tested bytes are retained at `/private/tmp/problemarium-p3-s3-cc-jAmLNy/ui-tested-bundles/{mac,linux}/archive/`; the per-file hashes and canonical comparison are recorded in `artifacts/cc-results/cc-ui-tested-hashes.json`. Assets match CDC's canonical consumer bundles byte-for-byte. The CC and CDC fresh PDF SHA-256 values differ; no cause is asserted. | Proposed done |
| S3-04 | Separate configured PDF.js 6.5.438 / Chrome 159 runs clicked all 40 actual local DOM links for each CC-generated 683-page PDF: 40/40 exact-name/byte/hash downloads, no helper errors, only loopback-origin requests. Results, as-run configs and screenshots are in `artifacts/cc-results/{mac,linux}/viewer/` and each `evidence/` directory. CDC's independently run clicks on its canonical PDFs are separate CDC evidence. | Proposed done |
| S3-05 | On each OS, real full TeX runs received SIGINT and SIGTERM after a running renderer and current nonempty pass log were observed. Outcomes were 130/143 with `E_CANCELLED`, empty output/artifacts, actual retained stage identity and nonempty log, no remaining owned process group, unchanged input census and sentinel bytes/inode. Compact results are in `artifacts/cc-results/{mac,linux}/evidence/`; raw Mac stages are under `/private/tmp/problemarium-p3-s3-cc-jAmLNy/mac/data-source/builds/`, and Linux retained-stage copies are in `artifacts/linux/cancel-{int,term}-retained-stage/`. | Proposed done |
| S3-06 | Built command check/render succeeded with `PATH=/nonexistent` and absolute TeX; generate-only succeeded with the intentionally missing renderer. Fresh data-only source trees had no `.git` or Cargo metadata. Linux proof ran natively in the pinned case-sensitive, nonroot, network-disabled container. | Proposed done |
| S3-07 | Reproduction notes, exact tool/binary/source provenance, output hashes and supported-reader limits are documented in `artifacts/cc-results/README.md`, platform records, and the canonical consumer README/records at `artifacts/cdc-2e5ec83/consumer/`. No runtime dependency, unsafe scope, source history/credits, or remote behavior changed. | Proposed done |
| S3-DOD | CC's evidence handoff is ready. Independent CDC review and ledger closure remain CDC's gate; CDC has separately reported its own Mac/Linux build, interruption, semantic, and 80/80 UI evidence as green. | Awaiting CDC closure |

## Corrections and limits

The early Mac Perl attempt failed only because its harness created the output directory that the builder requires to be absent; the corrected fresh Perl run passed. A first URI comparison used an incorrect harness normalizer; the pinned `archive/`-relative mapping corrected it and the full 40-target check passed. A first Linux viewer invocation lacked its temporary parent directory; creating it allowed the final invocation to pass. Initial INT/TERM harness attempts selected stale stage names; selecting only stages created after each process launch and checking retained-stage identity fixed the harness. These setup/oracle failures are retained and distinguished in the execution log; no product failure remained.

Linux browser interaction ran on the prepared Mac Chrome host against the native Linux-generated PDF. This validates that configured consumer workflow, not a Linux GUI. The evidence makes no Preview, `file://`, Firefox GUI, or universal-reader claim. The two historical MIT links remain citations and were not opened. CC and CDC output PDF hashes differ despite agreeing in tested book semantics, geometry, text, page count and all 40 exports; the report does not speculate about the cause.

## Bubble-up to Arc 1

S3 delivered the bounded cross-platform consumer evidence for the accepted main builder: native current-main check/build/generate-only, fresh same-engine Perl comparisons, retained real-TeX INT/TERM evidence, safe off-source consumer bundles, and actual PDF.js link downloads. S2 had exposed and corrected the ordered attachment-role discrepancy and separated frozen-408 oracle checks from current-main checks; S3 found no additional source behavior change. The full-platform and portable-reader responsibilities are now evidenced for this slice, subject to CDC's row walk. No new slice or Arc-plan change is indicated. Keep the existing Arc composition review and any later portability work with their current owners; this report does not advance Arc 2, M2, or publication.

## Evidence index

- CC S3 run record and exact shell/container commands: [`artifacts/execution-log.md`](artifacts/execution-log.md)
- CC concise result set: [`artifacts/cc-results/`](artifacts/cc-results/)
- Native Linux run and source census: [`artifacts/linux/`](artifacts/linux/)
- Canonical consumer deliverable and CDC verification: [`artifacts/cdc-2e5ec83/consumer/`](artifacts/cdc-2e5ec83/consumer/) and sibling platform verification records
- Exact CC UI-tested bundle paths and PDF hashes: [`artifacts/cc-results/cc-ui-tested-hashes.json`](artifacts/cc-results/cc-ui-tested-hashes.json)

The separate CC source worktree remains clean at the accepted pin. No planning files were staged or committed by CC.


## CC iteration01 — Rust-first documentation correction (proposed return)

The documentation-only candidate is proposed complete at source pin
`2e5ec8302601301f284b063b1b8bdd6da52399bb`; the exact ten changed paths are
`README.md`, `docs/BUILDING.md`, `docs/CLI.md`, `docs/CONFIGURATION.md`,
`docs/PERL.md`, `docs/MAINTENANCE.md`, `docs/PROJECT-HISTORY.md`, and the
`SKILL.md`, `setup.md`, and `troubleshooting.md` pages under
`docs/skills/generate-pdf/`. The README copyright/credits/license suffix is
byte-identical to the parent. No runtime or teaching source, defaults, saved
books, provenance/history content, dependency, or remote state changed.

| Reopened item | CC proposed evidence | State |
| --- | --- | --- |
| S3-07 | Rust-first entry/help/setup, source/build/runtime prerequisites, complete configuration schema and current Perl routes are documented; actual release build, readiness, generate-only, full-main rendering and error examples were exercised. Output and artifact counts are recorded in `artifacts/execution-log.md`. | Proposed done |
| S3-DOD docs | Local Markdown file/reference/anchor checks pass across all ten changed docs; README legal/credits suffix is byte-identical; source allowlist is exact; examples leave teaching inputs and saved books unchanged. | Awaiting CDC review |
| A1-07 | Main Rust builder and separate maintained Perl workflows are distinguished; existing dated history and credits are retained. | Proposed done |

### Bubble-up to Arc 1

This iteration makes the supplied Rust main-book workflow the product entry
path and documents the built command's check, generate-only and rendered-build
contracts, with Perl presented as the separate maintained path. During
independent docs review, CDC reproduced that `output.downloads` does not
currently honor doubled-brace literal expansion even though the accepted
configuration grammar promises it. The docs describe that limitation truthfully;
this remains an Arc 1 accepted-contract gap, not a closed row or an Arc 2
deferral. The authorized corrective iteration is expected to restore the
approved grammar and align the documentation after its behavior is proven.

Full main real-TeX rendering succeeded at 213 problems, 20 topics and 40
attachments (PDF SHA-256
`44cfa67e0c3c5bc1e89de3b4d892a33017a47d35dec105ae512d91bf93b6ce21`). The
fresh generate-only case with a missing renderer emitted no PDF; check created
no output; `E_OUTPUT_EXISTS`, `E_CONFIG` and `E_RENDER` cases returned their
documented diagnostics. The actual release build and all exact commands are
in the execution log. The docs source candidate is committed as
`95cdb17118ac2441c904acf238a0635b3c16279f` (`docs: make Rust builder the main
workflow`) and the source worktree is clean. It is ready for independent review;
no iteration01 CDC closure is claimed.

### Evidence references

- Exact execution commands and example results: [`artifacts/execution-log.md`](artifacts/execution-log.md)
- Candidate paths: the ten documentation files listed above
- Full-main output: `builds/docs-check-1797122536-full/`
- Generate-only output: `builds/docs-check-1797122536-gen/`

## CC iteration02 — approved download grammar repair (proposed return)

The S3 correction candidate is committed as
`9e5c26346af9ec19948403b9d37f0b3ef0e8ad8c` (`fix: expand attachment
templates once`) on `release/2.0.x`, based on docs candidate
`95cdb17118ac2441c904acf238a0635b3c16279f`. The source worktree is clean and
the commit contains only the six prompt-allowlisted files. No public API, crate,
unsafe code, teaching source, default behavior, saved consumer artifact, or
remote state changed.

| Reopened row | CC proposed evidence | State |
| --- | --- | --- |
| A1-03 | The formerly discarded validated download-template parse is retained in private Config state and cloned into `for_snapshot`; one shared one-pass expansion now drives both original and snapshot inventories. A public generate-only fixture asserts the exact literal-brace destination, source path, filename, role, frozen bytes/hash, 2/2/1 counts, no-PDF claims, and unchanged source census. Capture text that itself resembles a placeholder is covered by a focused unit. | Proposed done |
| S3-07 | The configuration guide now states the repaired grammar and keeps alternate-layout TeX macro adaptation explicitly future work. The generation skill uses `PROB_BIN`; its compiled-command check passed with PATH lacking Git/Cargo on Mac and Linux. Existing default real-TeX and ordered-export comparisons passed on both systems. | Proposed done |
| S3-DOD | All six changed paths match the issued allowlist; `git diff --check`, Rust formatting, all-target checks, strict Clippy, full tests, rustdoc and release builds pass on Mac and native strict-case Linux. | Awaiting CDC review |
| A1-07 | The README/docs candidate from iteration01 remains at `95cdb17`; this repair corrects the configuration and skill language without changing credits, history or the Perl-maintenance separation. | Proposed done |

### Bubble-up to Arc 1

The approved `{capture}`/literal/`{{`/`}}` grammar now applies to download
exports using the same parsed `TemplatePart` fold as filename templates. A
capture's inserted text is appended once, preventing subsequent placeholder
substitution. The two manifest calculations use parsed state from their
respective original/snapshot configs and remain byte/destination-equal before
copying. Public negative controls preserve existing config/path/collision
failures without publication or source/outside writes. Mac and native Linux
full gates are green, including current default real-TeX Perl comparisons.

This correction does not adapt the main TeX header for alternate output layouts,
and it does not claim the retained `2e5ec83` 80-click consumer was produced by
this correction. CDC will independently reproduce the candidate, review all
reopened rows and decide whether prior unchanged default-reader evidence remains
applicable. No additional Arc2/M2 task or deferral is proposed here; the
existing Arc 1 completion/owner judgments remain governed by their current
record.

### Evidence references

- Source-cited intake, exact commands, results, hashes and harness corrections: [`artifacts/execution-log.md`](artifacts/execution-log.md)
- Exact current correction candidate: source commit `9e5c26346af9ec19948403b9d37f0b3ef0e8ad8c`
- Final native Linux gate log: `/private/tmp/problemarium-s3-iteration02-linux-final/gates-final.log`
- Earlier corrected PROB_BIN Linux check: `/private/tmp/problemarium-s3-iteration02-linux/runtime-check.log`
- Original S3 consumer and 80-click evidence remain under `artifacts/cdc-2e5ec83/consumer/`; they are not attributed to this correction.


## CC iteration03 return — README wording

Committed the one-row correction as `764e3bfdbc92365d9b5ad54727dec7f424436125` (`docs: clarify staged book contents`), parent `9e5c26346af9ec19948403b9d37f0b3ef0e8ad8c`. The `books/staged` row now reads “Templates and saved PDF/driver/inventory for candidate additions to the main collection.” The existing link resolves to `books/staged/`; the copyright/credits suffix is byte-identical to the parent. `git diff --check` passed and the source worktree is clean. This is a README-only documentation descendant; runtime gates were not rerun, and CDC's independent runtime verification remains attributed to `9e5c263`.


## CC iteration04 — Rust-only active documentation (proposed return)

The documentation candidate is committed as `6383dfbe942868a73f33643fa026afe98a95c7bc` (`docs: make active guidance Rust-only`), parent `764e3bfdbc92365d9b5ad54727dec7f424436125`, on `release/2.0.x`. The source worktree is clean. Exact scope is 12 updated active documentation/index files and four witness-verified Markdown deletions; no product code, tests, CI, teaching payload, saved products, raw import helper/manifest, or remote state changed. Runtime remains pinned to `9e5c263`; no full runtime matrix was repeated for this docs-only correction.

| Reopened row | CC proposed evidence | State |
| --- | --- | --- |
| S3-07 | Active README, CLI/build/configuration guides, skill, setup and troubleshooting now describe the Rust main-only workflow and its real output/error/reader contracts. The test command is explicitly limited. Actual help, readiness, and generate-only examples passed. | Proposed done |
| S3-DOD | Exact 16-path allowlist and all deletion witnesses verified; all 14 active Markdown files scanned, 62 local links/two anchors resolve, no retired active commands/links remain. The focused selected tests pass 43/43 with no ignored cases. | Awaiting CDC review |
| A1-07 | Product-facing documentation describes the delivered Rust main builder and does not claim unsupported candidate generation or interpreter-independent full-suite acceptance. Existing source oracles and CI remain untouched under the conditional migration plan. | Proposed done for this documentation pass |
| A1-08 | README copyright/credits body is byte-identical; only the two named utility examples were removed from its license paragraph. Confirmed people, attribution boundaries, correction facts, exact source-register labels, original notice conditions, and deferred owner decisions remain. | Proposed done |

### Bubble-up to Arc 1

The current product documentation now has one active Rust workflow. Historical publishing and teaching-correction facts remain in neutral, accurate summaries, while the four old command/import records are retained in Git history rather than redirected into a new current manual. The conditional migration evidence is deliberately separate: `docs/provenance/import_archive.py` and its test still refer to the removed generated import record, and the historical helper/manifest, code, source-comparison tests, CI and old payloads remain for the later replacement-coverage and retirement sequence. No old run is relabeled as Rust evidence.

The main-book capability is documented as supported; candidate additions under `books/staged/` remain saved candidate material and are not represented as a second Rust workflow. Candidate PDF parity and fixture/coverage/CI replacement remain future Arc2/P3-21/22 conditions before the already-authorized retirement. This pass creates no runtime feature or additional arc scope.

### Evidence inventory

- Source commit: `6383dfbe942868a73f33643fa026afe98a95c7bc`; exact changed-path inventory is the commit diff.
- Test and CLI results, active-Markdown scan, rights/history checks, retained conditional residuals, and source identity: [`artifacts/execution-log.md`](artifacts/execution-log.md).
- Existing deletion witnesses: `artifacts/rust-only-transition/retired-doc-witnesses.json`.
- Prior runtime, parity and reader evidence remains at its earlier pins; no new output bundle was created.

CDC independent review and row disposition remain pending. No planning files were staged or committed by CC.

## CDC iteration04 disposition — 2026-12-13

Accepted6383dfb after independent final source/rights/history/nav/preservation
review and selected43-test proof at unchanged9e. All reopened slice/arc technical
rows are done; see [CDC verification](cdc-verification.md#rust-only-docs-correction--2026-12-13).
CC proposed-return wording above remains historical attestation. Conditional
P3-21/22 and existing ArcDOD Duncan judgment remain open at their proper scope.
