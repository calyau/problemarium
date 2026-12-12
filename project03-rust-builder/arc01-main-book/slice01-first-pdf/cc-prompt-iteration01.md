# CC refinement 01 — preserve the issued CLI contract

status: issued
issued: 2026-12-12
assignment: project03-rust-builder/arc01-main-book/slice01-first-pdf
predecessor: cc-prompt.md
source-reference: 408492de7f60b028e7458277dab1f5f833931f45
source-state: ongoing CC implementation on release/2.0.x; no source commit yet

## Authority and scope

Execute this refinement and continue the complete initial slice assignment.
Duncan's Arc 1 Autonomous Mode authority and exact CDC/CC model selections
continue unchanged. No new behavior, source-content edit, dependency family,
extra contributor or external action is authorized. CDC remains independent
of implementation authorship. All 13 slice rows stay open. This is the first
numbered refinement; earlier source checkpoints were part of the ongoing
initial self-review, not accepted implementation or completed review returns.

## Required reading and intake

Read this prompt fully, then slice-plan.md sections Command and results,
Types and entry points, Snapshot/generation/rendering/publication, Artifact and
inventory contract, and its current execution/assignment sections. The unchanged
cc-prompt.md, full slice plan/ledger and their required manifest still govern;
reuse text already reliably loaded in this context and reload anything lost.
Read Rust CLI-27, CLI-55 and CLI-56 completely if no longer reliably available.
Inspect current src/main.rs and its build/error consumers before edits.
Record current source/planning state and a concise correction readback in the
existing artifacts/execution-log.md. No additional permission is required.

## Findings in the actual new CLI

CDC inspected current src/main.rs after the first core compilation. This is
static source evidence during implementation; no complete candidate runtime
or full-slice verdict is claimed.

1. **S1-10, S1-12: result schema changed.** main::run currently returns
   {schema_version, ok, result}, and report_error returns {schema_version, ok,
   error}. The issued schema instead requires schema_version=1,
   operation="build", outcome="success" or "error", collection, rendered,
   output, artifacts, counts, diagnostic and retained_stage at their declared
   locations. Argument failures use that same error envelope. Success has a
   Boolean rendered flag; failed operations use null and empty artifacts, with
   counts present when discovery completed. Implement the specified data shape;
   do not change docs/tests to accept the accidental ok/result schema.
2. **S1-11, S1-12: main calls process::exit.** The issued contract and CLI-55
   require ordinary return through ExitCode so cleanup/flush guards run. Rewrite
   all normal help/error/success returns accordingly. Keep help/version archive-
   independent. Typed cancellation state should drive 130/143, rather than
   extracting a signal number from user-facing message text.
3. **S1-10, S1-12: stdout error semantics are lost.** write_document wraps a
   serde_json write failure with io::Error::other, which turns an underlying
   BrokenPipe into Other. Serialize to bytes and write through a stdout handle,
   or use another source-checked route that preserves ErrorKind. A successful
   build with closed result pipe returns 0 quietly. A failed build preserves
   its original nonzero status even if that pipe is closed. Other result-write
   failures return 1 and explicitly identify an already published output on
   stderr, preserving that directory.
4. **S1-10: avoid an unplanned repeated-format interface.** The initial design
   specifies one typed text/json choice. The new Vec/Append shape introduces
   normal successful repeated-option selection independently of clap defaults.
   Use the single typed format option and normal clap validity; keep the raw
   last-valid formatter scan solely for parse-error presentation before literal
   --. Exercise repetition/conflicts, invalid/missing values and -- through the
   actual binary, asserting the documented choice and clap result separately.

These repairs restore the original contract. They do not re-scope the slice.
Private code factoring is local discretion. A shared typed envelope helper in
src/main.rs or a small private module is reasonable; report any added file before
staging. src/error.rs is acknowledged as an allowed private module factoring.

## Tests and return

Run incremental cargo check when coherent, then the actual CLI against a fresh
fixture. Tests must assert exact original envelope field names/nullability,
stdout JSON isolation with logging/child failure, clap bootstrap formatting and
closed-pipe status/preservation. Do not derive expected schema from the current
implementation. Continue every initial requirement: real PDF and fresh Perl
comparison, generic library growth, configs/templates/symlinks/snapshots,
source-change/race/cancellation tests, documentation, required Cargo gates and
Mac/Linux execution. Linux remains pending the externally held Docker daemon;
continue supported host work, never report an unavailable check as a pass.

Return to CDC with exact source commit/files, per-row proposed disposition,
commands/results, original failed observations and corrections, platform limits
and artifacts. Commit explicit source filenames only. CDC owns planning/index;
CC may append evidence and author its actual closing report when ready.
