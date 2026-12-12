# Implementation prompt — First Rust PDF

status: issued
issued: true
revised: 2026-12-12
source-reference: 408492de7f60b028e7458277dab1f5f833931f45
assignment: project03-rust-builder/arc01-main-book/slice01-first-pdf

## Authority and entry

Duncan authorized Arc 1 Autonomous Mode execution on 2026-12-12 after any
needed first-slice review. CDC reviewed the packet and issues this assignment.
CDC is OpenAI gpt-6.1-sol High; CC is OpenAI gpt-6-luna High. No substitutions.
This authority supersedes older draft-only gates in the referenced documents.
Use the planning commit containing this issued prompt as the approved packet;
record its actual hash during intake. Source worktree is now
/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-2.0.x on release/2.0.x,
starting at 408492de7f60b028e7458277dab1f5f833931f45. Verify before edits.

The eventual delivery is a source commit on the approved release/2.0.x
development branch. Scope is the first usable PDF build through Rust/clap,
Confyg-based layers, twyg logs, generation, real pdflatex, and safe publication.
The source reference remains read-only evidence. This is an M1 builder slice.
Use Collection -> Topic -> Problem; category means topic. The design's proposed
maintenance APIs and MNT scenarios are follow-on M2 contracts, not instructions
to implement source writers, placeholder APIs or persistent identity storage.

## Required reading before dependent edits

Paths below are relative to this planning slice unless an absolute source
location is given. These documents are currently draft working-tree inputs.
At issuance, bind this manifest to the approved planning commit.

| Order and category | Material and extent | Purpose |
| --- | --- | --- |
| 1 Required-full | This cc-prompt.md, slice-plan.md and ledger.md. | Active scope, recipe and exact acceptance. |
| 2 Required-section | ../../project-plan.md, Outcome, Confirmed scope and boundaries, Milestones and maintenance readiness, Reference inputs and scope of comparison, Workflow and authority. | Project contract and authority. |
| 3 Required-full | ../arc-plan.md and ../ledger.md. | Arc scope and future ownership. |
| 4 Required-section | ../../design.md, Runtime shape, Inventory and domain types, Maintenance API refinements, Filesystem and publication guarantees, Rust craftsmanship and verification, Arc 1 design refinement. | Architecture context and narrow first-slice decisions. |
| 5 Required-full | Reference source lib/Problemarium/Builder.pm, Archive.pl, books/main/ArchiveHeader.tex and books/main/nosolution.tex at the source-reference pin. | Full current generation path and teaching macros. |
| 6 Required-section | Reference source t/build.t public discovery/output/symlink/executable cases and t/book.t fixture setup plus reference/geometry/state assertions. | Existing behavioral oracles. |
| 7 Required-data | Both selected problem directories at the pin, byte/path/mode/hash census; inventory rows for their two keys from books/main/inventory.json (historical output-base fields remain verbatim). Read selected primary/solution text fully. | Verify exact title, figures, export and missing written answer. |
| 8 Required-full | ../../../project02-perl-rehabilitation/rust-port-acceptance.md. | Barrier-based publication regressions. |
| 9 Required-full | Local rust-guidelines/SKILL.md at the installed skills root. | Rust-specific route and anti-pattern policy. |
| 10 Required-section | Rust guides 11-anti-patterns.md, Summary of Anti-Patterns and Critical Reminders for AI; 12-project-structure.md PS-01 through PS-05; 05-type-design.md TD-02/03/06; 03-error-handling.md EH-01/04/08/12. | Concrete types, visibility, ownership and error contracts. |
| 11 Required-section | Rust CLI guides 02-argument-parsing.md clap derive/typed choices, 03-error-handling.md CLI-55/56, 04-output-and-ux.md CLI-21/27, 05-configuration.md CLI-31/32, 06-testing.md CLI-34/37/38. | Interface and proof quality. |
| 12 Required-section | Published dependency sources named in slice-plan.md, Proposed toolchain and dependency selection, inspect the exact cited APIs and Confyg merge behavior. | Avoid assumed version-sensitive signatures. |
| 13 Required-full | Reference source .gitignore, .github/workflows/ci.yml, README.md and docs/BUILDING.md. | Inherit exclusions/Perl CI, current public copy, exact credits and source/output bases. |
| 14 Required-full | Reference source docs/skills/generate-pdf/SKILL.md, setup.md and troubleshooting.md; docs/PROJECT-HISTORY.md and old/README.md. | Extend existing workflows, preserve history boundaries and current move map. |
| 15 Required-section | ../../design.md, Current defaults and earlier source layouts, Repository and documentation integration; ../../project-plan.md, Existing post-cleanup PDF evidence. | Current baseline and complete-directory selection; recorded Perl evidence is not Rust acceptance. |

