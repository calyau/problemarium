# Slice 3 — CC closing report

**Doer disposition:** implementation complete; proposed evidence is attested and awaits independent review.  
**Active assignment:** `cc-prompt.md` (issued 2026-11-05; its same-assignment forward-applicability note was loaded and recorded in `artifacts/cc-execution.md`).  
**Source baseline:** `release/1.1.x` at `80234b7dbfdb6dcdbe3cd7c6253ac44da43090ab`.  
**Frozen source candidate:** `release/1.1.x` at `d8c633c404e0c8afeeea88787246f6d29c8d36ac`, clean.  
**Planning handoff:** slice artifacts and this report are doer-authored; ledger and plan remain CDC-owned and unchanged.

## Commits and scope delivered

- `63230ff7facf42b03d7043b3fcbf0a674f67740c` — `Repair selected MATLAB teaching scripts`: exactly the 19 permitted `.m` paths (10 canonical files, seven `archive/Auxfiles/` copies, and two named historical copies).
- `d8c633c404e0c8afeeea88787246f6d29c8d36ac` — `Add Octave runtime tests and MATLAB guide`: exactly `t/test_matlab_runtime.py` and `docs/MATLAB.md`.

The cumulative diff from `80234b7` contains exactly those 21 paths. All seven canonical/Aux pairs are byte-identical. Source file modes are unchanged. The fixes preserve unapproved equations, parameters, comments, and line endings; the car files retain their mixed endings. The two engine files retain their pre-existing blank newline before the removed literal `\\end{verbatim}` token, as the approved edit removes only the token.

The teaching examples and mathematics remain credited to David Trumper `<trumper@mit.edu>`. The commits identify Duncan McGreggor as committer and this as AI-assisted maintenance; they do not imply that David executed or reviewed the changes. No PDFs, TeX, book/report inputs, source manifest, `.mailmap`, or other source paths changed. `main` remains `24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0`; annotated tag `1.0.0` remains object `5fd3b0b2cfb4c0b86d70edfa8a284c0acce23b01`, peeling to the same baseline commit. No push, merge, tag operation, publication, or external message was performed. P2-12 remains held.

## Verification performed by CC

The final combined command was run before the two commits against source `HEAD=80234b7` plus the exact candidate working-tree bytes:

```sh
python3 -m py_compile t/test_matlab_runtime.py
python3 t/test_matlab_runtime.py --source . --output /private/tmp/problemarium-matlab-final-03
```

The command completed through the harness result write. Its complete results and raw run material are in [`artifacts/octave-run-final-2026-11-05/`](artifacts/octave-run-final-2026-11-05/). A post-commit comparison of its 1,874 path/hash/mode entries against the frozen candidate returned zero mismatches; this binds the pre-commit run to the committed bytes without describing it as a post-commit run. A fresh CDC/SolHigh execution is still required.

| Measure | Final-run observation |
|---|---|
| Ordinary source population | 100 `.m` paths; 54 distinct byte contents. |
| Parser projection | 114 inputs: 100 ordinary `.m`, 13 tracked alternate paths, one extracted `.m` zip member. All 100 ordinary paths parsed. The only failure was the declared damaged `Old and Unused Files/Working Files/hw2_prob1.asv`; the other 113 inputs parsed. |
| Fresh eligible scripts | 33 derived from the complete ordinary-path/content population; 33/33 completed in separate Octave 11.3.0 processes. |
| Tight callbacks | Ten real callback checks passed at 201 points with `RelTol=1e-10`, `AbsTol=1e-12`; largest absolute state error was `4.761889771387473e-10` (below `1e-7`). The historical missing-global and scalar-time-span negative controls reproduced. |
| Interactive drivers | Six real controlled-input drivers passed; 24 invalid-duration inputs across the three duration drivers were rejected as `Problemarium:InvalidDuration` before the `ode45` spy; `uint8(1)` was accepted. Three additional nonzero-start interval cases retained requested `[1,1.5,2]` output points. |
| Default-solver analytical errors | Blocked springs `[1.136224e-7, 3.523030e-6]`; crashworthiness `[7.488162e-5, 2.219564e-3]`; engine block `[4.451196e-8, 8.560388e-6]`, in the prompt's separate displacement/velocity bounds. Car/carsol maximum velocity error was `2.160082e-10`; CD-player error was `6.279914e-7`. Nonzero-start car/carsol error was `5.706102e-12`; CD-player error was `1.115529e-8`. |
| Octave compatibility plots | Actual `tfsol` step curve had maximum absolute error `6.750156e-14` and steady state `20.00000029`; actual `xp4` pole points matched the unchanged model at `-8.872983` and `-1.127017` with marker `x`; the repaired spring-mass script produced a plot. Six driver plots plus the compatibility plots were captured. |
| Source preservation | The harness reported source unchanged during its run. The full 1,874-path hash/mode sidecar still matched after commits. |

