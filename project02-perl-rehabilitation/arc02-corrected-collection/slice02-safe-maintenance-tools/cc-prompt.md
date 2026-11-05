# CC assignment — safe maintenance tools and source clarification records

ISSUED2026-11-05 after independently accepted editorial slice/report. Same user-selected gpt-6-luna high CC and gpt-6.1-sol high CDC; Autonomous Mode, two contributors. No model fallback or new permission. Source baseline 0bce0b8e8f104b9e74456ae835530464b9e84959, branch release/1.1.x, worktree /Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x. Planning remains separate. CC exclusively owns source mutation from complete intake/readback until frozen handoff. CDC owns plans/ledgers/independent review/retrospectives. No push/tag/merge/publication, external messages, original manifest/history rewrite or live import/replacement on the real corpus.

## Delivery and exact allowed source paths

Make replacement tools safe to inspect/apply, repair importer Git-path/integrity contracts using only throwaway imports, and deliver easy-to-find source-facing questions/notices David owns. This is project maintenance, not the future downloadable product CLI. Current book code/content/report and held P2-12 are unchanged.

Allowed source mutations only:
- replace.pl
- larryreplace.pl
- lib/Problemarium/Replace.pm (new shared core-Perl implementation)
- t/replace.t (meaningful behavior/failure tests)
- docs/provenance/import_archive.py
- t/test_import_archive.py (stdlib unittest; no new Python dependency)
- docs/provenance/IMPORT.md
- docs/MAINTENANCE.md
- docs/provenance/HISTORICAL-ISSUES.md
- docs/provenance/SOURCE-NOTICES.md
- README.md (scoped links/current maintenance description only)

Allowed planning writes: owning slice artifacts/ and closing-report.md. Never plans/ledgers/CDC records, other slices, Project1 historical evidence, main or source provenance manifest/.mailmap. Preserve existing failed/success evidence, do not construct archive machinery. Local scoped commits/dependencies authorized, but dependencies below are already available; no global Git/config/trust changes.

## Required complete intake before mutation

Read planning AGENTS, current project-plan/ledger, Arc2 plan/ledger, this slice plan/ledger/full prompt; completed editorial CDC record and current source pin. Load/reuse applicable full framework/engineering CC intake/testing/review contracts; no specialized Perl/Python domain skill installed, use actual source, core docs and real substrates. Read fully both replacement programs including original Rainer notices/history, pattern.txt, importer, IMPORT/CONTRIBUTORS, `README.md`, `LICENSE` and confirmed credits, original complete Perl/Python audit reports and source register JSON relevant rows. Read full original historical driver around topics/three candidate problems, current candidate problem files and backup differences without proposing unapproved math edits. Recover truncation before edits; readback exact allowlist, interfaces, failure/rollback policy, preservation, owner deferrals and proof plan. Do not delegate unresolved design or begin while required reads incomplete.

Audit homes: planning/project01-legacy-assessment/slice01-full-audit/artifacts/2026.11.02-audit-results-{perl,python}.md and 2026.11.02-historical-register.json. Preserve all. The source workbook is Old and Unused Files/Errors in Problems/Problem List.xls. No XLS edit or new extraction framework.

## Replacement implementation contract

Retain exact original Rainer Hillebrand notice/usage terms and historical version history in both wrappers. Preserve historical notice in shared derivative module too; do not add an MIT-overrides claim. Historical0.82 marker is not the project version and is unchanged. Replace old unsafe runtime body with thin wrappers/shared core Perl; don't alter Builder.pm or broaden a filesystem abstraction refactor.

Commands preserve positional forms:
`perl replace.pl DIR PATTERN_FILE` and `perl larryreplace.pl DIR FIND REPLACE` are dry-run by default. Explicit `--apply --backup-dir NEW_DIR` edits; recovery directory must be new, outside canonical selected source. Optional explicit --dry-run is fine; reject contradictory options, unknown/extra/missing args. Empty replacement is valid only when present; empty find invalid. Missing/unreadable/empty/malformed pattern file fails before traversal or writes. Pattern lines use CRLF/LF/CR; #%# splits once; blank lines ignored, nonblank malformed lines and empty finds rejected. Existing pattern.txt must parse with its literal TeX backslashes. Apply patterns in listed order as literal byte strings, all occurrences; no whitespace trimming or regex interpretation. All unaffected bytes/newlines remain exact.

