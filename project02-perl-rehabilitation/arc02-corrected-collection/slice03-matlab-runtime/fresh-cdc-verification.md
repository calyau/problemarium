# Fresh CDC MATLAB verification — phased review

**Current verdict: PASS for the bounded actual corrected MATLAB source/numerical/output gate at `6ea89292546a5dc8bf4137fcce57c6aba9a8ec47`.** Phase 2 below supersedes the initial readiness-only status. The following Phase 1 record is retained as history.

**Initial Phase 1 status: bounded read-only readiness complete; no numerical/output acceptance or final verdict was issued then.** Final verification must wait for root's explicit corrected-pin handoff and complete final source/doer-record reads. The superseded d8 candidate's full harness has **not** been executed by this reviewer. All R3-01..08 acceptance remains pending.

Reviewer `/root/project02_arc01_review`, existing explicitly approved OpenAI gpt-6.1-sol high CDC context, separate from owning CDC's private author-readiness pilot and LunaHigh CC implementation. Date 2026-11-05. Source mutation remains with the assigned contributor; this reviewer took no source/container ownership and read no moving working-tree payload as candidate content.

## Immutable intake and actual boundaries

Read the full phased assignment, current project plan1.10 and complete parent ledger, Arc2 plan/ledger, slice plan/eight-row ledger, full initial/corrective prompts, source-copy map, original MATLAB audit/Octave report and all three retained historical probe source files; preceding maintenance CDC verification/retrospective; owning CDC source/boundary findings; available full doer close/execution records, with truncated ranges recovered. Reused this context's completed governing framework/review/testing/verification contracts. Final doer records and actual corrected source must be re-read after the explicit final handoff; their preliminary/finalizing state is not acceptance.

Created fresh **private Git exports only** of predecessor `80234b7dbfdb6dcdbe3cd7c6253ac44da43090ab` and superseded candidate `d8c633c404e0c8afeeea88787246f6d29c8d36ac`; [locations and phase boundary](artifacts/fresh-review/readiness-inputs.json). Read all ten actual callback bodies, the six real interactive drivers, tf/xp/spring sources, linked physical statements including the engine's original forcing specification and plate-on-springs statement. Read all535old harness lines and complete guide without executing them. All19target input-map hashes bind to the predecessor; seven flat Aux pairs and two named historical pairs match their canonical bytes at both pins. [Static input/copy bindings](artifacts/fresh-review/readiness-source-bindings.json). These observations prepare review; they do not accept old source/runtime.

The consolidated pending correction is understood: three canonical plus three Aux string callback calls must become the assigned handles, the guide must name Duncan McGreggor, and the harness must reject source-contained output before writes and place scratch explicitly beneath validated external output. Read actual retained boundary failure JSON and exact six-call proof. No private CDC prototype payload was consumed as an implementation or execution witness. No source, plans, ledgers, prior evidence or root report was edited.

## Independent reference derivation from the physical source

Prepared [reference_models.py](artifacts/fresh-review/reference_models.py) and [201-point analytical reference data](artifacts/fresh-review/prepared-analytical-references.json). This is pure analytical preparation, **not execution of Octave, a candidate driver/callback or the permanent harness**. References use complex modal coefficients and a complex forcing phasor, rather than copying the author's real sine/cosine pilot implementation. Algebraic residual/initial-condition self-checks concern the reference formulas only; the largest formula equation residual is3.56e-15, which is not a measured solver error.

**Four constant-force callbacks:** Eqblockedspringssol, eqpos, eqpos2 and plate-on-springs eqpossol all implement `m y''+b y'+k y=fa`, state `[y,v]`. With roots `r1,r2=(-b±sqrt(b²−4mk))/(2m)`, equilibrium `ye=fa/k`, `z0=y0−ye`, coefficients `c1=(v0−r2 z0)/(r1−r2)`, `c2=z0−c1`, the independent reference is `y=ye+c1 exp(r1 τ)+c2 exp(r2 τ)` and its analytic derivatives. Tight representative parameters are m1,k4,b0.4,fa3,y0=v0=0. This includes the actual plate callback; there are nine original callbacks plus the tenth engine, not a nine-name inventory mislabeled ten.

**Free impact callback:** Eqcrashworthinesssol omits forcing. The same modal construction uses fa0,y0=0,v0=1 for the tight case. The actual driver reference must instead use m907.2,k780500, **its preserved rounded formula** `b=2*zeta*29.33*907.2`, v0=4.470, zeta0.1 and duration0.5. Replacing29.33with sqrt(k/m) would change the reference inputs and is not authorized.