The final plot images are in the final-run artifact bundle. I visually inspected the six driver images and the `tfsol`, `xp4`, and spring-mass images from focused run `debug-06`; its plotting code was unchanged in final run `final-03`. Fresh final-run images are retained separately for independent review. The headless tests use Octave 11.3.0, control 4.3.0 and gnuplot; they do not certify native MATLAB/Simulink or every model regime.

The check `git -c core.whitespace=cr-at-eol,-blank-at-eof diff --check` passed, and `python3 -m py_compile t/test_matlab_runtime.py` passed with generated `__pycache__` removed. Default `git diff --check` flags the now-final blank line in the two engine files because removing only the EOF token exposes an original blank newline; that adjacent byte was deliberately preserved. The exact allowlist check passed: 19 changed tracked teaching files and two new documentation/test files.

Earlier failures remain preserved rather than folded into the successful result: the corrected intake/early-edit sequence is in `artifacts/cc-execution.md`; the first focused harness failures are in `artifacts/first-harness-debug-02/` and `artifacts/first-harness-debug-runs/`; the first full population's 31/33 result and embedded EPS failures are in `artifacts/first-population-run-01/`. The current final result supersedes those runs while leaving their history inspectable.

## Eight-row doer walk

`R3-01` — **Proposed done, attested.** The final run parsed all 100 ordinary paths and derived 54 content identities, all 13 alternate paths, and the single zip member. The expected damaged historical autosave remains the only parser exception. See the final artifact's `parse-inputs.json`, `parse-results.json`, and `test-results.json`.

`R3-02` — **Proposed done, attested.** The actual `carsol.m` driver was run with stale global `m=999`; it updated the callback-visible mass to entered `m=2`, retained the requested output vector, and met the analytical velocity bound. The wrapper and console are in `drivers/driver-carsol/`.

`R3-03` — **Proposed done, attested.** All three duration drivers validated valid positive scalar inputs and integrated from `0` through `T`. The eight invalid values were tested against each driver with an `ode45` spy; all rejected before integration. The three interval drivers preserved both the five-point zero-start vector and a nonzero-start vector. Controlled-input wrappers and logs are under `drivers/`.

`R3-04` — **Proposed done, attested.** The ten callback fixtures met the tight `<1e-7` analytical gate. The separate default-solver driver measurements met each row-specific bound without changing solver tolerances or model physics. Values are reported above and in `test-results.json`.

`R3-05` — **Proposed done, attested.** The actual transfer-function step plot matched its independent partial-fraction reference; `xp4` actual pole points and lowercase marker matched the unchanged model. Outputs and result JSON are in `plots/tfsol/` and `plots/xp4/`.

`R3-06` — **Proposed done, attested.** All 33 derived eligible scripts completed in separate processes, the six real drivers and compatibility plots were captured, and the harness source identity check passed. The final output bundle records each execution. CC's visual inspection is attested only; fresh independent visual review remains part of CDC verification.

`R3-07` — **Proposed done, attested.** The exact 21-path scope, seven corrected copy pairs, unchanged modes, full path/hash/mode snapshot and role attribution were checked. The two source commits and protected refs are identified above. The source commit contains no report, manifest, `.mailmap`, PDF, TeX, or unrelated edit.

`R3-08` — **Open; independent gate pending.** CC's implementation, tests, self-review and visual inspection are not independent acceptance. CDC must reproduce source/runtime behavior and obtain the fresh approved SolHigh numerical/output review specified by the assignment. No private CDC readiness pilot is counted. Native MATLAB/Simulink remains unclaimed. This slice is not independently closed, and Arc 2 composition remains a later gate.