The installed skills root is
/Users/oubiwann/Library/Application Support/ChatGPT-Profiles/personal/codex-home/skills.
Reference source checkout is
/Users/oubiwann/lab/calyau/problemarium at 408492d (main; release/1.1.x is aligned).
The eventual implementation checkout must start from the refreshed integration
base, not the historical 3eb0f94 reference.
Verify their availability in the executing environment. Load the framework's
applicable workflow/intake instructions as required by local guidance.

Recover any truncated required reads. Record exact loaded extents, pinned or
dirty state, data queries, and conditional omissions in artifacts/execution-log.md.
Before source edits, give a concise source-cited contract readback covering
scope, API/results, configuration merge, snapshot/render/publication order,
failure/cancellation, test oracles and the authority gate. Source hashes or
file existence alone are not a reading/comprehension record.

## Implementation spine

Use slice-plan.md sections Contract and implementation decisions and Proposed
files and implementation recipe as the detailed implementation route.

1. Recheck source/plan drift and execution authority. Establish the Cargo
   package and locked proposed dependencies on Rust 1.95.0.
2. Wire thin main to typed config and one library build. Configure twyg stderr
   and explicit JSON/error/exit routing with clap try_parse.
3. Implement one-source Confyg reads and Problemarium overlays. False, zero,
   empty strings and arrays must replace earlier values. Validate compiled
   patterns/templates, explicit path anchors and known fields. Resolve one
   complete template directory from configured candidates; guard books and
   selected paths and retain earlier-layout fallback only for absence.
4. Discover/validate an owned domain inventory from a private byte-preserving
   snapshot. Retain source-relative exact filenames and compatibility keys.
   Use the maintained header/placeholder and generate driver/downloads.
5. Render three actual checked pdflatex passes from the snapshot. Capture
   logs, validate final references/PDF/geometry, rescan original input and
   atomically publish with rustix RenameFlags::NOREPLACE.
6. Wire cancellation flags, owned child group termination and reaping.
   Retain failure stage/log context. Report success only after publication.
7. Exercise the actual CLI, direct reusable library operations, real fixture
   rendering, failure injections and supported-platform publication cases.
   Exercise read-only inventory growth with an added problem and a new populated
   topic using library_population_growth; logical keys stay distinct from paths.
   This is disposable test setup, not a product maintenance operation.
   Land user docs and tests with this usable increment. Include current/earlier
   template-layout regressions, retain archive/ output and Problems namespace,
   extend existing docs/LLM skill and CI, and keep worktree/target ignores.
   Preserve README About/history boundaries and exact copyright/credits.

Private helper factoring is local discretion. The two source specimens are
test inputs, never production selectors. No Perl delegation from production
Rust is allowed. Full-main/staged, alternate asset layouts, editing and
standalone selection commands retain later owners.

## Verification and expected return

Run the exact Cargo gates and acceptance-to-test mapping in slice-plan.md.
The real specimen must produce two topics, two problems, absent/nonempty
written-solution states, four selected figures and one solution-role
diffplot1sol.m with source-identical bytes. Derive exact source titles and
page count from the actual reference; report mismatches instead of changing
expected results to fit Rust.