**CD velocity feedback:** the actual physical control is motor torque `G(r−v)` opposed by friction Bm v, so `I v'=−(Bm+G)v+G r`. Thus `v∞=G r/(Bm+G)` and `v=v∞+(v0−v∞)exp(−(Bm+G)τ/I)`. The tight callback uses I2,Bm0.5,G1.5,r10 and tends to **7.5**. The real driver asks for desired steady speed ss10 and computes `r=((Bm+G)/G)*ss`; its reference tends to **10**. Conflating those fixtures would weaken the check. The plotted output is actual motor torque `G(r−v)`, not velocity mislabeled as torque.

**Incline viscous callbacks:** carvisc/carviscsol implement `v'=g sin(alpha*pi/180)−(b/m)v`, consistent with the stated incline/viscous force model and angle units. The limiting speed is `m g sin(alpha*pi/180)/b`; the first-order exponential above uses rate b/m. Entered m2 must reach the callback even after seeding global m999. Source declaration alone is insufficient; final actual-driver state/error and callback-visible mass must be observed.

**Quadratic drag:** cardragsol states its nonnegative-velocity assumption and implements `v'=a−qv²`, a=g sin(alpha*pi/180), q=ACd/m. For rest start and the selected positive parameters, `v=sqrt(a/q)tanh(sqrt(aq)τ)`. This is explicitly a bounded positive-velocity case, not a negative-velocity/all-regime certification.

**Forced engine:** actual statement/driver/callback give `m y''+b y'+k y=fa sin(Om t)` with rest initial conditions. Retain m90.7,k3.152e6,b350,fa8.90,Om30. Independently let `P=fa/(k−m Om²+i b Om)` so the particular solution is `Im(P exp(i Om t))`. Its initial displacement/velocity are Im(P) and Om Re(P). The homogeneous modal reference uses `z0=−Im(P)`, `w0=−Om Re(P)` with the same roots/coefficient construction above, cancelling both initial values. Differentiate the complex expression analytically for velocity and acceleration; its equation residual and rest initial conditions are checked independently. Final tight callback uses201 points over0..0.2 with RelTol1e-10/AbsTol1e-12; the actual default driver must retain its original solver defaults and separate position/velocity bounds.

## Time semantics and compatibility oracles

Three scalar-duration drivers must reject0,−1,NaN,Inf,complex,vector,empty and quoted text **before** any ode45 call, accept a positive finite real numeric scalar including an integer type, and construct double `[0,T]`. Initial state, exact zero start/endT and original physical constants are separate observable properties.

Car/carsol/CD instead accept **interval vectors**. For a start t0=1 the reference uses elapsed time `τ=t−1`, retains exact requested `[1,1.5,2]` points, and initial velocity1.2 for cars or0.4 for CD. It must not silently reinterpret the vector as duration or restart the reference at absolute zero. Prepared data include these nonzero-start and stale-mass discriminators.

Default-driver absolute error bounds remain the issued blocked `[1e-6,3e-5]`, crash `[5e-4,1e-2]`, engine `[5e-7,5e-5]`, car/carsol<1e-6 and CD<1e-4. Tight ten-callback maxabs<1e-7 is a different fixture/tolerance contract. Engine velocity amplitude is small; report actual absolute and appropriately scaled relative errors without a uniform tight-accuracy claim or changing solver tolerances.

The actual tf numerator is `[1,110,1100,1000]`, denominator `[1,2,52,51,50]=(s²+s+1)(s²+s+50)`. Hence poles are `−1/2±i sqrt(3)/2`, `−1/2±i sqrt(199)/2`, DC step limit20. Independent step reference is `20+sum(N(p)/(p D'(p))*exp(p t))`, with initial value0; it will be checked against the actual plotted step data, not mere successful `step(tf(...))` completion.

xp4's actual constants make its model `10/(s²+10s+10)`, so poles are **−5±sqrt(15)** = approximately−8.872983346,−1.127016654. The lowercase x marker must be verified on the actual pole plot. The retained approximate `xt` sinusoid is separate pre-existing teaching content; this review will not silently repair or certify that waveform as the exact step response. Springmass's m=k=b=1 pulse plot is the unit-step response delayed2seconds minus that delayed10seconds; the parser repair must preserve both original calculations and this piecewise plot.

