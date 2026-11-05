# Building the Problemarium books

## Prerequisites

Use Perl 5.44.0 and `pdflatex` from a TeX Live installation. The maintained
headers decode the preserved teaching-source bytes as Windows-1252 (`cp1252`);
no source recoding is performed.

## Commands

Run from any working directory; paths with spaces are supported:

```sh
perl /path/to/problemarium/Archive.pl --output /path/to/new-main-build
perl /path/to/problemarium/ArchiveNew.pl --output /path/to/new-staged-build
```

Both commands require a previously nonexistent output path outside the selected
source checkout; the builder refuses to write anywhere inside that source tree.
Optional flags are
`--source-root ROOT` (defaults to the wrapper's repository),
`--pdflatex EXECUTABLE` (defaults to `pdflatex` on `PATH`), and
`--generate-only` (write the driver, inventory and attachments without rendering
or claiming a PDF). A build uses a sibling staging directory; after all checked
steps succeed, it renames that directory to the requested output. Failed staging
and pass logs are retained for diagnosis. Existing output is never replaced.

The workspace contains `archive/Archive.tex` or `archivenew/ArchiveNew.tex`,
the PDF after a rendered build, `inventory.json`, per-pass TeX logs, and
`archive/Auxfiles/<topic>/<problem>/<filename>` (or the staged equivalent)
attachment copies. A `Problems` or `ProblemsNew` symlink points back to the
read-only source for the driver and script listings. Download actions use
`Auxfiles/...` relative to the PDF's directory, so the PDF and its attachment
tree remain together when the workspace is moved.

Inventory source paths are relative to the source checkout. Attachment
destinations are relative to the output workspace and include the book
directory, such as `archive/Auxfiles/...`; they are not staging paths or
absolute paths. Each attachment record includes its exact filename, role, and
SHA-256. Input records retain exact selected primary and solution filenames,
stable `prob:id:<collection>/<topic>/<problem>/<P-or-S>` references, and any
unique legacy title aliases. Ambiguous title aliases are omitted; a source
reference to one fails preflight and must use a stable ID.

Solution state is recorded as `absent`, `placeholder`, or `nonempty`. Absent
solutions receive a message that no written solution is included. Placeholder
files receive a separate message identifying the placeholder. Nonempty means
only that a file contains material; it does not certify completeness or
correctness. Solution headings and associated solution-script listings remain
present in all three states.

Rendered builds also write `figure-geometry.tsv` beside the PDF. It records
each figure after caller options and intrinsic PDF rotation, including the
graphic and caption total height, the line/page limits, and whether the graphic
was reduced. The renderer preserves aspect ratio and limits the combined figure
and caption height to 0.8 of the text height. This is a fit check for the
current caption and page layout, not a guarantee for arbitrarily long future
captions.

## Maintained and historical books

A fresh main build contains both Problems and Solutions chapters from the
current `Problems/` collection. The retained `archive/ArchiveWithSolutions.tex`
and `archive/ArchiveWithSolutions.pdf` are earlier collection snapshots,
superseded by this maintained main build. They remain for provenance and are
not supported build entrypoints or current-population oracles.

The staged workflow regenerates from `ProblemsNew/` through `ArchiveNew.pl`;
the saved staged driver is not an input to generation. Use the maintained
commands above to create current drivers in a fresh output workspace.

## Supported and historical tools

`Archive.pl` and `ArchiveNew.pl` are the maintained public entrypoints. Perl
files under `Old and Unused Files/` and EPS conversion helpers are historical;
their syntax compatibility does not make them supported or safe build commands.
The root replacement utilities are separate historical tools, not part of book
building.

## First-build status and limits

This regenerated PDF preserves the published teaching content for comparison.
The maintained build scopes ordinary equation, figure, and section labels to
their problem and P/S role, while stable problem IDs remain global. Three TeX
passes must leave no unresolved references or duplicate labels/destinations.
A successful TeX run does not verify mathematics or certify MATLAB/Simulink
execution. The two ActivLab citations are retained as historical absolute URLs;
they are not local attachment links. The builder resolves case-only figure names
in generated input scope and records the actual filename; it does not rename
teaching files. For strict exact-case verification, use a case-sensitive Linux filesystem and
set `texmf_casefold_search=0` for the build; TeX may otherwise perform its own
case-folded fallback lookup. macOS alone cannot expose every filename collision.
