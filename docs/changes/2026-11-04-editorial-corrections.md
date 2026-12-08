# Approved editorial corrections to the Problemarium archive

Current file locations after the December 8 cleanup are listed in the
[move record](../../old/README.md). Paths and hashes in this correction
record identify the revisions at which the work was verified.

- **Prepared for David Trumper to review**
- **Authorization:** Duncan McGreggor, 2026-11-04
- **Applied:** 2026-11-05; content commit `e00afcb05ccf7e99cb60af0c48e9a27cf13543d4`
- **Original archive baseline (`1.0.0`):** `24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0`
- **Comparison baseline:** first rebuilt source `b4cb930cf5adc44502db263fc4a874da07f08ec9`

This record describes six approved corrections to existing teaching material. David Trumper remains credited as its mathematical and teaching-material author. Duncan approved the edits on November 4. The Git content commit uses David's author identity for teaching-material attribution and Duncan's configured committer identity. The maintenance edits were executed by an AI assistant under Duncan's authorization; this record does not imply that David personally made, reviewed, or approved these particular edits.

## Canonical changes

| # | Source | Before | Applied change | Reason |
| --- | --- | --- | --- | --- |
| 1 | `Problems/03-Higher-Order-Systems/001-structure-higher/structure-higher.tex` | The fourth-order equation repeats `a_2 d^2x/dt^2` and omits the first-derivative term. | Replace the second repeated term with `a_1 dx/dt`. | Restore the coefficient/derivative sequence represented by the problem's five coefficients. |
| 2 | `Problems/03-Higher-Order-Systems/002-structure-higher/structure-higher.tex` | Same repeated second-derivative term in the second statement copy. | Apply the same `a_1 dx/dt` correction. | Keep both preserved statement variants consistent. |
| 3 | `Problems/10-Differential-Equations/002-diff-eq-2/diff2sol.m` | Both plot titles say `+10dy/dt+1000y=0`. | Change the title text to `+10dy/dt+10000y=0`; no parameter, trajectory, or time-range code changed. | The existing model uses `k=10000`, `m=1`, and `b=10`, matching the statement's coefficient. |
| 4 | `Problems/10-Differential-Equations/003-diff-eq-3/diff3sol.m` | The plot title says `+200dy/dt+1000y=0`. | Change only the title text to `+200dy/dt+10000y=0`; computed `y` and the three plot ranges are unchanged. | Match the displayed title to the problem's stated differential equation and existing solution model. |
| 5 | `Problems/10-Differential-Equations/002-diff-eq-2/diff-eq-2.tex` | The original part-label sequence is `(a), (b), (c), (c), (d)`: the MATLAB plot and envelope questions both use `(c)`, and mechanical design uses `(d)`. | Keep the MATLAB item `(c)`, label the envelope question `(d)`, and label mechanical design `(e)`. | Give the five statement parts unique, ordered labels. |
| 6 | `Problems/10-Differential-Equations/002-diff-eq-2/diff-eq-2-solution.tex` | A figure explanation refers to `t=.01 s`; the envelope part has no preserved answer; mechanical design is the last item. | Correct the annotation to `t=0.1 s`, add the explicit note “No solution to this part is preserved in the source archive,” and retain the mechanical-system explanation as the fifth item. | Align the figure annotation with the stated initial conditions and make the absent answer visible without inventing a solution. |

The two higher-order statements still contain their respective original text and coefficient cases. The Differential Equations 2 mechanical-system answer is preserved; this change does not supply the missing envelope-bound answer.

## Propagated equation-title corrections

The canonical scripts are also distributed through the current main-book attachment bundle. Their two current archive copies and three existing plot PDFs were updated so the downloadable and embedded titles agree with the corrected scripts.

| Propagated file | Applied change |
| --- | --- |
| `archive/Auxfiles/diff2sol.m` | Both title strings now show `+10dy/dt+10000y=0`; bytes match the canonical `diff2sol.m`. |
| `archive/Auxfiles/diff3sol.m` | The title now shows `+200dy/dt+10000y=0`; bytes match the canonical `diff3sol.m`. |
| `Problems/10-Differential-Equations/002-diff-eq-2/diff2fig1.pdf` | Corrected its existing title text operation only. |
| `Problems/10-Differential-Equations/002-diff-eq-2/diff2fig2.pdf` | Corrected its existing title text operation only. |
| `Problems/10-Differential-Equations/003-diff-eq-3/diff3plots.pdf` | Corrected its existing title text operation only. |

