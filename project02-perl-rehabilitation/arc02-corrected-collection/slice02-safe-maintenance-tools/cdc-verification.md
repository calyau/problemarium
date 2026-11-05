# CDC verification — Safe maintenance tools

Reviewer owning CDC `/root/project02_cdc`, approved SolHigh, separate from LunaHigh implementing CC. **Current verdict: frozen3bb071f independently reviewed; not accepted because the production importer deadlocks on the Linux scale fixture below.** In-flight concrete issue below is not a final acceptance or full source assessment.

## Preliminary recovery-path review — 2026-11-05

Root's frozen copied Replace.pm hashcee1a393...9125d23 demonstrated successful public apply with correct source/backup bytes but double-encoded UTF8path metadata. CDC independently reproduced in a separate copied-tool fixture with both Unicode root and filename: source/path os.fsencode roundtrips false, actual edited/backup bytes correct. [Exact witness](artifacts/cdc-review/recovery-unicode-before.json) binds actual command/modulehash/sourcepaths/results. No live source/corpus mutation by either reviewer.

Cause inspected in actual manifest construction: raw readdir/abs2rel/root bytes passed straight to JSON::PPutf8. Issued preserved cc-prompt-iteration01.md specifies metadata-only decode/hex representation and actual public path/backup regression, preserving filesystem bytepaths and original semantic scope. Python path handling is separately implemented and not asserted defective here. Final source/actual tests/notices/owner records and code-wide independent review remain pending.

## Preliminary native source-boundary review

Root and CDC independently reproduced copied module939a6248 publicapply allowing inside-source recovery basename two-dots+literalbackslash+inside. Actual source changed/newbackupchildcreated although outside-source backup required. Separate CDC publicdryrun with an inside-source TMPDIR misleadingbasename exits0 and changes parentmtime through actual temporary writes, even though final tempcleanup removes children. Exact separate before proofs retained in cdc-review/. Broadseparator regex treats POSIXbackslash as separator. Issued preserved iteration02 native ancestor identity/precreation temp-parent correction, limited to existing Replace scope. Builder's different guard and Python not asserted defective. Final frozen combined-candidate review remains pending.

## Frozen3bb071f source review — production pipe backpressure

CDC read all440lines Replace.pm,639lines importer, both full test files, both wrappers and all11changed documentation/source paths. The native ancestry and metadata boundary repairs match their intended contracts on inspection; actual final independent runtime reproduction remains pending a passing combined candidate. No CDC source changes.

At importer lines394–415, all OID request bytes are written to cat-file stdin before any blob stdout is read. With finite pipes, the child fills stdout, stops consuming stdin, and the parent fills stdin and blocks. Independent public import of1,800 synthetic4KiB TeX files (7,372,800bytes), all at one captured timestamp, completed on macOS in0.93s but deadlocked on actual case-sensitive container-owned Linux as uid65534. The bounded15s run recorded both Python and git cat-file sleeping in pipe I/O, then terminated only its dedicated process group. Source and destination are synthetic throwaway trees; no live archive import or history change. Exact pins/commands/outcomes and process witness are preserved in artifacts/cdc-review/import-backpressure-*-before.*.

This blocks M2-03/04/05/08; the prior12small-fixture doer results remain true but do not establish production-sized verifier progress. Preserved iteration03 specifies a single outstanding OID request with flush, full response drain before the next request, checked framing/exit and bounded real large-corpus regression. Root's wording observation on SOURCE-NOTICES is included as a narrow clarity correction, without a new rights conclusion. All rows remain open pending corrected frozen handoff and independent reproduction.
