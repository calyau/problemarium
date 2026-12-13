# C1 independent verification

status: accepted and closed
reviewer: /root/project03_cdc — selected gpt-6.1-sol High
implementer: /root/project03_cdc/cc_slice01 — selected gpt-6-luna High
source: d65da858335e402b03553108e2a6286147463ea1
reference: fc63ef9fc03a65a6cf740666341f5c5db5be926f
assignment: cc-prompt-iteration04.md at planning9443532

All8 rows are independently done, with no deferrals/no-ops or C1 blocker.
CDC reviewed the full15-path capability diff, CC return and all issued prompts;
independently compiled/tested detached committed checkouts, reproduced public
both-book workflows and inspected actual PDF/visual products. No extra Operator
slice gate. Arc2's later configured-layout/fixture/retirement/composition work
remains open; candidate parity alone does not bypass replacement coverage.

## Final committed proof

[Mac gates](artifacts/cdc-d65da85/mac/gates/gates.json):69 tests
(8unit/20build/6candidate/20CLI/15output).
[Native Linux gates](artifacts/cdc-d65da85/linux/gates/gates.json):71 tests
(8/21/6/20/16). Zero failed/ignored,0doctests. Both pass fmt, locked offline
all-target check, strict all-target Clippy, warnings-denied rustdoc and release.
Actual versions/binary hashes/commands and individual logs are adjacent.
Mac arm64 UID501 uses Rust/Cargo1.95.0, TeXLive2020/pdfTeX1.40.21,
Poppler26.04. Native Linux aarch64 UID1000 uses Rust/Cargo1.95.0,
TeXLive2022/pdfTeX1.40.24, Poppler22.12, case-sensitive container-owned /tmp,
network none, casefold lookup off. Immutable image digest:
d9f8e1e8df6af46453ebb95cb2762dcf45106dd4606b6a2def06c97ad4b219d0.
Source and target are native; cached registry input is read-only. Hosted CI
was not triggered. The additional platform tests executed, rather than skipped.

Fresh [Mac](artifacts/cdc-d65da85/mac/workflow/result.json) and
[Linux](artifacts/cdc-d65da85/linux/workflow/result.json) public-CLI workflows
compare exact committed Rust with fresh archivedfc63 using the same engine:
ordered common inventory fields/IDs/aliases/states, entire driver/text/geometry,
ordered exports/roles/hashes and actual PDF URI actions agree. Candidate is
1topic/1problem/6pages/0exports/0actions; main is20topics/213problems/683pages/
40exports/42actions (40local). Every exported byte equals selected source and
reference. Read-only check produces no output/artifacts; generate-only works
with an intentionally missing renderer and claims no PDF. Both archives lack
.git; all2280 source entries preserve paths/bytes/modes/mtimes. Literal candidate
shell block from current docs executes successfully. No runtime Git dependency.

All6 candidate page rasters are byte-identical against the same-engine reference
on each OS ([Mac](artifacts/cdc-d65da85/mac/raster.json),
[Linux](artifacts/cdc-d65da85/linux/raster.json)). CDC viewed final Macpage4
(diagram/caption/problem) and Linuxpage6 (placeholder); fit/readability/no clipping
are satisfactory. Selected actual images and both small candidate PDFs are
retained. No claim of manual mathematical review or actual candidate downloads
when there are zero actions. Main actual reader proof remains pinned to Arc1;
fresh all-download composition belongs to the final Arc2 slice.

## Row disposition

| ID | Status | Independent evidence |
| --- | --- | --- |
| C1-01 | done | Common complete main/staged definitions plus staged output-only overlay reviewed. Final6candidate tests include bidirectional partial unused-profile disable, selected disable/re-enable, absent unused trees and strict unknown-field rejection; public workflows prove defaults. Frozen773 failure witness retained. |
| C1-02 | done | Current ordered full inventory and synthetic unprefixed/numeric/short/same-prefix topics/problems, all solution states, unique/ambiguous cross-topic aliases, roles/ordered hashes pass. Main duplicate-order rejection remains. |
| C1-03 | done | Fresh final-pin both-native reference/PDF/text/geometry/URI/export comparison,6page rasters and actual selected visual review above. |
| C1-04 | done | Real check/no-write and missing-TeX generate-only above; candidate complete preferred/absence-only fallback/incomplete/books-ancestor guards in final suite. Separate header/placeholder/directory symlink controls at773 retained because unchanged guard/runtime code; exact results adjacent. |
| C1-05 | done | Full final main and frozen408 specimen/lifecycle/race/source-change/retarget suites pass both OS. Protected1935 source files retain bytes/modes/mtimes. Spawn/dependencies/unsafe/teaching/books/CI unchanged. |
| C1-06 | done | Literal candidate example executes both OS; all14active Markdown docs/63local targets/2anchors pass; zero actual retired-language references; exact README copyright/credit body unchanged. Move-map/diagnostics corrected separately at e9d4cab. |
| C1-07 | done | Final independent69/71 matrices and every required gate above; no waiver/ignored test. |
| C1-DOD | done | CC exact return/row walk and preserved corrections checked, all8 IDs accounted for; this independent record, retrospective, artifact inventory and arc/project updates complete. |

[Static review](artifacts/cdc-d65da85/source-review-d65da85.json) preserves the
original1937-entry witness with two explicit author-approved exceptions:
src/output.rs (effective policy record) and old/README.md (linked current move-map).
The other1935 files are unchanged; no source-wide witness was silently reset.
Raw checkouts/targets/full reference/main outputs remain temporary under
/private/tmp/problemarium-a2-cdc-dqj7kp7x and the isolated CDC container;
substantive logs, runners/results, candidate PDFs and selected visuals are
canonical here. Original full Arc1 consumer stays immutable, not relabelled.

## Review history and bubble-up to the arc

Initial recipe missed the explicit effective-config consumer; unstarted01
corrected it.02 retained the real snapshot-root failure and truthful docs scope.
03 repaired the author-omitted linked old move-map and diagnostic precision in
an isolated docs descendant. Independent773 boundary testing then exposed a
new registration defect: a partial unused staged table failed main schema
loading.04 moves both complete definitions into common defaults, preserving
strict whole-map parsing and all values, and adds a failing-before/passing-after
bidirectional public regression. The final commit was independently reproduced;
pre-correction68/70 proof is retained at773, never promoted to final-pin proof.

Delivered scope matches the arc's usable candidate increment; no silent drop.
The unrelated existing snapshot_root+attachments E_SOURCE_CHANGED failure stays
OPEN under A2-02/P3-05 with exact original9e reproduction, source-provenance and
full TeX/download mapping obligations. The arc body was already refined and
is updated now before C2. P3-02 and complete shipped-default P3-04 close;
shared configured-path/craft/ownership rows remain open. P3-22 migration map
must include the newly added candidate.rs oracle target. Both PDF parities now
hold, but fixture/CI conversion must still pass before the authorized purge.
