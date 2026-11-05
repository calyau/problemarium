# Slice 1 — Safe book builder

status: closed
plan-version: 1.0
source-baseline: 24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0
current-assignment: cc-prompt-iteration04.md
workflow: two-contributor Autonomous Mode, Expedited

## Delivery

Replace the unsafe root execution path with a shared core-Perl builder and two thin maintained entrypoints. Users can regenerate the current 213-problem main book and single staged problem into a new output directory without changing teaching sources or previous outputs. Current mathematical content, labels and placeholder presentation remain the comparison baseline for Arc 2. Add documentation and meaningful regression checks with this capability. Historical generator variants receive syntax-only repair and explicit historical classification.

## Engineering decisions

The full implementation recipe and required reading are in the current prompt. Binding policy: explicit new `--output` directory, read-only discovery preserving directory IDs, deterministic lexical topic/problem/file order, fail on ambiguous case-insensitive matches even on macOS, exact selected filenames in the driver and a scoped figure-name map preserving original labels, cp1252 decoding declared, list-form child execution, checked staged completion and no replacement of existing output. Separate attachment destinations by topic/problem, preserving role. Build workspaces use read-only source symlinks; they do not duplicate the full archive. Failed staging/logs remain available. No source content edit is needed to repair case lookup. All eight Perl scripts must parse; historical variants are not supported runnable commands.

## Verification and evidence

Ledger S1-01 through S1-08 defines the gates. Real main/staged TeX builds are mandatory. `artifacts/` holds the first comparison outputs, CC execution/intake log and CDC independent checks because these are needed to reproduce and compare the corrected PDF. No whole-archive snapshot. Retain failed and successful diagnostics. Final project platform and content gates remain in the parent ledger.

## Author readiness

CDC inspected both root generators completely, both headers, README and complete original Perl/TeX reports at published baseline. Reproduced both syntax failures on Perl 5.44.0 without executing original generators; verified required core modules exist. No matching installed Perl/LaTeX domain skill exists; use actual source and installed perldoc plus testing real-substrate guidance. Resolved output/failure/case/role policy in prompt; controls discriminate old renumbering, shell use, ambiguity and hidden child failure. No mathematical/content decision is delegated. Reading intake and source state are required before CC edits. Known baseline labels/solution states remain Arc 2 obligations, not acceptance waivers.

## Assignment history

- 2026-11-04 — `cc-prompt.md`, initial assignment, active; CDC to separate Luna High CC, source mutation ownership begins on acknowledged intake. Five corrective iterations maximum. CDC owns planning/index; CC stages only explicitly listed source files and its allowed evidence log/output paths, never Project 1.

- 2026-11-04 — `cc-prompt-iteration01.md`, active, predecessor initial prompt: CDC corrects its erroneous prohibition on CC doer closing-report authorship. Initial implementation continues; no source/acceptance scope change, no budget reset. Initial prompt superseded as active assignment but binding recipe preserved. Late required-report recovery is recorded, not backdated.

- 2026-11-04 — `cc-prompt-iteration02.md`, active, predecessor iteration01; substantive correction after independent review of215da573. Four findings: actual primary filename consumption, source output containment, TeX comment parsing, retained root credits; README consistency. Prior36tests passed but did not discriminate these defects. Rerun strict-case Linux real TeX with casefold0 and affected safety/integration checks. No source/acceptance scope change or iteration-budget reset.

- 2026-11-04 — `cc-prompt-iteration03.md`, active, predecessor iteration02; finish same R3 across preserved CR/CRLF/LF line endings and fix disclosed positive-snapshot/normalized-outside oracles; document implemented output restriction and retain future binary goal. Source e7f52fb; earlier causal source-boundary/exact-primary repairs retained, no scope/gate/budget reset.

- 2026-11-04 — `cc-prompt-iteration04.md`, active, predecessor iteration03; complete selected filename/extensions through input/graphicx and finite PDFcase reader rules, real8variant builder integration. Source775672c; CDC acknowledges original stem-only design contribution. Existing exact-path acceptance/source scope unchanged; no budget reset. All prior other causal fixes retained.

- 2026-11-05 — closed at accepted source b4cb930 after independent functional reproduction and fresh independent documentation/arc gate; all eight child rows done. No scope change.
