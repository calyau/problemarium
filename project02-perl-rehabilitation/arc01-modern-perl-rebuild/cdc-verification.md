# Independent CDC verification — Arc 1 composition

**Verdict: PASS at `b4cb930cf5adc44502db263fc4a874da07f08ec9`.** The narrow CDC-authored documentation amendment passes S1-07 independently; the complete main/staged workflows compose into the safe first rebuild promised by Arc 1. All four arc criteria are met. The owning CDC may update the child/arc ledgers and closure records using this actual review. This review does not claim final Operator acceptance of Project 2 or authority to merge, tag, push or publish.

Reviewer: `/root/project02_arc01_review`, fresh independent CDC context, explicitly selected OpenAI `gpt-6.1-sol`, high reasoning. Date: 2026-11-05. Owning CDC `/root/project02_cdc` assembled the packet and authored the final documentation amendment; CC `/root/project02_cdc/project02_cc` implemented the functional builder on the approved `gpt-6-luna` high assignment. This reviewer authored this verdict and performed the fresh checks below; neither owning CDC nor root authored the independent result. Two-contributor Autonomous Mode with a fresh higher-scale CDC gate; no CRC role is implied.

## Intake and frozen state

Read the complete durable assignment; planning AGENTS; project plan 1.7 and all 38 project rows; arc plan, four-row ledger, closing packet and retrospective; child slice plan, eight-row ledger, full CDC verification/retrospective and final dated CC close/handoff. Loaded collaboration-framework routing, project-management README/arc closure and record rules, work-verification row closure/independence, code-review method, testing discipline/validation and PDF inspection guidance. No installed Perl/LaTeX domain skill exists; this review uses actual Perl/source/TeX consumers and execution evidence rather than claiming unavailable language guidance.

Planning HEAD at intake: `8d427e9d613ef9bfc8a54d35088bc68fa5279b2e`. [Exact input hashes](artifacts/fresh-composition/planning-inputs.json) bind the read records. Release source was frozen and clean on `release/1.1.x` at the exact candidate before review and rechecked afterward. Main and the **peeled** annotated `1.0.0` tag remain `24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0`. No protected source, project/child ledger or prior record was edited by this reviewer.

## S1-07 — narrow independent documentation gate: accepted

The complete `84aec0a3cd6c25ac172d2d37bbd3bf2d561b7e67` → candidate diff changes **only** `docs/BUILDING.md`: historical/current book classification and the strict-case TeX warning. [Exact diff](artifacts/fresh-composition/docs-only.diff).

Read both maintained wrappers, all of Builder.pm, both maintained headers, README and BUILDING. The main wrapper selects `Problems/`; `_driver` emits both Problems and Solutions chapters. The staged wrapper selects `ProblemsNew/` and creates its current driver from the header and discovered records; the saved staged driver is not consumed. Inspected retained `archive/ArchiveWithSolutions.tex` and its actual 393-page PDF; their old collection snapshot is preserved byte-for-byte and correctly classified as superseded, not a current population oracle. The current generated PDFs independently exhibit both chapters. No runtime claim in the amendment is contradicted by the actual sources or output.

The installed Linux TeX default is `texmf_casefold_search=1`, confirmed independently with `kpsewhich`; the fresh build environment explicitly returns `0`. A truly case-sensitive container filesystem with distinct `Case.txt`/`case.txt` was demonstrated. The new warning therefore describes a real consumer setting, not just a filesystem assumption. [Default configuration](artifacts/fresh-composition/linux-default-configuration.txt), [actual build environment/commands](artifacts/fresh-composition/linux/commands.json).

**Retained evidence, not a new test run:** the child CDC's functional reproduction remains at **84aec0a**, dated 2026-11-05: actual 144-test PASS streams on macOS and nonroot strict-case Linux, eight Perl syntax checks plus module, complete source snapshots, safety/collision/role controls and actual complete main/staged PDFs. Inspected both verification JSON records, actual PASS stream results and accessible artifact locations. [Retained stream identities/results](artifacts/fresh-composition/retained-test-evidence.json); [original independent child record](slice01-safe-book-builder/cdc-verification.md). The sole documentation delta changes no code, tests, teaching inputs, headers, dependencies or execution conditions; no current observation undermines those witnesses. That functional evidence remains applicable to S1-01..06/08 without relabeling its pin/date or rerunning 144 unrelated tests solely for documentation. The amendment plus fresh output usability checks below discharge the remaining S1-07 criterion independently.

## Fresh assembled execution at the candidate

Exported the exact candidate with `git archive`, copied its tar into **container-owned storage**, and extracted to `/workspace/fresh-composition-b4cb930-independent/source copy`. All **1,865** exported file paths and SHA256 values were then compared with the candidate Git blobs; all match. No old completed workspace was reused and no entire archive copy is retained in planning.

