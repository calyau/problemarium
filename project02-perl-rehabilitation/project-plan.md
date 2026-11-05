# Project 2 — Perl rehabilitation and corrected problem books

project: project02-perl-rehabilitation
status: active
created: 2026-11-04
plan-version: 1.15
owner: Duncan McGreggor
content-owner: David Trumper
source-baseline: 24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0
source-tag: 1.0.0
development-version: 1.1.0-dev
depends-on: [published 1.0.0 archive, Project 1 finding records]
blocks: [acceptance of the rehabilitated Perl/PDF workflow]
related: [project01-legacy-assessment, future standalone binary CLI]

## Outcome and authority

David and Duncan can rebuild the current problem book using current stable Perl,
with the known software and editorial defects corrected, usable attachments, and
a documented macOS/Linux workflow. Windows support is removed. The maintained
book remains David's teaching collection, with the confirmed contributor credits.

Duncan requested this plan in this order: conditional version update; current
Perl compatibility; first PDF regeneration; outstanding bug fixes; second PDF
regeneration; Windows support removal. This document plans those changes.
On 2026-11-04 Duncan approved execution of Project 2 in Autonomous Mode,
explicitly selecting `release/1.1.x` and worktree `.worktrees/release-1.1.x`,
CDC on OpenAI `gpt-6.1-sol` with high reasoning and CC on OpenAI `gpt-6-luna`
with high reasoning. This authorizes the named project's local implementation,
review, remediation and commits through the planned arcs, with the existing
David-owned decisions and final operator acceptance still explicit. Local runtime
installation needed for the approved current-Perl work is within this execution.
Merges to main, new release tags, pushes and publication are not authorized.
The prior authorization to publish 1.0.0 was fulfilled and is not a standing
instruction to publish later development versions.

Planning uses the existing orphan `planning` worktree and `projectNN-<slug>`
convention. Project 1 evidence remains historical and unchanged. Its audit
acceptance is still doer-attested; this project consumes its concrete findings,
not an invented independent acceptance. Each finding must be reproduced against
the published baseline before its fix is accepted.

## Inputs and current observations

- Published baseline: `1.0.0`, commit
  `24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0`; `main` tracks `origin/main` and is clean.
  Contributor corrections and the GitHub MIT-license commit are already present.
- [Audit index](../project01-legacy-assessment/slice01-full-audit/artifacts/2026.11.02-audit-index.md),
  [22 finding records](../project01-legacy-assessment/slice01-full-audit/artifacts/2026.11.02-findings.json),
  [Octave follow-up](../project01-legacy-assessment/slice01-full-audit/artifacts/2026.11.02-octave-followup.md),
  and the surface reports linked by the index are the defect inputs. The audit's
  statements about pending contributors, no license and no publication describe
  its earlier baseline; contributor confirmation and publication have since occurred.
- There are 213 main problem directories in 20 topics and one staged entry.
  Missing or comment-only solutions are collection states; this project must
  represent them honestly, not invent the missing mathematical solutions.
- No `VERSION`, package manifest, `$VERSION` assignment or comparable project
  version mechanism was found. The README's `1.0.0` sentence describes the
  preserved release. The `0.82` and earlier versions in `replace.pl` and
  `larryreplace.pl` are third-party utility history, not Problemarium versions.
