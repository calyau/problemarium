# Differential Equations 1 — authorized correction addendum

**Status:** The authorized source edit is applied and its exact-byte contract passes. Main-output, affected-page, root package, and fresh independent verification are pending. The saved main PDF has not been changed.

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

**Completed:** Exact span counts, expected whole-file hash, size, mode, CRLF count, inverse-byte comparison, and CRLF-aware whitespace check pass. The actual content diff is limited to the two approved spans.

**Pending:** A fresh, main-only public build and full old/new source, page, text, reference, attachment, geometry, action, and output comparison; root's review of actual affected pages and companion report/package; and fresh independent verification. The saved `archive/Archive.pdf` remains the baseline product until those checks are complete and an exact accepted replacement PDF is returned. The staged book, existing drivers and inventories, attachments/downloads, assets, headers, modules, and scripts remain outside this correction and must stay byte-identical.

This narrow check does not certify all mathematics, execute MATLAB/Simulink, validate other scripts, or imply final P2-12, project, or Operator acceptance. This addendum is separate from the frozen `docs/changes/2026-11-04-editorial-corrections.md` record and does not amend it.
