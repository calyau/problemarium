# CC assignment — distributed MATLAB runtime repairs

ISSUED2026-11-05 after independently accepted maintenance slice at80234b7dbfdb6dcdbe3cd7c6253ac44da43090ab. Source worktree /Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x, branch release/1.1.x; planning /Users/oubiwann/lab/calyau/problemarium/.worktrees/planning, exact owning home project02-perl-rehabilitation/arc02-corrected-collection/slice03-matlab-runtime/. Approved existing LunaHigh CC / SolHigh CDC; source ownership serialized. All mathematics/teaching material David Trumper <trumper@mit.edu>; Duncan committer and actual AI-assisted maintenance distinguished from David personal execution/review. Original1.0.0/main/tag/manifest/mailmap/credits untouched. No push/merge/tag/publication/external messages. Held P2-12 untouched unless root explicitly relays approval.

## Concrete source allowlist

- Old and Unused Files/Problem-Set-6/xoldprobs/022-spring-mass-system/springmasssol.m
- Old and Unused Files/Problem-Set-6/xoldprobs/033-Transfer-Function/tfsol.m
- Problems/04-Mechanical-Systems/005-Blocked-Springs/blockedspringssol.m
- Problems/04-Mechanical-Systems/011-Crashworthiness/crashworthinesssol.m
- Problems/12-Signals,-Transforms,-and-Transfer-Functions/010-spring-mass-system/springmasssol.m
- Problems/12-Signals,-Transforms,-and-Transfer-Functions/011-Transfer-Function/tfsol.m
- Problems/13-Controls/001-Rooftop-Antenna/xp4.m
- Problems/16-Case-Studies/002-CD-Player-2/velfdbksol.m
- Problems/16-Case-Studies/006-Pinewood-Derby-3/car.m
- Problems/16-Case-Studies/006-Pinewood-Derby-3/carsol.m
- Problems/16-Case-Studies/011-Engine-Block-Vibration-3/EqEngStartsol.m
- Problems/16-Case-Studies/011-Engine-Block-Vibration-3/engstartsol.m
- archive/Auxfiles/EqEngStartsol.m
- archive/Auxfiles/blockedspringssol.m
- archive/Auxfiles/car.m
- archive/Auxfiles/carsol.m
- archive/Auxfiles/crashworthinesssol.m
- archive/Auxfiles/engstartsol.m
- archive/Auxfiles/velfdbksol.m
- t/test_matlab_runtime.py (new stdlib runtime regression harness)
- docs/MATLAB.md (actual tested commands/bounds/classification)

Exactly19M files:10canonical,7flatAux copies,2explicit named historical copies. No general historical rewrite, PDF/assets/TeX/report/book-builder edits. No persistent .m test files (keep ordinary population100). Copy relationships and exact original bytes/newlines are bound by intake tree and immutable baseline; preserve modes/comments/all spans outside counted approved repairs. car/carSol have mixed LF/CRLF. Use bytes replacements with checked occurrence counts rather than global newline normalization. All7flatAux must remain byte-identical corrected canonical; both named old scripts stay explicitly historical/unsupported despite these exact repairs.

## Full intake before source changes

Read planning AGENTS.md; project02-perl-rehabilitation/project-plan.md and ledger.md; arc02-corrected-collection/arc-plan.md and ledger.md; this slice slice-plan.md,ledger.md,full cc-prompt.md and artifacts/source-copy-map.json; preceding slice02-safe-maintenance-tools/cdc-verification.md and cdc-retrospective.md completely. Reuse governing full contracts; read full original artifacts/2026.11.02-audit-results-matlab.md and artifacts/2026.11.02-octave-followup.md (under project01-legacy-assessment/slice01-full-audit), Octave followup plus actual run_octave_audit.py,run_script_checks.py,numerical_checks.m in planning project01-legacy-assessment/slice01-full-audit/artifacts/octave-followup/. Read all19target bytes plus actual10callbacks and neighboring current mechanical statements/models necessary to verify equations are preserved. Full source/readback before mutation; recover truncation. Readback exact paths/copies/mixed newlines/actual default-vs-tight bounds, classification, no native certification and independent-review boundary. CDC private pilot supplied author-readiness only; do not copy prototype payload or treat its outcomes as release acceptance.