Deterministic recursion over regular .tex files (case-insensitive extension is explicit), prune hidden directories, do not follow symlink files/dirs outside the tree; report actual skipped links clearly. No real collection replacement run during this task. Read/compute all candidate changes first. No-match files are never rewritten. Default dry run produces actual unified differences without files beneath source. Local BSD /usr/bin/diff supports -u and repeated -L labels; GNU Linux supports same. Use list-form child arguments and accept diff exit1 as expected changes; exit>1 is a checked error before apply. Use temporary diff payload outside source; no noncore Perl dependency.

For apply, resolve canonical/symlink/.. backup aliases before creating anything. Preserve changed-file originals plus path/mode/hash recovery manifest in explicit new recovery dir; only current changed files, not an archive subsystem. Stage/close all new contents in sibling temporary files and all originals outside source before publishing. Keep permissions. Atomic rename per file; on a failure rollback already published files from retained originals with checked atomic writes. Return nonzero; distinguish successful rollback from any actual rollback failure and keep recovery evidence. Cleanup stage leftovers beneath source; don't report partial success. No-match apply creates no useless backup data. Contents/modes are the rollback contract; do not promise untested nanosecond timestamp identity for restored files. Unchanged/no-match file times remain unchanged.

Put checked rename/I/O at a narrow private function boundary for genuine fault injection in tests, not a public test-only CLI/environment flag. Test a later publication rename failure after one successful commit, then actual rollback bytes/modes/path set; preserve the root cause and any failed recovery diagnostics. Also test real nonroot staging permissions. No user confirmation flow inside utilities beyond explicit --apply.

## Import helper implementation contract

Current module import must be side-effect-free; guarded main. Minimal explicit maintenance interface, no personal source/dest defaults:
`python3 docs/provenance/import_archive.py --source ROOT --destination NEW_DIR`
`python3 docs/provenance/import_archive.py --verify-only --source ROOT --destination EXISTING_DIR`
Verify-only reads destination/docs/provenance/archive-manifest.json, does not create/change source/destination/Git metadata, and uses GIT_OPTIONAL_LOCKS=0 for status. Use the same production verification function for final import and this read-only mode. Keep original initial helper recoverably at1.0.0; no duplicate legacy archive/helper file. Source manifest remains byte unchanged.

The Git path protocol must quote filesystem bytes, not JSON Unicode escapes: os.fsencode(relativepath), always double-quote, escape quote/backslash, use exact3digit octal for nonprintable/nonASCII bytes; Unix separators, no NUL/noncanonical path components. Decode Git ls-tree bytes with os.fsdecode for exact filesystem roundtrip. Primary manual https://git-scm.com/docs/git-fast-import#_filemodify; CDC actual throwaway proof at /private/tmp/problemarium-git-path-proof-ltz64vcf verified7Unicode/tab/CR/quote/backslash/LF names and blob bytes. Treat that as design feasibility, not acceptance of your helper.

Preflight before destination creation: source real directory/nonempty, full regular-file/symlink/special checks, captured bytes/mtimes/modes; Git availability/safe committer identity, destination parent existing and destination absent including dangling symlink; canonical destination outside source. Refuse metadata collisions (.git, generated README/.gitattributes and provenance output paths/ancestor files) rather than overwrite copied source. Keep project-specific David/neutral-tooling attribution policy and surviving-mtime reconstruction semantics; no claim of recovered original history. Fixtures configure Git identity locally/in environment, never global user config.

Keep copy2 byte/nanosecond-mtime verification; preserve source and previous destination on preflight failure. On later failure retain newly created destination/protocol diagnostics for inspection, never delete/retry over it or print verified success. Only clean transient protocol stream after checked import. Generated fixture provenance/README describe actual source/counts/date, not a false1854file/2026-11-02 claim; original real IMPORT.md historical facts stay intact with explicit new maintenance section. No real source import or history rewrite.

Replace all9production integrity assertions with explicit descriptive checked failures that remain active under python -O. Verify copied/source/committed bytes and executable modes, source population/mtime, cat-file framing/process success, git fsck and clean status. Read-only verification failures must fail under both runtimes with substantive path/check diagnosis and no verified-success JSON. Print verified only after checks. No production assert-dependent integrity. Do not write __pycache__ into real repo during checks (fixture copies or PYTHONDONTWRITEBYTECODE).

## Required source-facing records despite owner deferrals

