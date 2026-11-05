# CDC verification — Safe maintenance tools

Reviewer owning CDC `/root/project02_cdc`, approved SolHigh, separate from LunaHigh implementing CC. **Current verdict: pending frozen source/handoff and full independent review.** In-flight concrete issue below is not a final acceptance or full source assessment.

## Preliminary recovery-path review — 2026-11-05

Root's frozen copied Replace.pm hashcee1a393...9125d23 demonstrated successful public apply with correct source/backup bytes but double-encoded UTF8path metadata. CDC independently reproduced in a separate copied-tool fixture with both Unicode root and filename: source/path os.fsencode roundtrips false, actual edited/backup bytes correct. [Exact witness](artifacts/cdc-review/recovery-unicode-before.json) binds actual command/modulehash/sourcepaths/results. No live source/corpus mutation by either reviewer.

Cause inspected in actual manifest construction: raw readdir/abs2rel/root bytes passed straight to JSON::PPutf8. Issued preserved cc-prompt-iteration01.md specifies metadata-only decode/hex representation and actual public path/backup regression, preserving filesystem bytepaths and original semantic scope. Python path handling is separately implemented and not asserted defective here. Final source/actual tests/notices/owner records and code-wide independent review remain pending.
