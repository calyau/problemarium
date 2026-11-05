# CC closing report — Slice 1 Safe book builder

**Assignment:** Problemarium Project 2 / Arc 1 / Slice 1, active `cc-prompt-iteration01.md` (preserving the initial prompt's binding recipe).

**Source:** `/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x`, branch `release/1.1.x`, committed `215da573246cfb0813aa5436ffe83a5af4c0625c` (`Replace legacy Perl archive generators with safe builder`). The worktree is clean. The precommit binary diff digest was `d6919de61e624f5e0faa5f3ab04917daf0f8747d23bcdac873aedcb8c443d962`; it matches the committed baseline-to-HEAD diff. The corpus, original import manifest, `1.0.0` tag and `main` remain at their published baseline. No merge, push, new tag, Dropbox write or publication occurred.

Implementation adds a shared Perl builder behind both maintained entrypoints; read-only stable-ID discovery; exact case-folded input/figure selection with ambiguity rejection; cp1252-preserving drivers; nested role-separated attachment copies; checked three-pass TeX execution in a sibling staging directory; and documentation plus public-command regression tests. Historical generator edits are syntax-only. No math or teaching-source content was edited.

## Validation and artifacts

All eight tracked Perl scripts and `lib/Problemarium/Builder.pm` pass syntax checks with `/opt/homebrew/bin/perl` 5.44.0. `/opt/homebrew/bin/prove -Ilib -v t/build.t` passes 36/36 tests. Case-sensitive Linux positive and ambiguity fixtures passed in the CDC-provided `problemarium-project02-linux` container after copying the committed wrapper/module into container-owned storage; the container is now handed to CDC.

Final main build command:

```sh
/opt/homebrew/bin/perl Archive.pl --output .../artifacts/first-main/final-run-07
```

It used default PATH `pdflatex` and produced 213 problems across 20 topics, 150 named solutions, 40 attachments and a 690-page PDF. All 40 copied attachment bytes matched their recorded source bytes. Final staged build command:

```sh
/opt/homebrew/bin/perl ArchiveNew.pl --output .../artifacts/first-staged/final-run-07 --pdflatex /Library/TeX/texbin/pdflatex
```

It produced one problem and a five-page PDF. Both workspaces have exact drivers, `inventory.json`, three pass logs, PDFs and source mappings under the assigned `artifacts/` directory. Each initial failed render remains preserved; see the execution record for the concrete failure and correction history. The main pass-3 log retains duplicate-label warnings, `amsmath` foreign `\over`, and one float `h` to `ht` adjustment. No undefined-reference warning appears in the final main pass-3 log. The PDF page count is not a parity gate: current generation includes 40 MATLAB listings absent from the saved driver. CDC separately identified a tall Opamp Block figure/caption overflow on page 210; carry it into Arc 2 without changing this comparison baseline.

The selected exact-case inventory reports 10 primary and 70 solution case-only selections. Main plus staged selected TeX contains 446 active literal figure calls, with nine case-only references and zero missing or ambiguous mappings. CDC reconciled the broader audit count of 447: the extra reference is in the intentionally unselected `thermalblock-solution-wrong.tex` alternate. Kid-Skid page 52 retains the smart quotation, registered symbol and en dash; sampled title, contents, solution, figure and staged pages were visually inspected.

See [the CC execution record](artifacts/cc-execution.md) for exact artifact paths and hashes, full command results, marker query, version/tool identity, complete warning labels, test controls, case-sensitive fixture locations, preservation checks and failed-attempt details.

## Eight-row attestation

These are doer claims only; CDC independent review and acceptance remain pending.

| Row | CC disposition | Evidence / limit |
| --- | --- | --- |
| S1-01 | Proposed done | Tracked marker scan found no authoritative current Problemarium version; historical README 1.0.0 and utility versions retained. |
| S1-02 | Proposed done | All eight tracked scripts plus the shared module compile on Perl 5.44.0. |
| S1-03 | Proposed done | 36 public-CLI tests, stable-ID append/order checks, Linux exact-case positive and ambiguity controls, complete selected inventory. |
| S1-04 | Proposed done | Missing/unreadable primary, unreadable attachment copy, blocked output parent, missing/failed TeX, retained staging, and prior-output byte-preservation controls. |
| S1-05 | Proposed done | Main/staged script roles, no solution leakage, nested same-basename separation, and byte-identical production attachment copies. |
| S1-06 | Proposed done | Actual main/staged PDF builds, expected populations, cp1252 Kid-Skid text/render and recorded warnings. This does not certify mathematics. |
| S1-07 | Proposed done | README/build guide and first-PDF driver/inventory/log/PDF witnesses retained. |
| S1-08 | Partial; doer preservation evidence complete | Scoped commit and unchanged corpus/manifest/tag/main verified. Independent CDC reproduction and acceptance remain open. |

## Bubble-up

The build contract is implemented and the first main/staged PDFs are available for later comparison. The resolved integration findings were a mistaken staging parent, omitted header preamble, hard-coded staged driver basename, stale staging-absolute attachment destinations, and realpath resolution that changed the pdflatex symlink's invocation identity. Remaining duplicate labels, the higher-order transcription issue, absent/comment-only solutions, external-link cleanup, the page-210 figure overflow, and other editorial/content findings remain for Arc 2. The six approved mathematical/editorial proposals and P2-09 report request were not applied in this first-PDF slice.

**Handoff:** source is frozen at `215da573246cfb0813aa5436ffe83a5af4c0625c`; source worktree and Linux container ownership pass to CDC for independent review and reproduction. No CDC verification or retrospective is authored here.

## Iteration 02 corrective attempt — 2026-11-04

This appended section records the current doer verdict and supersedes iteration01's proposed source pin/status where the corrective evidence below differs. Earlier attempt history and the original36-test attestation remain above for provenance; they are not the current acceptance claim.

**Current source:** `/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x`, branch `release/1.1.x`, commit `e7f52fb7a0b9eab356242b046e99622672859a21` (`Fix builder source boundaries and exact inputs`), clean at CDC handoff. Five paths changed: `Archive.pl`, `ArchiveNew.pl`, `README.md`, `lib/Problemarium/Builder.pm`, `t/build.t`. No source corpus, math, figure sizing, saved production PDF/driver, tag, main, or manifest changes were made. No merge, push, Dropbox write, or publication occurred. CDC's independent verification remains pending; every status below is doer-attested, not accepted.

### Iteration 02 checks and outputs

- `/opt/homebrew/bin/prove -Ilib t/build.t` — 51/51 passed. New public-command controls verify exact primary stem consumption over fixture inventory inputs; commented figure calls, escaped `%`, and even-backslash comment handling; active missing figure failure; direct, symlink-parent, and `..` output containment rejection before source mutation; complete fixture source path/content SHA256 stability; and successful normalized output outside the source tree. Existing role, launcher-basename, failure, and output-preservation checks remain in the suite.
- NUL-safe syntax command `git ls-files -z '*.pl' | xargs -0 -n1 /opt/homebrew/bin/perl -c` — all eight tracked scripts passed. `/opt/homebrew/bin/perl -c lib/Problemarium/Builder.pm` passed. Staged diff whitespace check passed with the repository's CRLF accommodation.
- Real macOS main build: `/opt/homebrew/bin/perl Archive.pl --output .../artifacts/iteration02/mac-main`, exit0, 213 problems, 690-page PDF. Staged build: `/opt/homebrew/bin/perl ArchiveNew.pl --output .../artifacts/iteration02/mac-staged --pdflatex /Library/TeX/texbin/pdflatex`, exit0, 1 problem, 5-page PDF. See [iteration 02 execution evidence](artifacts/cc-execution.md) for exact byte sizes and hashes.
- Real Linux builds used a copied, container-owned corpus at `/workspace/cc-iteration02/source` in the CDC-provided Debian13 Perl5.44.0/TeXLive2025dev container. `TEXMFCNF` selected `texmf_casefold_search=0` and `kpsewhich -var-value=texmf_casefold_search` returned0 in the build environment. Full main/staged builds succeeded at `/workspace/cc-iteration02/main` and `/workspace/cc-iteration02/staged` (690/5 pages); a strict-case real TeX Zebra fixture using actual `zebra.tex` also succeeded. Main inventory is20 topics/213 problems/40 attachments; staged is1/1/0. Across214 selected input rows, inventory-primary-to-driver path projection found0 mismatches. All40 listed attachment destinations existed and matched source bytes. CDC retains the earlier TeX fallback-on success/fallback-off failure as the causality evidence explaining why ordinary Linux case sensitivity alone did not prove exact lookup.
- The main pass-3 log retains duplicate-label, foreign `\\over`, float `h`→`ht`, and overfull-box warnings. Staged diagnostics include `epstopdf` shell-escape-disabled and overfull-box warnings. First-PDF content/layout remains the comparison baseline, including page210 tall Opamp caption overflow and known mathematical/editorial/link findings for Arc2.

### Eight-row current doer attestation

| Row | Iteration 02 disposition | Evidence / limit |
| --- | --- | --- |
| S1-01 | Proposed done; unchanged | Prior tracked marker scan found no authoritative version marker; legacy1.0.0 and third-party utility versions retained. |
| S1-02 | Proposed done | All eight tracked Perl scripts plus module compile on Perl5.44.0. |
| S1-03 | Proposed done, corrected | 51 public tests; driver consumes exact selected primary stem; comments obey TeX escaping; strict-case Linux actual main/staged builds pass; 446 selected figure calls and nine case-only occurrences remain accounted for. |
| S1-04 | Proposed done, corrected | Direct/source-descendant, symlink alias, and lexical path outputs fail before writes; fixture source path/content snapshot unchanged; normalized outside output works; prior existing output preservation and other failure controls retained. |
| S1-05 | Proposed done; unchanged | Main/staged role, no leakage, nested attachment mapping; Linux inventories show40/0 attachments and all main attachment bytes match source. |
| S1-06 | Proposed done, corrected | Fresh real macOS and Linux builds; Linux case-fold fallback explicitly0; populations213/20 and1/1; 214/214 inventory primary paths match generated driver. Does not certify mathematical content. |
| S1-07 | Proposed done, corrected | README historical/maintained-generator distinction aligned; prior build guide and retained first-PDF evidence remain. |
| S1-08 | Doer preservation evidence proposed; CDC acceptance pending | Five-file scoped commit and clean source pin returned to CDC; no independent review/acceptance claimed. |

### Bubble-up

The concrete independent review findings were repaired within the original scope: actual primary filename consumption, source/output boundary, TeX line-comment handling for figure discovery, historical wrapper credits, and README consistency. A source inventory alone had not guaranteed the driver used that exact filename, and TeX's case-fold fallback had masked the defect; the strict fallback-off fixture and full builds now exercise the actual TeX lookup. No specified first-PDF content edits were introduced. The broader447 audit figure count still includes one unselected wrong thermal variant; selected population remains446. Layout and content defects identified for later correction remain open and visible rather than being folded into this safe-builder repair.

**Handoff:** CDC independently owns source and the shared Linux container again at the clean `e7f52fb7a0b9eab356242b046e99622672859a21` pin. This is proposed doer completion only. CDC must reproduce and decide ledger status; later arc composition and operator gates remain pending.

### Final report audit correction

The complete fixture source digest is captured after the first positive fixture generation and then compared across the three containment rejections; the test suite does **not** bracket the positive generation with before/after snapshots. Real main/staged corpus builds left the committed source worktree clean, but that is not a substitute for the requested fixture-level positive-generation assertion. S1-04's positive-generation snapshot subcriterion is therefore not fully evidenced by this suite and remains for CDC disposition or a further authorized correction. The source stayed frozen after handoff.

## Iteration 03 corrective attempt — 2026-11-04

This section is the current doer report at source pin `775672c98f52345611206a29ef9af34a5c1268cd` (`Handle legacy TeX newlines in builder`), branch `release/1.1.x`, clean at CDC handoff. It preserves the iteration01/02 reports above, including prior failed attempts and the disclosed S1-04 positive-snapshot gap. Iteration03 closes those specific gaps at the doer evidence level; independent CDC verification remains pending. Four source paths changed: Builder.pm, t/build.t, README.md, docs/BUILDING.md. No teaching sources, math, figure sizing, saved production PDFs/drivers, import manifest, tag, main, or historical third-party versions changed. No push/tag/merge/Dropbox write/publication occurred.

### Checks and artifacts

- `/opt/homebrew/bin/prove -Ilib t/build.t` —68/68 passed. The suite snapshots complete relative paths and file SHA256s before/after positive generation; preserves rejection snapshots; covers normalized output starting under source and resolving outside; and exercises LF, CRLF, CR, and mixed CRLF-title/CR-body comment, active missing figure, and escaped-percent/active-present cases through the public CLI. It checks emitted title is exactly the first logical line and the actual figure alias is mapped.
- All8 tracked Perl scripts and `lib/Problemarium/Builder.pm` pass Perl5.44.0 syntax checks. `git diff --check` and CRLF-aware staged diff check passed.
- Fresh macOS real builds succeeded: main213 problems/690 pages and staged1 problem/5 pages. PDFs: [main Archive.pdf](artifacts/iteration03/mac-main/archive/Archive.pdf) (SHA256 `59c8045e2b51281511c277fe4f62df39d0c2f67d281a38677e99d4ebde2abdd4`) and [staged ArchiveNew.pdf](artifacts/iteration03/mac-staged/archivenew/ArchiveNew.pdf) (SHA256 `bb73a0a2925575e9197f2268d5fb481b90cbd47c1e34c82852b1045e12235742`).
- Fresh strict-case Linux main/staged real builds in the CDC container succeeded (690/5 pages) with `texmf_casefold_search=0` verified for each command. Main inventory exact paths:213/213 primary,150/150 solution,40 attachments; staged1/1 primary,1/1 solution,0 attachments. Driver primary projection has0 mismatches; all40 attachment copies match source bytes.
- A real Linux TeX newline fixture rendered LF, CRLF, CR, and mixed newline inputs with expected exact title/stem rows to an11-page PDF. A public generate-only command rejects an active missing figure following a bare-CR-terminated comment. Output, driver and failure evidence are in `/workspace/cc-iteration03/fixture`; full outputs are in `/workspace/cc-iteration03/main` and `/workspace/cc-iteration03/staged`.
- Complete tracked corpus identity remained unchanged across the actual main/staged builds: Git tree IDs for `Problems`, `ProblemsNew`, `archive`, `archivenew` were identical before and after (see [execution evidence](artifacts/cc-execution.md)). This compares all tracked paths and blobs, not only the working-tree status.

### Eight-row current doer attestation

| Row | Iteration 03 disposition | Evidence / limit |
| --- | --- | --- |
| S1-01 | Proposed done; unchanged | Prior marker scan; preserved historical and third-party versions. |
| S1-02 | Proposed done | All8 tracked scripts plus shared module compile on Perl5.44.0. |
| S1-03 | Proposed done | 68 tests; exact primary consumption, case-fold-off real builds, TeX comments across LF/CRLF/CR/mixed endings, selected figure mapping.446 selected calls/9 case-only references remain reconciled; one broader audit call is the unselected wrong variant. |
| S1-04 | Proposed done, corrective evidence added | Complete pre/post positive-generation and rejection source digest tests; properly discriminating normalized-outside path; non-root failure cases retained; corpus Git tree identities identical across real builds. CDC should independently reproduce. |
| S1-05 | Proposed done; unchanged | Main/staged role controls; all40 main attachment bytes match inventory sources; staged0 attachments. |
| S1-06 | Proposed done | Fresh real macOS and Linux main/staged PDFs; strict-case fallback explicitly0; expected213/20 and1/1 populations, exact inventory sources and driver stems. This does not certify mathematical correctness. |
| S1-07 | Proposed done, corrected | BUILDING states outside-source and existing-target restrictions; README retains future downloadable binary CLI goal and distinguishes maintained Perl entrypoints from preserved variants. First-PDF evidence remains linked. |
| S1-08 | Proposed doer preservation evidence; CDC acceptance pending | Scoped four-file iteration03 commit and unchanged tracked corpus trees. CDC independent review and arc/project gates remain pending. |

### Bubble-up

The remaining universal-newline bug was in the same comment lexer and first-line title contract: LF-only state reset hid an active missing figure after bare CR and could consume a whole CR-only title file. The builder now normalizes line separators only in memory, preserving CP1252 source bytes, and the tests plus real strict-case Linux fixture cover each separator shape. The positive-build digest and normalized-outside path now distinguish the behaviors they claim to prove. Documentation accurately describes source/output policy without erasing the future binary CLI goal. Work remains within the assigned safe-builder scope; mathematical editorial proposals, report/PUB/P2-05 ownership decisions and layout/content corrections remain deferred to their later authorized work.

**Handoff:** CDC owns source and the Linux container again at clean commit `775672c98f52345611206a29ef9af34a5c1268cd`. These are CC doer claims, not acceptance. CDC must independently reproduce and decide ledger status.

## Iteration 04 corrective attempt — 2026-11-04

Current doer pin is `84aec0a3cd6c25ac172d2d37bbd3bf2d561b7e67` (`Pass complete selected filenames to TeX`), branch `release/1.1.x`, clean at CDC handoff. Five allowed paths changed: Builder.pm, both maintained TeX headers, `t/build.t`, and BUILDING. All earlier reports, corrections, failures and findings remain above. This closes the complete-filename reader defect at doer level; CDC independent review and ledger acceptance are pending. No teaching source, math, figure size, saved production PDF, manifest, tag, main, historical utility or wrapper change occurred; no merge/push/Dropbox/publication.

### Current checks and outcomes

- Focused tests: `/opt/homebrew/bin/prove -Ilib t/build.t` passed144/144 on macOS and the same144/144 under unprivileged Linux `nobody`, with `texmf_casefold_search=0`. Tests use valid copied PDF bytes and real main/staged headers+TeX. All eight PDF-extension case spellings are rendered, all eight TeX primary spellings plus rotated TeX solution spellings are selected and rendered, and basenames vary in case. Full filenames and exact driver/inventory mappings are checked.
- All8 tracked Perl scripts and the new module compile on Perl5.44.0; staged diff whitespace checks pass.
- Fresh full macOS and strict-case Linux main/staged builds succeeded. Each platform produced main213 problems/691 pages and staged1 problem/6 pages. The new main and staged PDFs are [macOS main](artifacts/iteration04/mac-main/archive/Archive.pdf), [macOS staged](artifacts/iteration04/mac-staged/archivenew/ArchiveNew.pdf); their hashes and Linux container paths are in [execution evidence](artifacts/cc-execution.md).
- Strict Linux full inventory check confirms exact actual input paths213/213 primary and150/150 solution; staged1/1 each. All40 main attachment destinations match source bytes. The selected source and solution TeX contain446 active literal figure calls (445 main+1 staged), including9 case-only requests, with0 missing/ambiguous. Full complete-filename inventory-to-driver check has0 mismatches. Selected figure aliases deduplicate to438 main and1 staged map entries.
- Git tree IDs for the complete tracked `Problems` and `ProblemsNew` corpora are unchanged before/after actual builds. Exact IDs and a note distinguishing intentionally changed maintained header trees appear in the execution record.

### Eight-row current doer attestation

| Row | Iteration 04 disposition | Evidence / limit |
| --- | --- | --- |
| S1-01 | Proposed done; unchanged | Prior authoritative marker scan and retained historical/version evidence. |
| S1-02 | Proposed done | All8 tracked scripts plus module compile on Perl5.44.0. |
| S1-03 | Proposed done, reader boundary completed | Exact selected full primary/solution/figure filenames, TeX extension dispatch, eight-case public builder+real TeX matrices on macOS/Linux, and strict-case full corpus mapping;446 selected calls/9 case-only/0 missing or ambiguous. |
| S1-04 | Proposed done; prior evidence retained | Positive/rejection source identity tests, outside-source containment controls, non-root permission/failure tests, complete tracked source corpus tree identities across full builds. |
| S1-05 | Proposed done; unchanged | Main/staged role controls; all40 main attachment bytes match; staged0. |
| S1-06 | Proposed done | Fresh real main/staged PDFs on macOS and strict-case Linux, exact inventories and mappings. Pagination is691/6 in this candidate vs690/5 in iteration03; this is reported, not treated as parity gate. No mathematical certification. |
| S1-07 | Proposed done, updated | BUILDING documents complete actual figure filenames in inventory; maintained and historical commands remain distinguished; first-PDF and diagnostic artifacts preserved. |
| S1-08 | Doer preservation attestation; CDC acceptance pending | Scoped five-file commit, clean source worktree and unchanged complete tracked corpus roots. CDC review and arc/project gates remain pending. |

### Bubble-up

The defect was between discovery and actual TeX consumption: carrying an exact basename stem still let TeX synthesize a different extension spelling. The corrected path now carries full filenames through driver and reader, while the two maintained headers explicitly register the finite PDF spelling set and retain semantic figure labels. The real matrix succeeded through both public builders and both headers on the older macOS and strict-case Linux engines. The original stem-only design came from CDC's initial implementation prescription; CDC has recorded its contribution for the later retrospective. The one-page increase in each full PDF is retained as an observed output difference for CDC inspection; no source math/content or figure sizing changed. Existing editorial, labels, placeholder, link and layout findings remain deferred to Arc2.

**Handoff:** CDC owns source and Linux container again at clean `84aec0a3cd6c25ac172d2d37bbd3bf2d561b7e67`. All results are CC doer evidence, not acceptance; CDC must independently reproduce and update the ledger.

## CDC handoff supplement — 2026-11-05

Independent functional acceptance and complete row walk are in `cdc-verification.md`; CC's earlier reports above remain their actual doer attestations. CDC subsequently authored only the BUILDING historical-book/strict-case clarification in source b4cb930cf5adc44502db263fc4a874da07f08ec9. It is not a CC-authored repair and is self-attested pending fresh independent review. No functional/test/teaching bytes differ from independently reproduced84aec0a. Slice closure is pending that narrow S1-07 gate; fresh Arc1 composition follows. See `cdc-retrospective.md` for actual author/implementation lessons.

## Accepted closure — 2026-11-05

Fresh independent CDC review atb4cb930 accepted S1-07 and actual Arc1 composition; see parent cdc-verification.md. All eight slice rows done; owning CDC closes this slice. Final functional implementation84, docs-only descendantb4, actual baseline PDFs/diagnostics and both contributor attestations remain distinctly attributed.
