# Slice1 — Candidate book through the shared Rust pipeline

status: accepted and closed at d65da85
created: 2026-12-13
plan-version: 1.5
source-entry: 6383dfbe942868a73f33643fa026afe98a95c7bc
reference: fc63ef9fc03a65a6cf740666341f5c5db5be926f
assignment: cc-prompt-iteration04.md

## Delivered increment

A user can select staged for check/build/generate-only without writing a config
or changing teaching data. The candidate book renders with correct placeholder,
figure, namespace and archivenew/ArchiveNew.pdf output; the main workflow stays
unchanged. This slice closes A2-01 and candidate portions of shared rows, not
alternate-layout or fixture/purge claims. Source implementation is CC-owned;
CDC independently accepts on committed Mac/Linux proof. No Operator slice gate.

## Design and scope

Both complete shipped collection definitions are embedded in config/default.toml.
Selecting key staged adds ONLY the config/staged.toml output defaults BEFORE
archive-root/explicit/env/CLI overlays. Physical roots/namespace never select a
profile. Both definitions remain available to strict whole-map deserialization,
so partial unused-profile overrides compose; only selected physical inputs are
opened. Main and candidate values/precedence remain preserved.

Add a named collection configuration boolean validate_order_identifiers, default
true for backward-compatible external profiles; main explicitly true, staged
false. Main continues unique numeric-capture validation. Staged preserves lexical
byte ordering and distinct physical problem identities without enforcing unique
numeric prefix captures; unprefixed topics/problems are supported. Its matcher
must capture all six existing names, using present empty order captures where
no prefix applies; normal three-digit problem prefixes produce the existing
stem. The historical numeric-leading stem rule removes four characters; preserve
it in the shipped matcher for supported paths and test the boundary explicitly
rather than silently treating every staged directory as a main identifier.
No stage/main hard-coded condition in discovery/render/output beyond selected
embedded default overlay selection. No new public type/API or dependencies.

No template edits are needed for default candidate parity: current candidate
header already embeds ProblemsNew/Auxfiles and matches the default snapshot and
book paths. Complete configurable TeX adaptation belongs to slice02 and remains
open, not inferred from a successful default render. Do not modify current
teaching files/saved books, the historical code/oracles/CI, private held-directory
adapter, publication semantics or source ownership. Keep Rust-only active docs.

## Verification and artifacts

Fresh archivedfc63 candidate comparison on Mac and native strict-case Linux:
all ordered inventory semantic rows/references/states, driver bytes, figure
geometry, text/pagecount and actual PDF actions; source paths/bytes/modes/mtimes
preserved. The observed baseline is1topic/1problem, placeholder,1figure,0downloads
and historically6pages, but derive current observations and explain disagreement.
Synthetic staged specimens prove unprefixed/topic display, numeric-leading stems,
same-prefix distinct paths, absent/placeholder/nonempty states, cross refs,
script/movie roles and exact export hashes. Positive current/absence-fallback
and incomplete/symlink/template-ancestor negatives use both collections.
Check/no-write and TeX-absent generate-only are truthful; config precedence,
selected-key versus namespace, unknown/disabled collection and invalid flags
must not regress. Full mandatory Rust gates run on both OS, including unchanged
real main and408specimen comparisons. No skip/ignored/native-host-bind substitute.
Actual relocated all-download composition is retained for the final slice;
zero-action real candidate PDF is checked honestly now. Main regression proof
is fresh because config/discovery changed. Docs/examples/nav/credits are checked.

Artifacts default to artifacts/ under this slice: use existing execution-log.md
for intake/commands/results and compact evidence needed for independent review.
No full duplicate archives or new harness framework. Exact committed candidate
then independent CDC fresh comparisons/selected visual review, all8row walk,
closing report/bubble-up and CDC retrospective close this slice.

## Applied guidance and author readiness

Rust CLI-31 MUST: defaults are lower precedence than every explicit source;
preserve presence-based overlay (Confyg false/empty merger caveat remains).
AP-09/25 AVOID: config/matcher/input failures use existing typed errors, not
panic/default fallback. AP-10 is about positional APIs; a named config boolean
expresses this existing per-profile check without a public bool argument.
Critical Rust ownership/RAII and validated private state: all original/snapshot
configs use the same selected profile and guard paths. No new unsafe/FD process
boundary. Testing discipline: real current candidate and full-main oracles plus
opposing synthetic names reject accidentally reusing numeric-only main rules.

Author inspected config load/validate/for_snapshot, discovery capture/order and
file/reference/classifier helpers, full latex emitter and output snapshot/
render plumbing, full current main comparison/common fixture, actual candidate
sources/headers and reference Builder rules. regex1.12.3 Captures::name and
existing overlay/Confyg APIs are source-checked; Rust1.95/hostTeX/Docker gates
image verified. No new version/API claim. Consequential scope/selection/order/
paths/failure/evidence decisions above are resolved; helper names are local
CC discretion. Existing substrate/verifiers suffice; no inquiry assignment.

## Assignment history

