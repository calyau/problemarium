# Project history

Problemarium grew out of David Trumper's wish to share a career's worth of
engineering mathematics problems with students and educators, wherever they
are. This page follows the collection from its MIT teaching roots to the
maintained problem book and the planned Rust tools.

## A teaching collection, and a friendship

David accumulated the problems over decades of teaching at MIT. The collection
includes mathematical exercises, physical-system models, diagrams, worked
solutions, and MATLAB examples. His students, fellow MIT mechanical engineering
faculty, and successive teaching assistants contributed problems, corrections,
and improvements.

Duncan McGreggor and David came to know each other through music, including
Berklee and bass, and found a shared enthusiasm for curiosity, teaching, and
mentoring. In 2026, Duncan began helping David preserve the collection and
make its software easier to use and maintain. The long-term aim was a
downloadable command-line tool that David, or an LLM working with him, could
use to look after the material.

Problemarium became the project's working name. With David's blessing,
`calyau/problemarium` became its initial GitHub home, with the possibility of
a later transfer to an organization for David's teaching efforts.

## The original archive and book generator

The surviving archive already contained a substantial publishing system.
Individual LaTeX problem files were organized by topic, with related figures,
solutions, and scripts kept alongside them. Perl programs assembled those
files into a book. A separate `ProblemsNew/` collection provided a place for
candidate additions to the main collection.

The surviving scripts and manuals credit Ross Hatton, whose name also appears
as Ross Hatten, with the original archive tooling and documentation, and Larry
Hawe with subsequent modifications. The original manual explains the move to
a topic-based book and the use of fixed problem identifiers when new material
was added. It is preserved with the other historical documentation.
[Original archive manual](../old/Documentation/ArchiveDocumentation.tex),
[contributor records](provenance/CONTRIBUTORS.md).

## Preserving the collection in 1.0

The modern repository began with a November 2, 2026 import of David's surviving
archive. The import retained all 1,854 original files, including source material,
generated books, earlier tools, and working files. The `1.0.0` snapshot,
prepared on November 4, preserved their original directory structure and bytes.
At that point the Perl tools were retained as legacy material and the new CLI
was a future goal. The original README remains available at that tag.
[The 1.0.0 README](https://github.com/calyau/problemarium/blob/1.0.0/README.md).

Git history was reconstructed using the surviving file modification times.
This records the preserved snapshot in timestamp order; it does not recover
the original sequence of development edits. The import manifest records paths,
hashes, sizes, permissions, and filesystem timestamps, and the provenance
documentation describes the preservation checks.
[Import provenance](provenance/IMPORT.md),
[original manifest](provenance/archive-manifest.json).

David confirmed the contributor list, as relayed by Duncan on November 4.
The repository credits the teaching material to David and the respective
contributors. Surviving notices supplied individual tooling credits, and
`.mailmap` provides a consistent display for Hatton/Hatten name variants.
The detailed record explains the attribution corrections made before the
initial publication.
[Copyright and credits](../README.md#copyright-and-credits),
[attribution history](provenance/CONTRIBUTORS.md).

## Restoring the publishing workflow in 1.1

The next step was to make the existing collection reliably usable before
porting its tools. An assessment of the Perl, LaTeX, problem files, and
numerical examples identified software defects and editorial questions.
The 1.1 series restored book generation on Perl 5.44.0 and established a
maintained macOS/Linux workflow.

The repairs covered source and output boundaries, filename and encoding
handling, scoped references, figure fitting, and downloadable script paths.
Missing, placeholder, and nonempty solutions gained distinct representations
in the inventory and book. Selected MATLAB examples received runtime fixes
and GNU Octave checks. The maintained main book includes both Problems and
Solutions chapters, and the candidate collection has its own generated book.
[Current building guide](BUILDING.md),
[MATLAB and Octave checks](MATLAB.md).

Targeted editorial changes were recorded separately, with their authorizations,
exact source changes, and verification evidence. Those records distinguish
software and rendering checks from assessment of the mathematics.
[Editorial corrections](changes/2026-11-04-editorial-corrections.md),
[Differential Equations 1 addendum](changes/2026-11-05-diffeq1-corrections.md).

The Windows launchers were retired as the maintained workflow settled on
macOS and Linux. Their original versions remain recoverable from `1.0.0`.
The main and candidate books were rebuilt with their associated downloads,
and the existing tools gained clearer instructions for David and LLM use.

## Clearer organization

In December 2026, the repository layout was simplified. Maintained templates
and saved products moved to `books/main/` and `books/staged/`. The latter
serves candidate additions to the main collection. Historical manuals, unused
material, a superseded book, and old build files moved into `old/`, while
`docs/` became the home for current project documentation.

Fresh Perl builds retain the established `archive/` and `archivenew/`
directory names inside their output workspaces. The generator also accepts
the earlier source-template layout. The move record maps historical paths to
their current locations.
[Layout and move record](../old/README.md).

## Maintenance and source records

The maintained replacement utilities preview literal text changes as unified
diffs. Applying changes requires an explicit option and a recovery directory.
The import helper has explicit source and destination arguments and a read-only
verification mode. Its maintenance tests use throwaway snapshots. The
operational guide documents these commands and their recovery behavior.
[Maintenance tools](MAINTENANCE.md).

Two historical issue-register notes and an absent-solution entry were retained
for clarification with David. Source labels, acknowledgements, and the original
replacement-utility terms also have their own records. These distinguish the
repository's software license, surviving notices, and questions awaiting
content-owner clarification.
[Historical questions](provenance/HISTORICAL-ISSUES.md),
[source notices](provenance/SOURCE-NOTICES.md).

## Looking toward 2.0

The planned 2.0 series moves the builder to Rust, using clap for its CLI,
confyg for TOML configuration, and twyg for logging. Its first goal is the
current generator's complete workflow, through LaTeX to PDF, with configurable
document organization and useful machine-readable results.

That foundation is intended to support later commands for inspecting the
collection and helping David add, update, and organize problems. The 1.1 series
is the final planned Perl line, with further feedback from David continuing
to guide the teaching material.
