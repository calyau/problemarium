# First Rust PDF acceptance ledger

status: active

Read [slice-plan.md](slice-plan.md) for scope and exact setup/oracles.
All rows are open. Planned commands and crate source inspection are not
implementation or runtime evidence. The assigned reviewer independently
reproduces substantive results before closure.

Execution is active under the project plan's 2026-12-12 Arc 1 authority.
All acceptance rows remain open; historical draft notes below describe prior
planning state, not a new execution hold.

| ID | Criterion | Verify | Significance | Origin | Status | Evidence | Test owner |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S1-01 | The actual CLI renders the two-problem archive through pdflatex. | Fresh pinned specimen with two topics/two problems, four figures, absent/nonempty solutions and one solution script. Compare actual Perl/Rust content/order/refs/geometry. | serious | P3-01/04/08/09; A1-01 | open | Pending | real_two_problem_pdf |
| S1-02 | Generate-only produces complete inputs without requiring TeX. | Missing TeX fixture, rendered=false, expected driver/inventory/snapshot/export, no PDF claim. | serious | P3-03; A1-01 | open | Pending | generate_only |
| S1-03 | Config layers implement exact presence-based overrides and anchors. | Default/file/env/CLI collisions; false, zero, empty scalar/list overrides; unknown fields and explicit missing file; unrelated cwd; configurable complete-directory template preference/fallback and incomplete preferred-directory failure. | serious | P3-06; A1-03 | open | Pending | config_overlay_values and template_layout_compatibility |
| S1-04 | Discovery is generic and retains identities, states and roles. | Inspect read-only library inventory without TeX; exact keys distinct from paths; added-problem/new-populated-topic variants with derived counts and unchanged source census; no fixture IDs in production; placeholder/ambiguity cases. No M2 writer API required. | serious | P3-04/07/08/16; A1-03 | open | Pending | library and input_guards |
| S1-05 | Source and template symlinks are rejected before use. | Linked file/topic/books ancestor/template directory/header/placeholder under current and earlier layouts; no output publication or source changes. | serious | P3-12/13; A1-05 | open | Pending | input_guards |
| S1-06 | Source snapshot is coherent and original inputs are preserved. | Hash/path/mode/mtime snapshots and controlled source change during copy/TeX, error E_SOURCE_CHANGED, no mixed output. | serious | P3-12/13; A1-05 | open | Pending | input_guards |
| S1-07 | Driver and canonical export retain the intended bytes and references. | Fresh same-engine Perl comparison for books/main and archive template variants, unchanged archive/ output/Problems namespace, solution script hash/role and URI, stable P/S keys and direct figure fit observations. | serious | P3-08/09/10; A1-04 | open | Pending | real_two_problem_pdf and template_layout_compatibility |
| S1-08 | Rendering failures return actionable evidence. | Missing/relative executable, bad exit/signal, bad final refs/geometry, empty PDF; assert code/log path/stage and preserved inputs/old outputs. | serious | P3-11/12; A1-05 | open | Pending | render_failures |
| S1-09 | Atomic publication refuses competing destinations. | Inherited barrier-based empty/sentinel and two valid writers on actual macOS/Linux; intact existing inode/bytes and one unmixed winner. | serious | P3-14; A1-05 | open | Pending | publication_conflicts |
| S1-10 | JSON and exit behavior is deterministic and isolated from logs. | Success/error/config/argument/format/bootstrap cases and -- delimiter; JSON parses with logging and child failure enabled. | serious | P3-15; A1-07 | open | Pending | cli_help_and_format |
| S1-11 | Cancellation terminates owned processes and prevents publication. | Actual CLI SIGINT/SIGTERM during a process-group fixture; expected exit, child/descendant stop, retained logs and intact source. | serious | P3-18; A1-05 | open | Pending | interrupt_render |
| S1-12 | Cargo checks and documentation describe the usable increment. | Pinned toolchain/lockfile, fmt/check/Clippy/test/doctest/rustdoc, required Rust/real-TeX CI retaining Perl, exact CLI example, current build/LLM-skill docs, inherited ignores and exact README credits/history-boundary review. | serious | P3-17/20; A1-07/08 | open | Pending | Cargo gates and docs review |
| S1-DOD | A fresh reviewer reproduces this increment at its source commit. | Complete row walk and fresh actual fixture build plus applicable failure/platform tests, then Duncan review. | serious | A1-01 | open | Pending | independent review |

## Repository refresh — 2026-12-08

S1-03/05/07/12 explicitly include current/earlier template layouts, the books
ancestor guard, unchanged output/reference bases and inherited docs/CI. Use the
refreshed `408492d` specimen. All 13 rows remain open; no Rust run is claimed.

## Maintenance refinement — 2026-12-12

S1-04 strengthens generic read-only inventory reuse and population growth;
its library coverage includes the named library_population_growth oracle.
All 13 criterion IDs stay open with unchanged owners. M2's proposed source-writing
APIs and MNT scenarios are outside this slice; no placeholder API is required.

## Execution refinement02 — 2026-12-12

Operator approved exactly the bounded private Unix child-cwd adapter and closed
lint boundary in the Slice1 parent-handle amendment. Current Slice1 assignment
is cc-prompt-iteration02.md. All earlier obligations and all existing criterion
IDs/statuses remain unchanged and open; API proof is not product acceptance.
