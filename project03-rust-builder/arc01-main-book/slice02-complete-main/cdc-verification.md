# S2 independent verification

status: accepted and closed
reviewer: /root/project03_cdc — selected gpt-6.1-sol High
implementer: /root/project03_cdc/cc_slice01 — selected gpt-6-luna High
source: 2e5ec8302601301f284b063b1b8bdd6da52399bb
reference: fc63ef9fc03a65a6cf740666341f5c5db5be926f
assignment: cc-prompt.md at planningbb27238

CDC independently reviewed the committed source and CC return, reproduced all
substantive gates in fresh checkouts, and performed a separate retained full
real-PDF comparison. All10 rows are done, no deferrals/no-ops or unresolved
findings. S2 has no new Operator gate; the existing Arc1/Duncan composition
judgment remains pending. S1 remains accepted atf064 against408.

## Independent platform gates

[Mac result](artifacts/cdc-2e5ec83/mac/result.json) and
[log](artifacts/cdc-2e5ec83/mac/gates.log):58 tests (5unit,18build,20CLI,15output).
[Linux result](artifacts/cdc-2e5ec83/linux/gates.json) and
[log](artifacts/cdc-2e5ec83/linux/container.log):60 tests (5unit,19build,20CLI,16output).
Zero ignored; doctest harness0. Both passed fmt, locked/offline all-target
check, strict all-target Clippy, warnings-denied rustdoc and release build.
Both ran unchanged external parent-retarget version/pass oracles successfully;
actual source census unchanged, no false publication/artifact claims, retained
moved stages verified by actual device/inode. Per-platform results are adjacent.

Mac: Darwin arm64 UID501, Rust/Cargo1.95.0, TeXLive2020, Perl5.44, Poppler26.04.
Linux: aarch64 kernel7.0.14, UID1000, Rust/Cargo1.95.0, TeXLive2022/Debian,
Perl5.36, Poppler22.12; native /tmp checkout/targets/behavioral fixtures,
network disabled, --init, texmf_casefold_search=0, host object/registry/seed
mounts read-only. Image digestd9f8e1e8df6af46453ebb95cb2762dcf45106dd4606b6a2def06c97ad4b219d0.
The [actual command](artifacts/cdc-2e5ec83/linux/command.json) and preserved
runners/setup identify the exact substrate. Native raw non-UTF8 PATH test
executes and proves E_ENCODING/path-byte diagnostics; case/unreadable-file
Linux tests also execute. Platform conditional tests are not accepted skips.
Hosted CI was source-checked, not triggered or claimed green.

## Retained independent full-main result

[Execution](artifacts/cdc-2e5ec83/mac/execution.json) records exact release binary
hash/commands, fresh same-engine Perl/Rust builds and real readiness check.
Rust check/build both passed PATH=/nonexistent with absolute pdflatex: no runtime
Rust/Cargo/Git/Perl lookup. The immutable fc63 archive's2281 entries, including
1927 files, kept bytes/modes/mtimes across both generators and check; before/after
censuses are retained. This is direct execution, not CC attestation.

[Comparison](artifacts/cdc-2e5ec83/mac/comparison.json):20 topics,213 ordered
inputs (63absent/134nonempty/16placeholder),438 input figure mappings,445
rendered geometry records (52scaled),40 ordered exports,683pages. Every Perl
semantic field/value agrees. Only named additive Rust inventory metadata is
allowed: top schema_version/build and input movies/problem_scripts/
solution_scripts/stem/topic_title. Every exported file matches actual selected
source bytes and recorded role/path/name/hash. Complete driver/text/geometry
bytes match. [Raster comparison](artifacts/cdc-2e5ec83/mac/raster-comparison.json)
proves all683 fresh72dpi page PNGs byte-identical, zero differences.

[Actual PDF URI comparison](artifacts/cdc-2e5ec83/mac/uri-comparison.json), using
pypdf3.4.1 in the prepared read-only image: all42 URI actions/page positions
agree;40 relative actions resolve to exactly the40 exported targets. The other
two are preserved historical MIT HTTP URLs and were not visited. This is
structural PDF action proof; S3 owns all-download actual browser interaction.

CDC visually inspected actual candidate pages207/208/214/464/502, retained in
artifacts/cdc-2e5ec83/mac/visual/: handdrawn opamp, tall sideways block scan,
widest Bode plot, long multi-chart captions and error-constant scan fit and
remain legible without new clipping/overlap. Original orientation/content is
preserved. All-page raster equality supports the remaining pages; no claim of
manually reading every page or mathematical correctness is made.

