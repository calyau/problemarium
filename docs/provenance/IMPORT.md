# Archive import provenance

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

The four files under `Documentation/`, eight Perl scripts, two Windows batch files,
`pattern.txt` and the Finder icon use a clearly labelled archive-import placeholder
identity pending contributor confirmation. Duncan is the committer for the import;
that does not claim he wrote the historical material. Placeholder identities can
be replaced after David confirms the contributors and their applicable scope.

Primary local attribution evidence (line numbers count CR, LF and CRLF as lines):

- `Archive.pl:3-4`: created by Ross Hatten; modified by Larry Hawe.
- `ArchiveNew.pl:3-4`: created by Ross Hatten; modified by Larry Hawe.
- `Documentation/ArchiveDocumentation.tex:5`: created by Ross Hatton, modified by Larry Hawe.
- `Documentation/OldVaultDocumentation.tex:5`: Ross Hatton.
- `replace.pl:5-13` and `larryreplace.pl:5-13`: Rainer Hillebrand and original usage terms.

The Hatton/Hatten spelling discrepancy is retained, not silently corrected.
A plausible identity is Ross L. Hatton at Oregon State University. His official
profile lists an MIT SB in Mechanical Engineering (2005), followed by a Carnegie
Mellon MS (2007) and PhD (2011). That fits the period, but does not establish the
identity of the archive author. If it is him, he was likely an MIT undergraduate
at the time rather than a graduate student. Ask David to confirm.

Official profile, consulted 2026-11-02:
https://engineering.oregonstate.edu/about/directory/ross-hatton

No licence was added and existing notices remain intact. No material has been
published to GitHub. The broader code/content audit and planning setup are pending.

## Verification

The import procedure verifies copied bytes and modification timestamps against
the captured manifest, checks every imported Git blob against its SHA-256,
rechecks the source for content or modification-time changes, runs `git fsck --full`,
and checks repository status. This validates preservation, not mathematical
correctness or executable behavior. See `import_archive.py` for the procedure.
