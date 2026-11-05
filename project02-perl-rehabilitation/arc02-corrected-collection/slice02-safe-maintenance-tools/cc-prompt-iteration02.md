# CC iteration02 — actual POSIX source containment

Issued2026-11-05 after root and CDC separately reproduced the copied-tool defect. Predecessor iteration01 remains preserved and its metadata correction retained. Same11source paths/criteria, same approved roles; no scope/model/user-decision/budget reset. Source0bce plus uncommitted maintenance implementation. Complete readback before further source changes; exclusive source/container ownership remains CC.

## Exact independent before evidence

Frozen copied Replace.pm SHA256939a6248eefd13b3a5543631f968a4100e56fda063c1daae95d528e9c823d003. Root's fixture /private/tmp/problemarium-backup-boundary-check-uzo6b3mo; CDC separate actual fixture /private/tmp/problemarium-cdc-backup-boundary-ykkj2qia. Public apply with backup SOURCE / basename consisting of two dots, one literal backslash, then inside exits0, creates an actual recovery child beneath source and changes source bytes. On macOS/Linux backslash is an ordinary filename byte, not a separator. Exact proof artifacts/cdc-review/backup-native-boundary-before.json.

Same predicate also lets actual dry-run diff workspace enter source: CDC fixture /private/tmp/problemarium-cdc-diff-boundary-p0rps678 sets TMPDIR to existing SOURCE / two-dots+backslash+tmp. Public dryrun exits0, creates/cleans its temp child there; source data stays old but directory mtime changes, proving writes inside selectedtree. Exact proof artifacts/cdc-review/diff-native-boundary-before.json. These are real copied-tool runs, no live source/corpus mutation. Builder.pm uses a different correct canonical/inode guard; no builder defect asserted or refactor authorized.

## Concrete native containment repair

Replace the abs2rel/prefix regex that accepts either slash or backslash as separators. Use one pure native ancestry helper for backup and diff-parent checks: given a canonical candidate(existing directory or new basename under an existing resolved parent), find its nearest existing directory ancestor; walk dirname parents, compare stat device+inode with selected canonical source root. A match means inside/same. Check stat failures and fail closed. Native dirname/File::Spec treat literal backslashes as component data on POSIX; no ad hoc separator replacement or lexical stringprefix. This also handles symlink/case aliases physically, without touching Builder.pm.

Backup: keep current existing-parent resolution/new-directory refusal, preserve literal basename bytes, call native ancestry helper and reject inside/same BEFORE any recovery/source write. Legitimate outside parent/sibling including a basename containing literal backslash remains allowed. Retain current symlink and actual .. alias rejection/allowance; no new product options.

Temporary diff: resolve actual chosen temp parent before creation (File::Spec tmpdir or equivalent actual native selection), require it outside selectedsource with same helper, then create tempdir explicitly under that validated parent. Recheck returned actual directory as appropriate. Do not create then remove a forbidden directory and claim zero writes. This fixes the existing outside-source dry-run workspace contract, including ordinary insideTMPDIR as well as misleading-backslash names. Keep temp payload/cleanup behavior for valid outside parents and all existing literal/diff semantics.

## Required real regressions and retained checks

Both public wrappers/sharedengine: fresh source with oldvalue, apply --backup-dir SOURCE/two-dots+literalbackslash+inside must exitnonzero with outside-source diagnosis, no newchild/recovery, unchanged complete source paths/bytes/modes/directorymtime. Include accepted actual outside sibling with literal-backslash basename as positive control; preserve normal outside/real .. /symlink cases.

Dryrun with TMPDIR existinginsideSource ordinarychild and misleadingbackslashchild must reject BEFORE directorycreation; capture that parent's old fixed mtime plus path/content snapshot and require unchanged, so cleanup alone cannot make a vacuous pass. Normal outside TMPDIRstill produces actual diff and unchanged source. Set fixture environment before new public subprocess starts (avoid File::Spec tempdir cache in parent test). Standard TMPDIR is used only for its intended controlled temp-location purpose; keep HOME/CODEX_HOME unchanged.

Run affected complete Perl gates/syntax on macOS and container-owned nonroot Linux against combined current metadata+nativeguard candidate; keep77Unicode/rawbyte proofs with their actual inputs and add new cases. Retain unaffected Python12normal/-O evidence with unchanged code/test identities, no book/144/Octave reruns. Source changes for this correction only existing Replace.pm,t/replace.t,docs/MAINTENANCE.md; finish original11path docs/tests responsibilities. Preserve both failed before proofs and all earlier source/test history.

Append actual iteration02 readback/results/pin to doer logs/close. Commit scoped originalallowlist only after relevant checks; no teaching/report/P2-12/original manifest/main/tag/.mailmap changes. Return clean frozen candidate and source/container ownership. Final CDC source review/independent reproduction remains required; no final acceptance is pre-filled. No routine permission needed.