## Final gates deliberately pending

| Row | Readiness coverage; actual disposition still pending |
| --- | --- |
| R3-01 | Whole100 ordinary/54unique and114 parser projection/exclusions understood; final parser and exact per-path mapping not yet independently run. |
| R3-02 | Entered/stale shared-mass discriminator derived; final actual-driver execution pending. |
| R3-03 | Scalar duration validation versus nonzero-start vector contracts specified; final34actual cases and boundary regressions pending. |
| R3-04 | All ten analytical models independently derived; final actual solver errors/default-versus-tight checks pending. |
| R3-05 | Independent tf response, xp poles/marker and spring pulse references ready; final actual plotted data/visuals pending. |
| R3-06 | Whole33eligible fresh-process requirement, real embedded print dependencies and source-snapshot scope understood; final combined execution/plot inspection pending. |
| R3-07 | Immutable input/copy bindings recorded; final exact corrected21 path scope, modes/notices/credits/report/protected-history preservation pending. |
| R3-08 | This record is readiness only; no final independent acceptance, retrospective closure or Arc 2 composition claim. |

**Next action requires root's explicit corrected-pin handoff.** Then read complete final deltas/guide/harness/doer records, bind a fresh immutable Git-aware copy and full source snapshots, run the actual permanent corrected harness and boundary tests in fresh external output, supplement with these independent reference checks, inspect actual representative plots, and issue the real bounded final verdict. A newer pin observed in a doer record is not that handoff. Native MATLAB/Simulink remain unavailable and unclaimed; all wider project/owner/P2-12 gates remain intact.


## Phase 2 — actual corrected candidate: PASS

Root explicitly authorized final execution at **`6ea89292546a5dc8bf4137fcce57c6aba9a8ec47`**, parent d8c633c, after bounded readiness. Read the updated full durable packet/Phase 2 handoff, complete eight-path corrective delta, all final harness/guide content (the entire old 535 line body plus full corrective delta), issued iteration01 and actual before proofs, complete doer execution and closing addenda, and owning CDC's actual final source/workspace review and draft retrospective. No candidate substitution or old-candidate full run occurred.

Created a fresh detached **local no-hardlinks Git clone** at `/private/tmp/problemarium fresh matlab readiness 5yumxsu6/final source with spaces`, exact pin and clean before execution. Its actual 1,874 working payloads/modes were independently compared with Git blobs/modes, not inferred from a label. [Exact location](artifacts/fresh-review/final-candidate-location.json). Source/container ownership was never taken; protected source stayed clean/frozen at 6ea throughout these read-only checks.

### Actual executed gates and source boundaries

Actual commands used `/opt/homebrew/bin/python3 -B` against that immutable copy:

```sh
python3 -B -m unittest -v t.test_matlab_runtime
python3 -B '/private/tmp/problemarium fresh matlab readiness 5yumxsu6/final source with spaces/t/test_matlab_runtime.py' --source '/private/tmp/problemarium fresh matlab readiness 5yumxsu6/final source with spaces' --output '<slice>/artifacts/fresh-review/actual final runtime' --octave /opt/homebrew/bin/octave-cli
```

Both exited0. [Exact argv/cwd/time/streams](artifacts/fresh-review/executed-commands.json), [runner](artifacts/fresh-review/execute_final.py). Actual versions independently recorded: **Octave 11.3.0, control 4.3.0, gnuplot 6.0.6**. No startup/site/history files, teaching code replacement, print shadowing or changed solver defaults were used.

**Five of five boundary tests executed/pass, zero skips**, including real supported basename case alias, physical source/self/child/symlink/lexical containment, before-write diagnostic ordering, external similar-prefix/literal-backslash controls and hostile source-local TMPDIR. Their minimal source fixtures intentionally reach a later missing alternate/zip assertion; this is a boundary witness, not a numerical pass. Full actual run scratch was beneath validated external output and was removed afterward. The source boundary was not established merely by tracked-file cleanliness.

Complete independent snapshots before units, after units and after full run match exactly: **1,874 files,310 directories,0 symlinks**, paths/types/modes/bytes snapshot SHA256 **`f039e52e09d74d473779110f451be3991a31c705168e59b8d9951f7e823fc6ae`**. Administrative `.git` internals were excluded deliberately. [Full before](artifacts/fresh-review/source-before-final.json), [after units](artifacts/fresh-review/source-after-boundary.json), [after runtime](artifacts/fresh-review/source-after-full-runtime.json), [summary](artifacts/fresh-review/actual-run-summary.json). The isolated clone and protected source remain Git-clean.