## Exact runtime repairs

car: close only xlabel,ylabel,title three call parentheses; retain existing globalm. carsol: close the two input calls and declare m in same global g alpha b statement so actual enteredmass reaches carviscsol. Preserve all physical equations/comments/units/constants. Both use corresponding exact @carvisc / @carviscsol handles. velfdbksol: grid\\→grid and exact @EqVelFdbksol handle; preserve vector integration interval.

EqEngStartsol and engstartsol: remove only literal LaTeX end-verbatim token(s), not surrounding MATLAB/power model. springmasssol both named copies: split end plot(t,X) into end followed by plot(t,X), preserving both statements and surrounding line style.

blockedspringssol,crashworthinesssol,engstartsol ask scalar positive durationT. Immediately after input, validate isnumeric,isreal,isscalar,not isnan,not isinf,T>0 with short-circuit guards; reject invalid with substantive Problemarium:InvalidDuration diagnostic BEFORE ode45. Convert to [0 double(T)] so accepted finite numeric scalar types form a valid double interval. Exact @Eqblockedspringssol,@Eqcrashworthinesssol,@EqEngStartsol handles (crash currently has erroneous .m suffix). Preserve initial states/physical params and original solver default tolerances. No validation/refactor of unrelated model parameters. car,carsol,velfdbk explicitly ask interval vectors: retain requested start/outputpoints, never reinterpret these as durations.

tfsol both namedcopies: legacy step(num,den)→step(tf(num,den)), exact unchanged vectors. xp4: uppercase X plotmarker→lowercase x. These are tested Octave compatibility observations, not established nativeMATLAB bugs. Original title-onlyDiffEq corrections/report/assets are accepted and untouched.

API primary sources already checked: MathWorks https://www.mathworks.com/help/matlab/ref/ode45.html and /global.html; function-handle/tspan vector and shared global declarations. Actual nativeMATLAB/Simulink unavailable, do not claim certification.

## Meaningful actual runtime gates

Runtime actual /opt/homebrew/bin/octave-cli11.3.0,control4.3.0,gnuplot6.0.6. Fresh process/scratchcopies per eligible/interactive script, --no-init-file --no-site-file --no-history --quiet, invisible graphics,pauseoff,loadcontrol as needed. Never source/run from live corpus. Bound timeout with failure evidence; no silent skips in this available substrate. No broad LinuxOctave install required; Linux/Perl book evidence belongs other gates.

Reparse all100ordinary tracked .m paths, require allpass with per-path mapping, including flatAux and2namedoldcopies; account13alternate+1zip source and explicit damaged historicalhw2_prob1.asv exclusion. Installed internal __parse_file__ is audit substrate only, not public stable API. Preserve all original failed/success evidence. Unique content count expected54. Fresh eligible scripts expected33 (original32 plus newly parse-valid noninteractive springmass; velfdbk remains interactive), require actual completion; prove exclusions and exact population rather than forcing expected count blindly. Full source path/type/byte snapshots unchanged by tests.

Actual six interactive drivers must consume controlled stdin, not a rewritten surrogate equation. blocked input k1e6,T.2; crash zeta.1,T.5; engineOm30,T.2. Exact start0/endT, correct2state initialcondition, finite/nontrivial response and original modelparams/tolerances. Default-solver analytical maxabs bounds respectively position/velocity: blocked[1e-6,3e-5],crash[5e-4,1e-2],engine[5e-7,5e-5]. Report actual measured values; engine tiny velocity amplitude can have several-percent relative default error, do not claim uniformly tight accuracy or change tolerances to satisfy an oracle. InvalidT0,-1,NaN,Inf,1+1i,[0 1],[],quotedtext must reject before integration; positive representative scalar numeric including integer-type duration must form valid interval.

