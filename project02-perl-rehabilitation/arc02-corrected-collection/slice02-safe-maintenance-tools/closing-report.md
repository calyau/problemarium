# Slice 02 — Safe maintenance tools: doer close

Date: 2026-11-05
Source branch: `release/1.1.x`
Source baseline: `0bce0b8e8f104b9e74456ae835530464b9e84959`
Committed candidate: `3bb071fc09a12cdabf3ed6c1c844c42e3fec06d4` (`Add safe Problemarium maintenance tools`)
Commit author and committer: Duncan McGreggor `<oubiwann@gmail.com>`

This is the implementation-side close and evidence map. All eight rows have doer evidence for CDC review; this report does not mark the slice independently accepted. Source and container ownership have been handed back to CDC at the commit above.

## Eight-row evidence walk

| Row | Doer result | Evidence |
|---|---|---|
| M2-01 | Both wrappers validate arguments/patterns before writes, use literal replacement, preserve unrelated bytes and modes, and retain dry-run by default. | `artifacts/macos-perl-final.log`, `artifacts/linux-perl-final.log` |
| M2-02 | Public dry-run emits a real diff; explicit apply keeps exact recoveries; later rename failure rolls back. Native containment rejects literal-backslash backup targets and both ordinary/misleading in-source TMPDIRs before creation, with path/content/mode/directory-mtime snapshots. A genuinely outside literal-backslash recovery name remains valid. | `artifacts/macos-perl-final.log`, `artifacts/linux-perl-final.log`, `artifacts/cdc-review/backup-native-boundary-before.json`, `artifacts/cdc-review/diff-native-boundary-before.json` |
| M2-03 | Throwaway importer tests verify Unicode/control/quoted filesystem paths, exact Git blob bytes/modes, and case-distinct names on Linux. | `artifacts/macos-python-final.log`, `artifacts/linux-python-final.log`; host/container importer and test SHA256s are recorded in `artifacts/cc-execution.md` |
| M2-04 | The shared production verifier passes positive/read-only fixtures and diagnoses deliberate source/copy/manifest/blob mismatches in normal and optimized Python modes. | `artifacts/macos-python-final.log`, `artifacts/linux-python-final.log` |
| M2-05 | Importing the helper is inert; preflight failures precede destination creation. The existing import manifest and `1.0.0` history remain intact; maintained documentation distinguishes the original import from the repaired helper. No live import or corpus replacement was run. | `artifacts/macos-python-final.log`, `artifacts/linux-python-final.log`, `artifacts/source-identity-committed.json`, `docs/provenance/IMPORT.md`, `docs/MAINTENANCE.md` |
| M2-06 | The three register notes remain source-grounded candidate mappings; the Engine Vibration missing solution is stated as observed; owner questions remain deferred with David via Duncan as owner and explicit re-entry conditions. | `docs/provenance/HISTORICAL-ISSUES.md`; source witnesses and exact register cells are recorded in `artifacts/cc-execution.md` |
| M2-07 | Rainer Hillebrand’s original notice/history is retained in both wrappers and shared module; repository MIT licensing is separately described. Confirmed credits, labels and bundled ActivLab references are recorded without a legal or live-site conclusion. Owner applicability remains deferred. | `docs/provenance/SOURCE-NOTICES.md`, `artifacts/source-identity-committed.json` |
| M2-08 | Maintained commands and source identity are documented. All eight tracked Perl scripts and both modules compile on macOS and Linux. Only the 11 allowlisted source paths changed; the committed worktree is clean, and protected refs/files match baseline. CDC review/reproduction remains pending. | `docs/MAINTENANCE.md`, `artifacts/macos-perl-syntax-final.log`, `artifacts/linux-perl-syntax-final.log`, `artifacts/source-identity-committed.json` |

## Final run results

- Perl suite: macOS Perl 5.44.0 has 97 planned assertions, 91 pass and six explicit non-UTF-8 filename capability skips. Linux Perl 5.44.0 runs all 97 successfully, including a public apply/recovery using a raw `0xFF` pathname.
- Importer suite: 12 tests pass on both hosts. macOS has one explicit case-sensitive-filesystem skip; Linux exercises distinct `Probe` and `probe` entries.
- Syntax: eight tracked `.pl` files plus `Builder.pm` and `Replace.pm` report `syntax OK` on both hosts.
- `git diff --check` and staged diff checks pass. No `__pycache__` remains in the source tree.
- No full book build, Octave run, real corpus import/replacement, publication, merge or tag creation was performed.

