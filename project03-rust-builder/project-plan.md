# Project 3 — Rust book builder

name: Rust book builder
project: project03-rust-builder
status: draft
created: 2026-11-30
plan-version: 1.0
owner: Duncan McGreggor
content-owner: David Trumper
target-version: 2.0.0
source-reference: 3eb0f94f2d207ebc06c48daa6dccd09af14ee9cd
planning-branch: planning
planning-worktree: /Users/oubiwann/lab/calyau/problemarium/.worktrees/planning
related: project02-perl-rehabilitation

## Outcome

David or his LLM can run a downloadable Rust CLI against the existing archive
and generate the complete main or staged book, through actual pdflatex
execution to a checked PDF with usable downloads. TOML describes the document
layout, with the current organization supplied as the default configuration.
The same library inventory can later serve list and status commands.

This is a draft for Duncan's review. [The architecture](design.md) records
proposed implementation choices. [The ledger](ledger.md) defines observable
acceptance obligations. All implementation criteria are open.

## Confirmed scope and boundaries

Duncan selected Rust, clap, confyg, twyg, fully configurable document paths,
and an initial feature set limited to the maintained book builder's work.
On November 30 he confirmed that the first Rust version must invoke pdflatex
and deliver PDFs, and authorized drafting this plan.

The initial delivery covers both maintained Perl entrypoints, including their
generate-only option, collection discovery, ordering, exact filename handling,
reference identities and aliases, solution states, figures, script roles,
download exports, inventories, rendering diagnostics, and output safeguards.
The deferred concurrent-publication requirement is included.

Later capabilities include list/status commands, problem and batch addition,
updates, retirement, duplicate review, and standalone topic/selection builds.
Their extension points belong in the architecture. Their commands, mutation
protocols, storage, semantic analysis, and subset reference policies belong to
later scopes. The historical import and literal replacement utilities are
separate from the maintained builders and are outside this port.

Teaching content remains David's, with the confirmed student, faculty, TA,
and tooling credits retained. Mathematical changes and source-notice questions
remain with their established owners.

## Reference inputs and scope of comparison

The live release/1.1.x worktree was clean at the source-reference pin.
Use that pin as the engineering reference, including its source-symlink guard.
Saved products predate that guard but generation was previously checked to
preserve their drivers and inventories. Reproduce comparisons during this
project before claiming Rust compatibility.

Observed at planning time, rather than imposed as permanent collection limits:

| Collection | Topics | Problems | Nonempty solutions | Placeholders | Absent solutions | Downloads |
| --- | --- | --- | --- | --- | --- | --- |
| Main | 20 | 213 | 134 | 16 | 63 | 40 |
| Staged | 1 | 1 | 0 | 1 | 0 | 0 |

The saved main PDF SHA-256 is
`1d7046fd7c9c3a7f241cb2588c72bd8acf157285440b8db1321e7fa9f38fc7af`.
The staged SHA-256 is
`8ceae940854d75f45f90a8921d6287cf57ab15d7477bb6c998c47c467f0f66a7`.
They identify existing products. They are not required hashes for new PDFs
produced by another toolchain.

Main inputs are `Archive.pl`, `ArchiveNew.pl`,
`lib/Problemarium/Builder.pm`, both maintained TeX headers, saved inventories,
`docs/BUILDING.md`, and `t/build.t` and `t/book.t` at the source-reference pin.
Source paths in those records are relative to the selected release checkout.

Carry forward these existing records without duplicating their evidence:

- [Concurrent publication acceptance](../project02-perl-rehabilitation/rust-port-acceptance.md).
- [Project 2 verification](../project02-perl-rehabilitation/cdc-verification.md).
- `docs/provenance/HISTORICAL-ISSUES.md` and
  `docs/provenance/SOURCE-NOTICES.md` in the release checkout.

David's assessment of the content fixes and final Project 2 Operator
acceptance remain open. Planning and reference-driven engineering can consume
the concrete source snapshot. Any later approved content changes require an
explicit reference update and affected comparison rerun. Final acceptance of
the Rust teaching collection must use the content revision Duncan selects.

## Proposed architecture and initial CLI

One Cargo package contains a thin clap application and a library for
configuration, discovery, validation, LaTeX generation, rendering, and
publication. It starts with synchronous code and concrete domain types.

The proposed public operation is `problemarium build`, with collection,
source-root, output, config, pdflatex, generate-only, and output-format options.
Examples and exact spellings are in the design. Build defaults to PDF
production. The library exposes inventory and validation results for reuse by
future read-only commands.

