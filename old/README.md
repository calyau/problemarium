# Historical material

This directory holds material moved during the December 8, 2026 cleanup.
Current project documentation is in [docs](../docs/), and maintained book
templates and saved products are in [books](../books/).

## Moves from the previous layout

| Previous location | Current location |
| --- | --- |
| `Documentation/` | `old/Documentation/` |
| `Old and Unused Files/` | `old/Old and Unused Files/` |
| `SP2005PS4Sol.pdf` | `old/SP2005PS4Sol.pdf` |
| `figures.eps` | `old/figures.eps` |
| Finder `Icon` file with a trailing carriage return | Same filename under `old/` |
| `archive/` maintained templates, book, driver and inventory | `books/main/` |
| `archive/Auxfiles/<topic>/<problem>/` current downloads | `books/main/Auxfiles/<topic>/<problem>/` |
| `archivenew/` candidate templates and saved products | `books/staged/` |
| `archive/ArchiveWithSolutions.pdf` and `.tex` | `old/archive/` |
| `archive/Archive.aux`, `.log`, `.out`, `.toc` | `old/archive/` |
| The 38 flat `archive/Auxfiles/<filename>` copies | `old/archive/Auxfiles/<filename>` |

The flat attachment copies belong to the earlier collection layout.
The current builder exports canonical scripts into a nested directory tree.
`ArchiveWithSolutions` is an older book snapshot. The maintained main book
already includes Problems and Solutions chapters.

Files were moved with their bytes, permission modes, and modification times
preserved. Historical source credits remain with those files. Historical path
and hash details remain available in prior repository history.

The books are organized by purpose: `books/main/` contains the supported main
book templates and saved products; `books/staged/` holds templates and saved
products for candidate additions to the main collection. Fresh Rust builds use
the same pipeline for the main collection and candidate additions, selected
with the `main` and `staged` keys. New workspaces default to `archive/Archive.pdf`
for the main book and `archivenew/ArchiveNew.pdf` for candidate additions.
Earlier saved workspaces for candidate additions use the historical
`archivenew/` name. The source template lookup also accepts the earlier source
layout. Saved inventories remain records of their original generated
workspaces.

The old issue-register questions and source notices remain documented in
[historical issues](../docs/provenance/HISTORICAL-ISSUES.md) and
[source notices](../docs/provenance/SOURCE-NOTICES.md).