### Full population and actual interactive execution

The permanent corrected harness actually completed **100 ordinary paths /54 distinct contents /114 parser inputs /33 fresh eligible scripts /34 driver cases /10 tight callbacks**, with complete per-path and per-run witnesses in [actual final runtime](<artifacts/fresh-review/actual final runtime>). Independently reconciled every ordinary path hash with the candidate and the complete parser projection: **100 ordinary+13 alternates+1 zip member;113 pass**, sole expected damaged historical `Old and Unused Files/Working Files/hw2_prob1.asv`. This preserved autosave is not advertised as a repaired supported script.

Eligibility derives from all ordinary paths/content identities: **33/33 actual fresh processes complete**,21 distinct exclusions (function or interactive fixture classifications) remain explicit. Unchanged `hw3_prob1.m` and `prob5.m` actually completed their embedded export dependencies; no fake print implementation suppressed those operations. Ten callback and six selected real interactive driver fixtures supplement eligibility; other classified functions/interactive examples are not silently called executed or universally validated. [Independent population reconciliation](artifacts/fresh-review/independent-population-proof.json).

Actual six drivers consume controlled stdin and real callback handles. The solution driver explicitly updates seeded global m999 to entered m2; its actual velocity differs from the independently derived wrong stale-mass999 trajectory by **0.5975832m/s**, a meaningful discriminator. All **24 invalid duration cases** return `Problemarium:InvalidDuration` before their detection-only ode45 spy (all marker files absent); positive typed `uint8(1)` produces a double 0..1 interval. The three nonzero-start vectors retain exactly `[1,1.5,2]`, with the correct nonzero initial conditions and elapsed-time reference. These are actual source runs, not surrogate differential equations standing in for the drivers.

### Independent numerical references and measured errors

Separately ran **ten fresh Octave processes** on copied actual committed callback bodies, retaining full states and command/log/input identities. Compared them with this reviewer's independently derived complex modal/phasor Python references from Phase 1, not author-pilot arrays. Also independently recomputed all real driver outputs against those references and extracted actual tf/xp/spring plot data in separate processes. [Actual supplement runner](artifacts/fresh-review/independent_actual_checks.py), [own actual results](<artifacts/fresh-review/independent actual checks/independent-results.json>), [independent driver comparison](artifacts/fresh-review/independent-driver-comparison.json).

| Actual callback family | Independent maximum absolute state error |
| --- | ---: |
| Eqblockedspringssol, eqpos, eqpos2, plate eqpossol | 3.27844e-11 each |
| Eqcrashworthinesssol | 1.44423e-11 |
| EqVelFdbksol | 5.51861e-11 |
| carvisc / carviscsol | 3.01786e-11 each |
| cardragsol | 4.76189e-10 |
| EqEngStartsol | 1.02563e-11 |

All meet the declared **<1e-7**,201 points, RelTol1e-10/AbsTol1e-12 callback criterion. Historical missing-global and scalar-tspan negative controls reproduce separately. The genuine ten-name count includes plate-on-springs and the repaired forced engine.

The **actual drivers retain default ode45 tolerances** and have different bounds. My independent modal/phasor calculations against their actual states give:

| Actual default driver | Position maxabs | Velocity maxabs | Issued bounds |
| --- | ---: | ---: | --- |
| Blocked springs | 1.13623e-7 | 3.52304e-6 | 1e-6 /3e-5 |
| Crashworthiness | 7.48817e-5 | 2.21957e-3 | 5e-4 /1e-2 |
| Engine block | 4.45120e-8 | 8.56039e-6 | 5e-7 /5e-5 |

Car/carsol max velocity error **2.16009e-10**, CD **6.27992e-7**; nonzero-start car/carsol **5.70611e-12**, CD **1.11553e-8**, within their 1e-6/1e-4 bounds. Typed-duration acceptance is not relabeled as a newly declared accuracy regime.

**Material numerical limit:** engine default velocity error is **5.35% of the maximum absolute analytical velocity at the sampled actual times**; displacement is about 1.36% on the same scale. Small absolute error does not imply uniformly high relative accuracy. The separate tight callback succeeds; no tolerance/model parameter was changed to improve either statistic. This is the prescribed bounded default-solver result, not a new failed criterion or all-regime certification.

