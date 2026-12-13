# Confirmed contributors and reconstructed Git credits

## Current locations

The path witnesses described by older records identify their named historical
revisions. The December 8 cleanup moved historical manuals and unused material
to `old/`, and maintained books to `books/main/` and `books/staged/`. See the
[move record](../../old/README.md).

## Confirmation

On 2026-11-04 Duncan McGreggor relayed David Trumper's confirmation of the
contributor list identified in the archive. David also requested acknowledgement
of MIT mechanical engineering faculty for contributions to the problem sets,
and successive teaching assistants for their fixes and improvements. These
collective contributions are credited in the README without inventing individual
names or per-file ownership.

The README acknowledges Ross Hatton, Larry Hawe, Justin Verdirame, David Cuff
and Rainer Hillebrand alongside David, his students, the faculty and teaching
assistants. David Cuff's association with the historical Windows build workflow
is preserved without treating a working-directory reference as file authorship.
Rainer Hillebrand's original utility notices remain applicable.

## Historical attribution scope

Ross Hatten, displayed as Ross Hatton through `.mailmap`, is credited with
creating the original archive publishing tools and documentation. Original
headers identify Larry Hawe as a modifier; reconstructed history includes him
as co-author where the surviving records explicitly support that credit. The
spelling in original records is preserved in their historical versions.

Rainer Hillebrand is credited for the separate text-replacement utilities and
their original notices. The import assigned neutral identity to six unsigned
or incidental entries; that import identity records the act of preserving them,
not unrecorded authorship.

All mathematics, professorial and teaching material retains
`David Trumper <trumper@mit.edu>` as its reconstructed primary author, following
Duncan's instruction. Some teaching models have more specific surviving
contributor notices for Larry Hawe and Justin Verdirame; those original notices
remain unchanged, and the README credits their contributions alongside David's.

## Names and email addresses

The source records use both **Ross Hatten** and **Ross Hatton**. `.mailmap`
displays **Ross Hatton** consistently in mailmap-aware Git commands, including
`git shortlog` and `git log --use-mailmap`.

No personal email address for Ross was established by the archive. His Git
identity therefore uses the explicitly non-deliverable placeholder
`ross.hatton@contributors.problemarium.invalid`. It is an attribution identifier,
not a claimed contact address. Larry's `lhawe2@mit.edu` and Rainer's
`rainer.hillebrand@muenster.de` are recorded in historical source headers; these
are historical addresses, not assertions of current reachability.

## History correction before publication

The initial import used placeholder authors for 16 tooling, documentation and
incidental entries. After confirmation, ten entries in nine reconstructed
commits were assigned the authors above. Six commits also credit Larry with
co-author trailers. Every existing commit tree, author timestamp, committer
identity and committer timestamp was preserved. Descendant commit IDs changed
as a consequence of the author metadata and trailer corrections.

The initial attribution record remains a record of that first import, not the
later corrected history. The initial local tip was
`ad63993c5084de35a1116aa323e05f534fe7cf1a`. The corrected tip, before release
documentation and the GitHub history join, was
`4299c0f88ac448bd91e18873a5d5689ff6d63763`.

## Preservation check on 2026-11-04

All 1,854 imported files matched their captured SHA-256 values in both the
repository and Dropbox. All repository modification timestamps matched the
capture record. Dropbox's Finder icon file had a newer modification timestamp,
`1793753840299847110` ns instead of `1793246676134618398` ns, with identical
bytes. Every other source modification timestamp matched. The source was not
changed by the release preparation.

## Windows launcher retirement (2026-11-05)

The two Windows launchers were removed from the maintained branch when the
supported build platforms were limited to macOS and Linux. Their exact original
bytes remain in the published `1.0.0` snapshot. Their historical path
associations describe that imported snapshot; they do not make the launchers
current build tools or establish additional file authorship. David Cuff's
confirmed historical workflow contribution remains credited in the README.
