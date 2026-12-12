# S1 independent CDC verification

status: accepted and closed after explicit Duncan review
reviewer: /root/project03_cdc — selected OpenAI gpt-6.1-sol High
implementer: /root/project03_cdc/cc_slice01 — selected OpenAI gpt-6-luna High
source: f064d5608baa88d46067a04cf62c7623bdd4c98c, release/2.0.x
reference: frozen 408492de7f60b028e7458277dab1f5f833931f45
review date: 2026-12-12

CDC independently checked committed source and ran separate fresh Mac and native
Linux builds. All13 S1 rows are done following Duncan’s explicit review and
acceptance recorded below. This is the two-specimen first increment, not full-main,
Arc1, portable-distribution or teaching-content acceptance. No unresolved
engineering finding or deferred engineering row remains. CC's closing-report.md
is its proposed return; its all-open wording describes submission before this
CDC ledger update.

## Reproduction and platform results

[Mac result](artifacts/cdc-f064d56/mac/result.json), [log](artifacts/cdc-f064d56/mac/gates.log)
and [runner](artifacts/cdc-f064d56/mac/run.py) record independent fmt, locked/offline
all-target check, strict Clippy, tests, warnings-denied rustdoc, release and
unchanged parent-retarget probes, all exit0. Mac ran43 tests:5 unit,16 build,
7 CLI,15 output; zero ignored. Rust/Cargo1.95.0, Darwin arm64 UID501,
TeX Live2020, Perl5.44.0 and Poppler26.04.0.

[Linux gates](artifacts/cdc-f064d56/linux/gates.json), [log](artifacts/cdc-f064d56/linux/container.log),
[command](artifacts/cdc-f064d56/linux/command.json) and preserved setup/runner
record the same checks, all exit0,45 tests:5 unit,17 build,7 CLI,16 output;
zero ignored. Native aarch64 Linux7.0.14, Rust/Cargo1.95.0, TeX Live2022/Debian,
Perl5.36.0, Poppler22.12.0. Image digest
sha256:d9f8e1e8df6af46453ebb95cb2762dcf45106dd4606b6a2def06c97ad4b219d0.
Checkout, target and behavioral trees were container-native /tmp, UID1000,
case-sensitive; network disabled, texmf_casefold_search=0, --init. Host source
objects/registry/fixture mounts were read-only. Linux-only tests exercised case
ambiguity and unreadable-file behavior without root privilege. No accepted skip.

The d95f4f6 candidate was superseded only by f064d56's five-case current/legacy
template symlink test addition. The committed runtime did not change. Earlier
92a60ce/71d716e checkpoints are not final acceptance; the71 Linux strict-lint
failure was corrected before the complete final run. Raw work remains under
/private/tmp/problemarium-p3-cdc-f064-qc0bk0ku; substantive logs/results and the
actual consumer PDF/script are copied into this canonical artifacts directory.
Temporary Cargo targets, full workspaces and rendered comparison PNGs are not
promised durable artifacts. Their recorded page hashes and final PDF remain.

## Row walk

### S1-01

Done. Fresh frozen-408 Perl and final release binary rendered the exact two-topic,
two-problem fixture with four figures, absent/nonempty solution states and one
solution script. [Comparison](artifacts/cdc-f064d56/mac/comparison.json) records
commands, binary hash and actual10-page outputs. Linux suite independently runs
the fresh Perl/Rust actual-TeX comparison on its own filesystem/engine.

### S1-02

Done. Actual generate-only tests use absent TeX, assert rendered=false and
complete driver/inventory/private snapshot/export with no PDF claim. The public
library population test needs no TeX. Final platform suites reproduced these.

### S1-03

