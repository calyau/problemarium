# Slice close proposal — retire Windows launchers

**Close type:** CC proposed close; owning CDC and fresh reviewer verdicts remain separate.

**Source baseline:** `692659383ed977a87129d379873342c839b4c1fe` on `release/1.1.x`.

**Source result:** `4b51208eea7a47f1772775b5aab9b857270cac08` (`Retire Windows book launchers`), authored and committed by Duncan McGreggor. The source checkout is clean at this pin. The commit changes exactly `Archive.bat` (delete), `Autorunperl.bat` (delete), `README.md`, `docs/BUILDING.md`, and `docs/provenance/CONTRIBUTORS.md`.

## Row-by-row walk

| ID | Proposed disposition | Evidence and result |
|---|---|---|
| U1-01 | **Proposed done** | Exact five-path Git delta; both root launchers are absent. Current docs identify macOS/Linux as supported targets and describe the launcher history. The active-code scan found no Windows execution branches or DOS drive paths in maintained wrappers, builder, or headers. CDC and root independently bound the source scope at the final pin. See `artifacts/cdc-review/source-scope-4b51208.json`, `artifacts/root-source-binding/root-final-source-binding.json`, and `artifacts/actual-mac-build/source-preservation-summary.json`. |
| U1-02 | **Proposed done** | All 46 accepted saved products/downloads and all production, teaching, asset, script, and test inputs remain byte/mode-identical to 692. The two deleted files remain recoverable with exact bytes from peeled `1.0.0`; protected refs and historical products are unchanged. CDC and root independently reproduced the preservation result. See `artifacts/cdc-review/source-scope-4b51208.json`, `artifacts/root-source-binding/root-final-source-binding.json`, and `artifacts/source-baseline-692.json`. |
| U1-03 | **Proposed done** | Actual post-removal host Mac main and staged three-pass builds passed at 683 and 6 pages, using Perl 5.44.0, pdfTeX 1.40.21 / TeX Live 2020, and `texmf_casefold_search=0`. The 2,259-entry physical snapshot (1,916 files, including the `.git` pointer, plus 343 directories) is identical before and after. Inventories are semantically equal to the accepted inventories; the consumer checks cover 428 headings, 420 aliases, 371 references, 446 figures, and 40 local plus two historical actions. The accepted saved PDFs were not overwritten. See `artifacts/actual-mac-build/run-summary.json`, `artifacts/actual-mac-build/source-preservation-summary.json`, `artifacts/mac-build-evidence-index.json`, and the independent inspection in `artifacts/fresh-review/mac/`. |
| U1-04 | **Proposed done; independently reproduced execution** | The separately approved fresh SolHigh reviewer ran both final public Linux builds at the same source pin, as uid 65534 against a copied case-sensitive source tree with spaces, casefold disabled, no network and no mounts. Both three-pass builds passed at 683/6 pages; all 2,258 source entries (1,915 files and 343 directories) were unchanged. Consumer results match the accepted Linux outputs. This execution is reproduced; the reviewer’s final six-row closure-record read remains distinct. See `artifacts/fresh-review/linux/run-summary.json`, its `main-summary.json` and `staged-summary.json`, and `artifacts/fresh-review/source-and-consumer-summary.json`. |
| U1-05 | **Proposed done** | README and BUILDING distinguish current supported targets from historical launcher use while retaining encoding, commands, limits and notices. CONTRIBUTORS preserves the existing neutral-import history and appends the dated retirement record. Both launcher blobs remain recoverable at `1.0.0`; credits, notices, manifest, mailmap and protected refs are unchanged. P2-05 and PUB-001 remain authorized deferrals with their recorded re-entry conditions; P2-12 remains OPEN/HELD. See `artifacts/source-baseline-692.json`, `artifacts/cdc-review/source-scope-4b51208.json`, and `artifacts/root-source-binding/root-final-source-binding.json`. |
| U1-06 | **Open pending independent closure records** | The exact source pin and CC close proposal are handed to the owning CDC and fresh reviewer. Their actual source/composition work is recorded, but the final slice/arc/project row walk and retrospectives have not been completed by this CC report. Final Operator acceptance remains separate. |

