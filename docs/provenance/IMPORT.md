# Archive import provenance

## Current locations

The path witnesses below describe their named historical revisions.
The December 8 cleanup moved historical manuals to `old/Documentation/`,
unused material to `old/Old and Unused Files/`, and maintained books to
`books/main/` and `books/staged/`. The original import manifest retains
its recorded paths. See the [move record](../../old/README.md).

Imported on 2026-11-02 from:

`/Users/oubiwann/Dropbox/Friends/David Trumper/MIT/ProblemArchiveWorking2026`

## Preservation and reconstructed history

All 1,854 regular files were copied without content edits, including generated
outputs, backups, temporary files and the Finder icon file. File modification
timestamps were preserved in the working copy. The manifest records each file's
relative path, size, SHA-256, nanosecond modification timestamp, available birth
time and permission bits, plus all 305 source directories. Git does not track
empty directories, macOS resource forks, extended attributes or filesystem times;
the untouched Dropbox source remains the original filesystem record.

Surviving file versions were introduced in modification-time order. Files sharing
a timestamp at whole-second resolution and an attribution are grouped in a commit.
Both Git author and committer dates use that timestamp with UTC offset +0000.
The original instant and nanosecond precision remain in the manifest. Modification
times are import ordering evidence, not proof of original creation, authorship,
or any unavailable intermediate revision. This is one surviving snapshot arranged
chronologically, not a recovered development history. Import documentation is
committed separately at the current time.

## Attribution

Duncan explicitly directed that all mathematics, professorial and teaching material
be credited to `David Trumper <trumper@mit.edu>`. This includes problems, solutions,
figures, models, and generated teaching documents.

The initial import assigned four files under `Documentation/`, eight Perl
scripts, two Windows batch files, `pattern.txt` and the Finder icon to a neutral
archive-import identity pending contributor confirmation. On 2026-11-04 Duncan
relayed David's confirmation. Ten files now carry the documented individual
authors; six unsigned or incidental files retain the neutral import identity.
Larry Hawe is additionally credited in co-author trailers where the surviving
notices explicitly name him as a modifier. Duncan remains the import committer.

See [confirmed contributor provenance](CONTRIBUTORS.md) for the complete scope,
name mappings, original and corrected history tips, and preservation evidence.
The captured manifest's `git_author` values and the original import script remain
unchanged records of the initial import.

Primary local attribution evidence (line numbers count CR, LF and CRLF as lines):

- `Archive.pl:3-4`: created by Ross Hatten; modified by Larry Hawe.
- `ArchiveNew.pl:3-4`: created by Ross Hatten; modified by Larry Hawe.
- `Documentation/ArchiveDocumentation.tex:5`: created by Ross Hatton, modified by Larry Hawe.
- `Documentation/OldVaultDocumentation.tex:5`: Ross Hatton.
- `replace.pl:5-13` and `larryreplace.pl:5-13`: Rainer Hillebrand and original usage terms.

The Hatton/Hatten spelling discrepancy is retained in the archived source;
`.mailmap` supplies the canonical contributor display name, Ross Hatton.
The original identity lead was Ross L. Hatton at Oregon State University;
David has now confirmed the contributor list. His official profile was consulted
on 2026-11-02:
https://engineering.oregonstate.edu/about/directory/ross-hatton

The diagnosis-only audit and Octave follow-up were completed on 2026-11-02.
Their working reports and evidence remain in the separate local planning
worktree; they are not part of the archived teaching collection.

The GitHub destination already contained an initial commit with an MIT license.
That commit is preserved by joining the two histories for publication, without
force-pushing. Existing source notices and separately stated terms remain intact;
see the README's copyright and license sections.

## Verification

The import procedure verifies copied bytes and modification timestamps against
the captured manifest, checks every imported Git blob against its SHA-256,
rechecks the source for content or modification-time changes, runs `git fsck --full`,
and checks repository status. This validates preservation, not mathematical
correctness or executable behavior. See `import_archive.py` for the procedure.

## Maintained helper — 2026-11-05

The original 2026-11-02 import run, its 1,854-file/305-directory counts, captured
manifest, initial helper, and later attribution-history correction remain
historical records. The current `import_archive.py` has a separate explicit
`--source ROOT --destination NEW_DIR` maintenance interface and a read-only
`--verify-only --source ROOT --destination EXISTING_DIR` mode. It is repaired
code; it does not revise or re-attest the original import run or rewrite the
published `1.0.0` history. Its exercised imports and tamper checks use
throwaway fixtures only. See [maintenance commands](../MAINTENANCE.md) for the
current interface and its boundaries.