The Linux run used container `9e7837194620bb5c839fbc72349f90b95aee9e261dbdd7f6639f25c4d134bac0`, image `problemarium-perl-tex:5.44.0`, network disabled, no mounts, with copied inputs and nonroot user `slice02` (uid 1001).

## Preservation and remaining gate

`artifacts/source-identity-committed.json` records the pinned baseline comparison: exactly the 11 allowlisted paths changed; 1,861 other baseline paths match their original mode/blob; no out-of-allowlist changes remain; the source worktree is clean. `main`, `origin/main`, peeled `1.0.0`, archive manifest and `.mailmap` match their baseline pins. Earlier real failure witnesses are preserved; corrected runs do not overwrite them.

P2-05 and PUB clarification remain deferred; M2-05 is a slice criterion, not a deferred owner issue. P2-12 remains held and untouched. CDC must independently review this frozen candidate and reproduce the recovery-path and containment behavior before changing the ledger or acceptance status.

## Iteration03 corrective close — 2026-11-05

The earlier `3bb071fc09a12cdabf3ed6c1c844c42e3fec06d4` result and its 12-case logs remain preserved as the preceding candidate; CDC's actual Linux backpressure witness is retained at `artifacts/cdc-review/import-backpressure-linux-before.json` and associated process/Mac proof files. The final frozen candidate supersedes it at `80234b7dbfdb6dcdbe3cd7c6253ac44da43090ab` (`Stream archive verifier blob reads`), with only three additional source paths changed: `docs/provenance/import_archive.py`, `t/test_import_archive.py`, and `docs/provenance/SOURCE-NOTICES.md`.

`verify_manifest` now sends one Git object ID, flushes it, validates the matching OID/type/header/declared size, reads exactly that blob and separator, and then requests the next object. On pipe/protocol errors it kills and waits for the child and includes captured stderr; after all blobs it closes stdin, drains stdout, waits, and checks status/trailing bytes. The public test adds 1,800 distinct 4 KiB files with a single timestamp (7,372,800 bytes), exact independent source/copy SHA-256 and Git blob-ID checks, tree/count assertions, 30-second process-group-bounded import and normal/`-O` verification, unchanged source/destination/Git snapshots, and a large committed-blob negative control in both modes. The bounded test fails on timeout and kills its dedicated process group. No live corpus import/history rewrite occurred.

Final additional suite evidence is `artifacts/macos-python-iteration03-final.log` (13 tests, 12 pass and one case-sensitive-filesystem skip; 6.877s) and `artifacts/linux-python-iteration03-final.log` (13/13 pass as nonroot; 3.591s). Both include the large import, successful normal and optimized read-only verification, and negative control. The previous 3bb logs were not overwritten. Perl sources are blob-identical to 3bb, so the earlier 97-assertion and 10-file syntax evidence is carried forward by identity rather than rerun. Documentation wording now states that the MIT License “is its recorded software-license statement”; the final owner-deferral sentence distinguishes the M2-05 criterion from deferred P2-05/PUB questions. The rollback contract remains bytes/modes; no timestamp-identity guarantee is claimed.

Postcommit scope/preservation is recorded in `artifacts/source-identity-committed-iteration03.json`: this correction changes exactly the issued three paths, cumulative changes remain within the original 11-path allowlist, the worktree is clean, 1,861 unaffected original paths retain mode/blob, and protected refs/files match baseline. CDC review and reproduction remain pending; no row is self-accepted. P2-05/PUB clarification remains deferred and P2-12 remains held.

## Owning CDC acceptance

All8criteria independently accepted2026-11-05 at80234b7 after complete source/delta review and fresh actual Mac/nonrootLinux reproduction. See [CDC record](cdc-verification.md) for per-row evidence and [retrospective](cdc-retrospective.md). Doer assertions above remain attributed to their actual candidate/attempt, not retroactively promoted. Owner clarification deferrals and heldP2-12 remain explicit; corrected-book/MATLAB/Windows work continues.