Rows U1-01 through U1-05 are proposed for closure, not self-accepted. U1-04 has an actual independent Linux reproduction, while the final independent closing-record read and row disposition remain outstanding. U1-06 stays open until the required owning/fresh closure records, retrospective, and project reconciliation are complete.

## Validation, limits, and preserved attempts

- The complete actual Mac commands, versions, streams, external output paths, source snapshots, and PDF identities are in `artifacts/actual-mac-build/run-summary.json`. The fresh Mac consumer inspection independently checked actual PDF references/destinations, link targets, geometry and extracted text.
- The fresh Linux run used the exact final source pin and passed the requested real main/staged build and consumer gates. CC did not use or alter the Linux container.
- Existing 234-test and 154-input parse evidence was not rerun: the exact-tree comparisons show their inputs unchanged. No tests were added for source deletions or documentation changes.
- The first host Python verifier attempt failed because Homebrew Python 3.14 lacked `pypdf`; no dependency was installed. The available bundled Python with `pypdf` 6.10.0 passed the actual PDF check.
- The initial staged state-text assertion expected a main-only absent-solution sentence. The staged PDF correctly contains its placeholder notice; the corrected assertion passed. Two initial preservation reports also contained mode-formatting false negatives; both attempts are retained, mode normalization was corrected, and final Git-tree and working-file comparisons pass with zero mismatches.
- The Mac physical snapshot counts the `.git` worktree pointer, hence 2,259 entries (1,916 files plus 343 directories). The fresh Linux Git export contains 2,258 entries (1,915 files plus 343 directories). This representation difference is recorded and is not a source change.
- The new Mac verification PDFs are not publication products: main `/private/tmp/problemarium-arc3-mac-4b51208-run01/main-output/archive/Archive.pdf` (683 pages, SHA-256 `59864cf1db52f6354715e894ae24eda3d948dafc280f6e615b44e0c0d28e31f4`) and staged `/private/tmp/problemarium-arc3-mac-4b51208-run01/staged-output/archivenew/ArchiveNew.pdf` (6 pages, SHA-256 `1b9bd1429fcfec8a404f31d47a1d2b2b95f9499554dae55c5f8ce00c980a2298`). The accepted saved PDFs remain unchanged.

## Scope as specified and delivered

The assignment specified two launcher deletions and three documentation updates, preserving current source/products and historical attribution. That exact five-path scope was delivered. No build code, teaching content, mathematical source, saved PDF, export, release tag, protected ref, or Windows validation claim was added. There are no new scope findings to bubble up; the recorded P2-05/PUB-001 deferrals and P2-12 hold are unchanged.

## Artifact inventory

- `artifacts/cc-execution.md` — full intake/readback, source identity, implementation history, actual Mac results, preserved failed attempts, and source handback.
- `artifacts/source-baseline-692.json` — exact source preimage and historical launcher identities.
- `artifacts/actual-mac-build/` — actual Mac commands, logs, source snapshots, inventories, geometry, and preservation proof.
- `artifacts/actual-mac-pdf-consumer/` and `artifacts/mac-build-evidence-index.json` — PDF consumer evidence and output identities.
- `artifacts/fresh-review/linux/` — independent actual Linux execution and source snapshots.
- `artifacts/cdc-review/source-scope-4b51208.json` and `artifacts/root-source-binding/root-final-source-binding.json` — independent source-scope and preserved-product checks.
- `artifacts/source-preservation-attempt01-mode-format.json` and `artifacts/source-preservation-attempt02-mode-normalization.json` — preserved initial false-failure records.
- `artifacts/run_mac_builds.py`, `artifacts/check_mac_outputs.py`, and `artifacts/verify_source_preservation.py` — doer evidence runners/checkers.
- `closing-report.md` — this row-by-row CC close proposal.

## Handoff

The source worktree `/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x` is clean at `4b51208eea7a47f1772775b5aab9b857270cac08`. I return source/runtime ownership to the owning CDC and fresh reviewer. No source change or further build is pending from CC. No merge, push, tag, or publication was performed. P2-05 and PUB-001 remain deferred, P2-12 remains OPEN/HELD, and final Operator acceptance remains separate.