| Prompt | Date | Predecessor/reason | State |
| --- | --- | --- | --- |
| cc-prompt.md | 2026-12-13 | Initial Arc2 candidate capability after accepted Arc1 | Superseded before source edits by iteration01; no executed refinement |
| cc-prompt-iteration01.md | 2026-12-13 | cc-prompt.md; author found explicit effective-config record consumer | Initial implementation compiled/default parity passed; superseded by iteration02 |
| cc-prompt-iteration02.md | 2026-12-13 | iteration01; retain open snapshot-path reproducer and truthful docs scope | Completed at7731faa; independently reproved at d65da85 |
| cc-prompt-iteration03.md | 2026-12-13 | iteration02; active move-map and diagnostic accuracy | Completed e9d4cab; independently reviewed |
| cc-prompt-iteration04.md | 2026-12-13 | iteration03; independent inactive-known-profile overlay failure | Completed d65da85; independently accepted |

## Author consumer correction — 2026-12-13

Current assignment cc-prompt-iteration01.md preserves the initial recipe and
adds src/output.rs ONLY for write_build_record's explicit new policy field.
The effective policy is reproduction-relevant; record it for main and staged
and assert actual JSON values in the new candidate target. No snapshot/process/
publication change. Allowlist14paths; version1.1. This is an unstarted prompt
replacement, not a reset or consumed executed refinement pass.


## Open configured-layout finding — 2026-12-13

CC's synthetic attachment/output case, independently reproduced by CDC on
immutable pre-Arc2 runtime9e/frozenfc63, shows changing output.snapshot_root
causes E_SOURCE_CHANGED at generation even though all2280reference source
entries remain unchanged. Original attachment.source prefixes differ from the
relocated snapshot's prefixes; inventory source provenance has the same mapping
interaction. Exact reproduced command/config/error is in
artifacts/snapshot-root-gap.json. This is a real OPEN A2-02/P3-05 obligation,
owned by slice02-alternate-layouts, not intentional behavior or an accepted/
deferred/ignored failure. Full configured-path obligations are unchanged.

C1's output-override proof is explicitly non-snapshot paths in generate-only;
its delivered increment remains default candidate parity, with full arbitrary
snapshot/TeX mappings already owned by the next slice. Do not repair general
snapshot logic here or claim this field works. Preserve the exact failed case
in planning; next slice must turn it into a passing public positive regression.
No existing source test is disabled/dropped. This clarifies the bounded C1
verification projection and does not reduce any Arc2/project criterion.
Current docs retain shipped snapshot_root and disclose the incomplete alternate-
snapshot mapping. Full legacy-oracle commands/prerequisites stay planning-only;
the documented lib/CLI/output selector excludes candidate/migration/PDF parity.
No generic reference-interpreter advice in active Rust-only docs.

Current assignment is cc-prompt-iteration02.md. The initial implementation under
iteration01 compiled and default candidate PDF comparison passed; this is the
first corrective assignment, with no reset of findings or refinement limits.


## Committed candidate doc-consumer correction — 2026-12-13

Runtime candidate7731faa passed CC68/70 and independent committed68/70 gates.
Independent committed readback found that the active old/README.md move-map,
linked from the main README, still says candidate generation is not delivered.
That index was omitted from the author's initial allowlist. The troubleshooting
E_SOURCE_CHANGED row also lacks the confirmed unsupported snapshot-root false-
positive. Current iteration03 authorizes ONLY those two doc fixes, no runtime
changes. Total capability delta now covers15source paths; all executable inputs
and prior exact773proof remain applicable. Recheck full active docs/links/
credits and protected-file exception set after the doc descendant. No broad
runtime matrix rerun solely for this prose. C1-06/DOD remain open pending review.
This is the second corrective assignment; findings/refinement count not reset.


## Registered-profile correction — 2026-12-13

Independent boundary testing on7731faa found a new C1-01 defect: a valid partial
[collections.staged] enabled=false overlay makes selected main fail E_CONFIG
(missing root), because complete candidate definitions were loaded only for a
staged request while typed Config deserializes ALL collection tables. Exact
failure is artifacts/unselected-profile-gap.json. This is an author recipe gap,
not an intentional limitation or next-layout deferral; C1 remains open.

Iteration04 moves the COMPLETE staged collection definition into common
config/default.toml beside main, and leaves only candidate OUTPUT defaults in
config/staged.toml selected before user layers. No duplicated authoritative
collection defaults, lazy unselected parsing, weakened unknown-field checks,
new schema/API/dependencies/unsafe or snapshot repair. Only selected physical
roots/templates are inspected; unused missing candidate inputs must not break
main. Add bidirectional partial-disable/reenable and strict unknown-field
controls, update config-file locations in docs, then fresh native final gates
and committed independent review. Earlier773/default PDF/gate observations
stay pinned as pre-correction, not final acceptance. This is third corrective
assignment after initial implementation; no reset of budget/findings.


## Independent close — 2026-12-13

All8 rows done at d65da85 under iteration04; see cdc-verification.md and
cdc-retrospective.md. Current status supersedes earlier dated open checkpoints.
Final independent Mac69/nativeLinux71 and fresh both-book public/reference
proof pass. Actual canonical artifact inventory is artifacts/execution-log.md,
original snapshot-root-gap.json/unselected-profile-gap.json and
artifacts/cdc-d65da85/ (platform gate/workflow logs/results, small candidate PDFs,
6page raster summaries/selected visuals, actual runners and static review).
Raw full workspaces/targets remain temporary; no duplicate full-main delivery.
Version1.5 records acceptance/common-default correction without changing any
issued prompt. The genuine configured snapshot-root gap remains OPEN for C2.
