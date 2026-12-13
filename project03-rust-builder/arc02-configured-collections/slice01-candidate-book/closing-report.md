# CC proposed return — Arc2 Slice1 candidate additions

**Assignment:** `cc-prompt-iteration02.md` (preserving `cc-prompt.md` and
`cc-prompt-iteration01.md`). **Source base:** `6383dfbe942868a73f33643fa026afe98a95c7bc`.
**Candidate commit:** `7731faa799116f37c61dbb85ece3e582a0a5e5db` on
`release/2.0.x`, exact fourteen-file allowlist, clean after commit. This is CC
proposed evidence for CDC review; every ledger row remains open here.

## Row-by-row proposed evidence

| ID | CC disposition | Evidence |
| --- | --- | --- |
| C1-01 | Proposed complete | Staged defaults selected through the key; public check and generate-only CLI, real rendered candidate PDF, explicit policy override, unchanged main policy, existing overlay/false/empty regressions, and non-snapshot output overrides pass. `build-record.json` records the effective selected policy. |
| C1-02 | Proposed complete | Synthetic fixture covers two unprefixed topics, same-prefix distinct problem paths, numeric-leading and short stems, display normalization, three solution states, stable IDs, unique cross-topic and ambiguous cross-topic aliases, and attachment roles. Exported bytes and hashes equal their source files. Main duplicate-order rejection and old-profile true default pass. |
| C1-03 | Proposed complete | Fresh immutable-fc63 Perl/Rust candidate PDF comparisons passed on macOS and native Linux: common ordered inventory fields, Rust-derived fields, export array, driver, geometry, extracted text, page count and PDF hrefs. Both derive six pages and zero candidate attachments. Manually retained Rust PDF SHA is `57a337de4568e7bd32877f15c368ea83f68d2ffe18de149091f910711ed3e1ea`; pages 1, 4, 5 and 6 were inspected for fit/legibility. |
| C1-04 | Proposed complete | Staged public readiness check is read-only; generate-only writes no PDF; preferred template, absence-only fallback, incomplete directory and symlink guards pass. Existing main template and failure checks remain green. |
| C1-05 | Proposed complete | Full Mac and native Linux suites include source/template preservation, existing main and frozen-408 comparisons, races, source-change, cancellation, failure and publication regressions. No new unsafe code or dependency. Full counts are recorded in `artifacts/execution-log.md`. |
| C1-06 | Proposed complete | Rust-only active docs explain staged selection, commands, settings, profile precedence, source/output paths, troubleshooting and scoped test selector. Local Markdown file links/heading anchors pass. Alternate snapshot/TeX layouts remain explicitly unsupported; no teaching, rights or credit content changed. |
| C1-07 | Proposed complete | Mac fmt/check/strict Clippy/warnings-denied rustdoc/test/release pass: 68 tests, zero ignored. Native Linux same gates pass: 70 tests, zero ignored, UID1000, network none, native `/tmp`, strict TeX case lookup. |
| C1-DOD | Submitted for independent review | Exact source commit, CC row walk and evidence are supplied. CDC must independently review/reproduce, update acceptance and complete the Arc2 closeout; CC does not close this row. |

## Bubble-up to the arc

The requested staged profile now builds candidate additions to the main
collection through the shared Rust pipeline. The staged key supplies its own
root, namespace, templates, output tree and duplicate-order policy while main
continues to reject duplicate order captures. The candidate's fresh six-page
real-TeX result matches the frozen `fc63ef9` reference on both local platforms.

The synthetic configured `output.snapshot_root = "source-copy"` case still
fails with `E_SOURCE_CHANGED` even though original source bytes/modes/mtimes
remain unchanged. It is an open configured-path mapping obligation owned by
Slice2-alternate-layouts, not an accepted limitation or completed criterion.
The exact reproduction is recorded in `artifacts/execution-log.md` and
`artifacts/snapshot-root-gap.json`; this Slice1 implementation does not alter
general snapshot or alternate TeX mapping behavior.

