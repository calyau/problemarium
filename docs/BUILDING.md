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
`Auxfiles/<topic>/<problem>/<filename>` attachment copies. A `Problems` or
`ProblemsNew` symlink points back to the read-only source so the TeX driver can
use the established relative paths. Inventory paths identify the exact selected
source and solution files; figure mapping values are complete selected PDF
filenames, including their actual extension spelling.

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

This initial regenerated PDF preserves the published 1.0.0 teaching content for
comparison. Existing duplicate-label/undefined-reference diagnostics and
placeholder or absent solutions remain recorded work for the next correction
arc. A successful TeX run does not verify mathematics, close old links, or
certify MATLAB/Simulink execution. The builder resolves case-only figure names
in generated input scope and records the actual filename; it does not rename
teaching files. For strict exact-case verification, use a case-sensitive Linux filesystem and
set `texmf_casefold_search=0` for the build; TeX may otherwise perform its own
case-folded fallback lookup. macOS alone cannot expose every filename collision.
