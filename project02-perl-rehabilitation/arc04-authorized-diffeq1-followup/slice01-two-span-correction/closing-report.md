# CC closing report — authorized DiffEq1 follow-up

Date: 2026-11-05  
Source branch: `release/1.1.x`  
Final source pin: `b6ee9d2cae3c3cd5046fa07e198b23b5c29a051a` (clean)

## Six-row walk

| Row | Doer disposition | Evidence and boundary |
|---|---|---|
| F1-01 | Proposed done | The approved missing-plus and `diff2sol.m` prose spans are the only teaching-file byte changes. The original/final full-file hashes, 36 CRLF lines, mode `100755`, exact counts and inverse-byte check are recorded in `artifacts/source-span-audit.json`. Teaching commit: `9bf7e13baa241b4285986c451e9d4c82296bf2eb`. |
| F1-02 | Proposed done | Separate canonical addendum is committed at `b6ee9d2cae3c3cd5046fa07e198b23b5c29a051a` (blob `63f7c26a638fd78e387d7b048b5a7867af49848d`; SHA-256 `b473afbfc421aa8d3d497dd782ccb8442d5e121507f5911e8ff328b5154c03ac`). It names Duncan's authorization/maintenance, David's teaching credit, and AI-assisted execution without claiming David personally reviewed or ran the correction. It distinguishes root's QA from the fresh reviewer's Mac-output review and Linux build, uses portable planning-relative evidence locators, and points companion disposition to separate supplemental planning verification. |
| F1-03 | Proposed done | Main-only Mac build from source pin `f213c60b304c3ef799f6cd1a566a82df3fa8996a` produced 683 pages, PDF SHA-256 `1d7046fd7c9c3a7f241cb2588c72bd8acf157285440b8db1321e7fa9f38fc7af`. Fresh independent strict-Linux build also passed at 683 pages (PDF SHA-256 `21da541e218d53777b2f0874693a1eb3e4fbdf282ff59d5ecd0c02a61826c047`). These are platform-specific artifacts; byte parity is not claimed. Detailed evidence is under `artifacts/actual-main-run/` and `artifacts/fresh-review/`. |
| F1-04 | Proposed done | Complete raw comparison found 682 of 683 pages identical, with only page 427 changed; page 428 retains the corrected script download and valid DiffEq2 `diff2sol.m` remains on page 432. The 371 references, 445 geometry rows, 42 URI actions, 40 attachments and staged six-page PDF were checked. Final source proof `artifacts/source-tree-comparison-final.json` passes: exactly three changed paths from baseline `4b51208eea7a47f1772775b5aab9b857270cac08`; 1,913/1,915 baseline records unchanged; 45/46 previously accepted saved products unchanged, with only the authorized main PDF replaced. All 140 M files, all 720 tracked figure assets (including the 439 selected assets), drivers, inventories, staged product and historical notices/manifest/mailmap remain exact. |
| F1-05 | Open / pending | The checked main PDF has been saved at `archive/Archive.pdf`, mode `100755`, 13,153,930 bytes, SHA-256 `1d7046fd7c9c3a7f241cb2588c72bd8acf157285440b8db1321e7fa9f38fc7af`, in product commit `e91cebd0feb4504b55b1622f2eca928f01f034b1` (blob `ade466fa99ed98368b741d72954e4a14c06632ac`). Root's actual affected-page/UI QA and fresh technical checks pass. The separate polished report, patch, editable source, replacement ZIP and final package QA remain with root/fresh. |
| F1-06 | Open / pending | This is a doer proposal, not final child/arc/project acceptance. Fresh final closure, applicable retrospectives/ledger decisions and Operator acceptance remain outstanding. P2-12 is not marked done here; P2-05/PUB deferrals and P2-DOD remain separate. |

## Applied source delta and handback

The exact three source paths changed from baseline are:

- `Problems/10-Differential-Equations/001-diff-eq-1/diff-eq-1-solution.tex`
- `archive/Archive.pdf`
- `docs/changes/2026-11-05-diffeq1-corrections.md`

The final production pin is clean at `b6ee9d2cae3c3cd5046fa07e198b23b5c29a051a`. The saved main PDF is the exact accepted Mac build. The final preservation proof is SHA-256 `c63ba936bd47f09b05be9e5e94096d736ad2a306b5433d58b062fe570208fa84`; the saved-copy audit is `artifacts/saved-pdf-copy-audit.json`. A first execution of the planning proof checker returned FAIL because its Git mode comparison did not normalize the leading zero in POSIX mode strings; the checker was corrected and the full proof rerun to PASS. No source files changed as part of that checker correction.

Iteration 03 corrected the canonical record's reviewer attribution and evidence locators at the final pin above; no PDF/source teaching content changed. Source/runtime ownership is returned to CDC/root at the clean final pin. Root's companion and package work and the final fresh/child/arc/project acceptance gates remain open. No merge, tag, push or publication was performed.