car/carsol actual m2,alpha10,b.4,v0=0,[0,.5,1,1.5,2], maxvelocityerror<1e-6; seed globalm999 before carsol, assert actual driver updates shared m2 and callback trajectory. Also nonzero-start/outputpoint interval case with known initialvalue; require exact requested points, not merely finaltime. CD I2,Bm.5,ss10,G1.5,v0=0,same5pointvector,maxvelocityerror<1e-4. Separate defaults from tight callback checks.

Run original9callback analyticalfixtures on fresh actual callbacks, RelTol1e-10 AbsTol1e-12,201points0..2,maxabs<1e-7. Original intentional missingglobal/scalarinterval negativecontrols remain historical controls, not evidence repaireddriversstillbroken. Add repairedEqEngStartsol10thcallback with201points0..0.2 and original m90.7,k3.152e6,b350,fa8.90,Om30,y0=v0=0. Independent forced damped reference: sigma=b/(2m),wd=sqrt(k/m-sigma^2),D=k-mOm^2,E=bOm,A=faD/(D^2+E^2),B=-faE/(D^2+E^2),C=-B,S=(sigmaC-AOm)/wd. y=A sinOm t+B cosOm t+exp(-sigma t)(C coswd t+S sinwd t); v=AOm cosOm t-BOm sinOm t+exp(-sigma t)((-sigmaC+wdS)coswdt+(-wdC-sigmaS)sinwdt). Require tight oracle<1e-7 with actual measured values, no allregimeclaim.

Actualtfsol LTI/stepplot compare independent analyticalstep, not just successful parser/call. denominator=(s^2+s+1)(s^2+s+50),poles-.5±i√3/2 and-.5±i√199/2,steady20,residuesN(p)/(pDprime(p)), ystep=20+sum(r exp(pt)). Actualxp4plot completes, plotted polelocations matchunchangedtfmodel and lowercase marker. Capture/visuallyinspect actual changed representative plots including6drivers/tf/xp/spring; numerical evidence does not certify wholecorpusmath.

Permanent stdlib Python harness writes any .m wrappers only in private tmp, calls actualscripts with controlledinputs, reportsreal errors and checksdriverglobal/time/parse/copy contracts. Avoid mirroring literal source strings as main test. Tests/docs ordinaryDuncanauthor; teaching19paths creditedDavid with explicit maintainer/Duncan authority/noDavidpersonalexecution claim, ideally separate scoped content andtestdocs commits. No originalnoticesstripped.

## Return/review

Allowed planning writes only owning slice artifacts/ and closing-report.md; never plans/ledgers/CDC records, other slices or historical evidence. Detailed actual per-row doer report, commands/streams/runtime/inputhashes/copy/byte-spanproof, original/current classification and excludedsource list, failed+successful evidence. Clean pinned scopedsource commits, fullpath/modepreservation and protectedrefs/manifest/.mailmap/report checks; source/container ownership returned. CDC independent source/tests plus approved freshSolHigh context must review actual frozen MATLAB code/numerical outputs because owningCDC private pilot informed recipe; privatepilot is not independent acceptance. Later Arc2 finalcomposition still separatelyrequired. No selfacceptance or routine approvalpause.

## Same-assignment forward applicability note

CDC/root clarified during intake:100ordinary paths and expected33eligible are this slice pin's actual accounting, not permanent product limits. Final corrected-book publication later adds40nested current attachment.M copies while retaining historical flats. Permanent harness derives actual ordinary paths/duplicate identities; recorded slice evidence verifies current100/54unique/33eligible without silently excluding a current historical path. Final expanded population will require canonical-byte/leaf identity and parse accounting. This does not authorize additional source paths in this slice or alter its current100path gate.