Used existing isolated Docker container `problemarium-project02-linux`, network mode `none`, **zero mounts**, uid/gid **65534:65534**. Actual interpreter `/usr/local/bin/perl` is **5.44.0**; actual `/usr/bin/pdflatex` is **pdfTeX 1.40.26, TeX Live 2025/dev/Debian**. `texmf_casefold_search=0` was present in each child build environment. Both source and output paths contain spaces, with an unrelated working directory. [Substrate witness](artifacts/fresh-composition/container-substrate.json), [composition runner](artifacts/fresh-composition/linux-compose.py), [real command streams/versions](artifacts/fresh-composition/linux/commands.json).

Actual public invocations (not generate-only, mocks or saved-driver compilation):

```sh
texmf_casefold_search=0 /usr/local/bin/perl '/workspace/fresh-composition-b4cb930-independent/source copy/Archive.pl' --output '/workspace/fresh-composition-b4cb930-independent/main output' --pdflatex /usr/bin/pdflatex
texmf_casefold_search=0 /usr/local/bin/perl '/workspace/fresh-composition-b4cb930-independent/source copy/ArchiveNew.pl' --output '/workspace/fresh-composition-b4cb930-independent/staged output' --pdflatex /usr/bin/pdflatex
```

Both exited **0**, ran the builder's **three real checked TeX passes**, and produced actual PDFs, drivers, inventories, logs and attachment bundles. Complete source path/type/byte snapshots before either build, after main and after staged are identical: **1,865 files, 309 directories, 0 symlinks**, snapshot JSON SHA256 `3b31db7d4c15500e2733ad2a0d5bb14d547a51d970a55050fac4b8fb07e6dbb9`. [Before](artifacts/fresh-composition/linux/source-before.json), [after main](artifacts/fresh-composition/linux/source-after-main.json), [after staged](artifacts/fresh-composition/linux/source-after-staged.json). Current tests were retained at 84; these fresh snapshots bracket the newly executed candidate builds.

| Actual result | Main | Staged |
| --- | ---: | ---: |
| Problems / unique topic+problem IDs | 213 | 1 |
| Topics | 20 | 1 |
| Exact selected solution files | 150 | 1 |
| Absent solution entries | 63 | 0 |
| Copied attachments | 40 | 0 |
| Problem / solution attachment roles | 7 / 33 | 0 / 0 |
| Observed PDF pages | 691 | 6 |
| Final undefined-reference diagnostics | 0 | 0 |
| Final duplicate-label diagnostics | 18 | 0 |

Traversed **every** inventory row: exact actual primary/solution/figure names exist, ordered full driver primary/solution/absent projections equal the inventory, and both chapter declarations occur exactly once. All **40** workspace-relative attachment destinations exist and match intended source SHA256 bytes; each has exactly one matching driver consumer in its correct chapter/role. Every scoped figure-map definition also equals its inventory map: 876 main definitions across 426 groups, two staged definitions across two groups. [Complete results](artifacts/fresh-composition/linux/composition-checks.json), [all attachment byte checks](artifacts/fresh-composition/linux/main-attachment-checks.json), [driver figure maps](artifacts/fresh-composition/driver-figure-maps.json), [inspection script](artifacts/fresh-composition/linux-inspect.py).

Retained actual comparison books: [main PDF](artifacts/fresh-composition/main/archive/Archive.pdf), [main driver](artifacts/fresh-composition/main/archive/Archive.tex), [main inventory](artifacts/fresh-composition/main/inventory.json); [staged PDF](artifacts/fresh-composition/staged/archivenew/ArchiveNew.pdf), [staged driver](artifacts/fresh-composition/staged/archivenew/ArchiveNew.tex), [staged inventory](artifacts/fresh-composition/staged/inventory.json). Full attachment files and three-pass logs are retained in those output homes. Copied source symlinks preserve their original container targets; source identity and rerun commands, rather than a second archived source tree, provide reconstruction. PDFs/attachment copies are usable independently of those source symlinks.

Main PDF SHA256 `61626296412fa2c364dae90eb0cad790cc259c77b24145f1abd297840c3a7416`; staged `e85fef18b1a4ace5b2e9cf2882fa42c6149358a61245c538f7a334960f22a3c9`. The observed 691/6 pagination agrees with the earlier candidate build, but neither pagination nor PDF byte identity is an acceptance oracle. Current source population, reader consumption, preserved inputs and actual rendered outputs establish this result.

## Actual PDF inspection and known first-stage defects

Rendered and personally inspected main pages **1, 2, 3, 53, 211, 342, 436, 691** and staged **1, 4, 6**. [Actual page PNGs](artifacts/fresh-composition/linux/visual-samples). David attribution/title, contents, Kid-Skid statement/schematic, handwritten solution scan, MATLAB listing and staged diagram are present and legible. Kid-Skid page53 text and rendering retain curly quotes, registered symbol and en dash; [extracted page](artifacts/fresh-composition/linux/kid-skid-page53.txt). Whole-PDF text also contains both Problems and Solutions headings.

