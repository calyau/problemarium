# Arc 1 acceptance ledger

status: closed; Duncan composition acceptance 2026-12-13

A1-01..08 are done after the independently accepted Rust-only docs correction;
A1-DOD is done after Duncan’s explicit composition acceptance. See [arc plan](arc-plan.md) and the
[project ledger](../ledger.md). Future evidence must name its source revision,
runtime and scope, and distinguish implementation attestation from independent
reproduction.

Execution is active under the project plan's 2026-12-12 Arc 1 authority.
Historical all-open notes below describe prior checkpoints; the current table
and accepted slice records govern.

| ID | Criterion | Verify | Significance | Origin | Status | Evidence | Owner |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A1-01 | The first useful Rust PDF increment is independently accepted. | S1 open-set criteria and fresh reviewer run of the actual executable. | serious | P3-03/11/12/14/15/17/18 | done | [Accepted S1](slice01-first-pdf/cdc-verification.md#operator-acceptance-and-formal-closure--2026-12-12) | slice01-first-pdf |
| A1-02 | The full main inventory and rendered collection match the selected reference. | Fresh Perl/Rust main builds and whole-population inventory, title/order/reference/solution-state comparison. | serious | P3-01/04/07/08 | done | [Accepted S2](slice02-complete-main/cdc-verification.md) | slice02-complete-main |
| A1-03 | Configuration, default layout, and future inventory reuse compose. | Actual layered/default configuration runs, current/earlier complete-directory template selection and books ancestor guard; unchanged output/namespace bases; direct read-only library inventory/validation without TeX on added-problem/new-populated-topic fixtures, with logical identities distinct from physical paths and no hard-coded population. | serious | P3-06/16 | done | [Corrected grammar independently verified](slice03-portable-main/cdc-verification.md#docs-and-approved-grammar-corrections); prior default proof retained. [S1 configuration/library proof](slice01-first-pdf/cdc-verification.md); [S2 current workflow](slice02-complete-main/cdc-verification.md) | slice01-first-pdf; slice02-complete-main |
| A1-04 | All main figures and downloads remain correct. | Whole-main figure geometry/render review and every attachment path/role/hash; relocated reader actions. | serious | P3-09/10 | done | [Full main geometry/export proof](slice02-complete-main/cdc-verification.md); [80 actual reader downloads](slice03-portable-main/cdc-verification.md) | slice02-complete-main; slice03-portable-main |
| A1-05 | All supported build failures and competing publications preserve inputs and outputs. | Failure injections, snapshots, source-change checks, cancellation and the inherited concurrent-publication cases on macOS/Linux. | serious | P3-11/12/13/14/18 | done | [S1 safety/failure matrix](slice01-first-pdf/cdc-verification.md); [unchanged 2e5 runtime gates](slice02-complete-main/cdc-verification.md); [real full-engine interruptions](slice03-portable-main/cdc-verification.md) | slice01-first-pdf; slice03-portable-main |
| A1-06 | The complete main book works on both supported operating systems. | Independent actual macOS and strict case-sensitive Linux runs with exact-case TeX behavior and documented tool versions. | serious | P3-07/11/17 | done | [Independent native Mac/Linux consumer proof](slice03-portable-main/cdc-verification.md) | slice03-portable-main |
| A1-07 | Machine output and source-facing documentation describe the delivered implementation. | CLI success/failure/format/help examples, JSON parsing, log isolation, inventories, Cargo/rustdoc gates, Rust/real-TeX CI alongside Perl, current build docs/LLM skill and docs readback. | serious | P3-15/17 | done | [Rust-only docs/rights independently accepted](slice03-portable-main/cdc-verification.md#rust-only-docs-correction--2026-12-13); original runtime/consumer proof retained | all slices |
| A1-08 | Credits, content pin, and pending owner decisions remain accurate. | Scoped source diff, retained original refs/notices, exact README credits and About/history boundary, selected pin and any content-change rerun record. | serious | P3-20 | done | [Rust-only docs/rights independently accepted](slice03-portable-main/cdc-verification.md#rust-only-docs-correction--2026-12-13); original runtime/consumer proof retained | all slices |
| A1-DOD | The slices compose into the full main Rust builder. | Independent integration-pin full run, all arc/project-row reconciliation, and Duncan review. | serious | P3-A1 | done | Duncan explicitly accepted Arc1 2026-12-13; [formal close](closing-report.md#operator-composition-acceptance-and-formal-close--2026-12-13) | arc composition |

## Repository refresh — 2026-12-08

A1-03/07/08 reflect the `408492d` template layout, inherited docs/CI and public
history/credit boundaries. Existing Perl evidence is linked from the project
plan; it is not Rust acceptance. All nine rows remain open with the same owners.

## Maintenance refinement — 2026-12-12

A1-03 carries M1's reusable read-only population/identity checks from P3-16.
All nine criterion IDs stay open with unchanged owners. MNT source-writing
scenarios are future M2 obligations, not implied by these builder checks.

## Execution refinement02 — 2026-12-12

Operator approved exactly the bounded private Unix child-cwd adapter and closed
lint boundary in the Slice1 parent-handle amendment. Current Slice1 assignment
is cc-prompt-iteration02.md. All earlier obligations and all existing criterion
IDs/statuses remain unchanged and open; API proof is not product acceptance.

## S1 review-ready checkpoint

S1-01 through S1-12 are independently done at f064d56; S1-DOD remains open
for Duncan review. See slice01-first-pdf/cdc-verification.md under Arc 1.
All rows at this higher scale remain open; no whole-main or arc composition
acceptance is inferred from the two-specimen increment.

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

S2 all10 rows accepted at2e5ec83. A1-02 done; shared configuration/safety/docs
and all-download/native composition rows remain open through S3/arc review.

## Engineering endpoint checkpoint — 2026-12-12

All three slices are independently closed. Separate actual Mac/native Linux
integration-pin check/generate-only/full-render and project-row reconciliation
are complete; see closing-report.md and cdc-retrospective.md. A1-DOD remains
open solely for the existing Duncan composition review. Arc1 is proposed-done,
not formally accepted/closed; no next arc or remote action is authorized.

## Corrected engineering endpoint — 2026-12-12

Current source764e3bf/runtime9e5c263 has independent Mac63/nativeLinux65 and
actual documented main workflow/original grammar reproducer proof. All eight
technical rows are done; only A1-DOD Duncan composition review is pending.
Historical2e consumer/80UI proof and earlier checkpoints retain their pins.

## Dec13 Rust-only docs transition

A1-07/08 reopened only for the explicitly changed active-doc/reference/rights
policy. All source/native/reader proof remains pinned; conditional final purge
belongs to P3-21/22 in future Arc2, not a current deletion or new approval gate.

## Rust-only docs reclosure — 2026-12-13

A1-07/08 are independently done at docs6383dfb/runtime9e; all eight technical
rows done. Only A1-DOD remains open for the existing Duncan composition review.
The14-file active-doc cleanup is complete; future P3-21/22 retirement and
fixture/CI replacement remain open, without a new deletion permission gate.
