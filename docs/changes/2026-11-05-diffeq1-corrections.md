# Differential Equations 1 — authorized correction addendum

Current file locations after the December 8 cleanup are listed in the
[move record](../../old/README.md). Paths and hashes in this correction
record identify the revisions at which the work was verified.

**Status:** The authorized source edit and checked main PDF are applied. The main PDF product was saved in commit `e91cebd0feb4504b55b1622f2eca928f01f034b1`: 683 pages, 13,153,930 bytes, SHA-256 `1d7046fd7c9c3a7f241cb2588c72bd8acf157285440b8db1321e7fa9f38fc7af`, Git blob `ade466fa99ed98368b741d72954e4a14c06632ac`, mode `100755`. Root's visual/configured-reader QA and fresh Mac/Linux main technical checks pass within their stated scope. This source record establishes teaching-source and main-product validation. Companion/report/bundle identities and final arc/project dispositions are recorded separately in supplemental planning verification; final Operator acceptance remains separate.

## Authority and attribution

On 2026-11-05, Duncan McGreggor explicitly authorized the two exact Differential Equations 1 changes recorded below. This approval is Duncan's content disposition relayed to the implementer; it does not claim that David Trumper personally reviewed or approved these new edits. The Problemarium teaching material remains credited to David Trumper <trumper@mit.edu>. The change was implemented and this record prepared as AI-assisted maintenance under Duncan's direction.

The teaching-source baseline is `4b51208eea7a47f1772775b5aab9b857270cac08`. The actual teaching content commit is `9bf7e13baa241b4285986c451e9d4c82296bf2eb`, authored by David Trumper and committed by Duncan McGreggor. It changes only `Problems/10-Differential-Equations/001-diff-eq-1/diff-eq-1-solution.tex`.

## Exact source changes and rationale

1. The substitution line changed from

   ```tex
   500c_1s_1e^{s_1t}1000c_1e^{s_1t}&=0\\
   ```

   to

   ```tex
   500c_1s_1e^{s_1t}+1000c_1e^{s_1t}&=0\\
   ```

   The stated differential equation is `500\dot y+1000y=0`. Substituting `y_h(t)=c_1e^{s_1t}` gives the sum of the derivative and response terms. The next existing line factors that sum as `(500s_1+1000)c_1e^{s_1t}=0`, so the existing pole `s_1=-2` is unchanged. No coefficient, model, solution, constant, threshold, or plot data changed.

2. The prose filename changed from `diff2sol.m` to `diffplot1sol.m`. The latter is the actual script in this problem directory and is the script already associated with the figure/download. Its unchanged expression is `y=10*exp(-6)*exp(-2*t)`, with title identifying `500dy/dt+1000y=0` and `y(-3 s)=10 m`; this matches the unchanged stated initial condition and solution. This correction identifies the existing attachment and does not change the script or figure.

The source file changed from SHA-256 `678d8a6230b0fc923d2f5d24f3bdd2003ac245deefe4784ec1a445b739d4d391` (1,420 bytes) to `0ea60028d1592ca9e4f9d17cc1f14520e852bba627b0849e137606edf6ad9e7e` (1,425 bytes), exactly the expected contract hash. Each old byte span occurred once; each replacement occurs once. Mode remains `100755`, all 36 CRLF line endings remain, there are no bare LF bytes, and reversing the two replacements recovers the complete original file byte-for-byte.

## Validation status and limits

**Completed:** Exact source-span counts, the expected 1,425-byte teaching-file SHA-256, mode `100755`, all 36 CRLF line endings, inverse-byte recovery, and the CRLF-aware whitespace check pass. The actual source edit is limited to the two approved spans. The real public main builder ran from production source pin `f213c60b304c3ef799f6cd1a566a82df3fa8996a`; the exact checked Mac output is saved as `archive/Archive.pdf` by product commit `e91cebd0feb4504b55b1622f2eca928f01f034b1`.

Root independently rendered all 683 main pages and found 682 pixel-identical to the accepted baseline; only page 427 changes. Root inspected physical pages 426–430 at 144 dpi: both corrected teaching witnesses are legible on page 427, with no new overlap or clipping; the inherited sparse continuation on page 429 is unchanged. Root compared all 42 URI/page/rectangle records, opened the unchanged six-page staged book, and exercised all 40 local PDF.js downloads successfully with no JavaScript errors. Root's separately authored evidence is retained in the planning worktree at `project02-perl-rehabilitation/arc04-authorized-diffeq1-followup/slice01-two-span-correction/artifacts/root-output-qa/root-output-qa.md`, with its machine evidence.

The fresh independent reviewer independently checked the actual Mac main output and ran one strict nonroot case-sensitive Linux main build from `f213c60b304c3ef799f6cd1a566a82df3fa8996a`. Both outputs have 683 pages; the Mac PDF SHA-256 is `1d7046fd7c9c3a7f241cb2588c72bd8acf157285440b8db1321e7fa9f38fc7af`, while the Linux PDF SHA-256 is `21da541e218d53777b2f0874693a1eb3e4fbdf282ff59d5ecd0c02a61826c047`. They are separate platform outputs; no cross-platform PDF byte identity is claimed. Fresh's raw per-page text comparison found 682/683 equal with only physical page 427 changed. On page 428 the original script/download action remains `Auxfiles/10-Differential-Equations/001-diff-eq-1/diffplot1sol.m`; the legitimate neighboring DiffEq2 `diff2sol.m` reference remains on page 432.

The actual Mac and fresh Linux checks bind all 371 source reference calls, all 445 main figure-geometry rows, all 42 URI actions (40 local plus two historical citations), and all 40 canonical attachment payloads, roles, filenames and leaves unchanged from prior accepted output. Main inventory objects are semantically equal; the saved inventory, generated driver, aux/out/toc and geometry bytes remain unchanged. The six-page staged PDF remains at SHA-256 `8ceae940854d75f45f90a8921d6287cf57ab15d7477bb6c998c47c467f0f66a7`.

The independent fresh full record is retained separately in the planning worktree at `project02-perl-rehabilitation/arc04-authorized-diffeq1-followup/slice01-two-span-correction/fresh-cdc-verification.md`. Its detailed raw text, page, source and output comparisons remain in the adjacent `artifacts/fresh-review/` and corresponding root QA artifacts. This canonical source record does not itself grant companion/report/bundle or final project acceptance; their actual identities and disposition are recorded in supplemental planning verification. This narrow edit does not certify all mathematics, execute MATLAB/Simulink, validate other scripts, determine licensing, promise universal viewer support, or establish final P2-12/project/Operator acceptance. This addendum remains separate from the frozen `docs/changes/2026-11-04-editorial-corrections.md` record.
