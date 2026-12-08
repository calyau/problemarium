# Confirmed contributors and reconstructed Git credits

## Current locations

The path witnesses below describe their named historical revisions.
The December 8 cleanup moved historical manuals to `old/Documentation/`,
unused material to `old/Old and Unused Files/`, and maintained books to
`books/main/` and `books/staged/`. The original import manifest retains
its recorded paths. See the [move record](../../old/README.md).

## Confirmation

On 2026-11-04 Duncan McGreggor relayed David Trumper's confirmation of the
contributor list identified in the archive. David also requested acknowledgement
of MIT mechanical engineering faculty for contributions to the problem sets,
and successive teaching assistants for their fixes and improvements. These
collective contributions are credited in the README without inventing individual
names or per-file ownership.

The README acknowledges Ross Hatton, Larry Hawe, Justin Verdirame, David Cuff
and Rainer Hillebrand alongside David, his students, the faculty and TAs.
David Cuff's name occurs in the Windows launchers' working-directory paths;
that association is preserved without treating a path alone as a file-author
notice. Rainer Hillebrand's original utility notices remain applicable.

## File-level attribution evidence

Line numbers below count CR, LF and CRLF as line separators.

| Surviving files | Reconstructed primary author | Additional credit and evidence |
| --- | --- | --- |
| `Archive.pl`, `ArchiveNew.pl` | Ross Hatten, displayed as Ross Hatton through `.mailmap` | Headers at lines 3–4 name Ross as creator and Larry Hawe as modifier; Larry receives a `Co-authored-by` trailer. |
| `Old and Unused Files/Errors in Problems/ArchiveWithSolutions2.pl`, `Old and Unused Files/Errors in Problems/Archivenosolutions.pl` | Ross Hatten, displayed as Ross Hatton | Same creator/modifier headers; Larry receives a `Co-authored-by` trailer. |
| `Documentation/ArchiveDocumentation.tex` and its PDF | Ross Hatton | TeX line 5 credits Ross as creator and Larry as modifier; Larry receives a `Co-authored-by` trailer. The generated PDF shares the source credit. |
| `Documentation/OldVaultDocumentation.tex` and its PDF | Ross Hatton | TeX line 5 names Ross; the generated PDF shares the source credit. |
| `replace.pl`, `larryreplace.pl` | Rainer Hillebrand | Lines 5–6 name the author and email. The latter filename alone is not treated as proof of a particular modifier. |

All mathematics, professorial and teaching material retains
`David Trumper <trumper@mit.edu>` as its reconstructed primary author, following
Duncan's instruction. This includes MATLAB material with more specific student
notices: Larry Hawe in `xLCR.m`, `xMKB.m` and `xMKsol.m`, and Justin Verdirame in
`zsrsol.m`. Those original notices are unchanged, and the README credits the
students' contributions alongside David's.

Six incidental or unsigned tooling files retain the neutral identity
`Problemarium archive import <archive-import@problemarium.invalid>`:

- `Archive.bat`
- `Autorunperl.bat`
- `Old and Unused Files/Problem-Set-6/xeps2pdf.pl`
- `Old and Unused Files/Working Files/xnew.pl`
- `pattern.txt`
- the Finder icon file, whose name is `Icon` followed by a carriage return

This identity records the import, without assigning unrecorded authorship.

## Names and email addresses

The source files use both **Ross Hatten** and **Ross Hatton**. The original
spelling remains in each file and in the corresponding reconstructed author
identity. `.mailmap` displays **Ross Hatton** consistently in mailmap-aware Git
commands, including `git shortlog` and `git log --use-mailmap`.

No personal email address for Ross was established by the archive. His Git
identity therefore uses the explicitly non-deliverable placeholder
`ross.hatton@contributors.problemarium.invalid`. It is an attribution identifier,
not a claimed contact address. Larry's `lhawe2@mit.edu` is recorded in MATLAB
headers; Rainer's `rainer.hillebrand@muenster.de` is recorded in the utility
headers. These are historical addresses, not assertions of current reachability.

## History correction before publication

The initial import used placeholder authors for 16 tooling, documentation and
incidental files. After confirmation, ten files in nine reconstructed commits
were assigned the authors above. Six commits also credit Larry with co-author
trailers. Every existing commit tree, author timestamp, committer identity and
committer timestamp was preserved. Descendant commit IDs changed as a consequence
of the author metadata and trailer corrections.

The captured `archive-manifest.json` and original `import_archive.py` remain
unchanged as records of the initial import. In particular, the manifest's
`git_author` records the **initial** attribution rather than the later corrected
history. This document records the correction; the original import script is not
a release-generation script.

The initial local tip was `ad63993c5084de35a1116aa323e05f534fe7cf1a`.
The corrected tip, before release documentation and the GitHub history join,
was `4299c0f88ac448bd91e18873a5d5689ff6d63763`.

## Preservation check on 2026-11-04

All 1,854 imported files matched their captured SHA-256 values in both the
repository and Dropbox. All repository modification timestamps matched the
manifest. Dropbox's Finder icon file had a newer modification timestamp,
`1793753840299847110` ns instead of `1793246676134618398` ns, with identical bytes.
Every other source modification timestamp matched. The source was not changed
by the release preparation.

## Windows launcher retirement (2026-11-05)

`Archive.bat` and `Autorunperl.bat` were removed from the maintained branch
when the supported build workflow was limited to macOS and Linux. Their
exact original bytes remain in the published `1.0.0` snapshot. The neutral
import identities and historical path associations listed above describe
that imported snapshot; they do not make the launchers current build tools
or establish additional file authorship. David Cuff's confirmed historical
workflow contribution remains credited in the README.