The [actual PDF](artifacts/cdc-2e5ec83/mac/consumer/archive/Archive.pdf), adjacent
40downloads, root inventory/build-record and reproduction README are retained
under mac/consumer. Raw full workspaces/PNG trees/targets are temporary at
/private/tmp/problemarium-p3-cdc-s2-ek26kqr6; substantive results and the actual
consumer artifact are copied here. The fresh Perl PDF remains temporary;
semantic/raster/URI evidence is canonical.

## Row disposition

| ID | Status | Independent evidence and checked limit |
| --- | --- | --- |
| S2-01 | done | Merge699c8cd parentsf064/fc63 verified; only setup doc conflict resolved by preserving Rust runtime paragraph/current anchor. All retained S1 Perl oracles now archive408; new fullmain oraclefc63. Teaching roots/history unchanged. |
| S2-02 | done | Independent full comparison plus both real-TeX suites verify all ordered213 records/states/aliases/scoped IDs/figures and40ordered exports; no specimen/count constants in product. |
| S2-03 | done | Retained exact-candidate real full PDF and fresh Perl compare driver/text/all445geometry/all40exports/all683rasters/all42actualURI actions; selected visual witnesses above. |
| S2-04 | done | Actual CLI local relative/spaced builds/external outputs and physical root/builds-other/dotdot/symlink/configured-input overlaps reproduced; original no-replace/competing-writer/source-census tests pass on both. |
| S2-05 | done | New source/header validation before queries, seven ordered package probes, held root cwd, no output/stage; missing/bad/empty/stderr-only/large-output probes and source mutation pass. Direct real full check source census unchanged. |
| S2-06 | done | Same presence config/anchors/resolver, PATH precedence/Mac fallback/explicit path and sibling distribution; selected key main preserved separately from namespaceProblems; JSON/text/help/argument/--/I/O and native raw-PATH checks pass. |
| S2-07 | done | INT/TERM success/failure/descendant cleanup, final post-census cancellation, original source/publication/retarget tests pass; new module forbids unsafe and approved adapter/dependencies untouched. |
| S2-08 | done | Exact source/docs/CI diff reviewed; checkout-local PROB_OUTPUT/check/external examples and frozen/current test prerequisites match. README credits/About/history and maintained Perl setup preserved; hosted CI unrun. |
| S2-09 | done | Fresh independent Mac58/Linux60 and all locked gates above passed; no waived gate. |
| S2-DOD | done | Full independent candidate row walk and concrete consumer PDF complete; CC report/bubble-up checked, this record and CDC retrospective complete. |

## Review findings and bubble-up to the arc

Full-main baseline found destination sorting disagreed with Perl's role-grouped
export order (eqpos.m versus Eqblockedspringssol.m). The generic sort removal
and opposing-case regression close it; strict ordered40 comparison now passes.
The actual post-merge S1 real-PDF test failed on its live408-file assertion.
Three other live-oracle sites were found by source review, not falsely called
observed test failures. All four now use archived408; actual witnesses and new
fc63 full test remain distinct. Git/tar/history prerequisites exist locally,
in the image and authored fetch-depth0 CI. Git appears in tests/build tooling,
not the production runtime. Initial baseline failure is preserved in existing
artifacts/initial-full-main-* and execution log.

Early review corrected fallible reader-thread startup cleanup, header decoding,
selected-key metadata, final cancellation guard and raw-path JSON serialization.
These were resolved within initial assignment; no broader unsafe/dependency or
public-contract expansion occurred. Source spawn.rs/Cargo files/toolchain and
Problems/ProblemsNew/books/history/provenance diffs are empty where required.
Atomic destination no-overwrite is retained; separate pre/post identity checks
do not serialize arbitrary same-UID namespace mutation, as recorded in S1.

S2 delivered its full-main and authorized current-main workflow slice at2e5ec83;
no silent scope drop across10rows. Supporting artifacts are the existing
artifacts/ working log/reference/initial witness plus cdc-2e5ec83 actual results;
close documents/issued prompt are first-class records. No new slice is needed.
S3 must retain full native Mac/Linux consumer artifacts and prove all40 relocated
reader downloads on both with the documented viewer, then Arc1 composition and
Duncan review. Do not infer those from S2's structural actions or unit tests.