The known tall figure on **page211 still places its caption below the footer**. The final main/staged pages retain the known effectively blank placeholder solutions. A bounded literal-comment source classification independently reproduces main **134 nonempty / 16 placeholder / 63 absent**, staged **1 placeholder**; these are source states, not mathematical availability certification. Page436 retains the as-yet-uncorrected displayed `1000y` plot-title text. These are preserved Arc2 baseline observations, not fixes and not new Arc1 scope.

Final-pass main has **18 duplicate-label diagnostics** (16 distinct labels; `eq:9` and `eq:first` each recur), all enumerated in [reference warnings](artifacts/fresh-composition/linux/main-reference-warnings.txt); staged has none. Both have zero undefined-reference diagnostics. Remaining main diagnostics include `amsmath` foreign `\over`, `h`→`ht`, disabled shell escape for epstopdf, and overfull/underfull boxes; staged retains the epstopdf warning. Full original streams and [main warning lines](artifacts/fresh-composition/linux/main-warnings.txt) remain available. The initial inspection regex counted16 by missing two wrapped long-label messages; focused multiline reconciliation correctly records18 and preserves the complete labels. No book rerun was needed for this evidence-parser correction.

Actual PDF URL actions number **42 main / 0 staged**: 40 attachment links and two historical ActivLab links retain old MIT URLs. [Actual URL actions](artifacts/fresh-composition/linux/main-urls.txt). Attachment byte/correspondence success does **not** mean the PDF bundle links are corrected or viewer-click verified; TEX-007 remains Arc2 work. Visual sampling is bounded, not whole-book layout or mathematical certification.

## Four-row arc walk and preservation

| Arc row | Independent disposition | Evidence and scope |
| --- | --- | --- |
| **A1-01** | **Met; eligible done** | One planned child, no missing/deferred slice. Owning CDC's independent functional acceptance at84aec0a remains applicable; this separate review accepts its sole authored docs amendment atb4cb930, discharging S1-07. Child retrospective and all eight child criteria accounted. |
| **A1-02** | **Met; reproduced** | Fresh actual main and staged public generators plus real three-pass TeX atb4cb930, uid65534 strict-case Linux; exact entire populations/consumer mappings, snapshots, diagnostics and actual PDFs above. Child reports alone were not used to establish composition. |
| **A1-03** | **Met; version action no-op** | Independently repeated tracked marker/Perl/module/README/build-guide scan: no authoritative current Problemarium version mechanism. Historical1.0.0 and third-party replacement-tool versions remain correct. Fresh pinned PDF/driver/inventory/attachments/versions/logs and bounded samples are retained for Arc2 comparison. |
| **A1-04** | **Met; reproduced and source-reviewed** | All22original audit IDs remain in38project rows; conditional version, first rebuild and preservation match Arc1 scope. Baseline tree/blob identities, main/tag, notices and unapplied teaching sources are preserved; all remaining project obligations below retain their planned homes. |

[Preservation/obligation/marker details](artifacts/fresh-composition/preservation-and-obligations.json) and [checker](artifacts/fresh-composition/preservation-check.py) establish: complete `Problems`, `ProblemsNew`, historical `archive/Auxfiles`, original `docs/provenance/archive-manifest.json`, `.mailmap`, and historical WithSolutions TeX/PDF are identical to1.0.0. Manifest blob remains `7eab28c7375264e1dece03d8ee24873e887ba614`; mailmap blob remains `8b41c514cbac9ff6935f650c36f20ecc1f9d5655`. An initial preservation probe incorrectly assumed root `Auxfiles`; actual tracked path `archive/Auxfiles` was inspected and checked successfully. This was a reviewer path-assumption error, not a source defect.

No arc capability/slice scope was silently dropped. Prerequisite portability/case/encoding/safety portions are implemented; broader parent findings remain governed by their full project criteria. All six canonical mathematical/editorial changes are approved by Duncan but **unapplied**, and P2-09's requested report remains Arc2 work. P2-10 tall-figure fit, duplicate-reference/placeholder/link correction, replacement/importer safety and MATLAB/Octave findings remain explicit. **P2-05 and PUB-001 are owner-approved deferrals, not fixes**, owned by David via Duncan with recorded clarification/error-reproduction re-entry conditions. **P2-11 source-facing notices/historical-note documentation remains an open required Arc2 deliverable despite those deferrals**. Windows launcher/support removal remains Arc3. Independent Arc1 acceptance does not close those project rows or certify native MATLAB/Simulink, all mathematics, reuse terms, or final release readiness.

**No new blocking Arc1 finding. Independent composition gate passes at the exact frozen candidate.** Source and Docker ownership are returned to `/root/project02_cdc` after the final clean-pin check; this reviewer does not edit ledgers or commit another contributor's work.