Own actual transfer-function step extraction: 677 points, maxabs error **7.46070e-14** versus independently factored/residue reference, last value20.0000002922 toward analytical20. Actual xp poles equal independently derived `−5±sqrt(15)` within 2.23e-16, imaginary parts zero and real plotted marker `x`. Its pre-existing approximate oscillatory xt is visible alongside the model step; no mathematical correction/certification of that approximation is claimed. Actual spring pulse curve has 2001 points and error **4.44090e-16** against independently derived delayed unit-step difference.

### Actual visual output and preservation

Personally inspected **all six captured driver images plus tf step, xp poles/step and spring pulse**, nine actual fresh-run PNGs. Axes, elapsed ranges, nontrivial curves, motor-torque output and engine displacement/input/dissipated/stored-power panels are present and legible. The crash driver reuses one figure, so its captured PNG is the final force output; this is not a claim that every paused intermediate image was separately captured/viewed. xp's original cramped pole axes/approximate overlay and spring's original unlabeled axes are preserved content, not newly repaired presentation. [Exact inspected images/hashes and limits](artifacts/fresh-review/actual-visual-inspection.json).

My independent counted-byte checker reconstructs **all 19 teaching outputs exactly** from predecessor 802, including original mixed endings, syntax/global/handle changes, duration block, token-only removal, two historical scripts and every copy; every Git mode matches. Cumulative source scope is exactly those 19 M plus test/guide, **21 paths**. Every one of **1,874actual candidate file bytes/modes** matches its Git blob; the doer's **1,874-row precommit** source manifest also matches this final Git tree exactly. Its run remains accurately labeled precommit, with proven input equivalence—not retroactively a clean postcommit run. [Full source/provenance proof](artifacts/fresh-review/independent-source-preservation.json), [checker](artifacts/fresh-review/verify_final_source.py).

Original manifest/.mailmap match 1.0.0; LICENSE, accepted editorial record, held DiffEq1 source and all TeX/PDF bytes remain unchanged from 802. Main/peeled 1.0.0 remain 24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0. Both initial maintenance commits explicitly name Duncan author/committer and David's underlying teaching/mathematical credit; corrective 6ea names Duncan and retains that source/guide attribution. It is not falsely presented as a personally executed/reviewed David maintenance commit. [Actual commit records](artifacts/fresh-review/actual-maintenance-commits.txt), [final source state](artifacts/fresh-review/final-state.json).

### Final eight-row fresh review walk

| Row | Fresh independent result at 6ea8929 |
| --- | --- |
| R3-01 | **PASS:** actual 100 ordinary parse; all 114 mapped inputs /54 contents; only declared damaged autosave negative. |
| R3-02 | **PASS:** actual entered/shared m2 after seeded999 and correct callback trajectory; independent stale-mass discriminator. |
| R3-03 | **PASS:** actual six drivers, 24 pre-integration invalid rejections, typed scalar acceptance, three exact nonzero-start interval/output vectors. |
| R3-04 | **PASS within declared bounds:** actual ten tight callbacks and independently derived default-driver errors; engine relative limit explicit. |
| R3-05 | **PASS:** actual tf step/poles/DC 20, xp real pole data/lowercase marker and spring pulse; Octave compatibility scope only. |
| R3-06 | **PASS:**33 fresh eligible processes, real embedded exports, actual representative plots and complete unchanged source snapshots; external scratch cleanup observed. |
| R3-07 | **PASS:**19 exact byte/mode transforms,7 Aux +2 historical pairs,21 path scope,1,874 Git payloads/doer-input relation, source notices/credits/protected history/report preserved. |
| R3-08 | **Fresh assigned numerical/output gate PASS.** Actual owning CDC source/workspace review and draft retrospective were read; owner integration/final retrospective follow-through and ledger closure remain its responsibility. This review does not close ledgers or Arc 2 composition itself. |

**No new blocking finding. Bounded actual corrected MATLAB review PASS at the exact frozen 6ea candidate.** Native MATLAB/Simulink, all archived mathematics, future forty nested downloads, corrected-book/attachment/viewer/layout composition, Windows removal and final project Operator acceptance remain outside this gate. P2-05/PUB clarifications are deferred rather than fixed; P2-12 remains held. No source, other agent record, ledger, root report or container mutation occurred. All new review evidence is confined to the assigned fresh-review home/private trees and is uncommitted for the owning CDC's scoped close.