Done. Source/API review plus both suites confirm defaults, source-root file,
explicit cwd-relative file, exact supported environment, then CLI presence-based
overlays. False/zero/empty/list replacement, malformed/unknown/missing explicit
config and anchors are covered. Confyg's published environment scanner is
adapted privately without process environment mutation. Whole preferred template
directory wins; absent preferred permits legacy fallback; incomplete preferred
fails without file mixing. Current/legacy marker and symlink fixtures passed.

### S1-04

Done. Direct read-only inventory/validation growth adds a problem and populated
topic, deriving counts and preserving logical Collection/Topic/Problem keys
apart from physical paths. Shared P/S alias candidates match driver ambiguity
semantics. Production has no specimen IDs, writer API or M2 stub. Concurrent
library builds preserve caller cwd.

### S1-05

Done. Both suites reject selected input/topic/attachment/books-ancestor/template
directory/header/placeholder symlinks. Native Linux proves case-ambiguous input
rejection. Required primary/missing/unreadable cases and no-publication/source
census checks passed.

### S1-06

Done. Controlled copy/render source mutations yield E_SOURCE_CHANGED without
mixed publication; byte/path/mode/mtime censuses prove preservation of unmutated
inputs. The final independent real build compared all18 specimen entries before
and after, unchanged. Held directory readers bind all private snapshot consumers.

### S1-07

Done. Final fresh driver bytes, extracted text and geometry match Perl. All ten
page PNGs are byte-identical under the same host engine; their hashes are in the
comparison. CDC visually inspected actual Rust pages4 and9: figures, captions,
text, code/download fit and remain legible. Inventory comparison preserves every
Perl semantic field/value while allowing the documented additive Rust metadata.
The initial whole-object comparison mistakenly rejected those additions; its raw
products were preserved and the explicit corrected rule is recorded. PDF byte
hashes differ, as expected from metadata; no PDF-byte parity claim.

The [relocated final PDF](artifacts/cdc-f064d56/mac/consumer/archive/Archive.pdf)
and adjacent Auxfiles are copied independently. [Actual PDF.js click](artifacts/cdc-f064d56/mac/viewer/viewer-results.json)
opened10 pages and clicked page9's script annotation, downloaded diffplot1sol.m,
151 bytes, SHA256 ae7487c83371ec26adf6616cb334c0cd1721d4fcb56885664ec43974ae010ada.
Official PDF.js6.5.438, Playwright1.62.1, isolated Chrome159.0.8154.58, explicit
docBaseUrl, loopback HTTP, external requests blocked. This proves the configured
reader interaction, not native Preview/file:// or universal reader behavior.

### S1-08

Done. Final real rendering and negative fixtures cover unavailable/nonexecutable/
relative renderer, bad exit/signal, empty PDF, malformed geometry and final
references. Stage/code/log diagnostics and preserved input/old-output assertions
passed. Actual pdflatex symlink argv0 is preserved and real TeX succeeds.

### S1-09

Done. Mac and Linux exercise actual rustix NOREPLACE backends, empty/sentinel
late destinations, same/distinct valid writers, unchanged losing destination
inode/bytes and unmixed winner. No check-then-rename or overwrite fallback.
Unchanged external version/pass parent-retarget probes pass on both final
binaries, with no replacement-source changes or publication/artifact claims;
retained paths resolve to actual moved stages with matching dev/ino. Original
failing-binary evidence is retained in cdc-initial-review.

Stage basename kind/dev/ino checks before publication and held-parent destination
identity checks after rename reject the tested rebinds. Kernel destination
no-overwrite is atomic; the surrounding identity observations are separate.
The builder owns its private namespace. Arbitrary same-UID mutation is not
serialized, and no claim of atomic source authentication is made. Observed
postcondition failure returns error without artifact claims or potentially
unsafe rollback/deletion of externally rebound entries.

### S1-10

Done. Final CLI suites prove original flat schema1 success/error envelope,
argument/config/bootstrap/format/help/version/-- handling, log isolation and
exit statuses. BrokenPipe preserves build outcome; other result-writer failures
return error and identify any successfully published output.