- The installed default Perl is `/usr/bin/perl` 5.34.1. Perl.org identifies
  **5.44.0** as the current stable release on 2026-11-04:
  [download page](https://www.perl.org/get.html),
  [stable release page](https://dev.perl.org/perl5/). Recheck at execution start,
  then record and use the exact stable interpreter rather than the system Perl
  or a development interpreter. Do not replace macOS's `/usr/bin/perl`.
- `latexmk`, `pdflatex` and Ghostscript are installed. The audit used explicit
  cp1252 input handling to rebuild the saved main driver to 673 pages, with
  remaining label warnings. That scratch compilation did not repair or validate
  the generator. Octave evidence is useful, not native MATLAB/Simulink certification.

## Sequence and dependencies

The original six-step roadmap has three capability arcs; the later explicitly authorized P2-12 content followup is supplemental Arc4. Each arc includes its code, documentation,
regression checks and review; tests are not postponed to a final testing arc.
Only the project roadmap is opened now. Detail each arc and its next slice when
execution is selected; do not pre-create implementation assignments or verdicts.

| Arc | Capability and delivery home | Actual prerequisites | Planned scope / exit |
| --- | --- | --- | --- |
| `arc01-modern-perl-rebuild` | A safe modern-Perl build of the main book, plus the active staged-book workflow; maintained root generators and documented build commands | Published baseline; selected stable Perl; existing TeX dependencies | Check conditional version markers; fix Perl compatibility and minimum filesystem/build prerequisites; regenerate the first main PDF from the generator and retain a comparison baseline. |
| `arc02-corrected-collection` | Corrected generators, teaching sources, attachments and provenance tooling, ending with the second regenerated PDF | Arc 1's working build and first-PDF record; finding reproductions; David's review of intended mathematics | Address every non-Windows finding and both Octave observations, reconcile the old issue notes, regenerate main/staged books and attachments, and compare against the first build. |
| `arc03-unix-only-workflow` | Supported macOS/Linux workflow without Windows launchers, compatibility code or current Windows instructions | Arc 2's corrected build and second PDF | Remove `Archive.bat` and `Autorunperl.bat`, finish removal of Windows support, and rerun the corrected workflow after cleanup. |

**First usable increment:** Arc 1 produces an actual book from the repaired
Perl generator, with a documented command and no source mutation. It is an
intermediate compatibility result, not a declaration that the collection is bug-free.

### 1. Conditional development-version update

At the first implementation slice, recheck all tracked source/configuration
version markers. Update any authoritative current Problemarium version to the
exact string `1.1.0-dev`. If there are none, record this step as an evidenced
no-op; do not add a version file solely to satisfy a conditional instruction.
Keep historical `1.0.0` release references, original manifests and third-party
version histories accurate. Use `1.1.0-dev` as this effort's development target.

### 2. Modern Perl and the first regeneration

`Archive.pl` and `ArchiveNew.pl` currently call Windows `del`, `copy`, `mkdir`
and `rmdir`, use mixed-case output paths, and invoke unsupported TeX options.
The main generator also renames problem directories while discovering them.
A syntax-only repair is therefore insufficient for a responsible first build.

Move these **prerequisite** portions of PERL-002/003/004 and TEX-001/002/003
into Arc 1: read-only deterministic discovery preserving existing IDs; portable
file/process operations; exact-case path handling; explicit encoding; isolated
outputs; checked failures; and drivers generated against the current source tree.
Use core Perl filesystem modules and argument-list subprocess calls where suitable.
Full defect closure still requires the regression criteria in the ledger.
Windows-only launcher removal remains the last arc, as Duncan requested.

All eight tracked Perl sources must pass syntax checks with the selected stable
interpreter. The two root archive generators are the maintained book entrypoints.
Historical variants and EPS utilities must have an explicit historical/supported
classification; obsolete layouts are not silently advertised as working commands.
A successful `perl -c` alone does not establish a working generator.

Build in a fresh disposable output workspace. Rendering must not rename, rewrite
or delete problems, figures, MATLAB sources or prior successful outputs. Missing
inputs, ambiguous path matches and failed TeX processes must stop with nonzero
status and an actionable diagnosis. Do not run the original mutating generators
on the repository or Dropbox while preparing the repair.

Generate a fresh main book from `Problems/` through the repaired generator,
then the TeX toolchain. Preserve enough of its PDF, generated driver, attachment
mapping, tool versions and diagnostics to compare the later corrected build.
These records belong to the owning slice's `artifacts/` and serve that comparison;
do not create another copy of the whole archive. Known editorial warnings may
remain in this first build only if individually recorded for Arc 2. Missing
content, unstable IDs, destructive behavior and solution leakage are not acceptable
intermediate shortcuts. Do not demand byte identity or exactly 673 pages.

### 3. Outstanding bugs and editorial corrections

The sibling [ledger](ledger.md) maps **all 22 audit IDs** to an owner, fix outcome
and verification route. It also covers the two Octave compatibility observations
and historical issue-register notes. No finding is silently dropped because its
source is old or because another surface is the immediate priority.

- Preserve existing problem IDs and topic/problem paths. Fix references or use
  explicit exact-path mappings; do not repair case errors by renumbering the corpus.
- Resolve duplicate labels using stable problem-scoped identities and update the
  reference sites. Preserve legitimate variant problems with duplicate titles.
- Classify solutions as absent, placeholder or nonempty; do not label every existing
  file as an available solution. Nonempty does not mean mathematically verified.
- Correct TEX-006's fourth-order equation and MATLAB-004's displayed coefficients
  with David's review of mathematical intent. Record reasoning and changed sources;
  do not convert a likely typo into an unreviewed change of the mathematical model.
- Repair distributed MATLAB syntax, callback parameter sharing and `ode45` time
  intervals. Update generated/current downloadable copies from their corrected
  sources; identify historical snapshots rather than applying replacements blindly.
- Address `tfsol.m`'s `step(num,den)` and `xp4.m`'s uppercase plot marker as Octave
  compatibility observations, with numerical/plot checks, not newly proven native
  MATLAB bugs. Reuse the analytical callback fixtures and exercise repaired drivers.
- Fix PY-001/002 in the tracked import helper with correctly quoted Git paths and
  explicit integrity checks. Test only throwaway source/destination repositories,
  including normal and optimized Python. Preserve the initial helper via `1.0.0`
  and update provenance documentation to distinguish the original run from the
  repaired helper. Never rerun the importer on the live archive or rewrite history.
- PUB-001 must be reassessed against the current license and confirmed credits.
  David/Duncan own remaining content/source acknowledgements and third-party-term
  decisions. Preserve notices; do not claim the README credit or a software license
  alone resolves every source's terms. This row stays open until addressed or an
  explicit operator disposition is recorded.
- Reconcile `Problem List.xls` entries D31 and D46 (`Errors`) and D41 (`No Solution`)
  with actual current problems and David. Old numbering is not a current ID. Any
  resulting concrete defects join this project's ledger; authoring an absent
  solution is a separate content task unless Duncan/David adds it to scope.

The root batch-launcher defect BAT-001 is resolved by removal in Arc 3, not by
investing in a repaired Windows workflow. This is a scheduled resolution, not an
unrecorded exception to the promise to address all findings.

### 4. Second PDF regeneration and comparison

After Arc 2 repairs, regenerate the complete main book and active staged output
from clean build workspaces. Deliver the main book at `archive/Archive.pdf` and
its required attachment bundle, and the staged book at `archivenew/ArchiveNew.pdf`;
keep generated TeX reproducible and intermediate logs outside the teaching source.
The historical `archive/ArchiveWithSolutions.pdf`/driver represent an earlier
collection: document them as superseded by the current main book unless an
explicitly selected maintained variant is implemented. Do not present their old
393-page population as the current source oracle.

Compare first/second builds by problem IDs, included sources, solution states,
resolved reference targets, text and rendered pages. Explain content/page-count
changes; dates and PDF metadata may vary. Require no unresolved internal references,
no duplicate-label warnings and no missing required files in the final supported
books. Review all changed pages and representative contents, diagrams, equations,
solution boundaries and attachment links. Inspect file links from the delivered
PDF-plus-attachments bundle, including a path containing spaces; do not depend on
the old MIT website or bare success from a TeX process. PDF viewers may impose
local-link policies, so document the supported opening workflow.

### 5. Remove Windows support and verify the delivered workflow

Delete the two root `.bat` launchers from the maintained tree. Remove any remaining
Windows execution branches, drive-letter assumptions, shell commands and current
Windows installation/use guidance from supported tools and documentation. Document
macOS and Linux as the proposed supported build targets and verify on both, with
at least one case-sensitive filesystem. If a runner is unavailable, record the
gap; do not label an unexecuted platform as verified.

Retain the published `1.0.0` tag, contributor credits and original manifest.
Historical manuals, snapshots and notices may still describe Windows; label them
as historical rather than erasing provenance. No Windows CI or packaging support
is required. Re-run the complete corrected generator/PDF/attachment checks after
removal. Replace a PDF again only if cleanup changes a generated input or behavior;
otherwise retain the already validated second PDF and record the confirming run.

## Rendering correction exposed by first rebuild

CDC inspected the first main PDF and found a tall Opamp Block Transfer Functions diagram on page210 whose caption falls below the page number (TeX reports66.6pt overfull vertical box). Arc2 will constrain figure presentation to the available page area and inspect the affected diagram/scan pages, preserving their content and mathematical meaning. This is separately tracked as P2-10; it is a rendering correction, distinct from the six approved mathematical/editorial source deltas and their report. Preserve first-build evidence before sizing changes.

## Acceptance and boundaries

Project completion requires the ledger's arc-close rows, all finding dispositions,
and a demonstrated fresh-checkout build of the assembled result. Add newly exposed
bugs to the ledger with evidence and an owner. No unresolved issue is called fixed
because a build succeeds. If a David-owned decision or unavailable runtime prevents
a promised check, leave the affected criterion open or obtain an explicit deferral
with rationale and re-entry condition; do not silently narrow “all outstanding bugs.”

This project does not implement the future compiled binary CLI, select its language,
create a database/website, translate every MATLAB model, invent missing solutions,
re-derive the whole collection or remove unrelated historical assets. Native MATLAB
and Simulink are not prerequisites for the Perl/PDF build. Octave checks must retain
their runtime and coverage limits; they cannot be reported as MATLAB certification.

## Workflow, integration and current status

- Operator: Duncan. Planner/CDC: Sofie in this context. Content decisions: David,
  relayed through Duncan. No messages to David are authorized or sent by this plan.
- Autonomous Mode uses the two-contributor arrangement and Expedited Mode.
  CDC coordination/planning/review is assigned to a separate configured
  `gpt-6.1-sol`, high-reasoning context; CC implementation is assigned to
  `gpt-6-luna`, high reasoning. Requested model settings are explicit tool
  configuration, not a claim about an unreported backend. No substitutions are
  authorized. A fresh CDC-role review context may independently check higher-scale
  composition using the same approved CDC model/settings.
- Source worktree: `/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x`,
  branch `release/1.1.x`, initially at `1.0.0`. Each implementation assignment
  gives CC exclusive mutation ownership there; CDC reviews after the handoff
  and does not repair its own candidate under a claim of independent review.
  Planning remains in the separate canonical orphan worktree. Preserve main,
  Dropbox and the published `1.0.0` tag.
- At execution, open the next arc's `arc-plan.md` and `ledger.md`, then the first
  slice's `slice-plan.md`, `ledger.md` and `cc-prompt.md`. Use slice-local
  `artifacts/` only for needed comparison and verification evidence. Preserve issued
  prompts, failed/successful checks, and independent review records.
- Slice acceptance uses `cdc-verification.md` in the default workflow. Arc and
  project closure require actual composition checks and attributed independent/
  operator gates; do not fabricate review or pre-fill a closing report.
- Current status: operator-approved execution; Arc 1 is being opened. All
  acceptance rows remain open until supported by the required evidence and review.
  Finish useful independent work while David-owned decisions are pending; surface
  only the affected gates. No acceptance or model substitution may be inferred.
- A later merge, `1.1.0` release tag or push requires its own instruction.

## Pending content-owner decisions — reviewable proposals, not applied

Prepared by CDC on 2026-11-04 against source baseline `24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0`. Duncan coordinates David's decisions. The following exact proposal is **applied and independently accepted** in Arc2 slice01 on2026-11-05: content commit `e00afcb05ccf7e99cb60af0c48e9a27cf13543d4`, corrected canonical record `0bce0b8e8f104b9e74456ae835530464b9e84959`. Its former approved-but-unapplied state is superseded; the exact original proposal below remains the authorization witness. On 2026-11-04 Duncan explicitly answered “Authorize these specific edits” to the asynchronous review of this exact section. This supersedes the David-review hold for these listed changes only, with mathematical/model checks retained. Apply them in Arc 2 after preserving the first PDF; all other source/reuse and historical-register decisions remain held. The first PDF retains baseline mathematics.

- **TEX-006:** replace the second repeated second derivative in both higher-order variants with `a_1 dx/dt`. The supplied coefficient vector is `[1,10,35,50,24]`; its polynomial factors as `(s+1)(s+2)(s+3)(s+4)`. Preserve both variants and their different exposition.
- **MATLAB-004:** change only three displayed plot titles from `1000y` to `10000y` (two in diff2sol, one in diff3sol), matching the supplied statements/models; computed solutions are unchanged.
- **TEX-008 and newly observed P2-08:** letter Differential Equations 2 as `(a)` through `(e)`. Its existing solution omits the envelope-bound answer; insert an explicit unavailable-solution sentence for `(d)` so the existing physical-system answer correctly becomes `(e)`, without inventing a solution. Correct that solution's isolated `t=.01s` prose to the source problem's `t=0.1s` conditions. This omission/time typo is a newly recorded editorial finding; it is not silently included in the old audit claim.

```diff
--- a/Problems/03-Higher-Order-Systems/001-structure-higher/structure-higher.tex
+++ b/Problems/03-Higher-Order-Systems/001-structure-higher/structure-higher.tex
@@ -4,5 +4,5 @@
 
 $$
-a_4 {d^4 x\over dt^4} + a_3 {d^3 x\over dt^3} + a_2 {d^2 x\over dt^2} + a_2 {d^2 x\over dt^2} + a_0 x = bu(t)
+a_4 {d^4 x\over dt^4} + a_3 {d^3 x\over dt^3} + a_2 {d^2 x\over dt^2} + a_1 {d x\over dt} + a_0 x = bu(t)
 $$
 Where x would be the roll angle and u the desired stabilizer fin angle.

--- a/Problems/03-Higher-Order-Systems/002-structure-higher/structure-higher.tex
+++ b/Problems/03-Higher-Order-Systems/002-structure-higher/structure-higher.tex
@@ -4,5 +4,5 @@
 
 $$
-a_4 {d^4 x\over dt^4} + a_3 {d^3 x\over dt^3} + a_2 {d^2 x\over dt^2} + a_2 {d^2 x\over dt^2} + a_0 x = bu(t)
+a_4 {d^4 x\over dt^4} + a_3 {d^3 x\over dt^3} + a_2 {d^2 x\over dt^2} + a_1 {d x\over dt} + a_0 x = bu(t)
 $$
 

--- a/Problems/10-Differential-Equations/002-diff-eq-2/diff2sol.m
+++ b/Problems/10-Differential-Equations/002-diff-eq-2/diff2sol.m
@@ -24,5 +24,5 @@
 y=c1*exp(-sigma*t).*cos(wd*t)+c2*exp(-sigma*t).*sin(wd*t);
 plot(t,y)
-title('d^2y/dt^2+10dy/dt+1000y=0 with dy/dt(0.1 s)=0 m/s and y(0.1 s)= -3 m')
+title('d^2y/dt^2+10dy/dt+10000y=0 with dy/dt(0.1 s)=0 m/s and y(0.1 s)= -3 m')
 xlabel('time (s)')
 ylabel('position (m)')
@@ -31,5 +31,5 @@
 y=c1*exp(-sigma*t).*cos(wd*t)+c2*exp(-sigma*t).*sin(wd*t);
 plot(t,y)
-title('d^2y/dt^2+10dy/dt+1000y=0 with dy/dt(0.1 s)=0 m/s and y(0.1 s)= -3 m')
+title('d^2y/dt^2+10dy/dt+10000y=0 with dy/dt(0.1 s)=0 m/s and y(0.1 s)= -3 m')
 xlabel('time (s)')
 ylabel('position (m)')
--- a/Problems/10-Differential-Equations/003-diff-eq-3/diff3sol.m
+++ b/Problems/10-Differential-Equations/003-diff-eq-3/diff3sol.m
@@ -8,5 +8,5 @@
 subplot(3,1,1)
 plot(t,y)
-title('d^2y/dt^2+200dy/dt+1000y=0 with dy/dt(0 s)=1 m/s and y(0 s)= 1 m')
+title('d^2y/dt^2+200dy/dt+10000y=0 with dy/dt(0 s)=1 m/s and y(0 s)= 1 m')
 xlabel('time (s)')
 ylabel('position (m)')

--- a/Problems/10-Differential-Equations/002-diff-eq-2/diff-eq-2.tex
+++ b/Problems/10-Differential-Equations/002-diff-eq-2/diff-eq-2.tex
@@ -11,7 +11,7 @@
 \item[(c)]
 Use Matlab to plot this response in the range $-0.5 \leq t \leq 1$. Indicate on your plot that the auxilary conditions are met.
-\item[(c)]
+\item[(d)]
 At what time is the value of the response guaranteed to be below $10^{-3}$? Do not calculate the exact time value when this occurs, but provide a bound using the exponential envelope of the waveform.
-\item[(d)]
+\item[(e)]
 Design a mechanical system which will have the differential equation given above. Clearly indicate the physical variable that $y$ represents, as well as the numerical values of the mechanical system parameters.
 \end{itemize}
--- a/Problems/10-Differential-Equations/002-diff-eq-2/diff-eq-2-solution.tex
+++ b/Problems/10-Differential-Equations/002-diff-eq-2/diff-eq-2-solution.tex
@@ -30,7 +30,9 @@
 \item
 \fig{diff2fig1}{width=4in}{Plot of Position vs. time}
-We can zoom in on the plot shown in Figure \figref{diff2fig1} near the given initial conditions to look at $\dot y$ and $y$ at $t=.01$s. This zoomed plot is shown in Figure \figref{diff2fig2}.
+We can zoom in on the plot shown in Figure \figref{diff2fig1} near the given initial conditions to look at $\dot y$ and $y$ at $t=0.1$s. This zoomed plot is shown in Figure \figref{diff2fig2}.
 \fig{diff2fig2}{width=4in}{Zoomed Plot of Position vs. time}
 If we look at Figure \figref{diff2fig2} at $t=0.1$s, we can see that the position is approximately -3 m. Because the position curve is at a peak, we can also conclude that the velocity $\dot y$ is 0.
+
+\item No solution to this part is preserved in the source archive.
 
 \item One physical system would be a mass-spring-dashpot system like the one shown below. The variable

```

Duncan additionally requested a clear shareable record/report of these edits on 2026-11-04. Arc 2 will deliver `docs/changes/2026-11-04-editorial-corrections.md`, covering these six canonical files with before/after changes, rationale, baseline1.0.0, Duncan approval (not personal David approval), actual applied commit, validation and propagated current copies/generated outputs. Root will produce an editable LaTeX/PDF companion under `/Users/oubiwann/Documents/ChatGPT/David Trumper` from the reviewed applied record; proposed and applied states must remain explicit.

Other held decisions remain separate: PUB-001's source acknowledgements/terms, and historical register D31/D41/D46 reconciliation.

### Remaining owner decisions — concrete evidence and options

The register is the preserved `Old and Unused Files/Errors in Problems/Problem List.xls`, already extracted to Project1's `2026.11.02-historical-register.json`. Its Sheet1 B/C/D columns identify Crandall problem number, old archive number and status. Candidate mappings below use the surviving old-layout `archive/ArchiveWithSolutions.tex`, not current numbers with the same digits:

| Register row | Original note | Old-driver witness | Candidate current source | Remaining uncertainty |
|---|---|---|---|---|
| D31 | B31=6.3; C31=2.4; Errors | line121: Crashworthiness, old02/004 | `Problems/04-Mechanical-Systems/011-Crashworthiness/` | What error was intended; whether it survives. Current ODE interface bug is separately known, not assumed to explain this note. |
| D41 | B41=8.4; C41=12.2; No Solution | line239: Engine Vibration, old12/002 | `Problems/04-Mechanical-Systems/006-Engine-Vibration/` | No solution file is currently present. Confirm historical identity; do not invent an answer. |
| D46 | B46=9.4; C46=12.10; Errors | line255: Propeller Shaft Vibration, old12/010 | `Problems/04-Mechanical-Systems/019-Propeller-Shaft-Vibration/` | What error was intended; whether it survives. Surviving .bak differs only in three cross-problem title references, not an identified mathematical repair. |

These are source-grounded candidate identities, not David's confirmation or proof that an old error persists. Duncan/David may confirm the mappings and provide the intended errors, or explicitly defer the unresolved content notes with reason, owner and re-entry condition (for example David's recollection or a concrete reproduction). On2026-11-04 Duncan explicitly selected “Defer clarification to David”. P2-05 is therefore deferred for the unspecified historical error intent/identity confirmation, owner David via Duncan, re-entry on clarification or a concrete current-error reproduction. Retain all exact notes/candidate mappings and the absent Engine Vibration solution in a source-facing record (P2-11); no solution is invented and no blanket re-derivation is authorized.

PUB-001's remaining source evidence is similarly concrete. Both replacement tools retain Rainer Hillebrand's original notice at lines8–17, which combines a public-domain statement with separately stated commercial-use, resale and derivative-source conditions. Preserve that notice; the repository MIT file is not evidence that the separate conditions vanished. Historical Sheet1 labels include From Crandall, Marty2.003/F03/spring04 and Ogata Problems. Those labels establish source-register provenance, not a complete ownership/permission determination. The proposed technical treatment is a source-notice record retaining exact witness paths, these historical labels and the scope limits, with third-party notices kept separate from the repository's software-license statement. On2026-11-04 Duncan explicitly selected “Document notices; defer clarification”. PUB-001 is deferred for remaining applicability/acknowledgement decisions, owner David via Duncan, re-entry on owner-supplied clarification. The source-notice documentation itself remains a required open deliverable (P2-11), with original Rainer notices retained and Crandall/Marty/Ogata labels separately documented; deferral does not omit that work. No legal conclusion or external message is being made.
 Software syntax and interface corrections may continue without changing these mathematical statements. This proposal does not certify the rest of the mathematics.

## Preserved originally held proposal — Differential Equations 1 (P2-12)

Prepared 2026-11-05 from immutable accepted Arc1 source `b4cb930cf5adc44502db263fc4a874da07f08ec9`, following root's concrete link-witness inspection. **Proposed only; not authorized or applied.** This is separate from the already-approved six-canonical-file editorial slice and does not amend its issued source allowlist. Duncan coordinates the content disposition; hold these two exact spans pending his explicit answer, while unaffected software work continues.

Only candidate source: `Problems/10-Differential-Equations/001-diff-eq-1/diff-eq-1-solution.tex` (legacy CRLF; preserve all bytes outside these spans).

1. Line6 substitution currently omits the addition operator:

```tex
500c_1s_1e^{s_1t}1000c_1e^{s_1t}&=0\\
```

Proposed exact replacement:

```tex
500c_1s_1e^{s_1t}+1000c_1e^{s_1t}&=0\\
```

The preceding supplied equation is `500\dot y+1000y=0`; the next line already factors `(500s_1+1000)c_1e^{s_1t}=0`, giving the preserved pole `s_1=-2`. The proposed plus restores that shown substitution without changing the model, solution or plot.

2. Line28 names the wrong plot script: replace only the prose token `diff2sol.m` with `diffplot1sol.m`. The same directory contains only the latter `.m` file; its actual code is `y=10*exp(-6)*exp(-2*t)` with title `500dy/dt+1000y=0 with y(-3 s)=10 m`, matching this statement, solution and generated attachment. It is not the second-order DiffEq2 script. Preserve the existing TeX quotation punctuation and sentence.

CDC read the complete statement, solution and actual script and confirmed the missing-operator span occurs only in this canonical TeX source. Verification after authorization would check the two exact byte spans, unchanged model/script/plot bytes, the pole/initial condition, and actual rendered solution/attached filename. No absent answer or new teaching derivation is proposed. If authorized, schedule a separate scoped editorial follow-up and report addendum; do not silently expand the six-file assignment or claim David personally approved.

## New explicit P2-12 authorization

On2026-11-05 Duncan explicitly authorized the two exact DiffEq1 spans above, as relayed by root (async response call6be670…); this supersedes the P2-12hold only for those two edits. They are now applied and independently accepted in supplemental Arc4 at final source b6ee9d2cae3c3cd5046fa07e198b23b5c29a051a (teaching 9bf7e13, productionf213c60, checked main producte91cebd). The preserved proposal records its earlier held state; it is not a current authorization hold. Supplemental arc04-authorized-diffeq1-followup owns exact source/addendum/mainPDF propagation and fresh/root verification; original three accepted arcs and six-file report remain at their actual pins. P2-DODOperator and original PUB/P2-05deferrals remain unchanged. No model/script/plot or other content edit is authorized.

## Version history

- 2026-11-04 — Plan 1.0: translate Duncan's six requested steps into three
  capability arcs, with the portable and non-mutating build prerequisites moved
  before the first PDF, full finding coverage, and final Windows retirement.

- 2026-11-04 — Plan 1.1: Duncan selected project-level Autonomous execution,
  CDC 6.1 Sol High / CC 6 Luna High, branch `release/1.1.x`, and worktree
  `release-1.1.x`. Record direct routine handoffs, separate review and local commits;
  preserve David's editorial gates and separate merge/publication authority.

- 2026-11-04 — Plan 1.2: source-grounded unapplied content proposals prepared during Arc 1; record P2-08 (missing answer/isolated time typo) for Arc 2, retaining owner approval gates.

- 2026-11-04 — Plan 1.3: Duncan explicitly authorized the exact pending mathematical/editorial patch via content-review reply. Supersede the David-review hold only for these listed edits; application waits until after the first-PDF baseline.

- 2026-11-04 — Plan 1.4: Duncan requested a clear shareable report of the exact approved corrections. Add canonical Markdown change record with applied provenance in Arc 2, plus root-produced editable LaTeX/PDF companion; no change to first-PDF ordering or content gates.

- 2026-11-04 — Plan 1.5: first-build visual review exposed tall-figure/caption overflow (P2-10). Add rendering-only fit correction and affected-page checks in Arc2; keep it separate from the six approved content edits/report.

- 2026-11-04 — Plan 1.6: prepare concrete remaining owner-decision witnesses during Arc1 review: candidate old-register mappings and retained source-notice treatment, preserving uncertainty and P2-05/PUB-001 gates. No content/terms disposition inferred.

- 2026-11-04 — Plan 1.7: Duncan explicitly deferred historical-register clarification to David and selected document-notices/defer-clarification for PUB-001. Preserve exact notes, mappings, absent-solution state and original terms; source-facing documentation remains required via P2-11. Owner David via Duncan, re-entry on clarification/concrete error reproduction or applicability/acknowledgement decisions. These are deferred, not fixed.

- 2026-11-05 — Plan 1.8: root surfaced two concrete DiffEq1 solution inconsistencies during attachment-source inspection; CDC independently read full immutable statement/solution/model and records exact held P2-12 proposal. Existing six-file assignment unchanged; content authorization not inferred.

- 2026-11-05 — Plan 1.9: Arc2slice01 independently closed all7rows, including actual11path content/propagation and final5page editable/PDF report; update approved proposal to applied commits while retaining original witness. Source notices/tools selected next; P2-12 remains separately held.

- 2026-11-05 — Plan1.10: Arc2slice02 all8rows independently accepted at80234b7 (prior3bb retained); safe literal tools/byte-exact optimization-safe streaming throwaway importer and source-facing owner records delivered. Exact11path scope/main/tag/manifest/credits preserved; P2-05/PUBremain deferred, P2-12held. MATLABruntime selected next; corrected books/Windows/finalcomposition remain open.

- 2026-11-05 — Plan1.11: Arc2slice03 all eight rows independently accepted at6ea8929 after exact19teaching/21path source proof and actual fresh bounded Octave runtime/model/plot review. Default-engine peak-scaled velocity error about5.35% stays explicit; no nativeMATLAB certification or physics/tolerance change. Corrected books selected next; P2-05/PUBdeferred and P2-12held remain unchanged.

- 2026-11-05 — Plan1.12: all ten corrected-book and six Arc2 criteria independently accepted6926593, with exact46saved products,683/6books,234assertions/full strictLinux, root689page/40download QA and actual140M/54contents/154parser census. Project ledger30done/6open/2explicitdeferrals. Select five-path Arc3 Windows retirement; retain accepted second PDFs by exact unchanged runtime/product identity. P2-12remains open/held; no model, content or publication authority inferred.

- 2026-11-05 — Plan1.13: Arc3sixchild/threearc and final composed engineering capability independently accepted4b51208; exact five-path retirement, actual post-removal Mac/strictLinux source/consumer proof, all46accepted products retained. Source1915payloads and55fileofflinebundle verified. Project ledger34done/2open/2explicitdeferrals; P2-DODOperator acceptance andP2-12OPEN/HELD remain, PUB/P2-05deferred. All unblocked engineering work complete; no push/tag/mainmerge/publication or content decision inferred.

- 2026-11-05 — Plan1.14: record Duncan explicit P2-12two-span authorization; open bounded supplemental arc4 at4b, exact three source paths, separate canonical addendum/root companion and checked main-only propagation. P2-12remains open until actual acceptance; prior records/products preserved.

- 2026-11-05 — Plan1.15: supplemental Arc4 all six child and three arc criteria independently accepted at b6ee9d2; exact two teaching spans and separate canonical record, real Mac/freshLinux main-only propagation, root 683-page / 40-download QA, checked saved main and separate two-page / seven-member / 56-file companions accepted. All 38 project rows reconciled: 35 done / 1 open / 2 explicit deferrals. P2-12 done; only P2-DOD Operator open; PUB/P2-05 remain deferred. Original reports/bundles/three-arc history and main/tag preserved; no publication authority inferred.
