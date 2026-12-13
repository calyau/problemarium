# Project 3 acceptance ledger

status: active
created: 2026-11-30
revised: 2026-12-13
project: project03-rust-builder

The [project plan](project-plan.md) defines scope and authority.
The [design](design.md) defines behavior. The current table distinguishes
independently completed main-book criteria from shared/future obligations.
Historical draft checkpoints below retain their original scope.

Rows retain their IDs when amended. Each completion needs concrete revision-pinned
evidence and independent reproduction. Deferrals need Duncan's explicit
decision, an owner, a reason, and re-entry conditions. Arc and project closure
require composition checks in addition to child acceptance.

Execution is active under Duncan's explicit 2026-12-13 Arc2 authority.
The current row dispositions govern; historical all-open notes below describe
prior planning states, not a new execution hold.

| ID | Criterion | Verify | Significance | Origin | Status | Evidence | Owner |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P3-01 | The main collection builds through the public Rust CLI to a checked PDF. | Run the released-mode executable against the selected full reference corpus and compare selection, ordering, headings, references, figures, and solution states with a fresh Perl build. | serious | Current main builder and PDF requirement | done | [Arc engineering row walk](arc01-main-book/closing-report.md), initial source2e5ec83; current runtime9e5c263/docs764e3bf correction verified; independent S1/S2/S3 proof | arc01-main-book |
| P3-02 | The staged collection builds through the same pipeline. | Run full staged PDF generation and compare source roles, placeholder handling, inventory, rendered content, and output paths with Perl. | serious | Current staged builder | done | [C1 independent both-native close](arc02-configured-collections/slice01-candidate-book/cdc-verification.md), source d65da85; original main proof retained | arc02-configured-collections |
| P3-03 | Generate-only produces complete build inputs and truthful result state. | Invoke the public command with TeX absent, verify driver/inventory/downloads and rendered=false or equivalent, and verify no PDF is claimed. | correctness-grade | Current generate-only feature | done | [Arc engineering row walk](arc01-main-book/closing-report.md), initial source2e5ec83; current runtime9e5c263/docs764e3bf correction verified; independent S1/S2/S3 proof | arc01-main-book |
| P3-04 | Default TOML codifies current source/output layout, discovery and file roles. | Compare default Rust and Perl inventories, exact case/titles/order/IDs/aliases/roles/states, books/main and books/staged template preference and complete-directory earlier-layout fallback; confirm archive/archivenew workspace paths and logical namespaces stay distinct. | serious | Current builder and configurable defaults | done | [C1 independent both-native close](arc02-configured-collections/slice01-candidate-book/cdc-verification.md), source d65da85; original main proof retained | arc01-main-book; arc02-configured-collections |
| P3-05 | The entire document path pipeline is configurable. | Build equivalent fixtures with renamed collections, changed nesting/prefixes/stems, separately located assets/templates, configured template candidate paths, and different output names/paths. Compare logical content, refs, and resolved downloads without changing teaching files or Rust code. | serious | Duncan configurable-layout requirement | open | Pending | arc02-configured-collections |
| P3-06 | Configuration precedence and failure behavior are predictable. | Exercise embedded/file/explicit-file/env/CLI collisions, omitted flags, nested overrides, collection add/disable, unknown fields, malformed input, relative anchors, and a missing explicit config. | correctness-grade | confyg and CLI design | open | Main-book portion independently proved at2e5ec83 and current9e correction: [Arc report](arc01-main-book/closing-report.md); shared/future-owner obligations retained | arc01-main-book; arc02-configured-collections |
| P3-07 | Legacy text, paths, and filename ambiguity preserve intended behavior. | Fixtures cover Windows-1252, LF/CRLF/CR, Unicode/space/metacharacter paths, case-only candidates, and unsupported path/encoding diagnostics. Run strict case-sensitive Linux checks. | serious | Existing source compatibility | open | Main-book portion independently proved at2e5ec83 and current9e correction: [Arc report](arc01-main-book/closing-report.md); shared/future-owner obligations retained | arc01-main-book; arc02-configured-collections |
| P3-08 | References and written solution states remain accurate. | Compare P/S scoped IDs, unique/ambiguous aliases, cross-topic references and final TeX warnings. Inspect distinct absent and placeholder messages, with no invented solutions. | serious | Existing reference and solution behavior | done | [Arc engineering row walk](arc01-main-book/closing-report.md), initial source2e5ec83; current runtime9e5c263/docs764e3bf correction verified; independent S1/S2/S3 proof | arc01-main-book |
| P3-09 | Figure fitting and geometry reporting compose with rendered output. | Validate geometry framing, exact figure choice, aspect ratio, captions, and known tall/wide/rotated/scan examples with full-book visual difference review. | correctness-grade | Current figure-fit behavior | open | Main-book portion independently proved at2e5ec83 and current9e correction: [Arc report](arc01-main-book/closing-report.md); shared/future-owner obligations retained | arc01-main-book; arc02-configured-collections |
| P3-10 | Downloads retain exact canonical bytes, roles, and relative actions. | Compare every selected attachment hash and filename. Relocate the consumer bundle and follow actual PDF download actions under the documented viewer configuration. | serious | Current downloadable exports | open | Main-book portion independently proved at2e5ec83 and current9e correction: [Arc report](arc01-main-book/closing-report.md); shared/future-owner obligations retained | arc01-main-book; arc02-configured-collections |
| P3-11 | pdflatex execution and final checks detect real failures. | Use real TeX plus fixtures for missing/relative executable, nonzero/signal exit, empty/missing PDF, undefined/multiply-defined references and duplicate destinations. Verify logs and argument-list execution. | serious | Duncan PDF requirement and Perl process behavior | done | [Arc engineering row walk](arc01-main-book/closing-report.md), initial source2e5ec83; current runtime9e5c263/docs764e3bf correction verified; independent S1/S2/S3 proof | arc01-main-book |
| P3-12 | Sources and existing products survive successful and failed builds. | Compare paths/bytes/modes/mtime before and after runs. Inject input/copy/write/TeX failures and inside-source or aliased output paths. Verify existing outputs remain intact and failure evidence is locatable. | serious | Current preservation contract | done | [Arc engineering row walk](arc01-main-book/closing-report.md), initial source2e5ec83; current runtime9e5c263/docs764e3bf correction verified; independent S1/S2/S3 proof | arc01-main-book |
| P3-13 | Symlink inputs are rejected and input reads are coherent. | Test linked collection/topic/file/template paths and template ancestors including books, declared asset boundaries, concurrent source modification during discovery and TeX reads, and no published mixed output. | serious | Perl guard and Rust consistency design | open | Main-book portion independently proved at2e5ec83 and current9e correction: [Arc report](arc01-main-book/closing-report.md); shared/future-owner obligations retained | arc01-main-book; arc02-configured-collections |
| P3-14 | Publication atomically refuses destinations created during a build. | Reproduce all cases in the linked Project 2 acceptance spec with barriers on macOS/Linux, including empty/sentinel destinations and exactly one winner for two valid builds. | serious | Explicit Rust publication-race carryover | done | [Arc engineering row walk](arc01-main-book/closing-report.md), initial source2e5ec83; current runtime9e5c263/docs764e3bf correction verified; independent S1/S2/S3 proof | arc01-main-book |
| P3-15 | Agent results and diagnostics have a stable documented contract. | Parse JSON from real success/error/config/argument cases, test format bootstrap failures, meaningful codes and paths, versioned schema, deterministic ordering, and zero log/TeX contamination of stdout. | correctness-grade | LLM-first use and twyg | done | [Arc engineering row walk](arc01-main-book/closing-report.md), initial source2e5ec83; current runtime9e5c263/docs764e3bf correction verified; independent S1/S2/S3 proof | arc01-main-book |
| P3-16 | Inventory and validation are reusable for later inspection and maintenance planning. | Call read-only library discovery/validation without TeX on a fixture before/after adding problems and a populated topic; assert logical keys separate from paths, correct roles/states/findings and no hard-coded populations; confirm generation consumes that model. No source-writing APIs or stubs required in M1. | correctness-grade | Duncan extension requirement | open | Main-book portion independently proved at2e5ec83 and current9e correction: [Arc report](arc01-main-book/closing-report.md); shared/future-owner obligations retained | arc01-main-book; arc02-configured-collections |
| P3-17 | Rust implementation meets the selected craftsmanship checks. | Run the documented Cargo fmt/check/Clippy/test/rustdoc/doctest gates on supported stable/MSRV. Review typed boundaries/errors, ownership, dependencies, API docs, unused abstractions, and Rust CI extending the existing Perl gates with required real-TeX coverage. | correctness-grade | Rust Guidelines | open | Main-book portion independently proved at2e5ec83 and current9e correction: [Arc report](arc01-main-book/closing-report.md); shared/future-owner obligations retained | all arcs |
| P3-18 | Cancellation cleans up owned processes and reports failure. | Interrupt a real or synchronized fixture render, verify child reaping, intact sources/old outputs, usable logs, and no completed output. | serious | Robust CLI rendering | done | [Arc engineering row walk](arc01-main-book/closing-report.md), initial source2e5ec83; current runtime9e5c263/docs764e3bf correction verified; independent S1/S2/S3 proof | arc01-main-book |
| P3-19 | Locally distributable binaries work for macOS and Linux consumers. | Build chosen targets with the locked dependency set, run from clean consumer locations without Perl, generate both PDFs with documented external TeX prerequisites, and verify bundled usage instructions and checksums. | serious | Downloadable CLI goal | open | Pending | arc03-distributable-builder |
| P3-20 | Attribution, existing history, and David-owned decisions remain explicit. | Review scoped diffs and frozen refs, credit teaching and tooling contributors, preserve people/teaching copyright/rights and About/history separation; retire active language-specific filenames/crosslinks per Dec13 while retaining truthful historical evidence outside the product tree, and reconcile David feedback or selected reference changes with rerun comparisons. | serious | Attribution and pending content assessment | open | Main-book portion independently proved at2e5ec83 and current9e correction: [Arc report](arc01-main-book/closing-report.md); shared/future-owner obligations retained | all arcs |
| P3-21 | The final product tree contains no Perl code or references. | After both full-PDF parities and P3-22 replacement validation, execute authorized retirement across all tracked code/helpers/manuals/docs/generated metadata/archives/CI/tests/packages; preserve unique teaching material, rights and exact historical evidence in prior branches/planning. Prove both current Rust books still build. No extra deletion permission gate. | serious | Duncan Rust-only direction 2026-12-13 | open | Both PDF parities independently done at d65da85; fixture/CI validation and authorized retirement pending | arc02-configured-collections |
| P3-22 | Captured reference fixtures replace executable oracles without losing retained acceptance coverage. | Before retirement, independently capture/verify main and candidate teaching/content/hash/semantic/PDF evidence, map every still-promised test/CI obligation, migrate Rust tests and native real-TeX CI, and run complete validation without interpreter lookup or ignored/disabled substitutes. Explicitly retired non-M1 tools are accounted for, not claimed passing. | serious | Duncan Rust-only direction 2026-12-13 | open | Future Arc2 migration; current oracles/CI deliberately unchanged | arc02-configured-collections |
| P3-A1 | Arc 1 is independently accepted as a usable main PDF builder. | Read child ledgers and independently run the full main workflow through the public executable at the accepted source pin. | serious | Arc roadmap | done | Duncan explicitly accepted Arc1 2026-12-13; [formal close](arc01-main-book/closing-report.md#operator-composition-acceptance-and-formal-close--2026-12-13) | arc01-main-book |
| P3-A2 | Arc 2 composes staged and alternate-layout builds with the same pipeline. | Read child ledgers and independently reproduce both collections and alternate-layout builds at the integrated pin; verify P3-21/22 conditional retirement and replacement validation. | serious | Arc roadmap | open | Pending | arc02-configured-collections |
| P3-A3 | Arc 3 delivers and independently verifies the complete binary workflow. | Read child ledgers and repeat clean-consumer builds with locally packaged binaries on the selected supported targets. | serious | Arc roadmap | open | Pending | arc03-distributable-builder |
| P3-DOD | The selected teaching corpus and complete Rust builder are accepted by Duncan. | Perform a complete row walk, independent integrated main/staged/configured-layout and consumer verification, resolve or explicitly disposition findings, and record Operator acceptance. | serious | Project outcome | open | Pending | project |

## Publication-race witness

P3-14 incorporates the existing
[acceptance specification](../project02-perl-rehabilitation/rust-port-acceptance.md).
Its prior reproduction is evidence of the Perl defect and a Rust test input.
It is not evidence that Rust has resolved the defect.

## Initial disposition

24 rows are open. No arc is active and no implementation assignment is issued.
The detailed arc/slice ledgers will map their criteria to these project rows
without silently dropping obligations.

## Arc 1 planning refinement — 2026-11-30

The [arc plan](arc01-main-book/arc-plan.md) and
[first-slice ledger](arc01-main-book/slice01-first-pdf/ledger.md) now map the
initial implementation increment. This mapping is planning traceability.
All 24 project rows remain open.

## Repository refresh — 2026-12-08

Current source/integration pin is `408492d`; `3eb0f94` remains historical.
P3-04/05/13 now explicitly cover current/earlier source template layouts and
ancestor guards without renaming output paths. P3-17/20 retain current CI and
public documentation/credit obligations. The project's recorded fresh Perl
PDF baseline is context only. All 24 IDs and open statuses are retained.
P3-04 now also names Arc 2 for candidate-template default/fallback coverage;
other owners are unchanged.

## Maintenance refinement — 2026-12-12

The domain is Collection -> Topic -> Problem; category means topic. P3-16 now
makes read-only reuse and population growth explicit. All 24 criterion IDs stay
open with unchanged owners; they gate M1 builder parity. The design's
[MNT-01 through MNT-08](design.md#future-maintenance-acceptance-scenarios)
are pending acceptance seeds for follow-on M2, not implementation rows closed
by this project's builder checks. Before M2 dispatch, Duncan and the planning
contributor must open its implementation ledger and retain all eight scenarios.

## Execution refinement02 — 2026-12-12

Operator approved exactly the bounded private Unix child-cwd adapter and closed
lint boundary in the Slice1 parent-handle amendment. Current Slice1 assignment
is cc-prompt-iteration02.md. All earlier obligations and all existing criterion
IDs/statuses remain unchanged and open; API proof is not product acceptance.

## S1 review-ready checkpoint

S1-01 through S1-12 are independently done at f064d56; S1-DOD remains open
for Duncan review. See [CDC verification](arc01-main-book/slice01-first-pdf/cdc-verification.md).
All rows at this higher scale remain open; no whole-main or arc composition
acceptance is inferred from the two-specimen increment.

## Arc 1 engineering endpoint — 2026-12-12

Eight single-Arc main-book technical criteria are independently done at2e5ec83.
Shared criteria retain their Arc2/all-arcs owners and remain open; their main
portion has evidence, not whole-project acceptance. P3-A1 remains open pending
the existing A1-DOD Duncan composition review. Arc2/3, staged/alternate layouts,
packaging, final project owner acceptance and M2 remain outside this result.

## Corrected Arc1 endpoint — 2026-12-12

The existing eight done main-only criteria retain their independent original
proof and current runtime9e/docs764e correction review. A1-03/A1-07 and all S3
rows are reclosed; grammar escaping is repaired, not deferred. Mixed/future
criteria remain open with their owners. P3-A1/A1-DOD await Duncan composition
review; no whole-project or next-arc acceptance is inferred.

## Rust-only transition — 2026-12-13

26stable IDs now include new open P3-21/22, owned by future Arc2. Earlier
24-row totals describe earlier checkpoints. Existing done main/runtime proof
is not relabelled as complete retirement. P3-20 exact-byte wording is superseded
only for language-specific active references, retaining people/rights/facts.
Both-parity deletion is already conditionally authorized, not a new approval
request. Current turn changes docs/plans only; actual code/oracles/CI stay.

## Rust-only docs accepted — 2026-12-13

Current active documentation is independently accepted at6383dfb, runtime9e
unchanged. Main-book P3-15/17/20 portions include the current Rust-only guidance,
limited-selector prerequisites, preserved people/rights/teaching facts and exact
retired-record witnesses. All1936 protected files remain unchanged. Shared
whole-project obligations stay open; P3-21/22 specifically remain open for
both-parity fixture/CI migration and already-authorized retirement in future
Arc2. P3-A1/A1-DOD await the existing Duncan composition review.26stable IDs
remain; this correction closes no future/staged/package criterion.

## Arc1 accepted; Arc2 active — 2026-12-13

Duncan explicitly accepted Arc1 and authorized Arc2 with unchanged models.
P3-A1 is done;26stable IDs now contain9done/17open rows. Arc2 maps candidate,
configured-path, shared safety/identity and P3-21/22 retirement obligations in
its own ledger; Arc3/package/final project owner judgments remain open.

## Candidate accepted — 2026-12-13

P3-02/04 are independently done at d65da85;26stable rows now contain11done/15open.
C1 closes all8 child rows/A2-01. P3-05 and shared configured/consumer/ownership/
craft rows remain open. The exact snapshot-root source-mapping failure stays
owned by C2. P3-22 includes newly added tests/candidate.rs executable-oracle
coverage; both parities permit the planned sequence, never a premature purge.