## Evidence locations and remaining review

- [Execution log](artifacts/execution-log.md): intake receipts, original snapshot-root finding, exact source commit, commands, results, platform details, and corrected wrapper attribution.
- [Snapshot-root reproducer](artifacts/snapshot-root-gap.json): source-grounded open Slice2 issue.
- [Candidate PDF and products](/private/tmp/problemarium-cc-candidate-render.GzfX2i/rust-candidate): six-page CLI output, JSON/build record, inventory, driver, geometry and TeX logs; rendered page PNGs are in the parent directory.
- [Native Linux gate log](/private/tmp/problemarium-arc2-candidate-linux-final.log): complete final run; macOS gates are in this execution record.

No C1 status has been changed. CDC review, any correction prompt, and independent
acceptance remain outstanding.

## Iteration03 docs-only correction

CDC's author-allowlist review found the linked historical move-map still
claimed the candidate workflow was not delivered, and the troubleshooting row
did not mention the confirmed unchanged-source `output.snapshot_root` failure.
The two authorized passages were corrected in the separate docs-only commit
`e9d4cabdbecc6be518e622fce41b82576999aebb`, descendant of the runtime candidate
`7731faa799116f37c61dbb85ece3e582a0a5e5db`. No executable inputs changed, so
this correction did not repeat the full runtime matrix. `git diff --check`,
local Markdown link/anchor checks for both documents, and the scoped legacy
language/tool-name scan passed. Only the current-status paragraph in
`old/README.md` and the `E_SOURCE_CHANGED` troubleshooting row changed; moves,
credits, notices and rights text were preserved. C1-06 and C1-DOD remain open
for CDC review, and the alternate snapshot-root failure remains open for
Slice2.

## Iteration04 profile-registration correction

CDC's frozen-runtime witness showed that a partial `[collections.staged]`
override could make an unrelated main check fail during whole-config
Deserialization. The new public test reproduces that `E_CONFIG/missing field
root` failure at runtime7731faa, then passes after both full shipped profile
definitions are embedded in `config/default.toml` and `config/staged.toml` is
reduced to the selected candidate output overlay. Bidirectional controls cover
explicit and archive-root staged disable with main success/default `archive/`
output, staged disable and later re-enable, main disable with staged success and
`archivenew/` defaults, unknown unselected-profile field rejection, absent
unused candidate trees on main, and source preservation.

The exact four-file source fix is `d65da858335e402b03553108e2a6286147463ea1`,
a separate descendant of `e9d4cabdbecc6be518e622fce41b82576999aebb`. Final
Mac gates pass with 69 tests; final native Linux gates pass with 71 tests,
zero ignored on either platform. Both include current-main, frozen-408, and
candidate/fc63 real-TeX comparisons, strict lint and documentation gates. Exact
commands, versions, source tar/log hashes, and the corrected test-fixture
construction note are in the execution log. The main and staged collection
TOML move was checked semantically; no cross-profile inheritance or weakened
schema validation was introduced. C1-01 now has proposed evidence for this
correction. C1-02 through C1-07 evidence remains as in the prior row walk; all
seven acceptance rows and C1-DOD stay open pending CDC review of this exact
commit. The unrelated configured snapshot-root mapping gap remains open for
Slice2.

## CDC final acceptance and artifact inventory — 2026-12-13

The independent reviewer accepts all8 stable rows at final source d65da85;
see [verification](cdc-verification.md) and [retrospective](cdc-retrospective.md).
Earlier proposed/open statements describe the prior implementation returns.
Final canonical support is artifacts/execution-log.md, the two preserved gap
witness JSON files, and artifacts/cdc-d65da85/ (Mac/Linux gates/logs, public
workflow results/raw machine outputs/candidate PDFs, raster summaries/selected
actual images, source/docs review and executed verification runners). Source
entry773/e9 and old independent proofs remain correctly pinned in the log.
Only the snapshot-root gap remains open for C2; C1 has no deferred/no-op row.