Configuration controls source discovery and generated document paths,
including paths used by TeX and downloads. Shipping defaults and the documented
file are generated from or checked against one authoritative configuration.
Every behavior lands with its public command integration, documentation,
focused tests, and independent review.

## Arc roadmap

Arcs are planned at capability level. Detailed slice plans and assignments
will be prepared as each arc approaches execution.

| Arc | Usable capability and intended destination | Required inputs |
| --- | --- | --- |
| arc01-main-book | Build the complete main PDF through the Rust CLI, including default TOML, inventory, attachments, JSON results, actual rendering, and safe publication. Deliver source, user docs, and tests on the eventual 2.0 development branch. | Reviewed design and ledger, selected source/content pin, selected dependency/toolchain versions, execution authority and contributor assignments. |
| arc02-configured-collections | Build the staged collection through the same pipeline and build equivalent fixtures from substantially different configured directory layouts. Complete the layout contract across discovery, TeX, downloads, and output. Deliver on the same development branch. | Independently accepted Arc 1 pipeline and its default-layout comparison. |
| arc03-distributable-builder | Provide locally built release binaries and install/use instructions for macOS and Linux. Demonstrate both complete books using those binaries in clean consumer locations and independently verify project composition. | Accepted Arc 1 and Arc 2 capabilities, selected target architectures, available real runtimes and pdflatex dependencies. |

Arc 1 should be split into reviewable slices that each render a real, useful
input population. Its first increment may be a small existing topic fixture
through the public command, followed by complete-main compatibility. Its arc
exit requires the full main book. Detailed assignments must preserve all
project criteria and fit implementation plus correction/review headroom.

Arc 3 owns packaging and clean-consumer usability. Validation, documentation,
and safety implementation occur in the arcs where each behavior first lands.
For example, main builds already require source preservation and race-safe
publication in Arc 1.

## Definition of done

The Rust executable produces complete main and staged PDFs from the selected
source pin on macOS and strict case-sensitive Linux. Comparison covers source
selection, order, headings, references, solution states, figures, attachment
bytes/roles, and reader usability. The alternate-layout fixtures prove that
the configuration controls the entire document path pipeline.

Generation preserves source bytes and metadata. Failed and competing builds
preserve existing destinations. Machine output, error codes, diagnostics,
retained failure evidence, build provenance, and documented TeX prerequisites
are usable by an agent. Rust checks pass on the selected supported toolchains.

All ledger rows have explicit dispositions, independently reproduced evidence,
and the required composition review. Duncan gives final acceptance. Distribution
artifacts can be prepared locally before any separately authorized publication.

## Workflow and authority

Planning reuses the established orphan planning branch and worktree, following
the existing projectNN naming convention. This project uses project03-rust-builder.
Its draft documents are project-plan.md, design.md, and ledger.md. The design
exists to review architecture and compatibility decisions before implementation.

Only planning is currently authorized for Project 3. Project 2's Autonomous
Mode model assignments were scoped to Project 2. Project 3 contributor
assignments and any Autonomous Mode selection will be recorded when execution
is authorized. The default future arrangement is the framework's
Two-Contributor Workflow with independent acceptance.

Proposed future source branch/worktree names are release/2.0.x and
release-2.0.x, starting from the selected 1.1.x reference. These are proposals
for review. Plan approval, source worktree creation, implementation execution,
final acceptance, and publication are distinct decisions.

Slice and arc plans and ledgers follow the existing canonical layout. Issued
prompts are preserved and numbered on follow-up. Source commits list explicit
files. Reviewers independently reproduce substantive acceptance evidence.
Conflicts in content, compatibility, safety, or scope return to Duncan.
Merges, tags, remote pushes, public binaries, and releases need their own
authorization, including inspection of automatic pipeline effects.

## Decisions to settle before the first implementation assignment

1. Review the proposed command spellings, source/config path resolution,
   reference compatibility, JSON/error contract, and layout grammar.
2. Select and record Rust toolchain, MSRV, locked dependency versions, target
   architectures, and tested no-replace publication mechanism. Verify confyg's
   actual merge/error behavior and twyg's selected API against those versions.
3. Select the content/reference pin. If David's assessment is pending, record
   exactly which engineering comparisons can proceed and which content claims
   remain pending.
4. Confirm the source branch/worktree and implementation/reviewer arrangement.
   Prepare the first arc and slice open sets before assignment.

These are named implementation-entry decisions. The draft can be reviewed
and refined without resolving every later slice.

## Version History

### 1.0 — 2026-11-30

Initial draft after Duncan narrowed the first Rust delivery to current builder
functionality and confirmed PDF production through pdflatex. Records configurable
layout, future list/status reuse, the selected crates, and the previously
deferred publication-race acceptance. No implementation criteria are closed.