Run safe publication tests on actual macOS and Linux. Record unavailable
required runtime as pending acceptance, never as a successful skip. Production
source must not grow barrier hooks merely for these tests.

Return source commit, explicit file list, full ledger disposition, commands
and exits, comparison/evidence paths, platform coverage, any justified private
implementation deviations, and remaining limits. The implementation report
is proposed-done until independent reviewer reproduction and Duncan review.

Expected supporting evidence belongs in this slice's artifacts/ directory.
Use execution-log.md for intake and command results, retaining comparison
outputs when they serve reproduction. Close/review documents are written
only when there is an actual implementation to assess.

Stop and surface source/contract drift, inaccessible required sources,
dependency incompatibility, unavailable required platform, or any proposed
change to configuration/identity/output/failure semantics. Do not silently
choose new public behavior. Commit explicit approved source filenames and
preserve unrelated working changes.

## Draft refresh — 2026-12-08

Updated for the cleaned `408492d` baseline and matching Arc 1/Slice 1 version
1.1. This is an edit to an unissued prompt, not a new execution assignment.

## Maintenance refinement — 2026-12-12

Aligned the reading manifest, domain terms and population-growth proof with
Arc 1/Slice 1 version 1.2. Builder parity stays first; M2's preview/apply APIs
remain unimplemented proposals. This prompt is still unissued.

## Issued execution and file ownership

Implement and self-review this initial assignment; return to CDC for independent
acceptance. Do not stop at intake/readiness. Read collaboration-framework and
its CC intake contract plus the required manifest completely, using bounded
reads and recovering truncation. Record source-cited readback in the existing
artifacts/execution-log.md before dependent source edits. Prior draft footers
are historical refresh notes, not current execution holds.

CC is sole source mutation/index owner. Explicit source commit allowlist:
Cargo.toml, Cargo.lock, rust-toolchain.toml, config/default.toml;
src/main.rs, src/lib.rs, src/config.rs, src/collection.rs, src/discovery.rs,
src/validation.rs, src/output.rs, src/latex.rs, src/render.rs;
tests/common/mod.rs, tests/cli.rs, tests/build.rs, tests/output.rs;
README.md, docs/BUILDING.md, docs/CLI.md (only if needed),
docs/skills/generate-pdf/SKILL.md, docs/skills/generate-pdf/setup.md,
docs/skills/generate-pdf/troubleshooting.md, .github/workflows/ci.yml.
Private module/test-helper factoring preserving the contract may add paths,
but report exact filenames to CDC before staging. Commit only explicit filenames,
never git add -A or git commit -a. No source/planning mixed commits.
Teaching trees, templates, saved books, Perl witnesses, provenance, history,
old/, main and release/1.1.x are read-only. Inherit .gitignore unchanged.
CDC owns plans/ledgers and planning index; CC writes only slice evidence there.

Run cargo through ~/.cargo/bin if PATH needs it, with /Library/TeX/texbin for
host TeX. Default exec currently fails on an inherited symlinked writable-root
configuration; require_escalated is the working authorized-task route. Do not
change Codex config to work around it. Linux image preparation is owned by root;
coordinate through CDC before runtime tests. Linux availability does not block
coherent implementation/host tests; acceptance cannot skip the real Linux gate.

Use source-checked Confyg/Twyg/clap/rustix/signal-hook APIs, not remembered ones.
Confyg add_file silently ignores missing files; explicitly validate requested
file presence so E_CONFIG is preserved. Its one-source environment TOML scalar
mapping needs observed tests for false/zero/quoted text/underscores. Keep guides'
illustrative truthiness merges subordinate to this exact overlay contract.

Follow the full Cargo and behavioral gates. CC evidence must not pretend remote
CI ran. Keep real-TeX tests required. Missing substrate or defects are pending,
never accepted skips. Return source commit, full row evidence and any unresolved
limits; CDC will review and issue preserved corrections when necessary.