## Artifact inventory and bubble-up

- Intake and correction chronology: [`artifacts/cc-execution.md`](artifacts/cc-execution.md).
- Failed/debug attempts: [`artifacts/first-harness-debug-02/`](artifacts/first-harness-debug-02/), [`artifacts/first-harness-debug-runs/`](artifacts/first-harness-debug-runs/), and [`artifacts/first-population-run-01/`](artifacts/first-population-run-01/).
- Final combined run, parser projection, logs, plots, source identity and summary: [`artifacts/octave-run-final-2026-11-05/`](artifacts/octave-run-final-2026-11-05/).

Scope delivered equals the issued 21-path allowlist. The known earlier defects discovered during test development were corrected and their failed observations remain visible; the final run covers the required criteria. There is no unapproved math, figure-size, publication, P2-12 or native-MATLAB proposal to bubble up. CDC should disposition R3-08 and perform the independent review; only after that should Arc 2 composition proceed.

## Corrective iteration 01 addendum — current doer disposition (2026-11-05)

The preceding report describes the first implementation candidate at `d8c633c`; it is preserved as the historical initial handoff. CDC's subsequent review found the six assigned callback strings still unchanged, an incorrect maintainer surname in the guide, and two source-write paths in the harness. Those findings are recorded in the iteration01 prompt and before-proofs. They are corrected by the new scoped source commit `6ea89292546a5dc8bf4137fcce57c6aba9a8ec47` on `release/1.1.x`, clean at handoff. The current candidate supersedes `d8c633c` for review; no earlier report or attempt has been erased.

The three canonical `ode45` calls now use `@carvisc`, `@carviscsol`, and `@EqVelFdbksol`; the three flat Aux copies are byte-identical to their canonical results. `docs/MATLAB.md` now credits maintenance to Duncan McGreggor while preserving David Trumper's mathematics credit and stating that it does not imply David ran or reviewed these checks. The harness rejects physical output ancestry within source before mkdir or missing-Octave diagnostics, and roots `TemporaryDirectory` under the validated external output. Public regressions cover source/self/child, lexical/symlink/case aliases, native literal-backslash and similar-prefix outside controls, full synthetic tree preservation, hostile `TMPDIR`, and diagnostic order.

On committed source, `python3 -B -m unittest -v t.test_matlab_runtime` passed 5/5. The final combined pre-commit run on the exact committed bytes passed 114 parser inputs, 33/33 eligible runs, ten callbacks (maximum absolute error `4.761889771387473e-10`), 34 driver cases, and all three actual compatibility plot checks. It preserved a 1,874-path source identity manifest with zero post-commit mismatches; scratch was under the output and removed. The actual outputs are retained under [`artifacts/iteration01-final-sealed-run/`](artifacts/iteration01-final-sealed-run/), with the full before/implementation/result chronology in [`artifacts/cc-execution.md`](artifacts/cc-execution.md). The source paths remain exactly the eight corrective allowlist paths, cumulative source scope remains the original 21-file Slice03 allowlist, and the worktree is clean.

Current disposition remains doer-proposed only. The prior independent acceptance status does not apply to this corrected candidate; CDC and the fresh approved SolHigh reviewer must inspect/reproduce against `6ea8929`. R3-08 stays open, no row is independently accepted by this report, and native MATLAB/Simulink remains unclaimed. The source-independent test fixture's expected later alternate/zip-population failures are explicitly diagnostic controls, not numerical passes. The earlier nine-to-ten callback intake correction, failed first harness attempts, early population failures, and first candidate remain preserved above and in their existing artifacts.

## Owning CDC acceptance

All eight rows independently accepted at6ea8929 on2026-11-05 after [owning source/workspace review](cdc-verification.md), [fresh actual numerical/output PASS](fresh-cdc-verification.md), and [closing retrospective](cdc-retrospective.md). Prior proposed/doer dispositions remain attributed history. Default engine accuracy and unavailable native certification stay explicit; corrected books, Windows removal and owner-held content remain later obligations.
