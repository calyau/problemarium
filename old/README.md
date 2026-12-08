# Historical material

This directory holds the historical material moved during the December 8, 2026
cleanup. Current project documentation is in [docs](../docs/), and maintained
book templates and saved products are in [books](../books/).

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
| `archivenew/` maintained templates and saved products | `books/staged/` |
| `archive/ArchiveWithSolutions.pdf` and `.tex` | `old/archive/` |
| `archive/Archive.aux`, `.log`, `.out`, `.toc` | `old/archive/` |
| The 38 flat `archive/Auxfiles/<filename>` copies | `old/archive/Auxfiles/<filename>` |

The flat attachment copies belong to the earlier collection layout.
The current builder exports canonical scripts into a nested directory tree.
`ArchiveWithSolutions` is an older book snapshot. The maintained main book
already includes Problems and Solutions chapters.

Files were moved with their bytes, permission modes, and modification times
preserved. Historical source credits remain in those files. The original
import manifest and revision-specific correction records retain their original
paths and hashes, with this table providing the current locations.

Both `books/main/` and `books/staged/` are active. Fresh Perl outputs still use
`archive/` and `archivenew/` inside the selected output workspace, preserving
the documented command interface. The source template lookup accepts both the
current and earlier source layouts. Saved inventories remain verbatim records
of their original generated workspaces.

The old issue-register questions and source notices remain documented in
[historical issues](../docs/provenance/HISTORICAL-ISSUES.md) and
[source notices](../docs/provenance/SOURCE-NOTICES.md).