### S1-11

Done. SIGINT/SIGTERM version/render barriers and direct-child/nonzero/success
paths prove process-group cleanup, descendant termination, waits, retained
logs, unchanged source and no cancellation publication. The original independent
successful-renderer descendant leak was repaired and regressions reproduced.

### S1-12

Done. Locked toolchain/dependencies, fmt/check/strict Clippy/test/rustdoc/release
passed independently on both platforms; the doctest harness has zero doctests.
Source/API review confirmed typed IDs/errors, owned descriptors, narrow public
read-only library and no added dependency/helper/public API for the adapter.
README copyright/credits and About/history/source records are unchanged; docs
BUILDING/CLI and existing generate-pdf skill were extended. PROB_OUTPUT examples,
layer anchors, error/status/runtime distinction and frozen-pin scope agree with
implementation. CI adds real-TeX Rust Mac/Linux jobs and preserves Perl checks;
its source/actions were checked, but hosted CI was not triggered and is not
claimed green. Release binary also rendered with PATH=/nonexistent and absolute
pdflatex, proving no runtime Rust/Cargo/Git/Perl lookup for this build.

The approved adapter alone registers pre_exec in src/spawn.rs with one local
unsafe allowance. It owns a >=3 CLOEXEC duplicate fd until exec; child callback
only fchdir and raw errno conversion. Pinned std/rustix APIs and signal-safety
reasoning were reviewed in the approved amendment; no allocation/env/locks/logs
or parent cwd mutation in the closure. Every other module/bin/build/test forbids
unsafe. CDC independently [checked copied actual f064 source](artifacts/cdc-f064d56/mac/unsafe-boundary/result.json):
baseline check0; injected unsafe in forbidden directory.rs check101 specifically
unsafe lint with forbid declaration. Production checkout untouched.

## Disposition, bubble-up and next gate

All observed serious/correctness issues were repaired and final regressions
reproduced. The original parent write-through, stale retained paths, stage
basename substitution, header/argv0, alias, output collision, decoding and
process cleanup failures remain in the execution log/initial-review evidence.
Undefined Windows-1252 text bytes reject losslessly; the active frozen text audit
found none, valid profiles match Perl, raw-copy payloads stay unchanged. This
approved clarification is not retrospective relabeling of malformed Perl behavior.

S1-DOD explicitly says “then Duncan review.” The project-management guide says
“Pending independent or Operator gates remain pending even at the authorization
endpoint” (guides/README.md174–175), consistent with engineering methodology's
Autonomous existing-gate contract. Duncan review is therefore binding. At the initial review-ready checkpoint, no new implementation approval was
requested and main synchronization/S2 were held. The acceptance section below
records that Duncan subsequently satisfied this gate.

After acceptance, revalidate latest main and perform the already-authorized local
main→release/2.0.x sync with deliberate semantic docs/workflow reconciliation
before S2. Current main/release1.1 fc63ef9 are not frozen408 oracles. Full213-main,
whole-main figure/download interaction, portable-reader composition and final
Arc1 review remain their later-slice owners. Project and Arc ledgers stay open.
No push, tag, publication, protected-branch merge or M2 work occurred.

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

## Bubble-up to the arc

S1 delivered the small real-PDF pipeline assigned by the arc roadmap; all13
rows closed without deferral or silent drop. The CC return is preserved, all
issued prompts remain immutable, and the artifact inventory is the existing
artifacts/cdc-reference, cdc-reference-linux, cdc-initial-review,
cdc-92a60ce-linux, cdc-f064d56 directories plus execution-log.md; the durable
review PDF/script override is recorded in the plan/log. The approved adapter,
descriptor-relative pipeline and identity postchecks are incorporated into the
arc contract. The explicit post-S1 current-main sync requires updating the arc
body/reference before S2; full-main and portable-reader obligations retain
S2/S3 owners. No whole-main acceptance is inferred.