HISTORICAL-ISSUES.md leads with clear questions for David. Separate two undescribed Errors notes from one missing written solution; preserve exact Sheet1 cells and candidate mapping evidence:
- B31=6.3,C31=2.4,D31=Errors; historical archive/ArchiveWithSolutions.tex:121 Crashworthiness old02/004 → candidate current Problems/04-Mechanical-Systems/011-Crashworthiness.
- B46=9.4,C46=12.10,D46=Errors; olddriver:255 Propeller-Shaft-Vibration old12/010 → current04/019-Propeller-Shaft-Vibration. Inspect current .bak difference:3title crossreferences, not a proved math correction.
- B41=8.4,C41=12.2,D41=No Solution; olddriver:239 Engine-Vibration old12/002 → current04/006-Engine-Vibration, no selected solution TeX. Don't invent an answer or equate scripts/nonempty source with certified solution.
Mappings are source-grounded candidates, not proof which mathematical error the old author intended. Ask what error/solution was intended, owner David via Duncan, reentry on clarification or concrete current defect reproduction. Record Duncan's exact Nov4choice “Defer clarification to David”; this is deferred, not fixed.

SOURCE-NOTICES.md separates repository MIT license (current LICENSE), retained original Rainer notice/terms, confirmed README contributors, and exact source labels: Sheet1 B3 From Crandall; F3 Marty 2.003; J3 Marty 2.003_F03; N3 Marty 2.003_spring04; O8 Ogata Problems. Preserve exact labels, no invented bibliography/identity/license. Also record actual ActivLab source citations: DiffEq1 ../activlab/activlab.html for already bundled diffsystem.pdf; DiffEq2 ../ActivLab/activlab.html for bundled diff2fig3.pdf. They are historical website citations, not script downloads or fabricated localHTML. Current link repair belongs later. Original relative case/target remains recorded, no live-site availability claim.

Duncan's exact source-term disposition is “Document notices; defer clarification” (Nov4). Owner David via Duncan; reentry on owner-supplied applicability/acknowledgement decisions. No legal conclusion, no rootMIT-overrides inference, no new approval gate. Source-facing docs make these questions easy to find and distinguish P2-11documentation delivered from P2-05/PUB deferred clarification. Maintain David Trumper <trumper@mit.edu> teaching credit, student/faculty/TA and original tooling notices. This is separate from the six-file editorial report and held P2-12; do not edit either.

MAINTENANCE.md gives real commands/default dry run/recovery and importer verification boundaries; README links these current maintenance/source records with a scoped addition, preserving historical1.0.0/future productCLI/credits. IMPORT.md preserves original1854file/305dir/confirmed contributor/history facts, unchanged original manifest and tagrecoverability; distinguishes repaired helper and throwaway tests from original import.

## Meaningful validation and deliverable handoff

Perl tests: each missing argument, empty find vs explicit empty replacement, missing/unreadable/malformed/no-valid patterns; actual pattern.txt literal parsing; indentation/CP1252/LF/CRLF/CR unchanged outside literal matches; ordered replacements; dry-run real diff/source snapshot/no backup writes; no-match bytes/mode/mtime; apply expected bytes/modes/recovery originals; real nonroot stage failure and later-rename fault injection/rollback; symlink/backup alias boundary. Test both public wrappers and shared engine, no implementation-mirroring coverage quota. All8Perl scripts plus both modules compile on selected5.44.0.

Python stdlib tests: real end-to-end throwaway import with UTF8/Japanese/tab/CR/quote/backslash/LF/IconCR names, bytes/executable bits/nanosecond mtimes/empty directories; exact ls-tree bytes and Git blobs. Multiple timestamp/attribution groups prove preserved incremental tree. Module import side-effect-free; missing/existing/nested/symlink/special/metadata-collision inputs fail before writes. Actual production read-only verifier succeeds without filesystem changes normally and with -O; deliberately mismatched copied/source/manifest/blob fixtures fail both modes with same substantive check/no verified success. No live import; fixtures outside source/planning Git trees. Test code assertions don't replace production checks; optimize only helper process, not unittest assertions.

Repeat relevant fixtures on macOS and container-owned case-sensitive nonroot Linux using existing problemarium-project02-linux (/usr/local/bin/perl5.44,python3,git,diff), no bind mount/network. Source paths contain spaces. Source snapshot/hash and main/peeled1.0.0/manifest/.mailmap checks before/after. Container exclusively yours during assigned tests; return ownership. Existing builder/teaching/first corrected previews unchanged: retain actualb4/e00/0bce evidence, don't rerun144tests/completebooks without a new reason. Historical Windows material remains until Arc3.

Commit only explicit allowed source paths with normal configured Duncan attribution; original authors/notices preserved, no claim David personally executed/approved maintenance. Scoped explicit staging, no source collection edits. Append doer execution/closing report with actual commits/commands/streams/results, every slice row, source notices/deferral distinctions, known remaining findings and actual bubble-up. Preserve failures, don't declare independent acceptance. Return clean frozen source/pin, source/container ownership and exact evidence paths. CDC independently reviews and reproduces meaningful checks; no permission pause at ordinary fixes.