The PDFs were authored from the immutable original blobs at the comparison baseline, not regenerated from the scripts. For each PDF, the actual committed file retains its one-page structure, MediaBox/CropBox, decoded resource/font graph, non-title content operations, and original author, creator, creation date and title metadata. The old producer (`Acrobat Distiller 5.0.5 (Windows)`) is retained in `/ProblemariumOriginalProducer`; `/Producer` identifies pypdf 6.10.0 maintenance and `/ModDate` records the current edit. In `diff3plots.pdf`, the separate `-1000` axis tick remains unchanged. Matched 144-dpi crop-box renders differ only in the top title strip: pixel-difference bounds are `(410,9)-(827,29)`, `(394,11)-(811,31)`, and `(459,12)-(837,32)` respectively. All three corrected titles were visually checked and fit.

## Validation and limits

- Exact counted replacements were computed from baseline Git blobs and checked against all eight committed text blobs. The six canonical text files retain CRLF; bytes outside the approved spans match. The two Aux files remain byte-identical to their canonical scripts.
- The committed PDF blobs were reopened and compared to their baseline originals: each has one changed `Tj` operation at the expected index (1344, 590, and 347), with unchanged operation counts (1352, 598, and 1009) and decoded resources. The legitimate `-1000` axis tick is intact.
- Octave 11.3.0 runs of both baseline and corrected scripts completed in fresh scratch directories. Their numerical parameter/array outputs are identical; the title strings are corrected. Checks also confirmed `s^4 + 10s^3 + 35s^2 + 50s + 24 = (s+1)(s+2)(s+3)(s+4)`, whose descending-power coefficient vector is `[1,10,35,50,24]`; the Differential Equations 2 conditions `y(0.1)=-3`, `y'(0.1)=0`; and the stated Differential Equations 3 analytic solution and initial conditions. This is Octave evidence, not native MATLAB certification.
- Fresh public main and staged generator-plus-TeX builds both exited successfully on Perl 5.44.0 and pdfTeX 1.40.21 (TeX Live 2020), with three real TeX passes. The actual invocations were:

  ```sh
  /opt/homebrew/bin/perl5.44.0 /Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x/Archive.pl --output "/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice01-editorial-corrections/artifacts/previews/main output" --pdflatex /Library/TeX/texbin/pdflatex
  /opt/homebrew/bin/perl5.44.0 /Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x/ArchiveNew.pl --output "/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice01-editorial-corrections/artifacts/previews/staged output" --pdflatex /Library/TeX/texbin/pdflatex
  ```

  Main retained 213 problems, 20 topics, 150 selected solution files, 63 absent solutions, and 40 copied attachments; all 40 copies match their selected sources and each has one driver consumer. Staged retained 1 problem, 1 topic, 1 selected solution, and 0 attachments. The generated PDFs are 691 pages and 6 pages. The previews ran before the content commit, with HEAD at `b4cb930cf5adc44502db263fc4a874da07f08ec9` and the 11 intended content edits in the working tree. Both the CC snapshot comparison and CDC’s independent row proof establish that all 1,865 Git payload paths and blob hashes used by the previews equal content commit `e00afcb05ccf7e99cb60af0c48e9a27cf13543d4`; the CDC proof checks all 1,865 rows. The 1,866-file filesystem snapshot includes one administrative `.git` linked-worktree pointer in addition to those Git payloads; it has 309 directories and no symlinks. The canonical report was added after the previews, so it was not a build input. See `artifacts/build-snapshot-vs-commit.json` and `artifacts/cdc-e00afcb/build-input-commit-proof.json`. Rendered higher-order statements, the Differential Equations 2 statement/solution, embedded plots and script listings were inspected.
- Both builds are **intermediate editorial previews**, not the final corrected Arc 2 book. They do not close duplicate-label, attachment-link, placeholder-solution or figure-layout work. Native MATLAB/Simulink behavior is not certified here.
- The source worktree was clean after the content commit. Main and the peeled `1.0.0` tag remain at `24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0`; the original manifest and `.mailmap` blobs are unchanged.

Detailed implementation evidence, command streams, inventories, proof runners and inspected renders are retained in the planning slice at:

`/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice01-editorial-corrections/artifacts/`

Key records are `cc-execution.md`, `source-span-proof.json`, `pdf-operator-proof.json`, `pdf-pixel-proof.json`, `octave-model-proof.json`, `preview-population-proof.json`, `build-preview-proof.json`, `precommit-scope-proof.json`, `content-commit-proof.json`, `build-snapshot-vs-commit.json`, and `cdc-e00afcb/build-input-commit-proof.json`. Independent acceptance is separate: the assigned CDC records its disposition in that slice's `cdc-verification.md`; this implementation report does not itself claim acceptance or final project completion.
